# Day 005 - Status Codes & Error Handling

🎯 **Objective**
Master HTTP status codes and implement comprehensive error handling strategies for production-grade APIs.

📚 **Concepts Covered**
- HTTP status code categories (2xx, 4xx, 5xx)
- `status_code` parameter in routes
- `HTTPException` and custom exceptions
- Global exception handlers
- Custom error response formats
- Validation error customization
- Error logging strategies

🧠 **Theory**

## Why Status Codes Matter

Status codes communicate the **result** of an API call to clients:

**2xx Success:**
- 200 OK - Standard success
- 201 Created - Resource created (POST)
- 204 No Content - Success but no response body (DELETE)

**4xx Client Errors:**
- 400 Bad Request - Malformed request
- 401 Unauthorized - Not authenticated
- 403 Forbidden - Authenticated but not authorized
- 404 Not Found - Resource doesn't exist
- 422 Unprocessable Entity - Validation failed

**5xx Server Errors:**
- 500 Internal Server Error - Generic server error
- 502 Bad Gateway - Upstream service failure
- 503 Service Unavailable - Temporarily unavailable

## HTTPException vs Exceptions

**HTTPException:**
- Intentional errors you raise
- Clear status code and message
- Example: `raise HTTPException(status_code=404, detail="Not found")`

**Python Exceptions:**
- Unexpected errors
- Should be caught and logged
- Return 500 to client
- Example: Database connection failure

## Custom Error Responses

Production APIs often standardize error format:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "User 123 not found",
    "details": {...}
  }
}
```

Instead of FastAPI's default:

```json
{
  "detail": "User 123 not found"
}
```

Use exception handlers to customize globally.

🔍 **Real-World Context**

Proper error handling is critical in:
- **Payment Processing**: Clear error messages for declined transactions
- **Multi-step Forms**: Tell users exactly which field failed validation
- **Microservices**: Propagate errors across service boundaries
- **Public APIs**: Consistent error format for API consumers

Security considerations:
- Don't leak stack traces to clients
- Log detailed errors internally
- Generic messages externally
- Include error codes for support team
