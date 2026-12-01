# Project Architecture — MediPredict

## 1. Architectural Overview

MediPredict uses a modular **3-Tier Web Architecture** designed for maintainability, clear separation of concerns, and cloud readiness:

1. **Presentation Layer (`templates/` + `static/`)**:
   - Server-rendered Jinja2 templates inheriting from `templates/base.html`.
   - Shared CSS design system (`static/css/styles.css`) and modular vanilla JavaScript (`nav.js`, `symptom-checker.js`, `disease-guide.js`).
   - Communicates asynchronously with backend JSON endpoints via the browser Fetch API.
2. **Application & API Layer (`app.py`, `wsgi.py`, `config.py`)**:
   - Flask application factory (`create_app()`) exposing 4 HTML pages and 5 JSON endpoints (`/predict`, `/api/diseases`, `/api/diseases/<name>`, `/api/symptoms`, `/api/stats`, `/health`).
   - Environment-driven configuration (`config.py`) and JSON/HTML error handlers (`400`, `404`, `500`).
3. **Data & Storage Service Layer (`services/dataset_service.py`)**:
   - `DatasetService` abstracts dataset loading from either **Amazon S3** (`boto3`) or **local CSV** (`disease_symptom_data.csv`), validates columns, precomputes normalized symptom sets, builds the unique disease catalog, and executes symptom matching.

---

## 2. Request & Data Flow

```text
User Browser
   │
   ├── GET /, /symptom-checker, /disease-guide, /about ──► Flask Jinja2 Templates ──► HTML Response
   │
   ├── POST /predict {"symptoms": "..."}
   │      └──► app.py validates JSON & length
   │             └──► DatasetService.predict_by_symptoms()
   │                    └──► Lowercase set-subset match against disease_symptom_data.csv
   │                           ├── Match found ──► HTTP 200 JSON (disease, causes, precautions, medicines)
   │                           └── No match    ──► HTTP 404 JSON error
   │
   ├── GET /api/diseases?q=...&symptom=... ──► Filtered catalog from DatasetService ──► HTTP 200 JSON
   ├── GET /api/symptoms                   ──► 26 symptom terms + 10 combinations ──► HTTP 200 JSON
   ├── GET /api/stats                      ──► Genuine CSV counts + storage status ──► HTTP 200 JSON
   └── GET /health                         ──► Service & dataset readiness JSON     ──► HTTP 200 / 503
```

---

## 3. Live Prediction vs. Offline Machine Learning Pipeline

To maintain complete technical accuracy:

- **Live Web Prediction (`/predict`)**:
  - Uses deterministic **CSV set-subset matching** implemented in `DatasetService.predict_by_symptoms()`.
  - Normalizes user symptoms into a lowercase set and checks `input_set.issubset(row_symptom_set)` against records from `disease_symptom_data.csv`.
- **Offline ML Pipeline (`train_model.py`)**:
  - Separate script using `CountVectorizer`, `LabelEncoder`, `train_test_split` (80/20), `RandomForestClassifier` (`n_estimators=100`), `GridSearchCV`, `cross_val_score`, `confusion_matrix`, and `joblib.dump()`.
  - Produces `random_forest_model.pkl`, `vectorizer.pkl`, and `label_encoder.pkl` for ML experimentation and academic evaluation. It is **not** invoked by the live `/predict` endpoint.

---

## 4. Cloud Architecture Summary

### Implemented in Codebase
- Production WSGI entry point (`wsgi.py`) with `gunicorn` (Linux) and `waitress` (Windows).
- Health-check endpoint (`GET /health`) reporting readiness, record count, and active dataset source.
- Amazon S3 dataset retrieval via `boto3` (`DATASET_SOURCE=s3`) with IAM/env-var authentication and automatic fallback (`ALLOW_S3_FALLBACK=true`).
- Cloud deployment definitions: `Procfile`, `render.yaml`, `Dockerfile`, `.dockerignore`, `.env.example`.

### Future / Optional Enhancements
- Live public cloud hosting URL (requires user's cloud provider account/deployment step).
- Managed database (PostgreSQL / DynamoDB) for user/admin-managed conditions.
- Integrating live ML model inference alongside confidence scores.
