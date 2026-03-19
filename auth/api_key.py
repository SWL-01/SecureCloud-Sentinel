"""
API Key authentication for FastAPI.
Supports X-API-Key header or Authorization: Bearer <key>.
"""

import os
from fastapi import Header, HTTPException, Security
from fastapi.security import APIKeyHeader, APIKeyQuery

# Header names
API_KEY_HEADER = "X-API-Key"
AUTH_HEADER = "Authorization"

api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)
api_key_query = APIKeyQuery(name="api_key", auto_error=False)


def _get_api_key_from_header(authorization: str | None) -> str | None:
    """Extract Bearer token from Authorization header."""
    if not authorization:
        return None
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    return parts[1]


async def _extract_api_key(
    x_api_key: str | None = Security(api_key_header),
    authorization: str | None = Header(default=None),
    api_key_query_val: str | None = Security(api_key_query),
) -> str | None:
    """Extract API key from X-API-Key, Authorization: Bearer, or query param."""
    return (
        x_api_key
        or _get_api_key_from_header(authorization)
        or api_key_query_val
    )


async def verify_api_key(
    x_api_key: str | None = Security(api_key_header),
    authorization: str | None = Header(default=None),
    api_key_query_val: str | None = Security(api_key_query),
) -> str:
    """
    Verify API key. Use for Guardrail and HITL service endpoints.
    Env: API_KEY. Set AUTH_DISABLED=1 to skip auth (dev only).
    """
    if os.getenv("AUTH_DISABLED", "").lower() in ("1", "true", "yes"):
        return "dev"
    key = await _extract_api_key(x_api_key, authorization, api_key_query_val)
    expected = os.getenv("API_KEY")
    if not expected:
        raise HTTPException(
            status_code=500,
            detail="API_KEY not configured. Set API_KEY or AUTH_DISABLED=1 for dev.",
        )
    if not key or key != expected:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return key


async def verify_admin_api_key(
    x_api_key: str | None = Security(api_key_header),
    authorization: str | None = Header(default=None),
    api_key_query_val: str | None = Security(api_key_query),
) -> str:
    """
    Verify Admin API key. Use for HITL approve/reject/pending endpoints.
    Env: HITL_ADMIN_API_KEY. Set AUTH_DISABLED=1 to skip auth (dev only).
    """
    if os.getenv("AUTH_DISABLED", "").lower() in ("1", "true", "yes"):
        return "dev"
    key = await _extract_api_key(x_api_key, authorization, api_key_query_val)
    expected = os.getenv("HITL_ADMIN_API_KEY")
    if not expected:
        raise HTTPException(
            status_code=500,
            detail="HITL_ADMIN_API_KEY not configured. Set it or AUTH_DISABLED=1 for dev.",
        )
    if not key or key != expected:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing admin API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return key
