# Complaint Management System

A full-stack complaint management application with a React frontend, Express/MongoDB API, and a separate FastAPI service for AI-assisted categorization, duplicate suggestions, priority scoring, summaries, and moderation.

## Repository layout

- `frontend/`: React + Vite user interface
- `backend/`: Express API, MongoDB models, authentication, complaint workflows
- `ai-service/`: FastAPI endpoints and Python AI helpers
- `docs/`: API and architecture documentation

## Requirements

- Node.js 20+
- Python 3.10+
- MongoDB
- A Gemini API key for AI-powered features

## Local setup

### Backend

```bash
cd backend
npm install
cp .env.example .env
```

Set the values in `backend/.env`, then start the API:

```bash
npm run dev
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_URL` only if your frontend configuration expects a non-default API host.

### AI service

```bash
cd ai-service
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Set `GEMINI_API_KEY` in `ai-service/.env`. The default model is `gemini-3.8-flash`; override it with `GEMINI_MODEL` if needed. Set `FRONTEND_ORIGINS` to a comma-separated list of trusted frontend origins when deploying.

## Configuration

See `backend/.env.example` and `ai-service/.env.example`. Never commit real credentials or production environment files.

## Important implementation notes

- Complaint creation uses the AI analysis service for optional summaries, duplicate suggestions, and priority recommendations.
- The moderation endpoint now returns HTTP 503 when the moderation provider is unavailable. It does not silently mark a request as allowed when it could not be checked.
- The backend CORS allowlist is configurable through `CLIENT_ORIGIN`.
- Installed Node dependencies are not source files and are excluded from Git. Run `npm install` in each app directory after cloning.
- User uploads are runtime data and are ignored by Git; keep only the upload placeholder in the repository.

## Current limitations

This repository still needs a full end-to-end test pass with a configured MongoDB instance, Gemini key, and frontend environment. AI output should be treated as a suggestion and reviewed by authorized staff before operational decisions.
