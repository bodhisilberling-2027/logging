"""
FastAPI application with automatic logging enabled.
"""
import asyncio

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from logging import setup_logger
from middleware import LoggingMiddleware
from instrumentation import instrument_app


# Set up logger (INFO level = 20)
setup_logger("app", level=20)

# Create FastAPI app
app = FastAPI(title="Auto-Logged API")

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Example routes (these will be automatically instrumented)
@app.get("/users")
async def get_users(request: Request):
    """Get all users."""
    # Simulate some work
    await asyncio.sleep(0.01)
    return {"users": ["alice", "bob"]}


@app.post("/users")
async def create_user(request: Request, name: str):
    """Create a new user."""
    # Simulate some work
    await asyncio.sleep(0.005)
    if name == "error":
        raise ValueError("Invalid user name")
    return {"user": name, "created": True}


@app.get("/health")
def health_check():
    """Health check endpoint (sync handler)."""
    return {"status": "ok"}


# Instrument all routes after they're registered
instrument_app(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
