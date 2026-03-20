"""
Synthetic Weather Data Generator
Generates realistic weather CSV data with seasonal patterns for HMM training.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple


def generate_synthetic_weather_data(
    start_date: str = "2023-01-01",
    num_days: int = 365,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate synthetic weather data with realistic seasonal patterns.
    
    Args:
        start_date: Starting date for the dataset (YYYY-MM-DD format)
        num_days: Number of days to generate
        seed: Random seed for reproducibility
        
    Returns:
        DataFrame with columns: Date, Temp, Humidity, Pressure, Precipitation
    """
    np.random.seed(seed)
    
    # Generate date range
    start = datetime.strptime(start_date, "%Y-%m-%d")
    dates = [start + timedelta(days=i) for i in range(num_days)]
    
    # Create seasonal temperature pattern (sinusoidal)
    day_of_year = np.array([d.timetuple().tm_yday for d in dates])
    base_temp = 20 + 10 * np.sin(2 * np.pi * (day_of_year - 80) / 365)
    
    # Add daily variation and random noise
    temp_variation = np.random.normal(0, 3, num_days)
    temperature = base_temp + temp_variation
    
    # Generate humidity (inverse correlation with temperature)
    base_humidity = 60 - 0.5 * (temperature - 20)
    humidity = np.clip(base_humidity + np.random.normal(0, 10, num_days), 20, 100)
    
    # Generate atmospheric pressure (slight seasonal variation)
    base_pressure = 1013 + 5 * np.sin(2 * np.pi * day_of_year / 365)
    pressure = base_pressure + np.random.normal(0, 7, num_days)
    
    # Generate precipitation (correlated with humidity, random events)
    precip_probability = (humidity - 40) / 60  # Higher humidity = more rain
    precip_events = np.random.random(num_days) < precip_probability
    precipitation = np.where(
        precip_events,
        np.random.exponential(5, num_days),  # Rain amount
        0.0
    )
    
    # Introduce some missing values (5% missing data)
    missing_indices = np.random.choice(num_days, size=int(0.05 * num_days), replace=False)
    temperature_with_missing = temperature.copy()
    humidity_with_missing = humidity.copy()
    temperature_with_missing[missing_indices[:len(missing_indices)//2]] = np.nan
    humidity_with_missing[missing_indices[len(missing_indices)//2:]] = np.nan
    
    # Create DataFrame
    df = pd.DataFrame({
        'Date': dates,
        'Temp': np.round(temperature_with_missing, 2),
        'Humidity': np.round(humidity_with_missing, 2),
        'Pressure': np.round(pressure, 2),
        'Precipitation': np.round(precipitation, 2)
    })
    
    return df


def create_weather_states(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add true hidden weather states for validation (not visible to model).
    
    States based on volatility:
    - Stable: Low temperature variance, low precipitation
    - Transitional: Medium variance, occasional rain
    - Volatile: High variance, frequent rain
    
    Args:
        df: Weather DataFrame
        
    Returns:
        DataFrame with added 'TrueState' column
    """
    df = df.copy()
    
    # Calculate rolling 7-day temperature variance
    temp_variance = df['Temp'].rolling(window=7, min_periods=1).std()
    
    # Define state conditions
    def assign_state(row_idx: int) -> str:
        variance = temp_variance.iloc[row_idx]
        precip = df['Precipitation'].iloc[row_idx]
        
        if variance < 2 and precip < 2:
            return 'Stable'
        elif variance > 5 or precip > 10:
            return 'Volatile'
        else:
            return 'Transitional'
    
    df['TrueState'] = [assign_state(i) for i in range(len(df))]
    
    return df


def save_synthetic_data(
    filepath: str = "data/synthetic_weather.csv",
    num_days: int = 365,
    include_states: bool = False
) -> str:
    """
    Generate and save synthetic weather data to CSV.
    
    Args:
        filepath: Output file path
        num_days: Number of days to generate
        include_states: Whether to include true hidden states (for validation)
        
    Returns:
        Path to saved file
    """
    df = generate_synthetic_weather_data(num_days=num_days)
    
    if include_states:
        df = create_weather_states(df)
    
    df.to_csv(filepath, index=False)
    print(f"✓ Synthetic data saved to: {filepath}")
    print(f"  - Rows: {len(df)}")
    print(f"  - Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"  - Missing values: {df.isnull().sum().sum()}")
    
    return filepath


if __name__ == "__main__":
    # Generate sample data for testing
    save_synthetic_data(
        filepath="synthetic_weather.csv",
        num_days=365,
        include_states=True
    )
