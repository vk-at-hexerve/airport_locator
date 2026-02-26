import pytest
from fastapi.testclient import TestClient
from main import app
from data import load_airports_data, airports_data

# Setting up test client
client = TestClient(app)
VALID_HEADERS = {"X-Internal-Token": "super_secret_internal_token_123"}
INVALID_HEADERS = {"X-Internal-Token": "wrong_token"}

@pytest.fixture(autouse=True)
def setup_data():
    """Ensure data is loaded before running tests."""
    if not airports_data:
        load_airports_data()

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_search_airports_by_city():
    # Test valid city search
    response = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "London", "limit": 5})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] > 0
    assert len(data["data"]) <= 5
    # Verify city matches case-insensitively
    assert any("london" in str(apt.get("city", "")).lower() for apt in data["data"])

def test_search_airports_with_filters():
    # Test city and country filter
    response = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "Paris", "country": "France", "limit": 5})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] > 0
    
    # Test specific IATA code
    response = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "New York", "iata_code": "JFK"})
    assert response.status_code == 200
    data = response.json()
    # Expect 1 or more depending on data nuances, but we should find JFK
    assert data["total"] >= 1
    assert data["data"][0]["iata_code"] == "JFK"

def test_search_airports_pagination():
    # Test basic pagination
    response1 = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "a", "skip": 0, "limit": 2})
    assert response1.status_code == 200
    data1 = response1.json()
    
    response2 = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "a", "skip": 2, "limit": 2})
    assert response2.status_code == 200
    data2 = response2.json()
    
    assert data1["total"] == data2["total"]
    if data1["total"] >= 4:
        # Verify pagination actually shifted results
        assert data1["data"] != data2["data"]

def test_search_airports_isnull_filters():
    # Test finding only airports WITHOUT an IATA code
    response = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "a", "iata_code__isnull": True})
    assert response.status_code == 200
    data = response.json()
    assert all(not apt.get("iata_code") or str(apt.get("iata_code")).strip() == "" for apt in data["data"])

    # Test finding only airports WITH an IATA code
    response2 = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={"city": "a", "iata_code__isnull": False})
    assert response2.status_code == 200
    data2 = response2.json()
    assert all(bool(apt.get("iata_code")) and str(apt.get("iata_code")).strip() != "" for apt in data2["data"])

def test_search_airports_or_filtering():
    # Test OR filtering (City is 'London' OR country is 'France')
    # Because of how the base code currently expects 'city' as a required param,
    # we can pass city="London" and country="France" with or_filtering=True
    response = client.get("/api/v1/airports/search", headers=VALID_HEADERS, params={
        "city": "London",
        "country": "France",
        "or_filtering": True
    })
    assert response.status_code == 200
    data = response.json()
    
    # Every returned airport should EITHER have City matching London OR Country matching France
    for apt in data["data"]:
        city_match = "london" in str(apt.get("city", "")).lower()
        country_match = "france" in str(apt.get("country", "")).lower()
        assert city_match or country_match

def test_nearby_airports():
    # Test finding nearby airports (e.g., around JFK coordinates roughly: lat 40.64, lon -73.77)
    response = client.get("/api/v1/airports/nearby", headers=VALID_HEADERS, params={
        "lat": 40.64,
        "lon": -73.77,
        "radius_km": 50.0
    })
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    
    # Verify distances are calculated and correctly sorted (closest first)
    assert "distance_km" in data[0]
    
    if len(data) > 1:
        assert data[0]["distance_km"] <= data[1]["distance_km"]
        
    # Verify radius constraint
    assert all(apt["distance_km"] <= 50.0 for apt in data)

def test_nearby_airports_status_filter():
    # Test nearby with a status filter that might return empty or specific set
    response = client.get("/api/v1/airports/nearby", headers=VALID_HEADERS, params={
        "lat": 0.0,
        "lon": 0.0,
        "radius_km": 1000.0,
        "status": "Inactive"
    })
    assert response.status_code == 200
    data = response.json()
    # Ensure all returned airports (if any) are inactive
    assert all(apt.get("status") == "Inactive" for apt in data)

def test_authentication_required():
    # Test without auth token
    response = client.get("/api/v1/airports/search", params={"city": "London"})
    assert response.status_code == 401
    
    # Test with invalid auth token
    response = client.get("/api/v1/airports/search", headers=INVALID_HEADERS, params={"city": "London"})
    assert response.status_code == 403
