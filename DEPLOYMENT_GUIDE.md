# MediPredict — Beginner-Friendly Render Deployment Guide

Follow these steps to deploy **MediPredict** publicly on **Render** from a **GitHub** repository (no tunneling tools required).

---

## 1. Prerequisites

- A free **GitHub** account
- A **Render** account ([https://render.com](https://render.com))

---

## 2. Push the Project to GitHub

Your application files (`app.py`, `requirements.txt`, `disease_symptom_data.csv`, `templates/`, `static/`) live inside the inner `MediPredict-main` folder.

Choose **one** of these clean options:
- **Option A (Recommended):** Push the contents of `c:\Users\affan\Downloads\MediPredict-main\MediPredict-main\` directly as the root of your GitHub repository.
- **Option B:** If you push the outer folder (`MediPredict-main/MediPredict-main/`), set **Root Directory** to `MediPredict-main` in Render during Step 3.

Make sure these files are included in GitHub (`.gitignore` already excludes `.env`, `venv/`, and `__pycache__/` while keeping `.csv`, `.pkl`, templates, and static files):
- `app.py`, `wsgi.py`, `config.py`, `gunicorn.conf.py`
- `services/`, `templates/`, `static/`, `tests/`
- `disease_symptom_data.csv`
- `requirements.txt`, `Procfile`, `render.yaml`

---

## 3. Deploy on Render (Dashboard Setup)

1. Log in to the **Render Dashboard**.
2. Click **New +** → **Web Service**.
3. Connect your **GitHub** account and select your MediPredict repository.
4. Fill in the service settings:
   - **Name**: `medipredict` (or any name you prefer)
   - **Region**: Choose the region closest to your users
   - **Branch**: `main` (or `master`)
   - **Root Directory**: Leave blank if `app.py` is at the repo root (or enter `MediPredict-main` if nested)
   - **Runtime / Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`
5. Open **Advanced** (or **Environment Variables**) and configure:
   - **Health Check Path**: `/health`
   - **Environment Variables**:
     - `PYTHON_VERSION` = `3.11.11`
     - `FLASK_ENV` = `production`
     - `FLASK_DEBUG` = `false`
     - `CLOUD_PROVIDER` = `render`
     - `DATASET_SOURCE` = `local`
     - `SECRET_KEY` = *(click **Generate** in Render so it creates a random secret)*
6. Click **Create Web Service**.

*(Alternative: Click **New +** → **Blueprint** in Render and select your repo containing `render.yaml` to auto-fill all of these settings.)*

---

## 4. Verify Your Live Website

Wait for the build logs to finish and show `Your service is live`. Then open your generated Render URL (`https://<your-service>.onrender.com`):

1. **`/health`** → Should return JSON `"status": "healthy"`, `"dataset_loaded": true`, `"total_records": 1000`.
2. **`/`** → Home page loads with styling and stats.
3. **`/symptom-checker`** → Test `Fever, Cough, Sore Throat` → Returns **Influenza** advisory.
4. **`/disease-guide`** → Displays all 10 conditions and live search/filter.
5. **`/about`** → Displays project workflow, ML distinction, and cloud architecture.

---

## 5. Quick Troubleshooting

- **Build fails finding `requirements.txt` or `app.py`**: Check **Root Directory** in Render Settings (set it to `MediPredict-main` if your repo has a nested folder).
- **First visit takes 20–40 seconds**: Normal on Render's Free plan after 15 minutes of inactivity (cold start).
- **Updating the live site**: Push new commits to GitHub and Render will automatically rebuild and redeploy.
