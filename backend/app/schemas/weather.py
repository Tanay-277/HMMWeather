from pydantic import BaseModel, ConfigDict, Field


class OpenMeteoLoadRequest(BaseModel):
    location_name: str = Field(..., min_length=1)
    latitude: float
    longitude: float
    start_date: str
    end_date: str


class TrainRequest(BaseModel):
    pass


class PredictRequest(BaseModel):
    horizon: int = Field(default=2, ge=1, le=10)
    context_window: int = Field(default=30, ge=5, le=365)


class LocationSearchResponseItem(BaseModel):
    label: str
    latitude: float
    longitude: float
    timezone: str


class DatasetSummaryResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    source: str
    dataset_name: str
    location: str
    date_range: str
    rows: int
    columns: int
    train_rows: int
    test_rows: int
    column_schema: dict[str, str] = Field(alias="schema")
