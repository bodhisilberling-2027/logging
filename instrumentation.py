"""
Automatic endpoint instrumentation for FastAPI.
Wraps all route handlers to log function execution and exceptions.
"""
import functools
import inspect
import time
from typing import Any, Callable, Coroutine

from fastapi import Request
from fastapi.routing import APIRoute

from logging import get_logger


logger = get_logger("app")


def _get_function_name(func: Callable) -> str:
    """Extract readable function name from handler."""
    if hasattr(func, '__name__'):
        return func.__name__
    if hasattr(func, '__qualname__'):
        return func.__qualname__
    return str(func)


def _is_async_function(func: Callable) -> bool:
    """Check if function is async."""
    return inspect.iscoroutinefunction(func) or inspect.isasyncgenfunction(func)


def _wrap_sync_handler(handler: Callable) -> Callable:
    """Wrap synchronous handler with logging."""
    func_name = _get_function_name(handler)
    
    @functools.wraps(handler)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        """Wrapped sync handler with logging."""
        start_time = time.perf_counter()
        
        # Try to extract request_id from request if available
        request_id = None
        for arg in args:
            if isinstance(arg, Request) and hasattr(arg.state, 'request_id'):
                request_id = arg.state.request_id
                break
        
        try:
            result = handler(*args, **kwargs)
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            logger.info(
                "",
                extra={
                    'request_id': request_id,
                    'function_name': func_name,
                    'action': 'resolved',
                    'latency_ms': latency_ms,
                }
            )
            
            return result
            
        except Exception as exc:
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            logger.error(
                "",
                exc_info=True,
                extra={
                    'request_id': request_id,
                    'function_name': func_name,
                    'action': 'failed',
                    'latency_ms': latency_ms,
                }
            )
            
            raise
    
    return sync_wrapper


def _wrap_async_handler(handler: Callable) -> Callable:
    """Wrap asynchronous handler with logging."""
    func_name = _get_function_name(handler)
    
    @functools.wraps(handler)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        """Wrapped async handler with logging."""
        start_time = time.perf_counter()
        
        # Try to extract request_id from request if available
        request_id = None
        for arg in args:
            if isinstance(arg, Request) and hasattr(arg.state, 'request_id'):
                request_id = arg.state.request_id
                break
        
        try:
            result = await handler(*args, **kwargs)
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            logger.info(
                "",
                extra={
                    'request_id': request_id,
                    'function_name': func_name,
                    'action': 'resolved',
                    'latency_ms': latency_ms,
                }
            )
            
            return result
            
        except Exception as exc:
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            logger.error(
                "",
                exc_info=True,
                extra={
                    'request_id': request_id,
                    'function_name': func_name,
                    'action': 'failed',
                    'latency_ms': latency_ms,
                }
            )
            
            raise
    
    return async_wrapper


def instrument_route(route: APIRoute) -> None:
    """
    Instrument a single FastAPI route by wrapping its endpoint.
    
    Args:
        route: FastAPI APIRoute instance to instrument
    """
    if not isinstance(route, APIRoute):
        return
    
    original_endpoint = route.endpoint
    
    # Skip if already wrapped (check for our wrapper attributes)
    if hasattr(original_endpoint, '_instrumented'):
        return
    
    # Wrap based on whether handler is async or sync
    if _is_async_function(original_endpoint):
        wrapped = _wrap_async_handler(original_endpoint)
    else:
        wrapped = _wrap_sync_handler(original_endpoint)
    
    # Mark as instrumented
    wrapped._instrumented = True
    
    # Replace endpoint
    route.endpoint = wrapped


def instrument_app(app) -> None:
    """
    Automatically instrument all routes in a FastAPI application.
    
    This should be called after all routes are registered.
    Also hooks into the router to instrument routes added later.
    
    Args:
        app: FastAPI application instance
    """
    # Instrument existing routes
    for route in app.routes:
        instrument_route(route)
    
    # Hook into router methods to instrument routes added later
    original_add_api_route = app.router.add_api_route
    original_include_router = app.include_router
    
    def add_api_route_with_instrumentation(*args, **kwargs):
        """Wrapper to instrument routes as they're added via add_api_route."""
        result = original_add_api_route(*args, **kwargs)
        # Instrument the newly added route
        if app.routes:
            instrument_route(app.routes[-1])
        return result
    
    def include_router_with_instrumentation(*args, **kwargs):
        """Wrapper to instrument routes added via include_router."""
        result = original_include_router(*args, **kwargs)
        # Instrument all routes (new ones will be at the end)
        for route in app.routes:
            instrument_route(route)
        return result
    
    app.router.add_api_route = add_api_route_with_instrumentation
    app.include_router = include_router_with_instrumentation
