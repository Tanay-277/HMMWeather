"""
Open-Meteo Historical API client utilities.
"""

from __future__ import annotations

import json
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd


OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
OPEN_METEO_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def search_open_meteo_locations(query: str, count: int = 8) -> list[dict]:
    """
    Search locations using Open-Meteo geocoding API.

    Returns a list of normalized location dicts containing:
    - name
    - country
    - admin1
    - latitude
    - longitude
    - timezone
    """
    query = (query or "").strip()
    if not query:
        return []

    params = {
        "name": query,
        "count": max(1, min(int(count), 20)),
        "language": "en",
        "format": "json",
    }

    url = f"{OPEN_METEO_GEOCODING_URL}?{urlencode(params)}"
    with urlopen(url, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    raw_results = payload.get("results", []) or []
    normalized: list[dict] = []

    for item in raw_results:
        normalized.append(
            {
                "name": item.get("name", "Unknown"),
                "country": item.get("country", "Unknown"),
                "admin1": item.get("admin1", ""),
                "latitude": float(item.get("latitude")),
                "longitude": float(item.get("longitude")),
                "timezone": item.get("timezone", "UTC"),
            }
        )

    return normalized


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
