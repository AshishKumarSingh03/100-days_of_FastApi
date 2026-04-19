"""
Example 1: Basic Environment Configuration
Demonstrates how to load and use environment variables.
"""

from fastapi import FastAPI
from pydantic import BaseSettings
import os

# Basic settings class
class Settings(BaseSettings):
    app_name: str = "My FastAPI App"
    debug: bool = False
    database_url: str
    secret_key: str
    
    class Config:
        env_file = ".env"

# Create settings instance
settings = Settings()

# FastAPI app
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

@app.get("/")
async def root():
    return {
        "app": settings.app_name,
        "debug": settings.debug,
        "database": settings.database_url[:20] + "..."  # Hide full URL
    }

@app.get("/config")
async def get_config():
    if not settings.debug:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Config not available in production")
    
    return {
        "app_name": settings.app_name,
        "debug": settings.debug,
        "database_url": settings.database_url,
        "secret_key_length": len(settings.secret_key)
    }

# To run: uvicorn basic_env_config:app --reload
