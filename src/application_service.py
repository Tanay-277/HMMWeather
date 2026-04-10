"""
Application service layer for orchestrating data ingestion, preprocessing, and HMM training.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, Tuple, List

from collections import Counter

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
        output_path: str = "data/open_meteo_history.csv",
    ) -> Tuple[pd.DataFrame, Any, Any]:
        """
        Fetch Open-Meteo data, persist curated dataset, and run preprocessing pipeline.
        """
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

    @staticmethod
    def build_viterbi_analytics(predicted_states: List[int], state_names: List[str]) -> Dict[str, Any]:
        """Build compact analytics for Viterbi path visualizations."""
        states = [int(s) for s in predicted_states]
        state_counts = Counter(states)

        occupancy = [
            {
                "state_idx": idx,
                "state": state_names[idx],
                "count": int(state_counts.get(idx, 0)),
            }
            for idx in range(len(state_names))
        ]

        transition_counts: Dict[Tuple[int, int], int] = {}
        for from_state, to_state in zip(states[:-1], states[1:]):
            key = (from_state, to_state)
            transition_counts[key] = transition_counts.get(key, 0) + 1

        transitions = [
            {
                "from_idx": from_idx,
                "to_idx": to_idx,
                "from_state": state_names[from_idx],
                "to_state": state_names[to_idx],
                "count": count,
            }
            for (from_idx, to_idx), count in sorted(transition_counts.items())
        ]

        return {"occupancy": occupancy, "transitions": transitions}
