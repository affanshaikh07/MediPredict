# MediPredict: Cloud-Based Intelligent Disease Prediction and Healthcare Advisory System

MediPredict is a multi-page Python and Flask web application that provides preliminary disease-related information—possible disease, causes, precautions, and medicine reference notes—based on symptoms entered by users. It is built for an MCA Cloud Computing mini-project with clean separation between its live CSV symptom-matching engine, offline Machine Learning training pipeline, and cloud-ready deployment configuration.

> **Medical Disclaimer:** MediPredict is an educational and informational project only. It does **not** provide medical diagnoses, clinical evaluations, or prescriptions. Always consult a qualified healthcare professional before making medical decisions.

---

## Features

- **Home Page (`/`)**: Overview, 3-step workflow, platform feature cards, and live dataset statistics computed directly from `disease_symptom_data.csv` (1,000 records, 10 conditions, 26 unique symptom terms).
- **Symptom Checker (`/symptom-checker`)**:
  - Dataset-backed autocomplete suggestions and removable symptom chips.
  - Supports free comma-separated symptom typing and quick example buttons.
  - Asynchronous Fetch API submission to `POST /predict` without page reload.
  - Loading states, inline accessible error handling (`400`, `404`, network/server failures), and Try Again / Clear reset.
- **Disease Guide (`/disease-guide`)**:
  - Live backend-driven disease catalog (`GET /api/diseases`).
  - Search by keyword and filter by symptom, with empty-state handling.
  - Accessible native `<dialog>` modal showing full condition details and deep-linking into the Symptom Checker.
- **About & How It Works (`/about`)**:
  - Clear visual workflow, technology stack, and cloud architecture diagram.
  - Explicit distinction between the **live CSV set-subset symptom matching** in `/predict` and the **separate offline ML training pipeline** (`train_model.py`).
- **Cloud Readiness**:
  - Production WSGI entry point (`wsgi.py`) with Gunicorn (Linux) / Waitress (Windows).
  - `/health` endpoint for cloud readiness probes.
  - Optional Amazon S3 dataset loader via `boto3` (`services/dataset_service.py`) with local CSV fallback.
  - Ready-to-use `Procfile`, `render.yaml`, `Dockerfile`, and `.env.example`.

---

## Technologies Used

- **Backend**: Python, Flask, Flask-CORS, Jinja2, Pandas, Gunicorn / Waitress
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Fetch API, native `<dialog>`, Popover API navigation)
- **Cloud Integration**: Amazon S3 (`boto3`), environment variables (`config.py`, `python-dotenv`), Docker, Render Blueprint
- **Offline ML Training (`train_model.py`)**: Scikit-learn (`CountVectorizer`, `LabelEncoder`, `RandomForestClassifier`, `GridSearchCV`), Joblib, Matplotlib, Seaborn

---

## Project Structure

```text
MediPredict-main/
├── app.py                      # Flask application factory, multi-page routes, REST APIs, error handlers
├── wsgi.py                     # Production WSGI entry point
├── config.py                   # Environment-driven configuration loader
├── services/
│   ├── __init__.py
│   └── dataset_service.py      # CSV/Amazon S3 dataset loader, catalog indexer, symptom matching
├── templates/
│   ├── base.html               # Shared layout, responsive navbar, footer
│   ├── index.html              # Home / Landing page
│   ├── symptom_checker.html    # Symptom Checker page
│   ├── disease_guide.html      # Disease Guide & modal dialog
│   ├── about.html              # About, workflow, ML distinction & cloud architecture
│   └── error.html              # Styled 404/500 error page
├── static/
│   ├── css/styles.css          # Responsive design system & accessibility styles
│   ├── images/
│   │   └── hero-medical.svg    # Healthcare dashboard SVG illustration
│   └── js/
│       ├── nav.js              # Adaptive popover/inline navigation controller
│       ├── symptom-checker.js  # Autocomplete, chips, Fetch API prediction & error states
│       └── disease-guide.js    # Live search, symptom filter & native <dialog> details
├── tests/
│   ├── __init__.py
│   └── test_app.py             # Automated unit & integration tests (20 tests)
├── train_model.py              # Offline Random Forest training & evaluation script
├── disease_symptom_data.csv    # Reference dataset (1,000 rows, 10 diseases, 26 symptom terms)
├── random_forest_model.pkl     # Offline-trained Random Forest artifact
├── vectorizer.pkl              # Offline-trained CountVectorizer artifact
├── label_encoder.pkl           # Offline-trained LabelEncoder artifact
├── requirements.txt            # Cross-platform Python dependencies
├── .env.example                # Environment variable template (no real secrets)
├── .gitignore                  # Git ignore rules
├── Procfile                    # PaaS process command (Gunicorn)
├── render.yaml                 # Render Blueprint configuration
├── Dockerfile                  # Container image definition
├── .dockerignore               # Docker build exclusions
├── DEVELOPMENT_PLAN.md         # Engineering plan & progress checklist
├── PROJECT_ARCHITECTURE.md     # Detailed system & workflow architecture
├── CLOUD_DEPLOYMENT.md         # Step-by-step cloud deployment & S3 guide
└── TESTING.md                  # Test strategy, cases & verification results
```

---

## Local Setup & Execution

### 1. Prerequisites
- Python 3.10 or higher

### 2. Install Dependencies
From inside `MediPredict-main/MediPredict-main`:

```powershell
# Optional virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install packages
pip install -r requirements.txt
```

### 3. Configure Environment (Optional)
Copy `.env.example` to `.env` if you want to customize settings:

```powershell
Copy-Item .env.example .env
```

By default, `DATASET_SOURCE=local` loads `disease_symptom_data.csv` directly.

### 4. Run Locally
```powershell
python app.py
```

Or using a production WSGI server on Windows (`waitress`):
```powershell
waitress-serve --host=127.0.0.1 --port=5000 wsgi:app
```

Open **`http://127.0.0.1:5000/`** in your browser.

---

## Running Tests

```powershell
python -m unittest discover -s tests -v
```

See [TESTING.md](TESTING.md) for complete test details.

---

## Cloud Deployment

See [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) for Render, Docker, and Amazon S3 dataset storage configuration instructions.

---

## Known Limitations

- Covers 10 medical conditions across 1,000 synthetic/curated CSV records.
- Live `/predict` uses exact normalized symptom-set subset matching rather than fuzzy spell-checking or live ML inference.
- Does not store user accounts, medical history, or personal health data.
- Not clinically validated; intended strictly for academic demonstration and preliminary health reference.
