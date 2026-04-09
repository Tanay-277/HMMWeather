from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile

from ...schemas.weather import DatasetSummaryResponse, LocationSearchResponseItem, OpenMeteoLoadRequest
from ...services.runtime import RuntimeStore

router = APIRouter(prefix="/weather", tags=["weather"])


def get_store(request: Request) -> RuntimeStore:
    return request.app.state.store


@router.get("/locations/search", response_model=list[LocationSearchResponseItem])
def search_locations(
    q: str = Query(..., min_length=2, description="Location search query"),
    store: RuntimeStore = Depends(get_store),
):
    try:
        return store.search_locations(q)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/load-open-meteo", response_model=DatasetSummaryResponse)
def load_open_meteo(payload: OpenMeteoLoadRequest, store: RuntimeStore = Depends(get_store)):
    try:
        return store.load_open_meteo(
            location_name=payload.location_name,
            latitude=payload.latitude,
            longitude=payload.longitude,
            start_date=payload.start_date,
            end_date=payload.end_date,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/load-upload", response_model=DatasetSummaryResponse)
async def load_upload(
    file: UploadFile = File(...),
    store: RuntimeStore = Depends(get_store),
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV uploads are supported")

    content = await file.read()
    try:
        return store.load_uploaded_csv(content, file.filename)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/dataset", response_model=DatasetSummaryResponse)
def get_dataset_summary(store: RuntimeStore = Depends(get_store)):
    try:
        return store.dataset_summary()
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
