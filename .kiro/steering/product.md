# Product

**api-request-simulator-backend** is a backend service that simulates and proxies HTTP API requests. It allows callers to configure an outbound HTTP request (method, target URL, headers, body) and returns a structured response capturing the status code, response headers, payload, and latency timing.

## Core Purpose

- Execute arbitrary HTTP requests on behalf of the caller
- Capture and return full response metadata (status, headers, body, timing)
- Support custom header injection and optional JSON/plain-text payloads
- Serve as a backend-only tool — no UI, no auth, no persistence in this phase
