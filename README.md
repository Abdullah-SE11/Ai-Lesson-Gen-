# AI Lesson Planner

Monorepo:
- `backend/`: FastAPI API (Cloud Run)
- `frontend/`: Flutter Web app (Firebase Hosting)

## Backend (local)

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```

Health check:
- `GET http://localhost:8000/api/health`

## Backend (Cloud Run, GCP)

- Build and deploy (example):

```bash
gcloud run deploy ai-lesson-planner-api ^
  --source backend ^
  --region us-central1 ^
  --allow-unauthenticated=false
```

- Set env vars / secrets (minimum):
  - `FIREBASE_PROJECT_ID`
  - `FIREBASE_SERVICE_ACCOUNT_JSON` (Secret Manager recommended)
  - `AI_PROVIDER` + `OPENAI_API_KEY` or `GEMINI_API_KEY`
  - `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_ID`
  - `FRONTEND_BASE_URL`

## Frontend (Flutter Web + Firebase Hosting)

Prereqs: install Flutter SDK + FlutterFire CLI, then configure Firebase.

- Build:

```bash
cd frontend
flutter pub get
flutter build web --dart-define=API_BASE_URL=https://YOUR_CLOUD_RUN_URL
```

- Deploy:

```bash
firebase deploy --only hosting
```

