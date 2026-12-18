import os
import requests
import pandas as pd
import streamlit as st


# ==================================
# 1. FLASK BACKEND CONNECTION
# ==================================

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5000")


def api_get(endpoint):
    """Send a GET request to the Flask backend and return its JSON response."""
    response = requests.get(f"{API_BASE_URL}{endpoint}", timeout=20)
    response.raise_for_status()
    result = response.json()
    if not result.get("success", False):
        raise RuntimeError(result.get("error", "Backend isteği başarısız oldu."))
    return result


def api_post(endpoint, payload):
    """Send a JSON POST request to the Flask backend."""
    response = requests.post(
        f"{API_BASE_URL}{endpoint}", json=payload, timeout=30
    )
    response.raise_for_status()
    result = response.json()
    if not result.get("success", False):
        raise RuntimeError(result.get("error", "Backend isteği başarısız oldu."))
    return result


# ==================================
# 2. PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="Öğrenci Performans Sistemi",
    page_icon="🎓",
    layout="wide"
)


# ==================================
# 3. CUSTOM CSS DESIGN
# ==================================

st.markdown("""
<style>
.stApp {
    background-color: #F7F3FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #8064A8, #563477);
}

[data-testid="stSidebar"] * {
    color: white;
}

.main-title {
    color: #563477;
    font-size: 34px;
    font-weight: 800;
}

.subtitle {
    color: #9277B3;
    font-size: 16px;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #E9DDF5;
    box-shadow: 0 4px 12px rgba(86, 52, 119, 0.07);
}

h1, h2, h3 {
    color: #563477 !important;
}

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(90deg, #A78BCA, #8064A8);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #563477;
    color: white;
}

.welcome-card {
    background: linear-gradient(120deg, #8064A8, #B99AD9);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin: 15px 0 25px 0;
    box-shadow: 0 5px 15px rgba(86, 52, 119, 0.12);
}

.welcome-card h2 {
    color: white !important;
}

.info-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #E9DDF5;
    margin-bottom: 15px;
}

.result-card {
    background: white;
    border: 2px solid #DCC9EF;
    border-radius: 18px;
    padding: 25px;
    text-align: center;
    margin-top: 20px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E9DDF5;
    border-radius: 12px;
}

hr {
    border-color: #E9DDF5;
}
</style>
""", unsafe_allow_html=True)


# ==================================
# 4. SIDEBAR MENU
# ==================================

st.sidebar.title("🎓 Öğrenci Sistemi")
st.sidebar.caption("Akıllı Performans Analizi")
st.sidebar.divider()

page = st.sidebar.radio(
    "Menü",
    [
        "Ana Sayfa",
        "Öğrenci Tahmini",
        "Öğrenci Kayıtları",
        "İstatistikler"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Student Performance Prediction")


# ==================================
# 5. MAIN HEADER
# ==================================

st.markdown(
    '<div class="main-title">🎓 Öğrenci Performans Tahmin Sistemi</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Makine Öğrenmesi ile Öğrenci Başarı Analizi</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================
# 6. ANA SAYFA - DASHBOARD
# ==================================

if page == "Ana Sayfa":
    st.header("🏠 Ana Sayfa")

    st.markdown("""
    <div class="welcome-card">
        <h2>Hoş Geldiniz! 🎓</h2>
        <p style="font-size:17px;">
            Öğrenci başarısını keşfedin ve performansını analiz edin.
        </p>
        <p>
            Machine Learning destekli öğrenci performans tahmin sistemi.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        dashboard = api_get("/api/dashboard")
        total_students = dashboard["total_students"]
        levels = dashboard["levels"]

        col1, col2, col3 = st.columns(3)
        col1.metric("👨‍🎓 Toplam Öğrenci", total_students)
        col2.metric("🎯 Model Doğruluğu", "%78.76")
        col3.metric("📊 Tahmin Sınıfı", "3")

        st.divider()
        st.subheader("📈 Öğrenci Başarı Dağılımı")

        dashboard_data = pd.DataFrame({
            "Öğrenci Seviyesi": ["Düşük", "Orta", "Yüksek"],
            "Öğrenci Sayısı": [
                levels.get("Düşük", 0),
                levels.get("Orta", 0),
                levels.get("Yüksek", 0)
            ]
        })

        if total_students > 0:
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.write("Öğrenci Sayıları")
                st.bar_chart(
                    dashboard_data,
                    x="Öğrenci Seviyesi",
                    y="Öğrenci Sayısı",
                    color="#8064A8"
                )

            with chart_col2:
                st.write("Başarı Seviyelerinin Dağılımı")
                st.vega_lite_chart(
                    dashboard_data,
                    {
                        "mark": {"type": "arc", "innerRadius": 65},
                        "encoding": {
                            "theta": {
                                "field": "Öğrenci Sayısı",
                                "type": "quantitative"
                            },
                            "color": {
                                "field": "Öğrenci Seviyesi",
                                "type": "nominal",
                                "scale": {
                                    "domain": ["Düşük", "Orta", "Yüksek"],
                                    "range": ["#D9A5C3", "#B99AD9", "#8064A8"]
                                }
                            },
                            "tooltip": [
                                {"field": "Öğrenci Seviyesi", "type": "nominal"},
                                {"field": "Öğrenci Sayısı", "type": "quantitative"}
                            ]
                        }
                    },
                    width="stretch"
                )
        else:
            st.info("Henüz öğrenci kaydı bulunmuyor.")

        st.divider()
        st.subheader("🎯 Öğrenci Başarı Seviyeleri")
        c1, c2, c3 = st.columns(3)
        c1.success("🔴 Düşük")
        c2.warning("🟡 Orta")
        c3.info("🟣 Yüksek")

    except Exception as error:
        st.error(f"Backend bağlantı hatası: {error}")
        st.info("Flask uygulamasının çalıştığını ve 5000 portunun açık olduğunu kontrol edin.")


# ==================================
# 7. ÖĞRENCİ TAHMİNİ
# ==================================

elif page == "Öğrenci Tahmini":
    st.header("🔮 Öğrenci Performans Tahmini")
    st.write("Öğrencinin bilgilerini girerek performans seviyesini tahmin edebilirsiniz.")

    with st.form("student_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📚 Akademik Bilgiler")
            hours = st.number_input("Günlük Çalışma Saati", min_value=0, max_value=24, value=5)
            attendance = st.number_input("Devam Oranı (%)", min_value=0, max_value=100, value=90)
            sleep = st.number_input("Uyku Saati", min_value=0, max_value=24, value=8)
            previous = st.number_input("Önceki Sınav Puanı", min_value=0, max_value=100, value=80)

        with col2:
            st.subheader("👨‍🎓 Eğitim Bilgileri")
            tutoring = st.number_input("Özel Ders Sayısı", min_value=0, max_value=20, value=2)
            motivation = st.selectbox("Motivasyon Seviyesi", ["Düşük", "Orta", "Yüksek"])
            parental = st.selectbox("Ebeveyn Katılımı", ["Düşük", "Orta", "Yüksek"])
            resources = st.selectbox("Eğitim Kaynaklarına Erişim", ["Düşük", "Orta", "Yüksek"])

        submitted = st.form_submit_button("✨ Performansı Tahmin Et")

    if submitted:
        category_map = {"Düşük": "Low", "Orta": "Medium", "Yüksek": "High"}
        student_data = {
            "hours_studied": int(hours),
            "attendance": int(attendance),
            "sleep_hours": int(sleep),
            "previous_scores": int(previous),
            "tutoring_sessions": int(tutoring),
            "motivation_level": category_map[motivation],
            "parental_involvement": category_map[parental],
            "access_to_resources": category_map[resources]
        }

        try:
            result = api_post("/api/predict", student_data)
            student_level = result["student_level"]
            new_student_id = result["student_id"]

            st.success("✅ Öğrenci başarıyla kaydedildi!")
            st.markdown(
                f"""
                <div class="result-card">
                    <h2>🎯 Tahmin Sonucu</h2>
                    <h1>{student_level}</h1>
                    <p>Öğrenci Numarası: {new_student_id}</p>
                </div>
                """,
                unsafe_allow_html=True
            )
        except Exception as error:
            st.error(f"Tahmin veya kayıt hatası: {error}")
            st.info("Flask uygulamasının çalıştığını kontrol edin.")


# ==================================
# 8. ÖĞRENCİ KAYITLARI
# ==================================

elif page == "Öğrenci Kayıtları":
    st.header("📋 Öğrenci Kayıtları")
    st.write("Sisteme kaydedilen öğrencileri görüntüleyebilir ve arayabilirsiniz.")

    try:
        records_result = api_get("/api/students")
        students = pd.DataFrame(records_result["students"])

        st.metric("👨‍🎓 Toplam Öğrenci", len(students))
        st.divider()

        search_col, filter_col = st.columns(2)
        with search_col:
            search_text = st.text_input(
                "🔍 Öğrenci Ara",
                placeholder="Öğrenci numarası veya bilgi giriniz..."
            )
        with filter_col:
            selected_level = st.selectbox(
                "Başarı Seviyesine Göre Filtrele",
                ["Tümü", "Düşük", "Orta", "Yüksek"]
            )

        filtered_students = students.copy()
        if not filtered_students.empty and search_text:
            search_results = filtered_students.astype(str).apply(
                lambda column: column.str.contains(
                    search_text, case=False, na=False
                )
            ).any(axis=1)
            filtered_students = filtered_students[search_results]

        if not filtered_students.empty and selected_level != "Tümü":
            filtered_students = filtered_students[
                filtered_students["student_level"] == selected_level
            ]

        st.write(f"Gösterilen öğrenci sayısı: {len(filtered_students)}")
        st.dataframe(filtered_students, width="stretch", hide_index=True)

        if filtered_students.empty:
            st.info("Aramanıza uygun öğrenci bulunamadı.")

    except Exception as error:
        st.error(f"Kayıtları yükleme hatası: {error}")
        st.info("Flask uygulamasının çalıştığını kontrol edin.")


# ==================================
# 9. İSTATİSTİKLER
# ==================================

elif page == "İstatistikler":
    st.header("📊 Öğrenci İstatistikleri")
    st.write("Öğrenci başarı seviyelerinin detaylı analizi.")

    try:
        stats = api_get("/api/statistics")
        total = stats["total"]
        levels = stats["levels"]
        low = levels.get("Düşük", 0)
        medium = levels.get("Orta", 0)
        high = levels.get("Yüksek", 0)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("👨‍🎓 Toplam", total)
        col2.metric("🔴 Düşük", low)
        col3.metric("🟡 Orta", medium)
        col4.metric("🟣 Yüksek", high)

        st.divider()
        chart_data = pd.DataFrame({
            "Öğrenci Seviyesi": ["Düşük", "Orta", "Yüksek"],
            "Öğrenci Sayısı": [low, medium, high]
        })

        if total > 0:
            chart_data["Yüzde"] = (
                chart_data["Öğrenci Sayısı"] / total * 100
            ).round(2)

            st.subheader("📈 Başarı Seviyesi Analizi")
            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.write("📊 Sütun Grafiği")
                st.bar_chart(
                    chart_data,
                    x="Öğrenci Seviyesi",
                    y="Öğrenci Sayısı",
                    color="#8064A8"
                )

            with chart_col2:
                st.write("🍩 Pasta Grafiği")
                st.vega_lite_chart(
                    chart_data,
                    {
                        "mark": {"type": "arc", "innerRadius": 65},
                        "encoding": {
                            "theta": {
                                "field": "Öğrenci Sayısı",
                                "type": "quantitative"
                            },
                            "color": {
                                "field": "Öğrenci Seviyesi",
                                "type": "nominal",
                                "scale": {
                                    "domain": ["Düşük", "Orta", "Yüksek"],
                                    "range": ["#D9A5C3", "#B99AD9", "#8064A8"]
                                }
                            },
                            "tooltip": [
                                {"field": "Öğrenci Seviyesi", "type": "nominal"},
                                {"field": "Öğrenci Sayısı", "type": "quantitative"},
                                {"field": "Yüzde", "type": "quantitative"}
                            ]
                        }
                    },
                    width="stretch"
                )

            st.divider()
            st.subheader("📌 Başarı Yüzdeleri")
            for _, row in chart_data.iterrows():
                st.write(f'{row["Öğrenci Seviyesi"]}: {row["Yüzde"]}%')
                st.progress(float(row["Yüzde"]) / 100)
        else:
            st.info("Henüz öğrenci kaydı bulunmuyor.")

    except Exception as error:
        st.error(f"İstatistik hatası: {error}")
        st.info("Flask uygulamasının çalıştığını kontrol edin.")
