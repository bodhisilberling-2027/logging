"""
FastAPI middleware for automatic HTTP request/response logging.
Logs all requests with method, path, status code, and latency.
"""
import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from logging import get_logger


logger = get_logger("app")


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that logs all HTTP requests and responses.
    
    Generates a request_id for each request and logs:
    - Request method and path
    - Response status code
    - Request latency
    - Exceptions with stack traces
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log response."""
        # Generate or get request_id
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())[:8]
        
        # Store request_id in request state for use in handlers
        request.state.request_id = request_id
        
        # Start timing
        start_time = time.perf_counter()
        
        # Process request
        try:
            response = await call_next(request)
            status_code = response.status_code
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            # Log successful request
            logger.info(
                "",
                extra={
                    'request_id': request_id,
                    'method': request.method,
                    'path': request.url.path,
                    'status_code': status_code,
                    'latency_ms': latency_ms,
                }
            )
            
            # Add request_id to response headers
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as exc:
            # Calculate latency even on exception
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            # Log exception with stack trace
            logger.error(
                f"Request failed: {str(exc)}",
                exc_info=True,
                extra={
                    'request_id': request_id,
                    'method': request.method,
                    'path': request.url.path,
                    'status_code': 500,
                    'latency_ms': latency_ms,
                }
            )
            
            # Re-raise to let FastAPI handle it
            raise
