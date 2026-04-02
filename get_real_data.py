import requests
import pandas as pd

print("Fetching actual historical weather data from Open-Meteo...")

# 1. Define the API endpoint and our parameters (London coordinates)
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 51.5085,
    "longitude": -0.1257,
    "start_date": "2021-01-01",
    "end_date": "2023-12-31",
    "daily": [
        "temperature_2m_mean", 
        "relative_humidity_2m_mean", 
        "surface_pressure_mean", 
        "precipitation_sum"
    ],
    "timezone": "GMT"
}

# 2. Make the request to the free API
response = requests.get(url, params=params)
data = response.json()

# 3. Extract the daily data from the JSON response
daily_data = data['daily']

# 4. Format it exactly how the HMMWeather app expects it
df = pd.DataFrame({
    'Date': daily_data['time'],
    'Temp': daily_data['temperature_2m_mean'],
    'Humidity': daily_data['relative_humidity_2m_mean'],
    'Pressure': daily_data['surface_pressure_mean'],
    'Precipitation': daily_data['precipitation_sum']
})

# Fill any missing days with the previous day's data so the AI doesn't crash
df = df.ffill()

# 5. Save to CSV
df.to_csv('actual_london_weather.csv', index=False)

print(f"Success! Saved {len(df)} days of real weather data to 'actual_london_weather.csv'")