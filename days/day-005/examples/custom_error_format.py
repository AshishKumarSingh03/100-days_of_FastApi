"""
Example 3: Custom Error Response Format
Demonstrates how to override FastAPI's default error format.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any

app = FastAPI()

class ErrorResponse(BaseModel):
    error: Dict[str, Any]

class NotFoundError(ErrorResponse):
    error: Dict[str, Any] = {
        "code": "NOT_FOUND",
        "message": "Resource not found",
        "path": ""
    }

# Custom 404 handler
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Custom handler for 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "NOT_FOUND",
                "message": exc.detail,
                "path": str(request.url.path)
            }
        }
    )

# Custom 400 handler
@app.exception_handler(400)
async def bad_request_handler(request: Request, exc: HTTPException):
    """Custom handler for 400 errors"""
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "BAD_REQUEST",
                "message": exc.detail,
                "path": str(request.url.path)
            }
        }
    )

# Custom 403 handler
@app.exception_handler(403)
async def forbidden_handler(request: Request, exc: HTTPException):
    """Custom handler for 403 errors"""
    return JSONResponse(
        status_code=403,
        content={
            "error": {
                "code": "FORBIDDEN",
                "message": exc.detail,
                "path": str(request.url.path)
            }
        }
    )

# Sample endpoints to trigger errors
@app.get("/items/{item_id}")
async def get_item(item_id: int):
    """Get item - will raise 404 if not found"""
    if item_id != 1:  # Simulate only item 1 exists
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    
    return {"id": item_id, "name": "Sample Item"}

@app.post("/items/")
async def create_item(item_data: dict):
    """Create item - will raise 400 if invalid data"""
    if not item_data.get("name"):
        raise HTTPException(status_code=400, detail="Item name is required")
    
    return {"message": "Item created", "item": item_data}

@app.get("/admin/data")
async def get_admin_data():
    """Admin endpoint - will raise 403 for demonstration"""
    raise HTTPException(status_code=403, detail="Admin access required")

# To run: uvicorn custom_error_format:app --reload
