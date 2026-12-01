# MediPredict — Development Plan & Progress Checklist

## 1. Inspection Summary of Existing Project

- **Workspace Path**: `c:\Users\affan\Downloads\MediPredict-main\MediPredict-main`
- **Existing Core Files**:
  - `app.py`: Flask server with `/` (`render_template('index.html')`) and `POST /predict`. Loads `random_forest_model.pkl`, `vectorizer.pkl`, `label_encoder.pkl`, and `disease_symptom_data.csv` at startup. Live `/predict` uses pandas set-subset matching (`set(symptoms_input.split(", ")).issubset(set(x.split(", ")))`) on `df['Symptoms']` and returns `predicted_disease`, `causes`, `precautions`, `medicines` (or 404 JSON error).
  - `train_model.py`: Offline ML training and evaluation script (`CountVectorizer`, `LabelEncoder`, `train_test_split`, `RandomForestClassifier`, `GridSearchCV`, `cross_val_score`, `confusion_matrix`, `joblib.dump`).
  - `disease_symptom_data.csv`: 1,000 rows, 5 columns (`Symptoms`, `Possible Disease`, `Causes`, `Precautions`, `Medicines`), 10 unique diseases, 10 unique symptom combinations, 26 unique symptom terms, 0 missing values.
  - `templates/index.html`: Single-page UI with inline CSS/JS, Tailwind-style utility classes without Tailwind loaded, `<datalist>` suggestions, and `fetch("http://127.0.0.1:5000/predict")`.
  - `requirements.txt`: `Flask`, `Flask-Cors`, `pandas`, `scikit-learn`, `joblib`.
- **Identified Bugs & Gaps to Fix**:
  1. `templates/index.html` hardcodes `http://127.0.0.1:5000/predict` (breaks in cloud deployment or non-5000 ports; should use relative `/predict`) and has `#result` with `hidden` class that is never removed because Tailwind isn't loaded.
  2. `app.py` does not handle missing/non-JSON request body (`request.get_json()` returning `None`), empty string inputs, or comma-separated inputs without trailing spaces (`"fever,cough"`).
  3. `app.py` mutates `df['Symptoms']` to lowercase in-place during `/predict`.
  4. Single-page only; lacks Home, Symptom Checker, Disease Guide, and About pages.
  5. Lacks `/health`, `/api/diseases`, `/api/symptoms`, `/api/stats`, production WSGI entry point, cloud storage integration, automated tests, and deployment/architecture docs.

---

## 2. Engineering Decisions

1. **Modular Flask Structure**: Organize backend logic into `config.py`, `services/dataset_service.py`, `app.py` (with `create_app()` factory + `app` instance for backward compatibility), and `wsgi.py`.
2. **Preserve Live `/predict` Logic**: Keep CSV-based set-subset matching in `/predict`, fixing whitespace/empty/malformed JSON edge cases without breaking existing contracts. Keep ML pipeline (`train_model.py`) clearly documented as an offline training pipeline.
3. **Cloud Storage Integration (`boto3` + Local Fallback)**: Support loading `disease_symptom_data.csv` from Amazon S3 when `DATASET_SOURCE=s3` and S3 config is set via environment variables, with graceful fallback to local CSV when `ALLOW_S3_FALLBACK=true` (and safe handling when `boto3` is absent or credentials are not configured).
4. **Cross-Platform `requirements.txt`**: Use environment markers (`gunicorn` on non-Windows, `waitress` on Windows) so dependencies install cleanly both locally on Windows and in Linux cloud containers.
5. **Accessible Modern Multi-Page UI**: Use Jinja2 base layout (`templates/base.html`) with shared CSS (`static/css/styles.css`) and modular JS (`static/js/nav.js`, `static/js/symptom-checker.js`, `static/js/disease-guide.js`) following modern web accessibility patterns (semantic landmarks, responsive popover navbar, native `<dialog>` modal, `aria-live` status announcements).

---

## 3. Progress Checklist

- [x] **Phase 1**: Inspect existing workspace, dataset, code, and create development plan
- [x] **Phase 2**: Backend foundation, `config.py`, `services/dataset_service.py` (CSV + S3 support), `wsgi.py`
- [x] **Phase 3**: Shared Jinja2 layout (`base.html`), design system CSS (`styles.css`), responsive navigation (`nav.js`)
- [x] **Phase 4**: Home / Landing Page (`home.html`) with genuine dataset stats and workflow
- [x] **Phase 5**: Symptom Checker (`symptom_checker.html` + `symptom-checker.js`) with autocomplete chips, loading, error states, reset
- [x] **Phase 6**: Disease Guide (`disease_guide.html` + `disease-guide.js`) with search, symptom filter, native `<dialog>` modal, empty state
- [x] **Phase 7**: About & How It Works (`about.html`) with workflow, tech stack, ML pipeline distinction, cloud architecture
- [x] **Phase 8**: Cloud deployment preparation (`Procfile`, `render.yaml`, `Dockerfile`, `.dockerignore`, `.env.example`, `.gitignore`, `requirements.txt`)
- [x] **Phase 9**: Automated test suite (`tests/test_app.py`) and end-to-end server verification
- [x] **Phase 10**: Documentation (`README.md`, `CLOUD_DEPLOYMENT.md`, `PROJECT_ARCHITECTURE.md`, `TESTING.md`)
- [x] **Phase 11**: Final polish, verification, and completion report
