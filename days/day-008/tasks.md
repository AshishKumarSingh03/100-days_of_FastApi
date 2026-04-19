# Day 008 - Tasks

## Task 1: Create .env File Structure

Set up environment configuration:

1. Create `.env` file in project root
2. Add the following variables:
   ```
   APP_NAME=My FastAPI App
   DEBUG=True
   DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
   SECRET_KEY=your-secret-key-here
   ENVIRONMENT=development
   ```
3. Create `.env.example` (template without real values)
4. Add `.env` to `.gitignore`

---

## Task 2: Pydantic Settings Class

Create type-safe configuration:

1. Install `pydantic-settings`: `pip install pydantic-settings`
2. Create `config.py` with Settings class
3. Load settings from `.env` file
4. Add validation for required fields
5. Test that invalid types are rejected

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str
    debug: bool = False
    database_url: str
    secret_key: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Task 3: Multiple Environment Configs

Create configs for different environments:

1. Create `.env.development`, `.env.staging`, `.env.production`
2. Each should have different values for:
   - `DATABASE_URL`
   - `DEBUG`
   - `ENVIRONMENT`
3. Load correct file based on `ENVIRONMENT` variable
4. Test switching between environments

---

## Task 4: Settings in FastAPI

Integrate settings into your app:

1. Import `settings` in `main.py`
2. Use `settings.app_name` in app title
3. Conditionally enable debug based on `settings.debug`
4. Inject settings via dependency injection

```python
@app.get("/")
async def root(settings: Settings = Depends(get_settings)):
    return {"app": settings.app_name}
```

---

## Task 5: Configuration Validation

Add robust validation:

1. Validate `DATABASE_URL` format
2. Ensure `SECRET_KEY` minimum length
3. Validate `ENVIRONMENT` is one of: development, staging, production
4. Provide helpful error messages

```python
from pydantic import Field, field_validator

class Settings(BaseSettings):
    @field_validator('secret_key')
    def validate_secret(cls, v):
        if len(v) < 32:
            raise ValueError("Secret key must be at least 32 chars")
        return v
```

---

## 🧪 Assignment

Build a **Configuration Management System**:

**Requirements:**
- Settings class with validation
- Three environment configs (dev, staging, prod)
- Dependency injection for settings
- Global settings object accessible throughout app
- Helpful error messages for missing/invalid config

**Test:**
- App should fail to start with invalid config
- Different environments should use different DB URLs
- Debug mode should only work in development

---

## 🚀 Advanced Challenge

1. **Dynamic Environment Loading**: Auto-detect environment from hostname
2. **Config Hot-Reload**: Reload config without restart (development only)
3. **Secret Rotation**: Support multiple active secret keys
4. **Cloud Integration**: Load from AWS Parameter Store or Azure Key Vault

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] `.env` files properly ignored in git
- [ ] Settings validation working
- [ ] Environment switching works correctly

**Next Day:** Database Setup with SQLAlchemy & Alembic
