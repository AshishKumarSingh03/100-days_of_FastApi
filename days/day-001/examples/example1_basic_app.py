# Example 1: Basic FastAPI App with Root Endpoint
from fastapi import FastAPI

app = FastAPI(
    title="My First API",
    description="A simple FastAPI application",
    version="0.1.0"
)


@app.get("/")
async def root():
    """Root endpoint - returns welcome message"""
    return {"message": "Welcome to FastAPI!", "status": "running"}


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "service": "my-api"}


# Run with: uvicorn example1:app --reload
