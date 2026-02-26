from typing import Optional
from pydantic import BaseModel, Field

class AirportBase(BaseModel):
    id: int
    name: str
    city: str
    country: str
    continent: str
    region: str
    iata_code: Optional[str] = None
    icao_code: Optional[str] = None
    latitude: float
    longitude: float
    tags: Optional[str] = None
    status: str

class AirportResponse(AirportBase):
    pass

class AirportDistanceResponse(AirportBase):
    distance_km: float

class PaginatedResponse(BaseModel):
    total: int
    skip: int
    limit: int
    data: list[AirportBase]
