"""Route handler for the execute endpoint."""

from fastapi import APIRouter

from app.models.execute import ExecuteRequest, ExecuteResponse
from app.services.http_client import execute_request

execute_router = APIRouter()


@execute_router.post(
    "/execute",
    response_model=ExecuteResponse,
    summary="Execute an outbound HTTP request",
    description=(
        "Accepts a fully configured HTTP request descriptor and executes it against "
        "the specified target URL. Returns the full response metadata including status "
        "code, headers, body, and round-trip duration in milliseconds."
    ),
)
async def execute_endpoint(request: ExecuteRequest) -> ExecuteResponse:
    """Delegate to the HTTP client service and return the result."""
    return await execute_request(request)
