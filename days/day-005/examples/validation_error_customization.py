"""
Example 4: Validation Error Customization
Demonstrates how to customize 422 validation error responses.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError
from typing import List, Dict, Any
from datetime import datetime

app = FastAPI()

class UserCreate(BaseModel):
    name: str
    email: str
    age: int
    password: str

# Custom validation error handler
@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Custom handler for validation errors (422)"""
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "error": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation failed",
            "fields": errors
        }
    )

# Sample endpoints that trigger validation errors
@app.post("/users/", status_code=201)
async def create_user(user: UserCreate):
    """Create user - will trigger validation errors for invalid data"""
    # Additional custom validation
    if user.age < 18:
        raise HTTPException(
            status_code=400,
            detail="User must be at least 18 years old"
        )
    
    if len(user.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 8 characters"
        )
    
    return {"message": "User created successfully", "user": user}

@app.post("/users/bulk/", status_code=201)
async def create_users_bulk(users: List[UserCreate]):
    """Create multiple users - demonstrates list validation errors"""
    valid_users = []
    for user in users:
        if user.age >= 18:
            valid_users.append(user)
    
    return {"message": f"Created {len(valid_users)} users", "users": valid_users}

class Product(BaseModel):
    name: str
    price: float
    tags: List[str] = []

@app.post("/products/", status_code=201)
async def create_product(product: Product):
    """Create product - demonstrates various validation scenarios"""
    return {"message": "Product created", "product": product}

# To run: uvicorn validation_error_customization:app --reload
