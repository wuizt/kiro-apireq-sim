# Requirements: API Request Simulator — Execute Endpoint

## Overview

Build a backend-only FastAPI service that exposes a single execution endpoint. The endpoint accepts a fully configured HTTP request descriptor and executes it against any external target, returning the full response metadata. The service acts as a programmable HTTP proxy — similar to how Postman executes requests.

---

## Functional Requirements

### FR-1: Execute Endpoint
- The service MUST expose a `POST /api/v1/execute` endpoint.
- The endpoint MUST accept a JSON request body conforming to the `ExecuteRequest` schema.

### FR-2: HTTP Method Support
- The endpoint MUST support the following HTTP methods as a target method: `GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `OPTIONS`, `HEAD`.
- The method MUST be validated on input; unsupported values MUST return a `422 Unprocessable Entity`.

### FR-3: Target URL
- The caller MUST provide a fully qualified target URL (e.g., `https://api.example.com/users/1`).
- The URL MUST be validated as a proper HTTP/HTTPS URL; invalid URLs MUST return a `422`.

### FR-4: Custom Headers
- The caller MAY provide custom headers as a flat key-value dictionary (`dict[str, str]`).
- If omitted, the field defaults to an empty dictionary.
- These headers MUST be forwarded as-is to the target request.

### FR-5: Request Body
- The caller MAY provide an optional request body.
- Supported body types: JSON object (`dict`) or plain text (`str`).
- If omitted, no body is sent to the target.
- Body MUST only be forwarded for methods that support it (`POST`, `PUT`, `PATCH`, `DELETE`).

### FR-6: Response Capture
The endpoint MUST return a structured `ExecuteResponse` containing:
- `status_code` — integer HTTP status code from the target response
- `headers` — response headers from the target as `dict[str, str]`
- `body` — response body as a string (decoded text)
- `duration_ms` — total round-trip execution time in milliseconds (float)

### FR-7: Error Handling
- Network errors (connection refused, DNS failure, timeout) MUST be caught and returned as a structured `ErrorResponse` with HTTP status `502 Bad Gateway`.
- Request timeout MUST be configurable and default to 30 seconds.
- All `httpx` exceptions MUST be caught; raw tracebacks MUST NOT be exposed to the caller.

---

## Non-Functional Requirements

### NFR-1: Async Execution
- All outbound HTTP calls MUST use `httpx.AsyncClient` inside an `async with` context manager.
- No synchronous blocking network calls are permitted.

### NFR-2: Validation
- All inputs MUST be validated via Pydantic v2 models.
- All outputs MUST be serialized via Pydantic v2 models.

### NFR-3: API Documentation
- All endpoints MUST include FastAPI `summary` and `description` fields.
- Pydantic models MUST include `Field` descriptions for automatic Swagger generation.

### NFR-4: No Persistence
- This service is stateless. No database, cache, or session storage is used.

### NFR-5: No Authentication
- No auth layer in this phase.

---

## Out of Scope

- Frontend UI of any kind
- Persistent storage or request history
- User authentication or multi-tenancy
- Request collections or saved environments
