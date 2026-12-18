"""Flask backend for the Student Performance Prediction project."""

from functools import lru_cache
from pathlib import Path
import os
from decimal import Decimal

import joblib
import pandas as pd
import psycopg
from flask import Flask, jsonify, request


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "student_performance_model_docker.pkl"
PREPROCESSOR_PATH = BASE_DIR / "student_preprocessor_docker.pkl"

FEATURES = [
    "hours_studied",
    "attendance",
    "sleep_hours",
    "previous_scores",
    "tutoring_sessions",
    "motivation_level",
    "parental_involvement",
    "access_to_resources",
]

LEVEL_TRANSLATION = {
    "Düşük": "Low",
    "Orta": "Medium",
    "Yüksek": "High",
    "Low": "Low",
    "Medium": "Medium",
    "High": "High",
}

app = Flask(__name__)


def get_connection():
    """Open a PostgreSQL connection using environment-based settings."""
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise RuntimeError(
            "DB_PASSWORD ortam değişkeni tanımlı değil. "
            "PowerShell'de DB_PASSWORD değişkenini ayarlayın."
        )

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5434")),
        dbname=os.getenv("DB_NAME", "student_performance_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
    )


@lru_cache(maxsize=1)
def load_ml_components():
    """Load the trained model and preprocessor once per backend process."""
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model dosyası bulunamadı: {MODEL_PATH.name}")
    if not PREPROCESSOR_PATH.is_file():
        raise FileNotFoundError(
            f"Ön işleyici dosyası bulunamadı: {PREPROCESSOR_PATH.name}"
        )

    model = joblib.load(MODEL_PATH)
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    return model, preprocessor


def make_json_safe(value):
    """Convert database values such as Decimal to JSON-compatible values."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: make_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]
    return value


def error_response(message, status_code):
    return jsonify({"success": False, "error": str(message)}), status_code


@app.get("/health")
def health_check():
    """Check that Flask and the PostgreSQL connection are available."""
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        return jsonify({
            "success": True,
            "message": "Flask Backend ve PostgreSQL bağlantısı çalışıyor.",
        })
    except Exception as error:
        app.logger.exception("Health check failed")
        return error_response(error, 500)


@app.get("/api/dashboard")
def get_dashboard():
    """Return dashboard totals and counts grouped by student level."""
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM public.students")
                total_students = cursor.fetchone()[0]

                cursor.execute(
                    """
                    SELECT student_level, COUNT(*)
                    FROM public.students
                    GROUP BY student_level
                    """
                )
                rows = cursor.fetchall()

        levels = {"Düşük": 0, "Orta": 0, "Yüksek": 0}
        for level, count in rows:
            if level in levels:
                levels[level] = count

        return jsonify({
            "success": True,
            "total_students": total_students,
            "levels": levels,
        })
    except Exception as error:
        app.logger.exception("Dashboard request failed")
        return error_response(error, 500)


@app.post("/api/predict")
def predict_student():
    """Predict a student's level and save the student and prediction."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error_response("Geçerli bir JSON isteği gönderilmelidir.", 400)

    missing_fields = [field for field in FEATURES if field not in data]
    if missing_fields:
        return error_response(
            "Eksik alanlar: " + ", ".join(missing_fields), 400
        )

    try:
        numeric_fields = [
            "hours_studied",
            "attendance",
            "sleep_hours",
            "previous_scores",
            "tutoring_sessions",
        ]
        student_values = {}
        for field in numeric_fields:
            student_values[field] = int(data[field])

        for field in ("motivation_level", "parental_involvement", "access_to_resources"):
            raw_value = str(data[field])
            if raw_value not in LEVEL_TRANSLATION:
                return error_response(
                    f"{field} alanı Düşük, Orta veya Yüksek olmalıdır.", 400
                )
            student_values[field] = LEVEL_TRANSLATION[raw_value]

        # Basic range validation for the values collected by the Streamlit form.
        if not 0 <= student_values["hours_studied"] <= 24:
            return error_response("hours_studied 0 ile 24 arasında olmalıdır.", 400)
        if not 0 <= student_values["attendance"] <= 100:
            return error_response("attendance 0 ile 100 arasında olmalıdır.", 400)
        if not 0 <= student_values["sleep_hours"] <= 24:
            return error_response("sleep_hours 0 ile 24 arasında olmalıdır.", 400)
        if not 0 <= student_values["previous_scores"] <= 100:
            return error_response("previous_scores 0 ile 100 arasında olmalıdır.", 400)
        if not 0 <= student_values["tutoring_sessions"] <= 20:
            return error_response("tutoring_sessions 0 ile 20 arasında olmalıdır.", 400)

        student_data = pd.DataFrame(
            [[student_values[field] for field in FEATURES]],
            columns=FEATURES,
        )
        model, preprocessor = load_ml_components()
        encoded_data = preprocessor.transform(student_data)
        prediction = model.predict(encoded_data)
        student_level = str(prediction[0])

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO public.students (
                        hours_studied,
                        attendance,
                        sleep_hours,
                        previous_scores,
                        tutoring_sessions,
                        motivation_level,
                        parental_involvement,
                        access_to_resources,
                        student_level
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING student_id
                    """,
                    (
                        student_values["hours_studied"],
                        student_values["attendance"],
                        student_values["sleep_hours"],
                        student_values["previous_scores"],
                        student_values["tutoring_sessions"],
                        student_values["motivation_level"],
                        student_values["parental_involvement"],
                        student_values["access_to_resources"],
                        student_level,
                    ),
                )
                new_student_id = cursor.fetchone()[0]

        return jsonify({
            "success": True,
            "student_id": new_student_id,
            "student_level": student_level,
            "message": "Öğrenci başarıyla tahmin edildi ve kaydedildi.",
        })
    except (TypeError, ValueError) as error:
        return error_response(f"Geçersiz öğrenci bilgisi: {error}", 400)
    except Exception as error:
        app.logger.exception("Prediction request failed")
        return error_response(error, 500)


@app.get("/api/students")
def get_students():
    """Return student records, newest first."""
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM public.students ORDER BY student_id DESC"
                )
                column_names = [item.name for item in cursor.description]
                rows = cursor.fetchall()

        students = [
            make_json_safe(dict(zip(column_names, row))) for row in rows
        ]
        return jsonify({"success": True, "students": students})
    except Exception as error:
        app.logger.exception("Student records request failed")
        return error_response(error, 500)


@app.get("/api/statistics")
def get_statistics():
    """Return total student count and the three achievement-level counts."""
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT student_level, COUNT(*)
                    FROM public.students
                    GROUP BY student_level
                    """
                )
                rows = cursor.fetchall()

        levels = {"Düşük": 0, "Orta": 0, "Yüksek": 0}
        for level, count in rows:
            if level in levels:
                levels[level] = count

        return jsonify({
            "success": True,
            "total": sum(levels.values()),
            "levels": levels,
        })
    except Exception as error:
        app.logger.exception("Statistics request failed")
        return error_response(error, 500)


if __name__ == "__main__":
    # Local development server. Docker configuration will be prepared later.
    app.run(host="127.0.0.1", port=5000, debug=False)
