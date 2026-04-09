from __future__ import annotations

import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# Allow importing existing project modules from root/src.
ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.application_service import WeatherPGMService
from src.model_engine import WeatherHMM
from src.open_meteo_client import search_open_meteo_locations


@dataclass
class DatasetMeta:
    source: str
    dataset_name: str
    location: str
    date_range: str
    rows: int
    columns: int
    train_rows: int
    test_rows: int
    schema: dict[str, str]


class RuntimeStore:
    def __init__(self) -> None:
        self.service = WeatherPGMService()
        self.df_processed: pd.DataFrame | None = None
        self.train_data = None
        self.test_data = None
        self.dataset_meta: DatasetMeta | None = None

    def has_data(self) -> bool:
        return self.df_processed is not None and self.train_data is not None

    def load_open_meteo(
        self,
        *,
        location_name: str,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
    ) -> dict[str, Any]:
        df_processed, train, test = self.service.load_open_meteo_dataset(
            latitude=latitude,
            longitude=longitude,
            start_date=start_date,
            end_date=end_date,
            output_path="data/open_meteo_history.csv",
        )

        self.df_processed = df_processed
        self.train_data = train
        self.test_data = test
        self.dataset_meta = DatasetMeta(
            source="Open-Meteo Historical API",
            dataset_name="data/open_meteo_history.csv",
            location=location_name,
            date_range=f"{start_date} to {end_date}",
            rows=int(len(df_processed)),
            columns=int(len(df_processed.columns)),
            train_rows=int(len(train)),
            test_rows=int(len(test)),
            schema={col: str(dtype) for col, dtype in df_processed.dtypes.items()},
        )

        return self.dataset_summary()

    def load_uploaded_csv(self, file_bytes: bytes, filename: str) -> dict[str, Any]:
        suffix = Path(filename).suffix or ".csv"
        tmp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(file_bytes)
                tmp_path = tmp.name

            df_processed, train, test = self.service.load_uploaded_dataset(tmp_path)
            date_range = "Unknown"
            if "Date" in df_processed.columns and len(df_processed) > 0:
                try:
                    date_range = (
                        f"{pd.to_datetime(df_processed['Date']).min().date()} "
                        f"to {pd.to_datetime(df_processed['Date']).max().date()}"
                    )
                except Exception:
                    date_range = "Available in uploaded file"

            self.df_processed = df_processed
            self.train_data = train
            self.test_data = test
            self.dataset_meta = DatasetMeta(
                source="Uploaded CSV",
                dataset_name=filename,
                location="User uploaded",
                date_range=date_range,
                rows=int(len(df_processed)),
                columns=int(len(df_processed.columns)),
                train_rows=int(len(train)),
                test_rows=int(len(test)),
                schema={col: str(dtype) for col, dtype in df_processed.dtypes.items()},
            )

            return self.dataset_summary()
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    def train(self) -> dict[str, Any]:
        if self.train_data is None:
            raise ValueError("No dataset loaded. Load data before training.")

        log_likelihood = self.service.train_hmm(self.train_data)
        model = self.service.model

        return {
            "message": "Model trained successfully",
            "states": len(WeatherHMM.STATE_NAMES),
            "observations": int(getattr(model, "n_observations", 0) or 0),
            "log_likelihood": float(log_likelihood),
        }

    def predict(self, horizon: int = 2, context_window: int = 30) -> dict[str, Any]:
        if self.train_data is None:
            raise ValueError("No dataset loaded. Load data before prediction.")

        model = self.service.model
        if not model.is_trained:
            raise ValueError("Model is not trained. Train model before prediction.")

        context = self.train_data[-context_window:]
        current_state_idx = int(model.predict_sequence(context)[-1])
        trans_matrix = model.get_transition_matrix()

        current_state = WeatherHMM.STATE_NAMES[current_state_idx]
        current_dist = np.zeros(len(WeatherHMM.STATE_NAMES), dtype=float)
        current_dist[current_state_idx] = 1.0

        predictions = []
        for step in range(1, horizon + 1):
            step_matrix = np.linalg.matrix_power(trans_matrix, step)
            future_dist = current_dist @ step_matrix
            next_idx = int(np.argmax(future_dist))
            prob = float(future_dist[next_idx])
            predictions.append(
                {
                    "day": step,
                    "state": WeatherHMM.STATE_NAMES[next_idx],
                    "probability": prob,
                }
            )

        confidence = float(model.calculate_confidence(self.train_data))

        return {
            "current_state": current_state,
            "confidence": confidence,
            "horizon": horizon,
            "predictions": predictions,
            "transition_matrix": trans_matrix.tolist(),
        }

    def dataset_summary(self) -> dict[str, Any]:
        if self.dataset_meta is None:
            raise ValueError("No dataset loaded.")
        return {
            "source": self.dataset_meta.source,
            "dataset_name": self.dataset_meta.dataset_name,
            "location": self.dataset_meta.location,
            "date_range": self.dataset_meta.date_range,
            "rows": self.dataset_meta.rows,
            "columns": self.dataset_meta.columns,
            "train_rows": self.dataset_meta.train_rows,
            "test_rows": self.dataset_meta.test_rows,
            "schema": self.dataset_meta.schema,
        }

    @staticmethod
    def search_locations(query: str) -> list[dict[str, Any]]:
        results = search_open_meteo_locations(query=query, count=8)
        normalized = []
        for item in results:
            parts = [item["name"]]
            if item.get("admin1"):
                parts.append(item["admin1"])
            parts.append(item.get("country", "Unknown"))
            label = ", ".join(parts)
            normalized.append(
                {
                    "label": label,
                    "latitude": float(item["latitude"]),
                    "longitude": float(item["longitude"]),
                    "timezone": item.get("timezone", "UTC"),
                }
            )
        return normalized
