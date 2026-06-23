# Kiro Instructions

## Spec-Driven Development (Non-Negotiable)

Never write implementation code before the following are approved:
- `requirements.md`
- `design.md`
- `tasks.md`

Always follow this order: requirements → design → tasks → implementation.

## Scope Boundaries

**Allowed:**
- HTTP method configuration (GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD)
- Target host, URL parsing, and path execution
- Custom header injection via key-value dictionaries
- Optional payload/body injection (JSON and plain text)
- Response payload, headers, status codes, and latency timing capture

**Forbidden in this phase:**
- No frontend UI, HTML, CSS, or JavaScript
- No persistent databases (SQL/NoSQL) unless explicitly requested
- No user authentication or multi-tenant workspace logic

## Separation of Concerns

Always split code into these distinct layers — never mix them:
- `models/` — Pydantic schemas and data structures
- `routes/` — FastAPI endpoint definitions only (no business logic)
- `services/` — HTTP execution logic and external request handling

## Async-First Networking

All network operations must use `httpx.AsyncClient`. Global state and synchronous blocking calls are forbidden.

## Code Style

- Type hints are mandatory on all function signatures and variables
- Catch all `httpx` exceptions and return structured JSON error responses with appropriate HTTP status codes
- All services must have docstrings; all FastAPI routes must use `summary=` and `description=` fields for Swagger generation
