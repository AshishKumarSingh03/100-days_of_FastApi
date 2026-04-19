"""
Day 008 Solution: Environment Variables & Configuration Management
Demonstrates comprehensive configuration management with Pydantic Settings.
"""

from fastapi import FastAPI, Depends
from pydantic import BaseSettings, Field, field_validator
from typing import Optional
import os
from enum import Enum

# Environment enum for validation
class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

# Settings class with validation
class Settings(BaseSettings):
    # Application settings
    app_name: str = Field(default="FastAPI App", description="Application name")
    debug: bool = Field(default=False, description="Debug mode")
    environment: Environment = Field(default=Environment.DEVELOPMENT, description="Environment")
    
    # Database settings
    database_url: str = Field(..., description="Database connection URL")
    database_pool_size: int = Field(default=5, description="Database connection pool size")
    
    # Security settings
    secret_key: str = Field(..., min_length=32, description="Secret key for JWT")
    algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=30, description="Access token expiration")
    
    # API settings
    api_v1_prefix: str = Field(default="/api/v1", description="API v1 prefix")
    cors_origins: list[str] = Field(default=["http://localhost:3000"], description="CORS origins")
    
    # Feature flags
    enable_users: bool = Field(default=True, description="Enable user endpoints")
    enable_admin: bool = Field(default=False, description="Enable admin endpoints")
    enable_metrics: bool = Field(default=True, description="Enable metrics")
    
    # External services
    redis_url: Optional[str] = Field(default=None, description="Redis URL")
    email_service_url: Optional[str] = Field(default=None, description="Email service URL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @field_validator('database_url')
    def validate_database_url(cls, v):
        """Validate database URL format"""
        if not v.startswith(('postgresql://', 'sqlite:///')):
            raise ValueError('Database URL must start with postgresql:// or sqlite:///')
        return v
    
    @field_validator('secret_key')
    def validate_secret_key(cls, v):
        """Validate secret key complexity"""
        if len(v) < 32:
            raise ValueError('Secret key must be at least 32 characters long')
        if v.isnumeric() or v.isalpha():
            raise ValueError('Secret key must contain both letters and numbers')
        return v
    
    @field_validator('environment', mode='before')
    def validate_environment(cls, v):
        """Validate environment and load appropriate env file"""
        if isinstance(v, str):
            v = v.lower()
            if v not in [env.value for env in Environment]:
                raise ValueError(f'Environment must be one of: {[env.value for env in Environment]}')
            
            # Load environment-specific file
            env_file = f".env.{v}"
            if os.path.exists(env_file):
                return v
        return v
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == Environment.DEVELOPMENT
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == Environment.PRODUCTION
    
    @property
    def database_config(self) -> dict:
        """Get database configuration"""
        return {
            "url": self.database_url,
            "pool_size": self.database_pool_size,
            "echo": self.debug
        }

# Create global settings instance
settings = Settings()

# Dependency injection for settings
def get_settings() -> Settings:
    """Get application settings"""
    return settings

# FastAPI app with configuration-based setup
app = FastAPI(
    title=settings.app_name,
    description=f"FastAPI application running in {settings.environment} mode",
    version="1.0.0",
    debug=settings.debug,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# Configuration endpoints
@app.get("/")
async def root(config: Settings = Depends(get_settings)):
    """Root endpoint showing configuration info"""
    return {
        "app": config.app_name,
        "environment": config.environment,
        "debug": config.debug,
        "message": f"Welcome to {config.app_name}!"
    }

@app.get("/config")
async def get_config(config: Settings = Depends(get_settings)):
    """Get current configuration (development only)"""
    if not config.debug:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not available in production")
    
    return {
        "app_name": config.app_name,
        "environment": config.environment,
        "debug": config.debug,
        "database_config": config.database_config,
        "features": {
            "users": config.enable_users,
            "admin": config.enable_admin,
            "metrics": config.enable_metrics
        },
        "cors_origins": config.cors_origins
    }

@app.get("/health")
async def health_check(config: Settings = Depends(get_settings)):
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": config.environment,
        "app": config.app_name,
        "debug": config.debug
    }

# Feature-gated endpoints
@app.get("/users", tags=["users"])
async def list_users(config: Settings = Depends(get_settings)):
    """List users (if feature enabled)"""
    if not config.enable_users:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="User feature disabled")
    
    return {"users": ["user1", "user2", "user3"]}

@app.get("/admin/dashboard", tags=["admin"])
async def admin_dashboard(config: Settings = Depends(get_settings)):
    """Admin dashboard (if feature enabled)"""
    if not config.enable_admin:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Admin features disabled")
    
    return {
        "message": "Admin dashboard",
        "environment": config.environment,
        "database_url": config.database_url[:20] + "..." if config.database_url else None
    }

@app.get("/metrics", tags=["monitoring"])
async def get_metrics(config: Settings = Depends(get_settings)):
    """Get metrics (if feature enabled)"""
    if not config.enable_metrics:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="Metrics disabled")
    
    return {
        "requests": 1000,
        "errors": 5,
        "uptime": "2 days",
        "environment": config.environment
    }

# Environment-specific middleware
if settings.debug:
    @app.middleware("http")
    async def add_debug_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Debug"] = "true"
        response.headers["X-Environment"] = settings.environment
        return response

# Startup event
@app.on_event("startup")
async def startup_event():
    """Application startup"""
    print(f"Starting {settings.app_name} in {settings.environment} mode")
    print(f"Debug mode: {settings.debug}")
    print(f"Database: {settings.database_url[:20]}...")
    print(f"Features: Users={settings.enable_users}, Admin={settings.enable_admin}, Metrics={settings.enable_metrics}")

if __name__ == "__main__":
    import uvicorn
    
    # Development vs production server configuration
    if settings.debug:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="debug"
        )
    else:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            workers=4,
            log_level="info"
        )
