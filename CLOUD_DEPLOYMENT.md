# Cloud Deployment Guide — MediPredict

This guide explains how to prepare, configure, deploy, and verify **MediPredict** on a cloud platform and optionally store `disease_symptom_data.csv` in **Amazon S3**.

---

## 1. Prerequisites

- Git repository containing the `MediPredict-main` project folder.
- A cloud hosting account (for example: **Render**, **Railway**, **Fly.io**, or **AWS App Runner / EC2**).
- *(Optional, only if using S3 dataset storage)* An AWS account with an S3 bucket and read permissions (`s3:GetObject`).

> **Cost Note:** Platform free tiers (such as Render Free Web Services or AWS S3 Free Tier) change over time and may spin down on inactivity or incur charges if limits are exceeded. Always review current pricing before provisioning resources.

---

## 2. Included Cloud-Ready Files

| File | Purpose |
|---|---|
| `wsgi.py` | Exposes WSGI `app` object via `create_app()` for production servers |
| `config.py` | Reads server and S3 settings strictly from environment variables |
| `services/dataset_service.py` | Loads dataset from Amazon S3 (`boto3`) or local CSV with optional fallback |
| `Procfile` | Start command for PaaS hosts (`gunicorn wsgi:app ...`) |
| `render.yaml` | Render Infrastructure-as-Code service specification with `/health` probe |
| `Dockerfile` & `.dockerignore` | Container image build for Docker-based cloud platforms |
| `.env.example` | Safe environment template without secret keys |

---

## 3. Environment Variables

Configure these variables in your cloud provider's dashboard (never commit `.env` or real AWS keys to Git):

| Variable | Default | Description |
|---|---|---|
| `FLASK_ENV` | `production` | Runtime environment (`production` or `development`) |
| `FLASK_DEBUG` | `false` | Must be `false` in production |
| `SECRET_KEY` | dev fallback | Strong random secret string |
| `PORT` | `5000` | Port injected by the cloud provider |
| `CLOUD_PROVIDER` | `local` | Label displayed in `/health` and About page (e.g., `render`, `aws`, `docker`) |
| `DATASET_SOURCE` | `local` | Set to `local` for bundled CSV or `s3` for Amazon S3 |
| `ALLOW_S3_FALLBACK` | `true` | Falls back to local CSV if S3 is unreachable when `true` |
| `AWS_S3_BUCKET` | `""` | S3 bucket name (required when `DATASET_SOURCE=s3`) |
| `AWS_S3_KEY` | `disease_symptom_data.csv` | Object key inside the S3 bucket |
| `AWS_REGION` | `us-east-1` | AWS region of the bucket |
| `AWS_ACCESS_KEY_ID` | *(unset)* | Optional; omit if running on AWS with an IAM Role |
| `AWS_SECRET_ACCESS_KEY` | *(unset)* | Optional; omit if running on AWS with an IAM Role |

---

## 4. Deploying on Render (Recommended Student Option)

1. Push the project directory (`MediPredict-main`) to GitHub.
2. Log in to **Render** and choose **New + -> Blueprint** (or **New Web Service**).
3. If using a Web Service manually, configure:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
   - **Health Check Path**: `/health`
4. Add environment variables (`FLASK_ENV=production`, `FLASK_DEBUG=false`, `CLOUD_PROVIDER=render`, `DATASET_SOURCE=local`, generated `SECRET_KEY`).
5. Click **Create Web Service** and wait for the build and health check to pass.

---

## 5. Deploying with Docker

Build and test the container image locally or push to a container registry (Docker Hub, AWS ECR, Google Artifact Registry):

```bash
docker build -t medipredict:latest .
docker run -p 5000:5000 -e CLOUD_PROVIDER=docker -e DATASET_SOURCE=local medipredict:latest
```

Then visit `http://localhost:5000/health`.

---

## 6. Configuring Amazon S3 Dataset Storage (Optional)

1. Create a **private** S3 bucket (for example, `medipredict-dataset-yourname`).
2. Upload `disease_symptom_data.csv` to the bucket root.
3. Create an IAM user or IAM role with least-privilege `s3:GetObject` permission for that object only.
4. Set environment variables on your host:
   - `DATASET_SOURCE=s3`
   - `AWS_S3_BUCKET=medipredict-dataset-yourname`
   - `AWS_S3_KEY=disease_symptom_data.csv`
   - `AWS_REGION=us-east-1`
   - `ALLOW_S3_FALLBACK=true` (keeps local fallback active if S3 fails) or `false` (strict cloud-only mode).
   - Provide `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` via encrypted host environment variables (or attach an IAM role on AWS).

---

## 7. Post-Deployment Verification

After deployment, verify these URLs on your public domain:

1. `GET https://<your-domain>/health` -> Expect HTTP `200`, `"status": "healthy"`, `"dataset_loaded": true`.
2. `GET https://<your-domain>/` -> Expect Home page with dataset counts (`1000`, `10`, `26`).
3. `GET https://<your-domain>/disease-guide` -> Expect 10 disease cards loaded from `/api/diseases`.
4. `POST https://<your-domain>/predict` with `{"symptoms": "Fever, Cough, Sore Throat"}` -> Expect HTTP `200` and `"predicted_disease": "Influenza"`.

---

## 8. Redeploying After Code Changes

1. Run local tests (`python -m unittest discover -s tests -v`).
2. Commit and push changes to your connected Git branch.
3. Render / PaaS will automatically rebuild and run the `/health` check before routing traffic to the new release.

---

## 9. Troubleshooting

- **`/health` returns `503` or build fails on startup**: Check logs for `DatasetLoadError`; verify `DATASET_SOURCE` and S3 bucket/region/credentials.
- **S3 AccessDenied**: Confirm the IAM policy grants `s3:GetObject` on `arn:aws:s3:::<bucket>/disease_symptom_data.csv`.
- **Cold-start delay on free tier**: Free PaaS instances sleep after inactivity; the first request may take 20–40 seconds to wake up.
