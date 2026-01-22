"""
Centralized logging configuration for FastAPI application.
Provides structured logging with timestamps and request context.
"""
import importlib.util
import os
import sys
from typing import Optional

# Import standard library logging module explicitly to avoid shadowing.
# When this file is named logging.py, we need to load the stdlib module directly.
_stdlib_path = os.path.dirname(os.__file__)
_logging_path = os.path.join(_stdlib_path, 'logging', '__init__.py')

if os.path.exists(_logging_path):
    spec = importlib.util.spec_from_file_location('_stdlib_logging', _logging_path)
    logging = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logging)
    # Store in sys.modules so other modules can access it
    sys.modules['_stdlib_logging'] = logging
else:
    # Fallback: temporarily manipulate sys.path
    _current_dir = os.path.dirname(os.path.abspath(__file__))
    _had_current_dir = _current_dir in sys.path
    if _had_current_dir:
        sys.path.remove(_current_dir)
    try:
        import importlib
        logging = importlib.import_module('logging')
        # Store reference
        sys.modules['_stdlib_logging'] = logging
    finally:
        if _had_current_dir:
            sys.path.insert(0, _current_dir)

# Make this module act as a proxy to stdlib logging for external imports
# This allows other modules to use logging.getLogger() etc.
def __getattr__(name):
    """Proxy attributes to standard library logging module."""
    return getattr(logging, name)


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured, readable logs."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with structured fields."""
        # Base timestamp and level
        parts = [
            self.formatTime(record, self.datefmt),
            record.levelname,
        ]
        
        # Add request_id if present
        if hasattr(record, 'request_id') and record.request_id:
            parts.append(f"request_id={record.request_id}")
        
        # Add HTTP method if present
        if hasattr(record, 'method') and record.method:
            parts.append(record.method)
        
        # Add path if present
        if hasattr(record, 'path') and record.path:
            parts.append(record.path)
        
        # Add status code if present
        if hasattr(record, 'status_code') and record.status_code:
            parts.append(f"-> {record.status_code}")
        
        # Add latency if present
        if hasattr(record, 'latency_ms') and record.latency_ms is not None:
            parts.append(f"{record.latency_ms:.1f}ms")
        
        # Add action (resolved/failed) if present (before function name)
        if hasattr(record, 'action') and record.action:
            parts.append(record.action)
        
        # Add function name if present
        if hasattr(record, 'function_name') and record.function_name:
            parts.append(record.function_name)
        
        # Add the message (skip if empty or if we have action+function which covers it)
        msg = record.getMessage()
        has_function_logging = (hasattr(record, 'action') and record.action and 
                               hasattr(record, 'function_name') and record.function_name)
        if msg and not has_function_logging:
            parts.append(msg)
        
        # Add exception info if present
        if record.exc_info:
            parts.append(self.formatException(record.exc_info))
        
        return " ".join(parts)


def setup_logger(name: str = "app", level: int = logging.INFO) -> logging.Logger:
    """
    Set up and configure the application logger.
    
    Args:
        name: Logger name
        level: Logging level (default: INFO)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger already configured
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    
    # Set formatter
    formatter = StructuredFormatter(
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    logger.propagate = False
    
    return logger


def get_logger(name: str = "app") -> logging.Logger:
    """
    Get the application logger.
    
    Args:
        name: Logger name
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
