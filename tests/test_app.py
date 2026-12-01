"""Comprehensive unit and integration tests for MediPredict."""

from __future__ import annotations

import io
import os
import sys
import types
import unittest
from unittest.mock import MagicMock

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # noqa: E402
from config import Config  # noqa: E402
from services.dataset_service import DatasetLoadError, DatasetService  # noqa: E402


class MediPredictRoutesTestCase(unittest.TestCase):
    """Integration tests for all HTML pages, REST APIs, and /health."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = create_app(Config)
        cls.app.testing = True
        cls.client = cls.app.test_client()

    # ------------------------------------------------------------------
    # Multi-Page HTML Routes
    # ------------------------------------------------------------------

    def test_home_page_renders(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Understand Your Symptoms. Explore Structured Health Guidance.", html)
        self.assertIn("Start Symptom Check", html)
        self.assertIn("Dataset-Based Matching", html)
        self.assertIn("Educational Health Information", html)
        self.assertIn("1000", html)

    def test_home_template_alias_renders(self) -> None:
        from flask import render_template

        with self.app.test_request_context("/"):
            service = self.app.extensions["dataset_service"]
            rendered = render_template(
                "home.html",
                active_page="home",
                stats=service.get_stats(),
                diseases_preview=service.get_diseases()[:4],
            )
            self.assertIn("MediPredict", rendered)
            self.assertIn("Start Symptom Check", rendered)

    def test_symptom_checker_page_renders(self) -> None:
        res = self.client.get("/symptom-checker")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Symptom Checker", html)
        self.assertIn("symptom-form", html)

    def test_disease_guide_page_renders(self) -> None:
        res = self.client.get("/disease-guide")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Disease Guide", html)
        self.assertIn("disease-detail-dialog", html)

    def test_about_page_renders(self) -> None:
        res = self.client.get("/about")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("About &amp; How It Works", html)
        self.assertIn("CSV-based set-subset symptom matching", html)
        self.assertIn("RandomForestClassifier", html)

    def test_unknown_page_returns_404_html(self) -> None:
        res = self.client.get("/nonexistent-page")
        self.assertEqual(res.status_code, 404)
        self.assertIn("Page Not Found", res.get_data(as_text=True))

    # ------------------------------------------------------------------
    # /predict Endpoint (Preserved CSV Set-Subset Logic)
    # ------------------------------------------------------------------

    def test_predict_all_ten_diseases(self) -> None:
        cases = [
            ("Joint Pain, Swelling, Stiffness", "Arthritis"),
            ("Fatigue, Pale Skin, Dizziness", "Anemia"),
            ("High Fever, Severe Headache", "Dengue"),
            ("Excessive Thirst, Frequent Urination", "Diabetes"),
            ("Headache, Nausea, Blurred Vision", "Migraine"),
            ("Shortness of Breath, Chest Pain", "Asthma"),
            ("Skin Rash, Itching, Redness", "Eczema"),
            ("Fever, Cough, Sore Throat", "Influenza"),
            ("Abdominal Pain, Bloating", "Gastritis"),
            ("Stomach Pain, Vomiting, Diarrhea", "Food Poisoning"),
        ]
        for symptoms, expected_disease in cases:
            with self.subTest(expected_disease=expected_disease):
                res = self.client.post("/predict", json={"symptoms": symptoms})
                self.assertEqual(res.status_code, 200)
                data = res.get_json()
                self.assertEqual(data["predicted_disease"], expected_disease)
                self.assertTrue(data["causes"])
                self.assertTrue(data["precautions"])
                self.assertTrue(data["medicines"])

    def test_predict_case_insensitive_and_no_space_after_comma(self) -> None:
        res = self.client.post("/predict", json={"symptoms": "FEVER,cough,  sore throat "})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["predicted_disease"], "Influenza")

    def test_predict_subset_match(self) -> None:
        res = self.client.post("/predict", json={"symptoms": "Fever"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["predicted_disease"], "Influenza")

    def test_predict_no_match_returns_404(self) -> None:
        res = self.client.post("/predict", json={"symptoms": "Toothache, Broken Arm"})
        self.assertEqual(res.status_code, 404)
        self.assertIn("error", res.get_json())

    def test_predict_empty_input_returns_400(self) -> None:
        res = self.client.post("/predict", json={"symptoms": "   "})
        self.assertEqual(res.status_code, 400)
        self.assertIn("error", res.get_json())

    def test_predict_invalid_json_returns_400(self) -> None:
        res = self.client.post("/predict", data="not json", content_type="text/plain")
        self.assertEqual(res.status_code, 400)
        self.assertIn("error", res.get_json())

    def test_predict_overlength_input_returns_400(self) -> None:
        res = self.client.post("/predict", json={"symptoms": "Fever, " * 100})
        self.assertEqual(res.status_code, 400)
        self.assertIn("error", res.get_json())

    # ------------------------------------------------------------------
    # Disease Guide, Symptoms, Stats, and Health APIs
    # ------------------------------------------------------------------

    def test_api_diseases_list_and_search(self) -> None:
        res = self.client.get("/api/diseases")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["count"], 10)
        self.assertEqual(len(data["diseases"]), 10)

        search_res = self.client.get("/api/diseases?q=dengue")
        self.assertEqual(search_res.status_code, 200)
        search_data = search_res.get_json()
        self.assertEqual(search_data["count"], 1)
        self.assertEqual(search_data["diseases"][0]["disease"], "Dengue")

        filter_res = self.client.get("/api/diseases?symptom=Headache")
        self.assertEqual(filter_res.status_code, 200)
        self.assertEqual(filter_res.get_json()["diseases"][0]["disease"], "Migraine")

    def test_api_disease_detail_and_404(self) -> None:
        res = self.client.get("/api/diseases/influenza")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["disease"], "Influenza")

        alias_res = self.client.get("/api/disease/influenza")
        self.assertEqual(alias_res.status_code, 200)
        self.assertEqual(alias_res.get_json()["disease"], "Influenza")

        missing = self.client.get("/api/diseases/unknown-illness")
        self.assertEqual(missing.status_code, 404)

    def test_api_symptoms(self) -> None:
        res = self.client.get("/api/symptoms")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["total_unique_symptoms"], 26)
        self.assertEqual(data["total_combinations"], 10)
        self.assertIn("Fever", data["symptoms"])

    def test_api_stats(self) -> None:
        res = self.client.get("/api/stats")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["total_records"], 1000)
        self.assertEqual(data["total_diseases"], 10)
        self.assertEqual(data["unique_symptoms"], 26)
        self.assertEqual(data["storage"]["active_source"], "local")

    def test_health_endpoint(self) -> None:
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["dataset_loaded"])
        self.assertEqual(data["total_records"], 1000)
        self.assertEqual(data["total_diseases"], 10)


class CloudStorageServiceTestCase(unittest.TestCase):
    """Unit tests for Amazon S3 dataset loading and local fallback behavior."""

    CSV_PATH = os.path.join(PROJECT_ROOT, "disease_symptom_data.csv")

    def test_s3_success_with_mocked_boto3(self) -> None:
        with open(self.CSV_PATH, "rb") as fh:
            csv_bytes = fh.read()

        mock_client = MagicMock()
        mock_client.get_object.return_value = {"Body": io.BytesIO(csv_bytes)}
        fake_boto3 = types.SimpleNamespace(client=MagicMock(return_value=mock_client))

        original_boto3 = sys.modules.get("boto3")
        sys.modules["boto3"] = fake_boto3  # type: ignore[assignment]
        try:
            service = DatasetService(
                local_path=self.CSV_PATH,
                dataset_source="s3",
                s3_bucket="demo-medipredict-bucket",
                s3_key="disease_symptom_data.csv",
                s3_region="us-east-1",
                allow_s3_fallback=True,
            )
            self.assertEqual(service.storage_status.active_source, "s3")
            self.assertFalse(service.storage_status.fallback_used)
            self.assertEqual(len(service.df), 1000)
            mock_client.get_object.assert_called_once_with(
                Bucket="demo-medipredict-bucket",
                Key="disease_symptom_data.csv",
            )
        finally:
            if original_boto3 is None:
                sys.modules.pop("boto3", None)
            else:
                sys.modules["boto3"] = original_boto3

    def test_s3_failure_falls_back_to_local_when_enabled(self) -> None:
        service = DatasetService(
            local_path=self.CSV_PATH,
            dataset_source="s3",
            s3_bucket="",
            s3_key="disease_symptom_data.csv",
            allow_s3_fallback=True,
        )
        self.assertEqual(service.storage_status.active_source, "local_fallback")
        self.assertTrue(service.storage_status.fallback_used)
        self.assertEqual(len(service.df), 1000)

    def test_s3_failure_raises_when_fallback_disabled(self) -> None:
        with self.assertRaises(DatasetLoadError):
            DatasetService(
                local_path=self.CSV_PATH,
                dataset_source="s3",
                s3_bucket="",
                s3_key="disease_symptom_data.csv",
                allow_s3_fallback=False,
            )


class RenderDeploymentConfigTestCase(unittest.TestCase):
    """Verify Render deployment files, WSGI/app entry points, and secret handling."""

    def test_app_and_wsgi_entry_points_expose_flask_app(self) -> None:
        from flask import Flask
        import app as app_module
        import wsgi as wsgi_module

        self.assertIsInstance(app_module.app, Flask)
        self.assertIsInstance(wsgi_module.app, Flask)

    def test_required_deployment_files_exist(self) -> None:
        required = [
            "requirements.txt",
            "Procfile",
            "render.yaml",
            "Dockerfile",
            "gunicorn.conf.py",
            ".gitignore",
            "disease_symptom_data.csv",
            "DEPLOYMENT_GUIDE.md",
        ]
        for filename in required:
            with self.subTest(filename=filename):
                self.assertTrue(os.path.isfile(os.path.join(PROJECT_ROOT, filename)))

        with open(os.path.join(PROJECT_ROOT, "requirements.txt"), encoding="utf-8") as fh:
            reqs = fh.read()
        self.assertIn("gunicorn", reqs)
        self.assertIn("Flask", reqs)

        with open(os.path.join(PROJECT_ROOT, "Procfile"), encoding="utf-8") as fh:
            self.assertIn("gunicorn app:app", fh.read())

        with open(os.path.join(PROJECT_ROOT, "render.yaml"), encoding="utf-8") as fh:
            ry = fh.read()
        self.assertIn("gunicorn app:app", ry)
        self.assertIn("/health", ry)

    def test_secret_key_not_hardcoded_placeholder(self) -> None:
        self.assertNotIn("change-in-production", Config.SECRET_KEY)
        self.assertGreaterEqual(len(Config.SECRET_KEY), 32)

    def test_gunicorn_config_uses_port_env_var(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "gunicorn_conf", os.path.join(PROJECT_ROOT, "gunicorn.conf.py")
        )
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        original_port = os.environ.get("PORT")
        os.environ["PORT"] = "10000"
        try:
            spec.loader.exec_module(module)
            self.assertEqual(module.bind, "0.0.0.0:10000")
        finally:
            if original_port is None:
                os.environ.pop("PORT", None)
            else:
                os.environ["PORT"] = original_port


if __name__ == "__main__":
    unittest.main()
