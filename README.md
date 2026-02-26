# Airport Locator Microservice

A lightning-fast FastAPI microservice that loads a comprehensive (~28MB, ~70k records) dataset of global airports into memory and provides powerful search and geospatial proximity endpoints.

## Features

- **Blazing Fast In-Memory Searches**: Parses the JSON once on startup (via FastAPI lifespan events) to provide sub-millisecond query responses.
- **Geospatial Proximity Search**: Uses the Haversine formula to accurately find airports by radius (km) around a specific latitude and longitude.
- **Flexible Filters**: Search by city keyword, country, IATA code, ICAO code, continent, and operational status.
- **Built-in Pagination**: Supports `skip` and `limit` for massive result sets.
- **Internal Authentication**: Secured by a fixed `X-Internal-Token` header.

## Requirements

- Python 3.9+
- See `requirements.txt` for exact dependencies (FastAPI, Uvicorn, Pydantic, Pytest).

## Local Development Setup

1. **Clone the repository** (if applicable) and navigate to the project root:
   ```bash
   cd d:\project\hexerve\microservices\airport_locator
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv env
   env\Scripts\activate   # On Windows
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Development Server**:
   ```bash
   uvicorn main:app --reload
   ```

5. **Test the API via Swagger UI**:
   Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser. 
   
   *Note: Click the "Authorize" padlock to input your internal token before executing requests.*

## Environment Variables

- `API_INTERNAL_TOKEN`: Used to override the default authentication token (`super_secret_internal_token_123`).

## Running Tests

Run the full pytest suite:

```bash
python -m pytest test_main.py -v
```

## Vercel Deployment

This repository includes a `vercel.json` configuration for Serverless Function deployment.

**Important Deployment Notes:**
1. Configure the `API_INTERNAL_TOKEN` Environment Variable securely in your Vercel project dashboard.
2. The `airport_bases.json` dataset is included in the `.gitignore` due to size limitations on standard repositories. When deploying via the Vercel CLI locally (`npx vercel`), ensure the `airport_bases.json` file is present in the root directory so the build uploads it alongside the function.
