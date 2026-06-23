# Design: API Request Simulator — Execute Endpoint

## Architecture Overview

The service follows a strict 3-layer separation of concerns:

```
Request → Route Handler → Service → httpx → External Target
                                  ↓
Response ← Route Handler ← Service ← httpx ← External Target
```

No layer may reach across layers (e.g., routes must not use `httpx` directly).

---

## Project Structure

```
app/
├── main.py                  # FastAPI app + router registration
├── models/
│   └── execute.py           # ExecuteRequest, ExecuteResponse, ErrorResponse
├── routes/
│   └── execute.py           # POST /api/v1/execute handler
└── services/
    └── http_client.py       # Outbound request execution logic
requirements.txt
```

---

## Pydantic Models (`app/models/execute.py`)

### `ExecuteRequest`
| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `method` | `HttpMethod` (enum) | ✅ | — | GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD |
| `url` | `AnyHttpUrl` | ✅ | — | Must be valid HTTP/HTTPS URL |
| `headers` | `dict[str, str]` | ❌ | `{}` | Forwarded as-is to target |
| `body` | `str \| dict \| None` | ❌ | `None` | JSON dict or plain text string |

### `ExecuteResponse`
| Field | Type | Notes |
|---|---|---|
| `status_code` | `int` | HTTP status from target |
| `headers` | `dict[str, str]` | Response headers from target |
| `body` | `str` | Decoded response text |
| `duration_ms` | `float` | Round-trip time in milliseconds |

### `ErrorResponse`
| Field | Type | Notes |
|---|---|---|
| `error` | `str` | Human-readable error category |
| `detail` | `str` | Exception message (sanitized) |

### `HttpMethod` Enum
```python
class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    OPTIONS = "OPTIONS"
    HEAD = "HEAD"
```

---

## Route Layer (`app/routes/execute.py`)

```
POST /api/v1/execute
  - Accepts: ExecuteRequest (JSON body)
  - Returns: ExecuteResponse (200) | ErrorResponse (502)
  - Delegates entirely to: http_client_service.execute_request()
```

The route handler has no business logic — it only:
1. Receives the validated `ExecuteRequest`
2. Calls the service
3. Returns the service result

---

## Service Layer (`app/services/http_client.py`)

### `execute_request(request: ExecuteRequest) -> ExecuteResponse`

**Responsibilities:**
1. Record start time with `time.perf_counter()`
2. Build the `httpx` call parameters from the request model:
   - Map `body` field: if `dict` → pass as `json=`, if `str` → pass as `content=`
   - Skip body for `GET`, `OPTIONS`, `HEAD`
3. Open `async with httpx.AsyncClient(timeout=30.0) as client`
4. Await `client.request(method, url, headers=headers, ...)`
5. Record end time, compute `duration_ms`
6. Build and return `ExecuteResponse`
7. Catch `httpx.TimeoutException` → raise/return `ErrorResponse` with `error="timeout"`
8. Catch `httpx.RequestError` → raise/return `ErrorResponse` with `error="connection_error"`
9. Catch all other exceptions → raise/return `ErrorResponse` with `error="unexpected_error"`

---

## Entry Point (`app/main.py`)

```python
app = FastAPI(
    title="API Request Simulator",
    version="1.0.0",
    description="Execute arbitrary HTTP requests and capture full response metadata."
)
app.include_router(execute_router, prefix="/api/v1")
```

---

## Error Flow

| Scenario | httpx Exception | HTTP Status Returned | Error Field |
|---|---|---|---|
| Target unreachable / DNS failure | `httpx.ConnectError` | 502 | `connection_error` |
| Request timed out | `httpx.TimeoutException` | 502 | `timeout` |
| Invalid URL (caught by Pydantic) | — | 422 | (Pydantic default) |
| Unexpected exception | `Exception` | 502 | `unexpected_error` |

---

## Sequence Diagram

```
Client          Route           Service         httpx        Target
  |               |               |               |             |
  |--POST /execute→|               |               |             |
  |               |--execute_req-->|               |             |
  |               |               |--AsyncClient-->|             |
  |               |               |               |--request---->|
  |               |               |               |<--response---|
  |               |               |<--response----|             |
  |               |<-ExecuteResp--|               |             |
  |<-200 JSON-----|               |               |             |
```
