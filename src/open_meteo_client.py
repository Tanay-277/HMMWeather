"""
Open-Meteo Historical API client utilities.
"""

from __future__ import annotations

import json
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd


OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_open_meteo_daily(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    timezone: str = "UTC",
) -> pd.DataFrame:
    """
    Fetch daily historical weather features from Open-Meteo Archive API.

    Returns a DataFrame with Open-Meteo canonical column names:
    - time
    - temperature_2m_mean
    - relative_humidity_2m_mean
    - surface_pressure_mean
    - precipitation_sum
    - weather_code
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": ",".join(
            [
                "temperature_2m_mean",
                "relative_humidity_2m_mean",
                "surface_pressure_mean",
                "precipitation_sum",
                "weather_code",
            ]
        ),
        "timezone": timezone,
    }

    url = f"{OPEN_METEO_ARCHIVE_URL}?{urlencode(params)}"
    with urlopen(url, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if "daily" not in payload:
        reason = payload.get("reason", "unknown error")
        raise ValueError(f"Open-Meteo response missing 'daily' field: {reason}")

    daily = payload["daily"]
    required = [
        "time",
        "temperature_2m_mean",
        "relative_humidity_2m_mean",
        "surface_pressure_mean",
        "precipitation_sum",
        "weather_code",
    ]
    missing = [col for col in required if col not in daily]
    if missing:
        raise ValueError(f"Open-Meteo daily payload missing fields: {missing}")

    df = pd.DataFrame(
        {
            "time": daily["time"],
            "temperature_2m_mean": daily["temperature_2m_mean"],
            "relative_humidity_2m_mean": daily["relative_humidity_2m_mean"],
            "surface_pressure_mean": daily["surface_pressure_mean"],
            "precipitation_sum": daily["precipitation_sum"],
            "weather_code": daily["weather_code"],
        }
    )

    # Map Open-Meteo columns to expected names
    df = df.rename(
        columns={
            "time": "Date",
            "temperature_2m_mean": "Temp",
            "relative_humidity_2m_mean": "Humidity",
            "surface_pressure_mean": "Pressure",
            "precipitation_sum": "Precipitation",
        }
    )

    return df
