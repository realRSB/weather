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