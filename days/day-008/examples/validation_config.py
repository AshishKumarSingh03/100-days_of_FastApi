"""
Example 3: Configuration Validation
Demonstrates how to add robust validation to settings.
"""

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseSettings, Field, field_validator
from enum import Enum

class Environment(str, Enum):
    DEV = "development"
    STAGING = "staging"
    PROD = "production"

class Settings(BaseSettings):
    app_name: str = Field(default="My App", min_length=1, max_length=100)
    debug: bool = Field(default=False)
    environment: Environment = Field(default=Environment.DEV)
    database_url: str = Field(..., description="Database connection URL")
    secret_key: str = Field(..., min_length=32, description="Secret key")
    port: int = Field(default=8000, ge=1, le=65535)
    
    class Config:
        env_file = ".env"
    
    @field_validator('database_url')
    def validate_database_url(cls, v):
        if not v.startswith(('postgresql://', 'sqlite:///')):
            raise ValueError('Database URL must start with postgresql:// or sqlite:///')
        return v
    
    @field_validator('secret_key')
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError('Secret key must be at least 32 characters')
        if v.isnumeric() or v.isalpha():
            raise ValueError('Secret key must contain mixed characters')
        return v
    
    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PROD

def get_settings() -> Settings:
    return Settings()

app = FastAPI()

@app.get("/")
async def root(settings: Settings = Depends(get_settings)):
    return {
        "app": settings.app_name,
        "env": settings.environment,
        "valid": True
    }

@app.get("/validate")
async def validate_config(settings: Settings = Depends(get_settings)):
    """Endpoint to validate current configuration"""
    issues = []
    
    if settings.environment == Environment.PROD and settings.debug:
        issues.append("Debug mode should not be enabled in production")
    
    if settings.environment == Environment.PROD and "localhost" in settings.database_url:
        issues.append("Production should not use localhost database")
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "environment": settings.environment,
        "debug": settings.debug
    }

# To run: uvicorn validation_config:app --reload
