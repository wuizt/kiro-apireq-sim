# Project Structure

```
api-request-simulator-backend/
├── app/
│   ├── main.py              # FastAPI app instantiation and router registration
│   ├── models/              # Pydantic v2 schemas (request/response shapes)
│   │   └── request.py       # SimulateRequest, SimulateResponse, ErrorResponse
│   ├── routes/              # FastAPI route definitions (no business logic)
│   │   └── simulator.py     # /simulate endpoint(s)
│   └── services/            # HTTP execution logic
│       └── http_client.py   # Outbound request execution via httpx.AsyncClient
├── tests/
│   └── test_simulator.py    # pytest test cases
├── requirements.txt         # Pinned dependencies
└── .kiro/
    └── steering/            # AI assistant guidance files
```

## Layer Responsibilities

- **`app/main.py`** — creates the `FastAPI()` instance, registers routers, sets app metadata (title, version)
- **`app/models/`** — only Pydantic schemas; no logic, no imports from routes or services
- **`app/routes/`** — only FastAPI route decorators and handler signatures; delegates all work to services
- **`app/services/`** — owns all `httpx` usage, response parsing, timing, and error handling

## Naming Conventions

- Files and folders: `snake_case`
- Pydantic models: `PascalCase`
- Route functions: `snake_case` verbs (e.g., `simulate_request`)
- Service functions: `snake_case` verbs with clear intent (e.g., `execute_http_request`)

## Import Order

Follow PEP 8: stdlib → third-party → local app imports, each group separated by a blank line.
