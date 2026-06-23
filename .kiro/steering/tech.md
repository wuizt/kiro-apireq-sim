# Tech Stack

## Core

| Layer | Choice |
|---|---|
| Language | Python 3.11+ |
| Framework | FastAPI |
| HTTP Client | httpx (async) |
| Validation | Pydantic v2 |

## Key Libraries

- **FastAPI** — route definitions, dependency injection, automatic Swagger/OpenAPI docs
- **httpx** — async HTTP client for outbound request execution; use `httpx.AsyncClient` exclusively
- **Pydantic v2** — request/response schema validation and serialization
- **uvicorn** — ASGI server for running the FastAPI app

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest

# View auto-generated API docs
# Swagger UI: http://localhost:8000/docs
# ReDoc:       http://localhost:8000/redoc
```

## Rules

- Always use `async def` for route handlers and service functions
- Use `httpx.AsyncClient` via a context manager (`async with`) — never instantiate it globally
- Pydantic models must use v2 syntax (`model_config`, `model_validator`, etc.)
