# FastAPI Backend (HMMWeather)

This folder contains a production-style backend scaffold for your Vite frontend.

## Structure

- app/main.py: FastAPI app entrypoint
- app/core/config.py: App settings and CORS
- app/services/runtime.py: In-memory runtime state and integration with existing src/ modules
- app/schemas/weather.py: Request/response schemas
- app/api/routes/health.py: Health endpoint
- app/api/routes/weather.py: Location search + dataset load endpoints
- app/api/routes/model.py: Train + predict endpoints

## Run

From repository root:

```bash
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

## Main Endpoints

- GET /api/v1/health
- GET /api/v1/weather/locations/search?q=berlin
- POST /api/v1/weather/load-open-meteo
- POST /api/v1/weather/load-upload (multipart CSV file)
- GET /api/v1/weather/dataset
- POST /api/v1/model/train
- POST /api/v1/model/predict

## Example Request

```json
POST /api/v1/weather/load-open-meteo
{
  "location_name": "Berlin",
  "latitude": 52.52,
  "longitude": 13.41,
  "start_date": "2016-01-01",
  "end_date": "2025-12-31"
}
```

This backend reuses your current model/data pipeline in src/ so migration is fast.
