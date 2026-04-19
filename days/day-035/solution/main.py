"""
Day 035 Solution: Error Handling & Exception Management
Demonstrates comprehensive error handling strategies for FastAPI applications.
"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, ValidationError
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import logging
import traceback

app = FastAPI(
    title="Error Handling & Exception Management",
    description="Comprehensive error handling demonstration",
    version="1.0.0"
)

# Enums
class ErrorType(str, Enum):
    VALIDATION = "validation"
    BUSINESS = "business"
    SYSTEM = "system"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    NOT_FOUND = "not_found"

class ErrorSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Models
class ErrorResponse(BaseModel):
    error_id: str
    error_type: ErrorType
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    severity: ErrorSeverity = ErrorSeverity.MEDIUM
    request_id: Optional[str] = None
    path: Optional[str] = None

class ValidationErrorDetail(BaseModel):
    field: str
    message: str
    value: Any

class ValidationErrorResponse(ErrorResponse):
    validation_errors: List[ValidationErrorDetail]

# Custom Exceptions
class BusinessException(Exception):
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(message)

class NotFoundException(BusinessException):
    def __init__(self, resource: str, identifier: Any):
        super().__init__(f"{resource} with identifier '{identifier}' not found")
        self.resource = resource
        self.identifier = identifier

class DuplicateResourceException(BusinessException):
    def __init__(self, resource: str, field: str, value: Any):
        super().__init__(f"{resource} with {field} '{value}' already exists")
        self.resource = resource
        self.field = field
        self.value = value

class InsufficientPermissionException(BusinessException):
    def __init__(self, required_permission: str):
        super().__init__(f"Insufficient permission: {required_permission} required")
        self.required_permission = required_permission

# Error Handler
class ErrorHandler:
    def __init__(self):
        self.error_log = []
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(level=logging.INFO)
    
    def log_error(self, error_response: ErrorResponse):
        """Log error for monitoring"""
        self.error_log.append(error_response)
        self.logger.error(f"Error {error_response.error_id}: {error_response.message}")
    
    def create_error_response(self, 
                            error_type: ErrorType,
                            message: str,
                            details: Dict[str, Any] = None,
                            severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                            request_id: str = None,
                            path: str = None) -> ErrorResponse:
        """Create standardized error response"""
        import uuid
        
        error_response = ErrorResponse(
            error_id=str(uuid.uuid4()),
            error_type=error_type,
            message=message,
            details=details,
            severity=severity,
            request_id=request_id,
            path=path
        )
        
        self.log_error(error_response)
        return error_response

# Initialize error handler
error_handler = ErrorHandler()

# Custom Exception Handlers
@app.exception_handler(NotFoundException)
async def not_found_exception_handler(request: Request, exc: NotFoundException):
    """Handle resource not found exceptions"""
    error_response = error_handler.create_error_response(
        error_type=ErrorType.NOT_FOUND,
        message=exc.message,
        details={
            "resource": exc.resource,
            "identifier": exc.identifier
        },
        severity=ErrorSeverity.LOW,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response.dict()
    )

@app.exception_handler(DuplicateResourceException)
async def duplicate_resource_exception_handler(request: Request, exc: DuplicateResourceException):
    """Handle duplicate resource exceptions"""
    error_response = error_handler.create_error_response(
        error_type=ErrorType.BUSINESS,
        message=exc.message,
        details={
            "resource": exc.resource,
            "field": exc.field,
            "value": exc.value
        },
        severity=ErrorSeverity.MEDIUM,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=error_response.dict()
    )

@app.exception_handler(InsufficientPermissionException)
async def insufficient_permission_exception_handler(request: Request, exc: InsufficientPermissionException):
    """Handle insufficient permission exceptions"""
    error_response = error_handler.create_error_response(
        error_type=ErrorType.AUTHORIZATION,
        message=exc.message,
        details={
            "required_permission": exc.required_permission
        },
        severity=ErrorSeverity.HIGH,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content=error_response.dict()
    )

@app.exception_handler(BusinessException)
async def business_exception_handler(request: Request, exc: BusinessException):
    """Handle general business exceptions"""
    error_response = error_handler.create_error_response(
        error_type=ErrorType.BUSINESS,
        message=exc.message,
        details=exc.details,
        severity=ErrorSeverity.MEDIUM,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.dict()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors"""
    validation_errors = []
    
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        validation_errors.append(ValidationErrorDetail(
            field=field,
            message=error["msg"],
            value=error.get("input")
        ))
    
    error_response = ValidationErrorResponse(
        error_id=str(uuid.uuid4()),
        error_type=ErrorType.VALIDATION,
        message="Validation failed",
        validation_errors=validation_errors,
        severity=ErrorSeverity.LOW,
        path=request.url.path
    )
    
    error_handler.log_error(error_response)
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unhandled exceptions"""
    error_response = error_handler.create_error_response(
        error_type=ErrorType.SYSTEM,
        message="An unexpected error occurred",
        details={
            "exception_type": type(exc).__name__,
            "exception_message": str(exc)
        },
        severity=ErrorSeverity.CRITICAL,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict()
    )

# Mock Application Logic
class User(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool = True

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=8)

class UserService:
    def __init__(self):
        self.users = {}
        self.next_id = 1
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user with business logic validation"""
        # Check for duplicate username
        for user in self.users.values():
            if user.username == user_data.username:
                raise DuplicateResourceException("User", "username", user_data.username)
            
            if user.email == user_data.email:
                raise DuplicateResourceException("User", "email", user_data.email)
        
        # Create user
        user = User(
            id=self.next_id,
            username=user_data.username,
            email=user_data.email
        )
        
        self.users[self.next_id] = user
        self.next_id += 1
        
        return user
    
    def get_user(self, user_id: int) -> User:
        """Get user by ID"""
        user = self.users.get(user_id)
        if not user:
            raise NotFoundException("User", user_id)
        
        return user
    
    def delete_user(self, user_id: int, current_user_role: str = "user"):
        """Delete user with permission check"""
        if current_user_role != "admin":
            raise InsufficientPermissionException("admin")
        
        user = self.get_user(user_id)
        del self.users[user_id]
        return user

# Initialize user service
user_service = UserService()

# API Endpoints with Error Handling
@app.post("/users", response_model=User)
async def create_user(user_data: UserCreate):
    """Create a new user with comprehensive error handling"""
    try:
        user = user_service.create_user(user_data)
        return user
    except DuplicateResourceException:
        raise  # Re-raise to be handled by exception handler
    except Exception as e:
        raise BusinessException(f"Failed to create user: {str(e)}")

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get user by ID with proper error handling"""
    try:
        user = user_service.get_user(user_id)
        return user
    except NotFoundException:
        raise  # Re-raise to be handled by exception handler
    except Exception as e:
        raise BusinessException(f"Failed to retrieve user: {str(e)}")

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, user_role: str = "user"):
    """Delete user with permission checking"""
    try:
        deleted_user = user_service.delete_user(user_id, user_role)
        return {"message": f"User {deleted_user.username} deleted successfully"}
    except NotFoundException:
        raise  # Re-raise to be handled by exception handler
    except InsufficientPermissionException:
        raise  # Re-raise to be handled by exception handler
    except Exception as e:
        raise BusinessException(f"Failed to delete user: {str(e)}")

# Error demonstration endpoints
@app.get("/demo/validation-error")
async def demo_validation_error():
    """Demonstrate validation error"""
    # This will cause a validation error
    invalid_data = {"username": "ab", "email": "invalid-email", "password": "123"}
    user_create = UserCreate(**invalid_data)
    return user_create

@app.get("/demo/not-found-error")
async def demo_not_found_error():
    """Demonstrate not found error"""
    user_id = 999999
    user = user_service.get_user(user_id)
    return user

@app.get("/demo/duplicate-error")
async def demo_duplicate_error():
    """Demonstrate duplicate resource error"""
    # First create a user
    user_data = UserCreate(username="demo_user", email="demo@example.com", password="password123")
    user_service.create_user(user_data)
    
    # Try to create the same user again
    user_service.create_user(user_data)
    return {"message": "This should not be reached"}

@app.get("/demo/permission-error")
async def demo_permission_error():
    """Demonstrate permission error"""
    # Create a user first
    user_data = UserCreate(username="target_user", email="target@example.com", password="password123")
    user = user_service.create_user(user_data)
    
    # Try to delete with insufficient permissions
    user_service.delete_user(user.id, "regular_user")
    return {"message": "This should not be reached"}

@app.get("/demo/system-error")
async def demo_system_error():
    """Demonstrate system error"""
    # This will cause a division by zero error
    result = 1 / 0
    return {"result": result}

# Error monitoring endpoints
@app.get("/errors/log")
async def get_error_log():
    """Get error log for monitoring"""
    return {
        "total_errors": len(error_handler.error_log),
        "recent_errors": [error.dict() for error in error_handler.error_log[-10:]]
    }

@app.get("/errors/stats")
async def get_error_stats():
    """Get error statistics"""
    if not error_handler.error_log:
        return {"message": "No errors logged yet"}
    
    stats = {
        "total_errors": len(error_handler.error_log),
        "by_type": {},
        "by_severity": {},
        "by_path": {}
    }
    
    for error in error_handler.error_log:
        # Count by type
        error_type = error.error_type.value
        stats["by_type"][error_type] = stats["by_type"].get(error_type, 0) + 1
        
        # Count by severity
        severity = error.severity.value
        stats["by_severity"][severity] = stats["by_severity"].get(severity, 0) + 1
        
        # Count by path
        path = error.path or "unknown"
        stats["by_path"][path] = stats["by_path"].get(path, 0) + 1
    
    return stats

@app.post("/demo/test-all-errors")
async def test_all_error_types():
    """Test all error types for demonstration"""
    
    results = []
    
    # Test validation error
    try:
        await demo_validation_error()
    except Exception as e:
        results.append({"type": "validation", "handled": True, "error": str(e)})
    
    # Test not found error
    try:
        await demo_not_found_error()
    except Exception as e:
        results.append({"type": "not_found", "handled": True, "error": str(e)})
    
    # Test duplicate error
    try:
        await demo_duplicate_error()
    except Exception as e:
        results.append({"type": "duplicate", "handled": True, "error": str(e)})
    
    # Test permission error
    try:
        await demo_permission_error()
    except Exception as e:
        results.append({"type": "permission", "handled": True, "error": str(e)})
    
    # Test system error
    try:
        await demo_system_error()
    except Exception as e:
        results.append({"type": "system", "handled": True, "error": str(e)})
    
    return {
        "message": "All error types tested",
        "results": results,
        "error_log_size": len(error_handler.error_log)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Error Handling & Exception Management",
        "error_types": [t.value for t in ErrorType],
        "error_severities": [s.value for s in ErrorSeverity],
        "endpoints": {
            "users": {
                "create": "POST /users",
                "get": "GET /users/{user_id}",
                "delete": "DELETE /users/{user_id}"
            },
            "error_monitoring": {
                "log": "GET /errors/log",
                "stats": "GET /errors/stats"
            },
            "demo_errors": {
                "validation": "GET /demo/validation-error",
                "not_found": "GET /demo/not-found-error",
                "duplicate": "GET /demo/duplicate-error",
                "permission": "GET /demo/permission-error",
                "system": "GET /demo/system-error",
                "all_tests": "POST /demo/test-all-errors"
            }
        },
        "features": [
            "Custom exception classes",
            "Global exception handlers",
            "Validation error handling",
            "Business logic errors",
            "Permission errors",
            "System error handling",
            "Error logging and monitoring",
            "Standardized error responses"
        ],
        "error_handling_patterns": {
            "validation": "Pydantic validation with detailed field errors",
            "business": "Custom business exceptions with context",
            "authorization": "Permission-based access control errors",
            "system": "Graceful handling of unexpected errors"
        }
    }

if __name__ == "__main__":
    import uvicorn
    import uuid
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
