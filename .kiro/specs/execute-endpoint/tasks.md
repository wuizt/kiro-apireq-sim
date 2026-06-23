# Tasks: API Request Simulator — Execute Endpoint

## Task List

- [x] 1. Project scaffolding
- [x] 2. Pydantic models
- [x] 3. HTTP client service
- [x] 4. Route handler
- [x] 5. FastAPI app entry point
- [x] 6. Dependencies file

---

## Task 1: Project Scaffolding

Create the folder structure:
```
app/
app/models/
app/routes/
app/services/
```
Add `__init__.py` to each package directory.

**Acceptance:** All directories and `__init__.py` files exist.

---

## Task 2: Pydantic Models (`app/models/execute.py`)

Implement:
- `HttpMethod` — `str` enum with 7 values
- `ExecuteRequest` — validated input model with `method`, `url`, `headers`, `body`
- `ExecuteResponse` — output model with `status_code`, `headers`, `body`, `duration_ms`
- `ErrorResponse` — error model with `error` and `detail`

All fields must use `Field(...)` with descriptions for Swagger.

**Acceptance:** Model instantiation and validation work correctly; invalid method or URL raises `ValidationError`.

---

## Task 3: HTTP Client Service (`app/services/http_client.py`)

Implement `async def execute_request(request: ExecuteRequest) -> ExecuteResponse`:
- Use `time.perf_counter()` for duration measurement
- Use `async with httpx.AsyncClient(timeout=30.0)`
- Route body correctly: `json=` for dict body, `content=` for str body, omit for bodyless methods
- Catch `httpx.TimeoutException`, `httpx.RequestError`, and base `Exception`
- Return `ExecuteResponse` on success
- Raise `HTTPException(status_code=502, detail=ErrorResponse(...).model_dump())` on failure

**Acceptance:** Executes a real GET request to a public URL and returns correct `ExecuteResponse`; simulated timeout returns 502 with `error="timeout"`.

---

## Task 4: Route Handler (`app/routes/execute.py`)

Implement:
- `APIRouter` with prefix (none — prefix set in `main.py`)
- `POST /execute` handler with `summary`, `description`, response model set to `ExecuteResponse`
- Handler body: call `execute_request(request)`, return result
- No business logic in this file

**Acceptance:** Route is registered, Swagger shows correct schema, handler delegates to service.

---

## Task 5: FastAPI Entry Point (`app/main.py`)

Implement:
- `FastAPI` instance with `title`, `version`, `description`
- Include `execute_router` with prefix `/api/v1`

**Acceptance:** `uvicorn app.main:app --reload` starts without errors; `/docs` shows the execute endpoint.

---

## Task 6: Dependencies (`requirements.txt`)

Pin exact versions:
```
fastapi==0.111.0
uvicorn[standard]==0.29.0
httpx==0.27.0
pydantic==2.7.1
```

**Acceptance:** `pip install -r requirements.txt` installs cleanly in a fresh Python 3.11 environment.
