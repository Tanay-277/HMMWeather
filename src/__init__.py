"""
HMM Weather Predictor - Source Package
Contains core modules for data processing, HMM modeling, and UI configuration.
"""

__version__ = "1.0.0"
__author__ = "HMM Weather Team"

from src.data_manager import WeatherDataManager
from src.model_engine import WeatherHMM
from src.ui_config import COLORS, BRUTALIST_CSS, STATE_EMOJIS

__all__ = [
    'WeatherDataManager',
    'WeatherHMM',
    'COLORS',
    'BRUTALIST_CSS',
    'STATE_EMOJIS',
]
