"""
Example 5: Global Exception Handler
Demonstrates how to implement global error handling for unhandled exceptions.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging
import traceback
import uuid
from datetime import datetime

app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global exception handler for all unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global handler for all unhandled exceptions"""
    # Generate unique error ID for tracking
    error_id = str(uuid.uuid4())
    
    # Log full error details
    error_details = {
        "error_id": error_id,
        "timestamp": datetime.now().isoformat(),
        "path": str(request.url.path),
        "method": request.method,
        "exception_type": type(exc).__name__,
        "exception_message": str(exc),
        "traceback": traceback.format_exc()
    }
    
    logger.error(f"Unhandled exception: {error_id}", extra=error_details)
    
    # Return generic error to client (don't expose internal details)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "error_id": error_id,
                "support_contact": "support@example.com"
            }
        }
    )

# Sample endpoints that might cause different types of errors
@app.get("/items/{item_id}")
async def get_item(item_id: int):
    """Get item - might cause database errors"""
    # Simulate database error
    if item_id == 999:
        raise ConnectionError("Database connection failed")
    
    # Simulate unexpected error
    if item_id == 888:
        result = 1 / 0  # This will cause ZeroDivisionError
    
    return {"id": item_id, "name": f"Item {item_id}"}

@app.post("/items/")
async def create_item(item_data: dict):
    """Create item - might cause various errors"""
    # Simulate processing error
    if item_data.get("name") == "error":
        raise RuntimeError("Item processing failed")
    
    return {"message": "Item created", "item": item_data}

@app.get("/external-api/")
async def call_external_api():
    """Call external API - might cause network errors"""
    # Simulate network error
    raise TimeoutError("External API timeout")

# Custom business exception
class BusinessLogicError(Exception):
    def __init__(self, message: str, code: str = "BUSINESS_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)

@app.exception_handler(BusinessLogicError)
async def business_logic_handler(request: Request, exc: BusinessLogicError):
    """Handler for business logic errors"""
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "path": str(request.url.path)
            }
        }
    )

@app.get("/business-logic/")
async def business_logic():
    """Endpoint that demonstrates business logic error"""
    raise BusinessLogicError("Business rule violated", "INVALID_BUSINESS_RULE")

# To run: uvicorn global_exception_handler:app --reload
