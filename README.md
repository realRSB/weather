## Weather App

Simple weather dashboard with a Flask API backend and Streamlit frontend. The backend fetches
weather data and stores snapshots in a local SQL database.

## Demo Video
https://drive.google.com/file/d/1k3GujlDs9h-KJrQxAHVY6fJOi40R4nF1/view?usp=sharing

## Project Structure
- `backend/`: Flask API + SQLAlchemy models
- `frontend/`: Streamlit UI

## Setup

1) Create a virtual environment and install dependencies.
2) Add environment variables in a `.env` file at the project root:

```
WEATHER_API_KEY=your_weatherapi_key
```

## Run

Backend:
```
python backend/main.py
```

Frontend:
```
streamlit run frontend/dashboard.py
```

## API Endpoints

- `GET /weather?city=...`
- `GET /forecast?city=...&days=...`
- `GET /get_location?city=...`
- `POST /save_snapshot`
- `GET /get_snapshots`
- `DELETE /clear_snapshots`

## Request (frontend to backend)
- TYPES:
    - get (access a resource)
    - post (create a resource)
    - put/patch (update a resource)
    - delete (delete a resource)
- json: {}

## Response (backend to frontend)
- STATUS:
    - 200: OK
    - 201: Created
    - 204: No Content
    - 400: Bad Request
    - 404: Not Found
    - 500: Internal Server Error
- json: {}

## ERD

```mermaid
erDiagram
    SNAPSHOT {
        int id PK
        string city
        float lat
        float lng
        string snapshot_type
        json snapshot
        datetime created_at
    }
```