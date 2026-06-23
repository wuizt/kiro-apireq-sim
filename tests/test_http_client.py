"""Tests for app/services/http_client.py — execute_request()."""

import pytest
import httpx
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import HTTPException

from app.models.execute import ExecuteRequest, ExecuteResponse, HttpMethod
from app.services.http_client import execute_request


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_request(**kwargs) -> ExecuteRequest:
    defaults = {
        "method": HttpMethod.GET,
        "url": "https://httpbin.org/get",
        "headers": {},
        "body": None,
    }
    defaults.update(kwargs)
    return ExecuteRequest(**defaults)


def _mock_response(status_code: int = 200, text: str = '{"ok": true}', headers: dict | None = None):
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    resp.headers = headers or {"content-type": "application/json"}
    return resp


# ---------------------------------------------------------------------------
# Happy-path tests (mocked httpx)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_successful_get_returns_execute_response():
    """A 200 GET response should produce a well-formed ExecuteResponse."""
    mock_resp = _mock_response()

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request()
        result = await execute_request(request)

    assert isinstance(result, ExecuteResponse)
    assert result.status_code == 200
    assert result.body == '{"ok": true}'
    assert isinstance(result.headers, dict)
    assert result.duration_ms >= 0


@pytest.mark.asyncio
async def test_post_with_dict_body_uses_json_kwarg():
    """A POST with a dict body must be forwarded with json= to httpx."""
    mock_resp = _mock_response()

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request(method=HttpMethod.POST, body={"key": "value"})
        await execute_request(request)

    call_kwargs = mock_client.request.call_args.kwargs
    assert "json" in call_kwargs
    assert call_kwargs["json"] == {"key": "value"}
    assert "content" not in call_kwargs


@pytest.mark.asyncio
async def test_post_with_str_body_uses_content_kwarg():
    """A POST with a str body must be forwarded with content= to httpx."""
    mock_resp = _mock_response()

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request(method=HttpMethod.POST, body="raw text")
        await execute_request(request)

    call_kwargs = mock_client.request.call_args.kwargs
    assert "content" in call_kwargs
    assert call_kwargs["content"] == "raw text"
    assert "json" not in call_kwargs


@pytest.mark.asyncio
async def test_get_with_body_omits_body():
    """GET must never forward a body even if one is supplied."""
    mock_resp = _mock_response()

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request(method=HttpMethod.GET, body={"should": "be ignored"})
        await execute_request(request)

    call_kwargs = mock_client.request.call_args.kwargs
    assert "json" not in call_kwargs
    assert "content" not in call_kwargs


@pytest.mark.asyncio
async def test_head_with_body_omits_body():
    """HEAD must never forward a body."""
    mock_resp = _mock_response(text="")

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request(method=HttpMethod.HEAD, body="ignored")
        await execute_request(request)

    call_kwargs = mock_client.request.call_args.kwargs
    assert "json" not in call_kwargs
    assert "content" not in call_kwargs


@pytest.mark.asyncio
async def test_options_with_body_omits_body():
    """OPTIONS must never forward a body."""
    mock_resp = _mock_response(text="")

    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(return_value=mock_resp)
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request(method=HttpMethod.OPTIONS, body="ignored")
        await execute_request(request)

    call_kwargs = mock_client.request.call_args.kwargs
    assert "json" not in call_kwargs
    assert "content" not in call_kwargs


# ---------------------------------------------------------------------------
# Error-handling tests (mocked httpx)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_timeout_raises_502_with_timeout_error():
    """httpx.TimeoutException must produce a 502 with error='timeout'."""
    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(side_effect=httpx.TimeoutException("timed out"))
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request()
        with pytest.raises(HTTPException) as exc_info:
            await execute_request(request)

    exc = exc_info.value
    assert exc.status_code == 502
    assert exc.detail["error"] == "timeout"
    assert "detail" in exc.detail


@pytest.mark.asyncio
async def test_connection_error_raises_502_with_connection_error():
    """httpx.ConnectError (a RequestError) must produce a 502 with error='connection_error'."""
    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(
            side_effect=httpx.ConnectError("connection refused")
        )
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request()
        with pytest.raises(HTTPException) as exc_info:
            await execute_request(request)

    exc = exc_info.value
    assert exc.status_code == 502
    assert exc.detail["error"] == "connection_error"


@pytest.mark.asyncio
async def test_unexpected_exception_raises_502_with_unexpected_error():
    """Any non-httpx exception must produce a 502 with error='unexpected_error'."""
    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(side_effect=RuntimeError("something exploded"))
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request()
        with pytest.raises(HTTPException) as exc_info:
            await execute_request(request)

    exc = exc_info.value
    assert exc.status_code == 502
    assert exc.detail["error"] == "unexpected_error"


@pytest.mark.asyncio
async def test_error_detail_contains_exception_message():
    """The detail field in the error payload must carry the exception message."""
    with patch("app.services.http_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.request = AsyncMock(
            side_effect=httpx.TimeoutException("request timeout after 30s")
        )
        mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)

        request = _make_request()
        with pytest.raises(HTTPException) as exc_info:
            await execute_request(request)

    assert "30s" in exc_info.value.detail["detail"]


# ---------------------------------------------------------------------------
# Real network test (integration — skipped in offline environments)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
@pytest.mark.integration
async def test_real_get_request_to_public_url():
    """Execute a real GET against httpbin and verify the ExecuteResponse shape."""
    request = _make_request(url="https://httpbin.org/get")
    result = await execute_request(request)

    assert isinstance(result, ExecuteResponse)
    assert result.status_code == 200
    assert result.duration_ms > 0
    assert isinstance(result.headers, dict)
    assert len(result.body) > 0
