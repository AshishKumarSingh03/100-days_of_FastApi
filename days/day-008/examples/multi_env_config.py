"""
Example 2: Multiple Environment Configuration
Demonstrates how to handle different configurations for dev/staging/production.
"""

from fastapi import FastAPI, Depends
from pydantic import BaseSettings, Field
from enum import Enum
import os

class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

class Settings(BaseSettings):
    app_name: str = "FastAPI App"
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False
    database_url: str
    secret_key: str
    
    class Config:
        env_file = ".env"  # Will be overridden dynamically
    
    def __init__(self, **kwargs):
        # Determine which env file to load
        env = os.getenv("ENVIRONMENT", "development")
        env_file = f".env.{env}"
        
        # Set env file if it exists
        if os.path.exists(env_file):
            self.Config.env_file = env_file
        elif os.path.exists(".env"):
            self.Config.env_file = ".env"
        
        super().__init__(**kwargs)

# Dependency for settings
def get_settings() -> Settings:
    return Settings()

app = FastAPI()

@app.get("/")
async def root(settings: Settings = Depends(get_settings)):
    return {
        "app": settings.app_name,
        "environment": settings.environment,
        "debug": settings.debug,
        "database_type": "sqlite" if "sqlite" in settings.database_url else "postgresql"
    }

@app.get("/environment")
async def get_environment(settings: Settings = Depends(get_settings)):
    """Get current environment info"""
    return {
        "environment": settings.environment,
        "is_development": settings.environment == Environment.DEVELOPMENT,
        "is_staging": settings.environment == Environment.STAGING,
        "is_production": settings.environment == Environment.PRODUCTION,
        "debug_enabled": settings.debug
    }

# To run with different environments:
# ENVIRONMENT=development uvicorn multi_env_config:app --reload
# ENVIRONMENT=staging uvicorn multi_env_config:app --reload
# ENVIRONMENT=production uvicorn multi_env_config:app --reload
