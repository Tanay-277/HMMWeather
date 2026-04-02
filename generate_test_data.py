"""
Quick test script to verify the new HMM Weather app functionality
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Generate sample weather data for testing
def generate_sample_data(days=365):
    """Generate synthetic weather data for testing"""
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Generate date range
    end_date = datetime.now() - timedelta(days=5)
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Generate synthetic weather data with seasonal patterns
    data = []
    
    for i, date in enumerate(dates):
        # Seasonal temperature variation
        day_of_year = date.timetuple().tm_yday
        seasonal_temp = 15 + 10 * np.sin(2 * np.pi * day_of_year / 365)
        
        # Add noise and random variations
        temp = seasonal_temp + np.random.normal(0, 5)
        humidity = max(20, min(100, 60 + np.random.normal(0, 15)))
        pressure = 1013 + np.random.normal(0, 10)
        precipitation = max(0, np.random.exponential(1) if np.random.random() < 0.3 else 0)
        
        data.append({
            'Date': date.strftime('%Y-%m-%d'),
            'Temp': round(temp, 1),
            'Humidity': round(humidity, 1),
            'Pressure': round(pressure, 1),
            'Precipitation': round(precipitation, 1)
        })
    
    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    # Generate sample data
    sample_data = generate_sample_data()
    
    # Save to CSV for testing
    sample_data.to_csv('sample_weather_data.csv', index=False)
    
    print(f"✅ Generated {len(sample_data)} days of sample weather data")
    print("\nSample data preview:")
    print(sample_data.head())
    print("\nSample data stats:")
    print(sample_data.describe())
    
    print(f"\n📁 Saved to: sample_weather_data.csv")
    print("You can now upload this CSV file to test the HMM Weather app!")