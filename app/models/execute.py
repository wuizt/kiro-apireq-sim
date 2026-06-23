"""Pydantic v2 models for the execute endpoint."""

from enum import Enum
from typing import Union

from pydantic import AnyHttpUrl, BaseModel, Field


class HttpMethod(str, Enum):
    """Supported HTTP methods for outbound requests."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    OPTIONS = "OPTIONS"
    HEAD = "HEAD"


class ExecuteRequest(BaseModel):
    """Input model for configuring and dispatching an outbound HTTP request."""

    method: HttpMethod = Field(
        ...,
        description="HTTP method to use for the outbound request.",
    )
    url: AnyHttpUrl = Field(
        ...,
        description="Fully qualified target URL (must be a valid HTTP or HTTPS URL).",
    )
    headers: dict[str, str] = Field(
        default={},
        description="Optional key-value headers to forward to the target request.",
    )
    body: Union[str, dict, None] = Field(
        default=None,
        description=(
            "Optional request body. Supply a JSON object (dict) or plain text (str). "
            "Ignored for GET, OPTIONS, and HEAD methods."
        ),
    )


class ExecuteResponse(BaseModel):
    """Output model capturing the full metadata of the target HTTP response."""

    status_code: int = Field(
        ...,
        description="HTTP status code returned by the target server.",
    )
    headers: dict[str, str] = Field(
        ...,
        description="Response headers returned by the target server.",
    )
    body: str = Field(
        ...,
        description="Decoded response body text from the target server.",
    )
    duration_ms: float = Field(
        ...,
        description="Total round-trip execution time in milliseconds.",
    )


class ErrorResponse(BaseModel):
    """Structured error model returned when the outbound request fails."""

    error: str = Field(
        ...,
        description="Human-readable error category (e.g. 'timeout', 'connection_error').",
    )
    detail: str = Field(
        ...,
        description="Sanitized exception message providing additional context.",
    )
