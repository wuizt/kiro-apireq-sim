"""HTTP client service for executing outbound requests via httpx."""

import time

import httpx
from fastapi import HTTPException

from app.models.execute import ErrorResponse, ExecuteRequest, ExecuteResponse, HttpMethod

# Methods that must not have a body forwarded to the target
_BODYLESS_METHODS = {HttpMethod.GET, HttpMethod.OPTIONS, HttpMethod.HEAD}


async def execute_request(request: ExecuteRequest) -> ExecuteResponse:
    """Execute an outbound HTTP request and return a structured response.

    Builds and dispatches the request described by *request* using an
    `httpx.AsyncClient`.  Timing is measured with `time.perf_counter()` so
    the returned `duration_ms` reflects the true round-trip latency.

    Body forwarding rules:
    - ``dict`` body  → passed as ``json=`` (sets Content-Type: application/json)
    - ``str`` body   → passed as ``content=`` (raw bytes)
    - bodyless methods (GET, OPTIONS, HEAD) → body is always omitted

    Raises:
        HTTPException(502): on timeout, connection error, or any unexpected
            exception.  The ``detail`` field is an ``ErrorResponse`` dict so
            callers always receive a structured payload.
    """
    url: str = str(request.url)
    method: str = request.method.value

    # Build optional body kwargs
    body_kwargs: dict = {}
    if request.method not in _BODYLESS_METHODS and request.body is not None:
        if isinstance(request.body, dict):
            body_kwargs["json"] = request.body
        elif isinstance(request.body, str):
            body_kwargs["content"] = request.body

    start = time.perf_counter()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=request.headers,
                **body_kwargs,
            )
        end = time.perf_counter()

        duration_ms: float = (end - start) * 1000.0

        return ExecuteResponse(
            status_code=response.status_code,
            headers=dict(response.headers),
            body=response.text,
            duration_ms=duration_ms,
        )

    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=502,
            detail=ErrorResponse(
                error="timeout",
                detail=str(exc),
            ).model_dump(),
        ) from exc

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=ErrorResponse(
                error="connection_error",
                detail=str(exc),
            ).model_dump(),
        ) from exc

    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=502,
            detail=ErrorResponse(
                error="unexpected_error",
                detail=str(exc),
            ).model_dump(),
        ) from exc
