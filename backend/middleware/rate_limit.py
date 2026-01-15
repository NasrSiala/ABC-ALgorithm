"""
Rate Limiting Middleware
"""

import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import asyncio
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Token bucket rate limiter"""
    
    def __init__(self, rate: int, per: int):
        """
        Args:
            rate: Number of requests allowed
            per: Time window in seconds
        """
        self.rate = rate
        self.per = per
        self.allowance: Dict[str, float] = defaultdict(lambda: float(rate))
        self.last_check: Dict[str, float] = defaultdict(lambda: time.time())
        self.lock = asyncio.Lock()
    
    async def is_allowed(self, key: str) -> Tuple[bool, Dict[str, int]]:
        """
        Check if request is allowed
        
        Returns:
            Tuple of (is_allowed, headers_dict)
        """
        async with self.lock:
            current = time.time()
            time_passed = current - self.last_check[key]
            self.last_check[key] = current
            
            # Replenish tokens
            self.allowance[key] += time_passed * (self.rate / self.per)
            
            if self.allowance[key] > self.rate:
                self.allowance[key] = float(self.rate)
            
            headers = {
                "X-RateLimit-Limit": self.rate,
                "X-RateLimit-Remaining": int(self.allowance[key]),
                "X-RateLimit-Reset": int(current + self.per)
            }
            
            if self.allowance[key] < 1.0:
                retry_after = int((1.0 - self.allowance[key]) * (self.per / self.rate))
                headers["Retry-After"] = retry_after
                return False, headers
            
            self.allowance[key] -= 1.0
            return True, headers


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware for FastAPI"""
    
    def __init__(self, app, rate: int = 100, per: int = 60, exclude_paths: list = None):
        """
        Args:
            app: FastAPI application
            rate: Number of requests allowed
            per: Time window in seconds
            exclude_paths: List of paths to exclude from rate limiting
        """
        super().__init__(app)
        self.limiter = RateLimiter(rate, per)
        self.exclude_paths = exclude_paths or ["/health", "/docs", "/openapi.json"]
    
    def get_client_identifier(self, request: Request) -> str:
        """Get unique identifier for the client"""
        # Try to get real IP from proxy headers
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct client IP
        if request.client:
            return request.client.host
        
        return "unknown"
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for excluded paths
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)
        
        # Get client identifier
        client_id = self.get_client_identifier(request)
        
        # Check rate limit
        allowed, headers = await self.limiter.is_allowed(client_id)
        
        if not allowed:
            logger.warning(f"Rate limit exceeded for client: {client_id}")
            return HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again later.",
                headers=headers
            )
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers to response
        for key, value in headers.items():
            response.headers[key] = str(value)
        
        return response


def create_rate_limiter(rate: int = 100, per: int = 60) -> RateLimitMiddleware:
    """Factory function to create rate limiter middleware"""
    def _create_middleware(app):
        return RateLimitMiddleware(app, rate=rate, per=per)
    return _create_middleware
