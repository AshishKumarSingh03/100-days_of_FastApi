# Day 008 - Environment Variables & Configuration Management

🎯 **Objective**
Learn to manage environment variables, configuration files, and settings for different deployment environments (development, staging, production).

📚 **Concepts Covered**
- Environment variables with `python-dotenv`
- `.env` file structure and best practices
- Pydantic Settings for configuration validation
- Different configs for dev/staging/production
- Secrets management basics
- Configuration inheritance patterns

🧠 **Theory**

## Why Environment Variables?

**Hardcoded Configuration (Bad):**
```python
DATABASE_URL = "postgresql://user:password@localhost:5432/mydb"
SECRET_KEY = "my-secret-key-123"
DEBUG = True
```

Problems:
- Credentials in source code
- Different values for each environment
- Security risks
- Hard to deploy

**Environment Variables (Good):**
```python
import os
DATABASE_URL = os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
```

Benefits:
- Separate code from configuration
- Different configs per environment
- No secrets in codebase
- Easy deployment

## Pydantic Settings Class

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "My API"
    debug: bool = False
    database_url: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

Auto-validates types, provides defaults, loads from `.env`.

## Environment-Specific Configs

```
.env.development    # Local development
.env.staging        # Staging server
.env.production     # Production server
```

Load based on `ENVIRONMENT` variable:
```python
env_file = f".env.{os.getenv('ENVIRONMENT', 'development')}"
```

🔍 **Real-World Context**

Configuration management is critical for:
- **Multi-tenant Apps**: Different DB per customer
- **Microservices**: Service discovery URLs
- **Payment Processing**: Different API keys per environment
- **Feature Flags**: Enable/disable features per environment

Security best practices:
- Never commit `.env` files
- Use `.env.example` as template
- Rotate secrets regularly
- Use secret management services in production (AWS Secrets Manager, HashiCorp Vault)
