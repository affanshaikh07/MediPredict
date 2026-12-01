"""MediPredict Flask web application and REST API."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from config import Config
from services.dataset_service import DatasetService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def _is_api_request() -> bool:
    """Determine whether the incoming request expects a JSON response."""
    path = request.path or ""
    return (
        path.startswith("/api/")
        or path in {"/predict", "/health"}
        or request.accept_mimetypes.best == "application/json"
    )


def create_app(config_class: type[Config] = Config, dataset_service: DatasetService | None = None) -> Flask:
    """Application factory creating and configuring the Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config["TEMPLATES_AUTO_RELOAD"] = bool(app.config.get("FLASK_DEBUG", False))

    CORS(app, resources={r"/*": {"origins": app.config.get("CORS_ORIGINS", "*")}})

    if dataset_service is None:
        dataset_service = DatasetService(
            local_path=app.config["LOCAL_DATASET_PATH"],
            dataset_source=app.config["DATASET_SOURCE"],
            s3_bucket=app.config["AWS_S3_BUCKET"],
            s3_key=app.config["AWS_S3_KEY"],
            s3_region=app.config["AWS_REGION"],
            allow_s3_fallback=app.config["ALLOW_S3_FALLBACK"],
        )

    app.extensions["dataset_service"] = dataset_service

    def get_dataset_service() -> DatasetService:
        return app.extensions["dataset_service"]

    # ------------------------------------------------------------------
    # Multi-Page HTML Routes
    # ------------------------------------------------------------------

    @app.route("/", methods=["GET"])
    def home():
        service = get_dataset_service()
        stats = service.get_stats(app.config["BASE_DIR"])
        diseases_preview = service.get_diseases()[:4]
        return render_template(
            "index.html",
            active_page="home",
            stats=stats,
            diseases_preview=diseases_preview,
        )

    @app.route("/symptom-checker", methods=["GET"])
    def symptom_checker():
        service = get_dataset_service()
        symptoms_data = service.get_symptoms()
        stats = service.get_stats(app.config["BASE_DIR"])
        return render_template(
            "symptom_checker.html",
            active_page="symptom_checker",
            symptoms_data=symptoms_data,
            stats=stats,
        )

    @app.route("/disease-guide", methods=["GET"])
    def disease_guide():
        service = get_dataset_service()
        symptoms_data = service.get_symptoms()
        diseases = service.get_diseases()
        stats = service.get_stats(app.config["BASE_DIR"])
        return render_template(
            "disease_guide.html",
            active_page="disease_guide",
            symptoms_data=symptoms_data,
            diseases=diseases,
            stats=stats,
        )

    @app.route("/about", methods=["GET"])
    def about():
        stats = get_dataset_service().get_stats(app.config["BASE_DIR"])
        return render_template(
            "about.html",
            active_page="about",
            stats=stats,
            cloud_provider=app.config.get("CLOUD_PROVIDER", "local"),
        )

    # ------------------------------------------------------------------
    # REST API Endpoints
    # ------------------------------------------------------------------

    @app.route("/predict", methods=["POST"])
    def predict():
        """Predict matching disease from submitted comma-separated symptoms."""
        if not request.is_json:
            return jsonify({"error": "Request body must be valid JSON."}), 400

        payload: Any = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Malformed JSON payload."}), 400

        raw_symptoms = payload.get("symptoms", "")
        if not isinstance(raw_symptoms, str):
            return jsonify({"error": "Field 'symptoms' must be a text string."}), 400

        if len(raw_symptoms) > 500:
            return jsonify({"error": "Symptoms input exceeds maximum length (500 characters)."}), 400

        service = get_dataset_service()
        try:
            result = service.predict_by_symptoms(raw_symptoms)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        if result is None:
            return (
                jsonify(
                    {
                        "error": (
                            "No matching disease found in our dataset for the entered symptoms. "
                            "Try selecting suggested symptoms or check the Disease Guide."
                        )
                    }
                ),
                404,
            )

        return jsonify(result), 200

    @app.route("/api/diseases", methods=["GET"])
    def api_diseases():
        """Return unique disease records with optional search query and symptom filter."""
        query = request.args.get("q", "")
        symptom = request.args.get("symptom", "")
        service = get_dataset_service()
        diseases = service.get_diseases(query=query, symptom=symptom)
        return jsonify({"count": len(diseases), "diseases": diseases}), 200

    @app.route("/api/diseases/<string:disease_name>", methods=["GET"])
    @app.route("/api/disease/<string:disease_name>", methods=["GET"])
    def api_disease_detail(disease_name: str):
        """Return details for a specific disease by name."""
        service = get_dataset_service()
        entry = service.get_disease_by_name(disease_name)
        if entry is None:
            return jsonify({"error": f"Disease '{disease_name}' was not found."}), 404
        return jsonify(entry), 200

    @app.route("/api/symptoms", methods=["GET"])
    def api_symptoms():
        """Return unique symptom vocabulary and known symptom combinations."""
        return jsonify(get_dataset_service().get_symptoms()), 200

    @app.route("/api/stats", methods=["GET"])
    def api_stats():
        """Return genuine dataset statistics and storage configuration summary."""
        return jsonify(get_dataset_service().get_stats(app.config["BASE_DIR"])), 200

    @app.route("/health", methods=["GET"])
    def health():
        """Cloud health-check endpoint reporting application and dataset readiness."""
        service = get_dataset_service()
        stats = service.get_stats(app.config["BASE_DIR"])
        is_healthy = stats["total_records"] > 0
        status_code = 200 if is_healthy else 503
        return (
            jsonify(
                {
                    "status": "healthy" if is_healthy else "degraded",
                    "service": app.config["APP_NAME"],
                    "version": app.config["APP_VERSION"],
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "dataset_loaded": is_healthy,
                    "total_records": stats["total_records"],
                    "total_diseases": stats["total_diseases"],
                    "dataset_source": stats["storage"]["active_source"],
                    "cloud_provider": app.config.get("CLOUD_PROVIDER", "local"),
                }
            ),
            status_code,
        )

    # ------------------------------------------------------------------
    # Error Handlers
    # ------------------------------------------------------------------

    @app.errorhandler(404)
    def handle_404(_error):
        if _is_api_request():
            return jsonify({"error": "Requested resource not found."}), 404
        return (
            render_template(
                "error.html",
                active_page="",
                status_code=404,
                error_title="Page Not Found",
                error_message="The page you are looking for does not exist or may have moved.",
            ),
            404,
        )

    @app.errorhandler(500)
    def handle_500(error):
        logger.exception("Unhandled server error: %s", error)
        if _is_api_request():
            return jsonify({"error": "An internal server error occurred."}), 500
        return (
            render_template(
                "error.html",
                active_page="",
                status_code=500,
                error_title="Server Error",
                error_message="Something went wrong on the server. Please try again later.",
            ),
            500,
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=app.config["HOST"],
        port=app.config["PORT"],
        debug=app.config["FLASK_DEBUG"],
    )
