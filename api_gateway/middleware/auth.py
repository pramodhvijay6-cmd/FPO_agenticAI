"""
Intelligent API Gateway - Security & Identity Layer
Protects ML Agent endpoints and tracks service-to-agent communication.
"""
import os
import logging
from fastapi import Request, HTTPException, Security
from fastapi.security import APIKeyHeader
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = logging.getLogger("APIGateway")

# API Key header definition
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Identity Registry (In production, move to a secure vault or DB)
VALID_API_KEYS = {
    "dev-key-12345": {"name": "Local-Dev", "role": "admin"},
    "backend-key-67890": {"name": "Spring-Boot-Backend", "role": "service"},
}

# Sync with environment variables for production deployments
env_api_key = os.getenv("ML_SERVICE_API_KEY")
if env_api_key:
    VALID_API_KEYS[env_api_key] = {"name": "Prod-Environment-Key", "role": "admin"}

class AuthMiddleware(BaseHTTPMiddleware):
    """
    Gateway Middleware that validates the X-API-Key header.
    Ensures that only authorized services can trigger Agent reasoning.
    """
    PUBLIC_PATHS = ["/", "/health", "/docs", "/redoc", "/openapi.json"]

    async def dispatch(self, request: Request, call_next):
        # 1. Bypass auth for health checks and documentation
        if request.url.path in self.PUBLIC_PATHS:
            return await call_next(request)

        # 2. Extract and validate API Key
        api_key = request.headers.get("X-API-Key")

        if not api_key:
            logger.warning(f"Unauthorized access attempt to {request.url.path} from {request.client.host}")
            return JSONResponse(
                status_code=401,
                content={"error": "Identity Required", "message": "X-API-Key header is missing."}
            )

        if api_key not in VALID_API_KEYS:
            logger.error(f"Invalid API Key used for path {request.url.path}")
            return JSONResponse(
                status_code=403,
                content={"error": "Access Denied", "message": "The provided API key is unauthorized."}
            )

        # 3. Inject identity context into the request state
        # This allows agents to know who is requesting the data
        request.state.client_info = VALID_API_KEYS[api_key]

        logger.info(f"Service '{VALID_API_KEYS[api_key]['name']}' accessing {request.url.path}")
        return await call_next(request)

def get_api_key(api_key: str = Security(api_key_header)) -> dict:
    """FastAPI Dependency for route-level protection."""
    if not api_key or api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid or missing API Key")
    return VALID_API_KEYS[api_key]

def require_role(required_role: str):
    """Dependency to enforce Role-Based Access Control (RBAC) across agents."""
    def role_checker(client_info: dict = Security(get_api_key)) -> dict:
        if client_info.get("role") != required_role:
            raise HTTPException(
                status_code=403,
                detail=f"Access restricted to {required_role} role."
            )
        return client_info
    return role_checker