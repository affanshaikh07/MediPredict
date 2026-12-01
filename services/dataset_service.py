"""Dataset loading, Amazon S3 integration, symptom matching, and disease catalog services."""

from __future__ import annotations

import io
import logging
import os
from dataclasses import dataclass
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "Symptoms",
    "Possible Disease",
    "Causes",
    "Precautions",
    "Medicines",
]


class DatasetLoadError(RuntimeError):
    """Raised when the dataset cannot be loaded from any configured source."""


@dataclass
class StorageStatus:
    """Tracks where the dataset was loaded from and any fallback warnings."""

    configured_source: str
    active_source: str
    s3_configured: bool
    s3_bucket: str
    s3_key: str
    s3_region: str
    fallback_used: bool = False
    storage_notice: str = ""


class DatasetService:
    """Manages dataset ingestion (local CSV or Amazon S3), querying, and symptom matching."""

    def __init__(
        self,
        local_path: str,
        dataset_source: str = "local",
        s3_bucket: str = "",
        s3_key: str = "disease_symptom_data.csv",
        s3_region: str = "us-east-1",
        allow_s3_fallback: bool = True,
    ) -> None:
        self.local_path = local_path
        self.dataset_source = (dataset_source or "local").strip().lower()
        self.s3_bucket = (s3_bucket or "").strip()
        self.s3_key = (s3_key or "disease_symptom_data.csv").strip()
        self.s3_region = (s3_region or "us-east-1").strip()
        self.allow_s3_fallback = allow_s3_fallback

        self.storage_status = StorageStatus(
            configured_source=self.dataset_source,
            active_source="uninitialized",
            s3_configured=bool(self.s3_bucket and self.s3_key),
            s3_bucket=self.s3_bucket,
            s3_key=self.s3_key,
            s3_region=self.s3_region,
        )

        self.df = self._load_dataframe()
        self._symptom_sets: list[set[str]] = []
        self._catalog: list[dict[str, Any]] = []
        self._unique_symptoms: list[str] = []
        self._symptom_combinations: list[str] = []
        self._build_indexes()

    def _load_from_s3(self) -> pd.DataFrame:
        """Fetch dataset CSV bytes from Amazon S3 using environment/IAM credentials."""
        if not self.s3_bucket or not self.s3_key:
            raise DatasetLoadError(
                "AWS_S3_BUCKET and AWS_S3_KEY must be set when DATASET_SOURCE=s3."
            )
        try:
            import boto3  # type: ignore
        except ImportError as exc:
            raise DatasetLoadError(
                "boto3 is not installed. Install boto3 to load datasets from Amazon S3."
            ) from exc

        try:
            client = boto3.client("s3", region_name=self.s3_region)
            response = client.get_object(Bucket=self.s3_bucket, Key=self.s3_key)
            body_bytes = response["Body"].read()
            return pd.read_csv(io.BytesIO(body_bytes))
        except Exception as exc:
            raise DatasetLoadError(
                f"Failed to load dataset from S3 bucket '{self.s3_bucket}' key '{self.s3_key}': {exc}"
            ) from exc

    def _load_from_local(self) -> pd.DataFrame:
        """Load dataset CSV from local disk."""
        if not os.path.isfile(self.local_path):
            raise DatasetLoadError(f"Local dataset file not found at '{self.local_path}'.")
        return pd.read_csv(self.local_path)

    def _validate_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ensure required dataset columns exist and strip surrounding whitespace."""
        missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing:
            raise DatasetLoadError(
                f"Dataset is missing required columns: {', '.join(missing)}"
            )
        cleaned = df.copy()
        for col in REQUIRED_COLUMNS:
            cleaned[col] = cleaned[col].fillna("").astype(str).str.strip()
        return cleaned

    def _load_dataframe(self) -> pd.DataFrame:
        """Load dataset according to configured source, with optional S3-to-local fallback."""
        if self.dataset_source == "s3":
            try:
                df = self._load_from_s3()
                validated = self._validate_dataframe(df)
                self.storage_status.active_source = "s3"
                self.storage_status.storage_notice = (
                    f"Loaded from Amazon S3 ({self.s3_bucket}/{self.s3_key})."
                )
                return validated
            except DatasetLoadError as exc:
                logger.warning("S3 dataset load failed: %s", exc)
                if not self.allow_s3_fallback:
                    raise
                df = self._load_from_local()
                validated = self._validate_dataframe(df)
                self.storage_status.active_source = "local_fallback"
                self.storage_status.fallback_used = True
                self.storage_status.storage_notice = (
                    f"S3 unavailable ({exc}); using local CSV fallback."
                )
                return validated

        df = self._load_from_local()
        validated = self._validate_dataframe(df)
        self.storage_status.active_source = "local"
        self.storage_status.storage_notice = "Loaded from local CSV dataset."
        return validated

    @staticmethod
    def parse_symptom_list(raw_symptoms: str) -> list[str]:
        """Parse a comma-separated symptom string into cleaned, non-empty terms."""
        if not isinstance(raw_symptoms, str):
            return []
        parts = [part.strip() for part in raw_symptoms.split(",")]
        return [part for part in parts if part]

    def _build_indexes(self) -> None:
        """Precompute normalized symptom sets, disease catalog, and symptom vocabulary."""
        self._symptom_sets = [
            {term.lower() for term in self.parse_symptom_list(row_text)}
            for row_text in self.df["Symptoms"]
        ]

        all_symptoms: set[str] = set()
        seen_combinations: dict[str, None] = {}
        for row_text in self.df["Symptoms"]:
            terms = self.parse_symptom_list(row_text)
            for term in terms:
                all_symptoms.add(term)
            if row_text not in seen_combinations:
                seen_combinations[row_text] = None

        self._unique_symptoms = sorted(all_symptoms)
        self._symptom_combinations = list(seen_combinations.keys())

        counts = self.df["Possible Disease"].value_counts().to_dict()
        unique_df = self.df.drop_duplicates(subset=["Possible Disease"]).sort_values(
            by="Possible Disease"
        )

        catalog: list[dict[str, Any]] = []
        for _, row in unique_df.iterrows():
            disease_name = row["Possible Disease"]
            symptom_terms = self.parse_symptom_list(row["Symptoms"])
            catalog.append(
                {
                    "disease": disease_name,
                    "symptoms": symptom_terms,
                    "symptoms_text": row["Symptoms"],
                    "causes": row["Causes"],
                    "precautions": row["Precautions"],
                    "medicines": row["Medicines"],
                    "record_count": int(counts.get(disease_name, 0)),
                }
            )
        self._catalog = catalog

    def predict_by_symptoms(self, raw_symptoms: str) -> dict[str, Any] | None:
        """
        Match entered symptoms against dataset rows using set-subset matching.

        Preserves the original MediPredict CSV matching logic: all entered symptoms
        (case-insensitive) must be a subset of a dataset record's symptom set.
        """
        parsed_terms = self.parse_symptom_list(raw_symptoms)
        if not parsed_terms:
            raise ValueError("Please enter at least one symptom.")

        input_set = {term.lower() for term in parsed_terms}

        for idx, row_symptom_set in enumerate(self._symptom_sets):
            if input_set.issubset(row_symptom_set):
                matched = self.df.iloc[idx]
                return {
                    "predicted_disease": matched["Possible Disease"],
                    "causes": matched["Causes"],
                    "precautions": matched["Precautions"],
                    "medicines": matched["Medicines"],
                    "matched_symptoms": self.parse_symptom_list(matched["Symptoms"]),
                    "entered_symptoms": parsed_terms,
                }
        return None

    def get_diseases(self, query: str = "", symptom: str = "") -> list[dict[str, Any]]:
        """Return unique disease catalog entries filtered by search query and/or symptom."""
        q_norm = (query or "").strip().lower()
        symptom_norm = (symptom or "").strip().lower()

        results: list[dict[str, Any]] = []
        for entry in self._catalog:
            if symptom_norm:
                entry_symptoms_lower = {s.lower() for s in entry["symptoms"]}
                if symptom_norm not in entry_symptoms_lower:
                    continue

            if q_norm:
                searchable = " ".join(
                    [
                        entry["disease"],
                        entry["symptoms_text"],
                        entry["causes"],
                        entry["precautions"],
                        entry["medicines"],
                    ]
                ).lower()
                if q_norm not in searchable:
                    continue

            results.append(entry)
        return results

    def get_disease_by_name(self, disease_name: str) -> dict[str, Any] | None:
        """Look up a single disease entry by case-insensitive exact name."""
        target = (disease_name or "").strip().lower()
        if not target:
            return None
        for entry in self._catalog:
            if entry["disease"].lower() == target:
                return entry
        return None

    def get_symptoms(self) -> dict[str, Any]:
        """Return unique symptom vocabulary and known symptom combinations."""
        return {
            "symptoms": self._unique_symptoms,
            "combinations": self._symptom_combinations,
            "total_unique_symptoms": len(self._unique_symptoms),
            "total_combinations": len(self._symptom_combinations),
        }

    def get_stats(self, base_dir: str | None = None) -> dict[str, Any]:
        """Compute genuine dataset statistics and storage/ML artifact status."""
        artifact_dir = base_dir or os.path.dirname(self.local_path)
        ml_artifacts = {
            "random_forest_model.pkl": os.path.isfile(
                os.path.join(artifact_dir, "random_forest_model.pkl")
            ),
            "vectorizer.pkl": os.path.isfile(
                os.path.join(artifact_dir, "vectorizer.pkl")
            ),
            "label_encoder.pkl": os.path.isfile(
                os.path.join(artifact_dir, "label_encoder.pkl")
            ),
        }
        return {
            "total_records": int(len(self.df)),
            "total_diseases": int(len(self._catalog)),
            "unique_symptoms": int(len(self._unique_symptoms)),
            "unique_combinations": int(len(self._symptom_combinations)),
            "storage": {
                "configured_source": self.storage_status.configured_source,
                "active_source": self.storage_status.active_source,
                "s3_configured": self.storage_status.s3_configured,
                "fallback_used": self.storage_status.fallback_used,
                "notice": self.storage_status.storage_notice,
            },
            "ml_pipeline": {
                "live_prediction_method": "CSV set-subset matching",
                "offline_training_script": "train_model.py",
                "artifacts_present": ml_artifacts,
            },
        }
