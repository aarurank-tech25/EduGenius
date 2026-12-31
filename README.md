# EduGenius — AI-Powered Personalized Learning Platform

EduGenius is a full-stack, Dockerized AI-powered personalized learning platform built with **React + TypeScript + Vite + Tailwind CSS**, **FastAPI + SQLAlchemy + PostgreSQL**, and **Scikit-learn** for recommendations, learning path generation, and doubt assistance.

## Project Structure

- `frontend/` — React, TypeScript, Vite, Tailwind CSS application
- `backend/` — FastAPI REST API, JWT authentication, SQLAlchemy ORM, Alembic migrations, seed data
- `ml/` — Scikit-learn TF-IDF course recommender, learning path generator, and AI doubt assistant (with local NLP fallback)
- `tests/` — Backend pytest suite (`tests/backend/test_api.py`)
- `.github/workflows/ci.yml` — GitHub Actions CI/CD (tests, build, Docker, GHCR)
- `docker-compose.yml` — PostgreSQL + Backend + Frontend orchestration
- `render.yaml` — Render deployment blueprint

## Running Locally with Docker Compose

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Start all services:
   ```bash
   docker compose up --build
   ```
3. Access the platform:
   - Frontend: `http://localhost:5173`
   - Backend API Docs: `http://localhost:8000/docs`

### Demo Accounts (Seeded Automatically)
- **Student**: `student@edugenius.ai` / `Student@1234`
- **Instructor**: `instructor@edugenius.ai` / `Instructor@1234`
- **Admin**: `admin@edugenius.ai` / `Admin@1234`

## Running Tests

### Backend
```bash
PYTHONPATH=backend:. pytest tests/backend -v
```

### Frontend 

```bash
cd frontend
npm ci
npm test
npm run build
```

