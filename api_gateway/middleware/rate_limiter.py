"""
Rate Limiter Middleware
Simple in-memory rate limiting for API endpoints
"""

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from datetime import datetime, timedelta
from collections import defaultdict
import time


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware to prevent API abuse

    Implements token bucket algorithm with configurable limits
    """

    def __init__(self, app, requests_per_minute: int = 60, requests_per_hour: int = 1000):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour

        # Storage: {ip_address: {minute: count, hour: count, reset_time}}
        self.rate_limits = defaultdict(lambda: {
            'minute_count': 0,
            'hour_count': 0,
            'minute_reset': datetime.now() + timedelta(minutes=1),
            'hour_reset': datetime.now() + timedelta(hours=1)
        })

    async def dispatch(self, request: Request, call_next):
        """Process request with rate limiting"""

        # Skip rate limiting for health check and docs
        if request.url.path in ["/health", "/", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)

        # Get client IP
        client_ip = request.client.host

        # Get or create rate limit entry
        limits = self.rate_limits[client_ip]
        now = datetime.now()

        # Reset counters if time window expired
        if now >= limits['minute_reset']:
            limits['minute_count'] = 0
            limits['minute_reset'] = now + timedelta(minutes=1)

        if now >= limits['hour_reset']:
            limits['hour_count'] = 0
            limits['hour_reset'] = now + timedelta(hours=1)

        # Check limits
        if limits['minute_count'] >= self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Limit: {self.requests_per_minute}/minute",
                    "retry_after": int((limits['minute_reset'] - now).total_seconds())
                }
            )

        if limits['hour_count'] >= self.requests_per_hour:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Limit: {self.requests_per_hour}/hour",
                    "retry_after": int((limits['hour_reset'] - now).total_seconds())
                }
            )

        # Increment counters
        limits['minute_count'] += 1
        limits['hour_count'] += 1

        # Add rate limit headers to response
        response = await call_next(request)
        response.headers["X-RateLimit-Limit-Minute"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining-Minute"] = str(
            self.requests_per_minute - limits['minute_count']
        )
        response.headers["X-RateLimit-Limit-Hour"] = str(self.requests_per_hour)
        response.headers["X-RateLimit-Remaining-Hour"] = str(
            self.requests_per_hour - limits['hour_count']
        )

        return response

    def cleanup_old_entries(self):
        """Clean up expired entries (call periodically)"""
        now = datetime.now()
        expired = [
            ip for ip, limits in self.rate_limits.items()
            if now >= limits['hour_reset'] + timedelta(hours=24)
        ]
        for ip in expired:
            del self.rate_limits[ip]



