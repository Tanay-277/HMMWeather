"""
Data Manager - Weather Data Loading and Preprocessing
Handles CSV loading, discretization, encoding, and train/test splitting.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, List
from pathlib import Path


class WeatherDataManager:
    """Manages weather data preprocessing for HMM training."""
    
    # Discretization bins
    TEMP_BINS: List[float] = [-np.inf, 15, 25, np.inf]
    TEMP_LABELS: List[str] = ['Cold', 'Mild', 'Hot']
    
    HUMIDITY_BINS: List[float] = [-np.inf, 40, 70, np.inf]
    HUMIDITY_LABELS: List[str] = ['Low', 'Medium', 'High']
    
    PRESSURE_BINS: List[float] = [-np.inf, 1010, 1020, np.inf]
    PRESSURE_LABELS: List[str] = ['Low', 'Normal', 'High']
    
    PRECIP_BINS: List[float] = [-np.inf, 0.1, 5, np.inf]
    PRECIP_LABELS: List[str] = ['None', 'Light', 'Heavy']
    
    def __init__(self):
        """Initialize the data manager."""
        self.raw_data: pd.DataFrame = None
        self.discretized_data: pd.DataFrame = None
        self.encoded_observations: np.ndarray = None
        self.observation_map: Dict[str, int] = {}
        self.reverse_observation_map: Dict[int, str] = {}
        
    def load_weather_data(self, file_path: str) -> pd.DataFrame:
        """
        Load weather data from CSV file.
        
        Args:
            file_path: Path to CSV file with columns: Date, Temp, Humidity, Pressure, Precipitation
            
        Returns:
            Loaded DataFrame
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If required columns are missing
        """
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        df = pd.read_csv(file_path)
        
        # Validate required columns
        required_cols = ['Date', 'Temp', 'Humidity', 'Pressure', 'Precipitation']
        missing_cols = set(required_cols) - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        # Convert Date column to datetime
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Sort by date
        df = df.sort_values('Date').reset_index(drop=True)
        
        self.raw_data = df
        print(f"✓ Loaded {len(df)} rows from {file_path}")
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values using forward-fill (time-series standard).
        
        Args:
            df: DataFrame with potential missing values
            
        Returns:
            DataFrame with missing values filled
        """
        df = df.copy()
        
        # Count missing before
        missing_before = df.isnull().sum().sum()
        
        # Forward fill for time-series continuity
        numeric_cols = ['Temp', 'Humidity', 'Pressure', 'Precipitation']
        df[numeric_cols] = df[numeric_cols].fillna(method='ffill')
        
        # If first rows are NaN, back-fill
        df[numeric_cols] = df[numeric_cols].fillna(method='bfill')
        
        # Count missing after
        missing_after = df.isnull().sum().sum()
        
        if missing_before > 0:
            print(f"✓ Filled {missing_before - missing_after} missing values")
        
        return df
    
    def discretize_observations(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convert continuous values into categorical observations.
        
        Discretization:
        - Temperature: Cold (<15°C), Mild (15-25°C), Hot (>25°C)
        - Humidity: Low (<40%), Medium (40-70%), High (>70%)
        - Pressure: Low (<1010 hPa), Normal (1010-1020 hPa), High (>1020 hPa)
        - Precipitation: None (<0.1mm), Light (0.1-5mm), Heavy (>5mm)
        
        Args:
            df: DataFrame with continuous weather values
            
        Returns:
            DataFrame with discretized categorical columns
        """
        df = df.copy()
        
        # Discretize each feature
        df['Temp_Cat'] = pd.cut(
            df['Temp'],
            bins=self.TEMP_BINS,
            labels=self.TEMP_LABELS
        )
        
        df['Humidity_Cat'] = pd.cut(
            df['Humidity'],
            bins=self.HUMIDITY_BINS,
            labels=self.HUMIDITY_LABELS
        )
        
        df['Pressure_Cat'] = pd.cut(
            df['Pressure'],
            bins=self.PRESSURE_BINS,
            labels=self.PRESSURE_LABELS
        )
        
        df['Precip_Cat'] = pd.cut(
            df['Precipitation'],
            bins=self.PRECIP_BINS,
            labels=self.PRECIP_LABELS
        )
        
        self.discretized_data = df
        print(f"✓ Discretized observations into categories")
        
        return df
    
    def encode_observations(self, df: pd.DataFrame) -> np.ndarray:
        """
        Encode categorical observations as integers for HMM.
        
        Creates combined observation strings (e.g., "Cold-High-Normal-None")
        and maps them to integer codes.
        
        Args:
            df: DataFrame with discretized categories
            
        Returns:
            Array of integer-encoded observations
        """
        # Combine categories into single observation string
        observation_strings = (
            df['Temp_Cat'].astype(str) + '-' +
            df['Humidity_Cat'].astype(str) + '-' +
            df['Pressure_Cat'].astype(str) + '-' +
            df['Precip_Cat'].astype(str)
        )
        
        # Create mapping from unique observations to integers
        unique_obs = observation_strings.unique()
        self.observation_map = {obs: idx for idx, obs in enumerate(unique_obs)}
        self.reverse_observation_map = {idx: obs for obs, idx in self.observation_map.items()}
        
        # Encode observations
        self.encoded_observations = observation_strings.map(self.observation_map).values
        
        print(f"✓ Encoded {len(unique_obs)} unique observation types")
        
        return self.encoded_observations
    
    def split_train_test(
        self,
        observations: np.ndarray,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Split observations into train and test sets (chronological split).
        
        Args:
            observations: Array of encoded observations
            test_size: Proportion of data for testing (default: 0.2)
            
        Returns:
            Tuple of (train_observations, test_observations)
        """
        split_idx = int(len(observations) * (1 - test_size))
        
        train = observations[:split_idx]
        test = observations[split_idx:]
        
        print(f"✓ Split data: {len(train)} train, {len(test)} test")
        
        return train, test
    
    def process_pipeline(
        self,
        file_path: str,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
        """
        Complete preprocessing pipeline: load → handle missing → discretize → encode → split.
        
        Args:
            file_path: Path to CSV file
            test_size: Test set proportion
            
        Returns:
            Tuple of (train_data, test_data, discretized_df)
        """
        print("\n" + "="*60)
        print("WEATHER DATA PREPROCESSING PIPELINE")
        print("="*60)
        
        # Load data
        df = self.load_weather_data(file_path)
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        # Discretize
        df = self.discretize_observations(df)
        
        # Encode
        observations = self.encode_observations(df)
        
        # Split
        train, test = self.split_train_test(observations, test_size)
        
        print("="*60)
        print(f"✓ Pipeline complete!")
        print("="*60 + "\n")
        
        return train, test, df
    
    def get_observation_label(self, obs_code: int) -> str:
        """
        Get human-readable label for observation code.
        
        Args:
            obs_code: Integer observation code
            
        Returns:
            Observation label string
        """
        return self.reverse_observation_map.get(obs_code, "Unknown")


# Example usage
if __name__ == "__main__":
    # Test the data manager
    manager = WeatherDataManager()
    
    # Process synthetic data
    train, test, df = manager.process_pipeline(
        "synthetic_weather.csv",
        test_size=0.2
    )
    
    print(f"\nSample discretized data:")
    print(df[['Date', 'Temp', 'Temp_Cat', 'Humidity', 'Humidity_Cat']].head(10))
    
    print(f"\nSample encoded observations: {train[:10]}")
    print(f"Decoded: {[manager.get_observation_label(x) for x in train[:10]]}")
