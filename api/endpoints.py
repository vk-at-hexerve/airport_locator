from fastapi import APIRouter, Query, HTTPException, Security, Depends
from fastapi.security import APIKeyHeader
from typing import Optional, List
import os
from models import PaginatedResponse, AirportResponse, AirportDistanceResponse
from data import get_airports_data
from utils import haversine

router = APIRouter()

# Setup fixed internal token based authentication
API_KEY_NAME = "X-Internal-Token"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)

# Define the expected secure token (in production, this should come from environment variables)
# We handle it statically or via env var here
EXPECTED_TOKEN = os.getenv("API_INTERNAL_TOKEN", "super_secret_internal_token_123")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != EXPECTED_TOKEN:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: Invalid Internal Token"
        )
    return api_key

@router.get("/search", response_model=PaginatedResponse, dependencies=[Depends(verify_api_key)])
async def search_airports(
    city: str = Query(..., description="Keywords for the city name (case-insensitive substring match)"),
    country: Optional[str] = Query(None, description="Exact or partial country name match"),
    iata_code: Optional[str] = Query(None, description="Exact IATA code match"),
    icao_code: Optional[str] = Query(None, description="Exact ICAO code match"),
    continent: Optional[str] = Query(None, description="Exact continent match"),
    status: Optional[str] = Query(None, description="Exact status match (e.g., 'Active')"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """
    Search for airports matching the provided city keywords and optionally other filters.
    """
    airports = get_airports_data()
    city_lower = city.lower()
    
    results = []
    
    for airport in airports:
        # Base filter: City match
        if not airport.get("city") or city_lower not in str(airport["city"]).lower():
            continue
            
        # Optional filters
        if country and country.lower() not in str(airport.get("country", "")).lower():
            continue
            
        if iata_code and str(airport.get("iata_code", "")).upper() != iata_code.upper():
            continue
            
        if icao_code and str(airport.get("icao_code", "")).upper() != icao_code.upper():
            continue
            
        if continent and str(airport.get("continent", "")).title() != continent.title():
            continue
            
        if status and str(airport.get("status", "")).title() != status.title():
            continue
            
        results.append(airport)
        
    total = len(results)
    paginated_results = results[skip : skip + limit]
    
    return PaginatedResponse(
        total=total,
        skip=skip,
        limit=limit,
        data=paginated_results
    )

@router.get("/nearby", response_model=List[AirportDistanceResponse], dependencies=[Depends(verify_api_key)])
async def nearby_airports(
    lat: float = Query(..., description="Latitude coordinate"),
    lon: float = Query(..., description="Longitude coordinate"),
    radius_km: float = Query(50.0, gt=0, description="Search radius in kilometers"),
    status: Optional[str] = Query("Active", description="Exact status match (e.g., 'Active'). Use empty string to ignore.")
):
    """
    Find airports within a specific radius of a given lat/long coordinate.
    Results are sorted by distance (closest first).
    """
    airports = get_airports_data()
    results = []
    
    for airport in airports:
        airport_lat = airport.get("latitude")
        airport_lon = airport.get("longitude")
        
        if airport_lat is None or airport_lon is None:
            continue
            
        # Status Filter
        if status and str(airport.get("status", "")).title() != status.title():
            continue
            
        distance = haversine(lat, lon, airport_lat, airport_lon)
        
        if distance <= radius_km:
            airport_copy = airport.copy()
            airport_copy["distance_km"] = round(distance, 2)
            results.append(airport_copy)
            
    # Sort by distance
    results.sort(key=lambda x: x["distance_km"])
    
    return results
