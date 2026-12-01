"""Application configuration loaded from environment variables."""

import os
import secrets


def _load_dotenv_if_present(env_path: str) -> None:
    """Load key=value pairs from a local .env file without overriding existing env vars."""
    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(env_path, override=False)
        return
    except ImportError:
        pass

    if not os.path.isfile(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_load_dotenv_if_present(os.path.join(BASE_DIR, ".env"))


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Central configuration for local and cloud deployments."""

    APP_NAME = "MediPredict"
    APP_VERSION = "2.0.0"
    BASE_DIR = BASE_DIR

    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    FLASK_ENV = os.environ.get("FLASK_ENV", "production")
    FLASK_DEBUG = _parse_bool(os.environ.get("FLASK_DEBUG"), default=False)
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))

    # Dataset and Cloud Object Storage (Amazon S3) settings
    DATASET_SOURCE = os.environ.get("DATASET_SOURCE", "local").strip().lower()
    LOCAL_DATASET_PATH = os.environ.get(
        "LOCAL_DATASET_PATH",
        os.path.join(BASE_DIR, "disease_symptom_data.csv"),
    )
    AWS_S3_BUCKET = os.environ.get("AWS_S3_BUCKET", "").strip()
    AWS_S3_KEY = os.environ.get("AWS_S3_KEY", "disease_symptom_data.csv").strip()
    AWS_REGION = os.environ.get(
        "AWS_REGION",
        os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
    ).strip()
    ALLOW_S3_FALLBACK = _parse_bool(os.environ.get("ALLOW_S3_FALLBACK"), default=True)

    # Cloud runtime metadata (non-sensitive)
    CLOUD_PROVIDER = os.environ.get("CLOUD_PROVIDER", "local").strip()
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")
