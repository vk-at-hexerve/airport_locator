from fastapi import FastAPI
from contextlib import asynccontextmanager

from api import endpoints
from data import load_airports_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load data on startup
    load_airports_data()
    yield
    # Clean up (if necessary) on shutdown

app = FastAPI(
    title="Airport Locator Microservice",
    description="A microservice to find airports by city or proximity using geographical coordinates.",
    version="1.0.0",
    lifespan=lifespan
)

# Include the airport routers
app.include_router(endpoints.router, prefix="/api/v1/airports", tags=["Airports"])

@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}
