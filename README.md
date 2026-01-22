# FastAPI Automatic Logging

Production-ready automatic logging for FastAPI applications. Logs all HTTP requests, responses, and endpoint executions without requiring manual decorators or changes to route handlers.

## Features

- **Automatic HTTP logging**: Logs all requests with method, path, status code, and latency
- **Endpoint instrumentation**: Automatically wraps all route handlers to log execution and exceptions
- **Request ID tracking**: Generates and propagates request IDs across the request lifecycle
- **Structured logs**: Clean, readable log format suitable for ingestion
- **Async + sync safe**: Works with both async and synchronous handlers
- **Minimal overhead**: Efficient implementation with low performance impact
- **Zero code changes**: No decorators or manual logging required in route handlers

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Setup

```python
from fastapi import FastAPI
from logging import setup_logger
from middleware import LoggingMiddleware
from instrumentation import instrument_app

# Set up logger
setup_logger("app", level=20)  # INFO level

# Create FastAPI app
app = FastAPI()

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Define your routes (no changes needed)
@app.get("/users")
async def get_users():
    return {"users": ["alice", "bob"]}

# Instrument all routes (call after all routes are registered)
instrument_app(app)
```

### Running the Application

```bash
python main.py
# or
uvicorn main:app --reload
```

## Log Format

### HTTP Request Logs
```
2024-01-15 10:30:45 INFO request_id=abc123 GET /users -> 200 18.4ms
```

### Endpoint Execution Logs
```
2024-01-15 10:30:45 INFO request_id=abc123 resolved get_users 12.1ms
```

### Error Logs
```
2024-01-15 10:30:45 ERROR request_id=abc123 failed create_user 5.3ms Traceback(...)
```

## Components

### `logging.py`
- Centralized logger configuration
- Custom structured formatter
- Timestamp formatting

### `middleware.py`
- HTTP request/response middleware
- Request ID generation and propagation
- Request timing and status code logging

### `instrumentation.py`
- Automatic endpoint wrapping
- Async and sync handler support
- Function execution logging

## Request ID

Each request automatically gets a unique `request_id`:
- Generated as a short UUID if not provided in `X-Request-ID` header
- Stored in `request.state.request_id` for use in handlers
- Included in response headers as `X-Request-ID`
- Propagated through all log entries for the request

## Example

See `main.py` for a complete working example with:
- Async endpoints
- Sync endpoints
- Error handling
- Request ID propagation

## Requirements

- Python 3.8+
- FastAPI 0.104.0+
- Uvicorn (for running the server)
