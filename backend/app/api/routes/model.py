from fastapi import APIRouter, Depends, HTTPException, Request

from ...schemas.weather import PredictRequest
from ...services.runtime import RuntimeStore

router = APIRouter(prefix="/model", tags=["model"])


def get_store(request: Request) -> RuntimeStore:
    return request.app.state.store


@router.post("/train")
def train_model(store: RuntimeStore = Depends(get_store)):
    try:
        return store.train()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/predict")
def predict(payload: PredictRequest, store: RuntimeStore = Depends(get_store)):
    try:
        return store.predict(horizon=payload.horizon, context_window=payload.context_window)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
