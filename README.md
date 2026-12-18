# Student Performance Prediction System

A machine-learning web application that predicts a student's academic performance level (Low, Medium, or High) and stores student records in PostgreSQL.

## Features

- Predict student performance from academic and educational inputs.
- Save predictions and student records to PostgreSQL.
- View, search, and filter student records.
- Display dashboard metrics and performance-level statistics.

## Technology Stack

- **Frontend:** Python, Streamlit, Pandas, Requests
- **Backend:** Python, Flask, Gunicorn
- **Machine Learning:** scikit-learn, joblib
- **Database:** PostgreSQL
- **Containers:** Docker and Docker Compose

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit frontend |
| `backend.py` | Flask REST API and prediction logic |
| `Dockerfile.frontend` | Builds the frontend image |
| `Dockerfile.backend` | Builds the backend image |
| `docker-compose.yml` | Runs the frontend and backend containers |
| `requirements-frontend.txt` | Frontend Python dependencies |
| `requirements-backend.txt` | Backend Python dependencies |
| `student_performance_model_docker.pkl` | Trained model used by Docker |
| `student_preprocessor_docker.pkl` | Preprocessing pipeline used by Docker |
| `.env.example` | Example environment variable file |

## Prerequisites

- Docker Desktop with Docker Compose.
- A PostgreSQL database reachable from the backend container.
- The PostgreSQL database must be named `student_performance_db` and contain the `public.students` table with the columns used in `backend.py`.

> **Database note:** The current `docker-compose.yml` starts the frontend and backend only; it does not create a PostgreSQL container or initialize the database table. Configure your PostgreSQL container/service so the backend can resolve the hostname `student-postgres` on the same Docker network, or update `DB_HOST` in `docker-compose.yml` to the reachable database hostname. Ensure the database and table exist before using the application.

## Run with Docker Compose

1. Clone this repository and open its directory.
2. Create a local `.env` file from the example:
   - Windows PowerShell: `Copy-Item .env.example .env`
   - macOS/Linux: `cp .env.example .env`
3. Open `.env` and replace the placeholder with your PostgreSQL password:

   ```env
   DB_PASSWORD=your_local_postgres_password
   ```

   Do not commit the real `.env` file.
4. Make sure PostgreSQL is running, the database/table are initialized, and the backend can reach it using the configured `DB_HOST`.
5. Build and start the application:

   ```bash
   docker compose up --build
   ```

6. Open the frontend at [http://localhost:8501](http://localhost:8501).

To stop the containers, press `Ctrl+C`, then run `docker compose down` in another terminal if needed.

## Backend API

The Flask backend provides these endpoints:

- `GET /health` — backend and database health check.
- `GET /api/dashboard` — dashboard totals and student-level counts.
- `POST /api/predict` — predict a student's level and save the record.
- `GET /api/students` — list student records.
- `GET /api/statistics` — performance-level statistics.

The frontend communicates with the backend using the `API_BASE_URL` environment variable, set to `http://backend:5000` by Docker Compose.

## Security

- Keep your real `.env` file and database password private.
- Only commit `.env.example`, which contains a placeholder value.
- Do not upload real student personal data or database backups to a public repository.

## Project Purpose

This project demonstrates the integration of machine learning, a REST API, a web interface, relational database storage, and containerization in an academic student-performance prediction application.
