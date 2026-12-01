# Testing Documentation — MediPredict

## 1. Test Strategy

MediPredict uses automated unit and integration tests built with Python's standard `unittest` module (`tests/test_app.py`, also runnable with `pytest`), combined with live HTTP server verification.

Tests cover:
1. **Multi-Page HTML Rendering**: Status `200` and expected content on `/`, `/symptom-checker`, `/disease-guide`, `/about`, plus styled `404` error page.
2. **Symptom Prediction (`POST /predict`)**:
   - All 10 diseases in `disease_symptom_data.csv`.
   - Case-insensitive matching, irregular spacing/commas, and single-symptom subset matching.
   - Validation and error handling: empty input (`400`), non-JSON body (`400`), overlength input (`400`), unrecognized symptoms (`404`).
3. **Catalog, Symptoms, Stats & Health APIs**:
   - `GET /api/diseases`, `?q=` keyword search, `?symptom=` filtering, `GET /api/diseases/<name>`, missing disease `404`.
   - `GET /api/symptoms` (verifies 26 unique symptom terms and 10 combinations).
   - `GET /api/stats` (verifies 1,000 rows, 10 diseases, 26 unique symptoms).
   - `GET /health` (verifies healthy status and dataset readiness).
4. **Cloud Object Storage (`DatasetService`)**:
   - Mocked `boto3` S3 client returning CSV bytes (`active_source == "s3"`).
   - Missing/failing S3 config falling back to local CSV when `ALLOW_S3_FALLBACK=true` (`active_source == "local_fallback"`).
   - Missing/failing S3 config raising `DatasetLoadError` when `ALLOW_S3_FALLBACK=false`.

---

## 2. Running Automated Tests

From `MediPredict-main/MediPredict-main`:

```powershell
python -m unittest discover -s tests -v
```

---

## 3. Observed Test Results

- **Automated Test Suite (`tests/test_app.py`)**: **20 / 20 tests passed** (`Ran 20 tests in 0.379s — OK`).
- **Live Server Probe (`python app.py`)**: Verified HTTP `200` responses across `/health`, `/`, `/symptom-checker`, `/disease-guide`, `/about`, `/static/css/styles.css`, `/static/js/nav.js`, `/static/js/symptom-checker.js`, `/static/js/disease-guide.js`, `/api/diseases`, `/api/stats`, and `POST /predict` (`Influenza` match).
