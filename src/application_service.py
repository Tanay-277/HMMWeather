"""
Application service layer for orchestrating data ingestion, preprocessing, and HMM training.
"""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Dict, Any, Tuple

import pandas as pd

from src.data_manager import WeatherDataManager
from src.model_engine import WeatherHMM
from src.open_meteo_client import fetch_open_meteo_daily


class WeatherPGMService:
    """Backend service for the probabilistic weather project."""

    def __init__(self) -> None:
        self.data_manager = WeatherDataManager()
        self.model = WeatherHMM(n_states=3)

    def load_open_meteo_dataset(
        self,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        output_path: str | None = None,
    ) -> Tuple[pd.DataFrame, Any, Any]:
        """
        Fetch Open-Meteo data, persist curated dataset, and run preprocessing pipeline.
        """
        # Default web requests use isolated files, removed after preprocessing.
        if output_path is None:
            with TemporaryDirectory(prefix="hmmweather-") as directory:
                return self.load_open_meteo_dataset(
                    latitude, longitude, start_date, end_date,
                    output_path=str(Path(directory) / "weather.csv"),
                )
        df_api = fetch_open_meteo_daily(
            latitude=latitude,
            longitude=longitude,
            start_date=start_date,
            end_date=end_date,
            timezone="UTC",
        )

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        df_api.to_csv(output, index=False)

        train, test, df_processed = self.data_manager.process_pipeline(str(output), test_size=0.2)
        return df_processed, train, test

    def load_uploaded_dataset(self, temp_csv_path: str) -> Tuple[pd.DataFrame, Any, Any]:
        """
        Load and preprocess uploaded dataset from CSV path.
        """
        train, test, df_processed = self.data_manager.process_pipeline(temp_csv_path, test_size=0.2)
        return df_processed, train, test

    def train_hmm(self, train_data) -> float:
        """
        Train HMM model on encoded observations.
        """
        self.model = WeatherHMM(n_states=3)
        return self.model.train_model(train_data)

    @staticmethod
    def build_prediction_export(
        location_name: str,
        prediction_horizon: int,
        next_pred: Dict[str, Any],
        confidence: float,
        log_likelihood: float,
        timestamp: str,
    ) -> Dict[str, Any]:
        return {
            "timestamp": timestamp,
            "location": location_name,
            "current_state": next_pred["current_state_name"],
            "forecast_horizon": prediction_horizon,
            "predictions": [
                {
                    "day": i + 1,
                    "state": next_pred["prediction_names"][i],
                    "probability": float(next_pred["probabilities"][i]),
                }
                for i in range(prediction_horizon)
            ],
            "model_confidence": float(confidence),
            "log_likelihood": float(log_likelihood),
        }
