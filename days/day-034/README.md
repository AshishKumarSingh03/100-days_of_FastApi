# Day 034 - Logging Middleware Implementation

🎯 **Objective**
Implement comprehensive logging middleware for request/response tracking and debugging.

📚 **Concepts Covered**
- Structured logging format
- Request/Response logging
- Performance metrics logging
- Error logging with stack traces
- Log levels and filtering
- Correlation IDs

## Implementation

```python
import logging
import uuid
from starlette.middleware.base import BaseHTTPMiddleware

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        # Generate correlation ID
        correlation_id = str(uuid.uuid4())
        request.state.correlation_id = correlation_id
        
        # Log request
        logging.info(f"[{correlation_id}] {request.method} {request.url}")
        
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            duration = time.time() - start_time
            
            # Log response
            logging.info(
                f"[{correlation_id}] {response.status_code} "
                f"in {duration:.3f}s"
            )
            
            response.headers["X-Correlation-ID"] = correlation_id
            
            return response
            
        except Exception as e:
            logging.error(f"[{correlation_id}] Error: {str(e)}", exc_info=True)
            raise
```

🔍 **Real-World Context**
Production logging with ELK stack, Splunk, CloudWatch
