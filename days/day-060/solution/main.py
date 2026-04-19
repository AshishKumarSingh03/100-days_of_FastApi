"""
Day 060 Solution: Advanced API Error Handling
Demonstrates sophisticated error handling patterns and recovery strategies.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Error Handling",
    description="Sophisticated error handling patterns and recovery strategies demonstration",
    version="1.0.0"
)

# Enums
class ErrorType(str, Enum):
    VALIDATION = "validation"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    NOT_FOUND = "not_found"
    BUSINESS_LOGIC = "business_logic"
    EXTERNAL_SERVICE = "external_service"
    SYSTEM = "system"
    RATE_LIMIT = "rate_limit"
    TIMEOUT = "timeout"

class ErrorSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RecoveryAction(str, Enum):
    RETRY = "retry"
    FALLBACK = "fallback"
    CIRCUIT_BREAKER = "circuit_breaker"
    DEGRADE = "degrade"
    NOTIFY = "notify"

# Models
class ErrorContext(BaseModel):
    request_id: str
    user_id: Optional[str] = None
    endpoint: str
    method: str
    timestamp: datetime = Field(default_factory=datetime.now)
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    additional_data: Dict[str, Any] = {}

class APIError(BaseModel):
    id: str
    error_type: ErrorType
    severity: ErrorSeverity
    code: str
    message: str
    details: Dict[str, Any] = {}
    context: ErrorContext
    recovery_actions: List[RecoveryAction] = []
    timestamp: datetime = Field(default_factory=datetime.now)

class ErrorPattern(BaseModel):
    id: str
    name: str
    description: str
    error_type: ErrorType
    pattern: str  # Regex or condition
    severity: ErrorSeverity
    recovery_strategy: str
    enabled: bool = True

class ErrorRecovery(BaseModel):
    error_id: str
    action: RecoveryAction
    result: str
    details: Dict[str, Any] = {}
    timestamp: datetime = Field(default_factory=datetime.now)

# Error Handler
class AdvancedErrorHandler:
    def __init__(self):
        self.errors = []
        self.patterns = {}
        self.recoveries = {}
        self.circuit_breakers = {}
        self.retry_policies = {}
        self.next_error_id = 1
        self.next_pattern_id = 1
        self.next_recovery_id = 1
    
    def create_error(self, error_type: ErrorType, severity: ErrorSeverity,
                   code: str, message: str, context: ErrorContext,
                   details: Dict[str, Any] = None,
                   recovery_actions: List[RecoveryAction] = None) -> str:
        """Create and log an error"""
        error_id = f"error_{self.next_error_id:06d}"
        self.next_error_id += 1
        
        error = APIError(
            id=error_id,
            error_type=error_type,
            severity=severity,
            code=code,
            message=message,
            details=details or {},
            context=context,
            recovery_actions=recovery_actions or []
        )
        
        self.errors.append(error)
        return error_id
    
    def create_error_pattern(self, name: str, description: str, error_type: ErrorType,
                          pattern: str, severity: ErrorSeverity,
                          recovery_strategy: str) -> str:
        """Create error pattern for detection"""
        pattern_id = f"pattern_{self.next_pattern_id:06d}"
        self.next_pattern_id += 1
        
        error_pattern = ErrorPattern(
            id=pattern_id,
            name=name,
            description=description,
            error_type=error_type,
            pattern=pattern,
            severity=severity,
            recovery_strategy=recovery_strategy
        )
        
        self.patterns[pattern_id] = error_pattern
        return pattern_id
    
    def detect_error_pattern(self, error: Exception, context: ErrorContext) -> Optional[ErrorPattern]:
        """Detect if error matches any patterns"""
        import re
        
        for pattern in self.patterns.values():
            if not pattern.enabled:
                continue
            
            # Check if error message matches pattern
            error_str = str(error)
            if re.search(pattern.pattern, error_str, re.IGNORECASE):
                return pattern
            
            # Check if error type matches
            if hasattr(error, '__class__'):
                error_class_name = error.__class__.__name__.lower()
                if pattern.pattern.lower() in error_class_name:
                    return pattern
        
        return None
    
    async def handle_error_with_recovery(self, error: Exception, context: ErrorContext,
                                     recovery_strategy: str = None) -> Dict[str, Any]:
        """Handle error with automatic recovery"""
        
        # Detect error pattern
        pattern = self.detect_error_pattern(error, context)
        
        # Create error record
        error_type = self._classify_error(error)
        severity = self._determine_severity(error, pattern)
        
        error_id = self.create_error(
            error_type=error_type,
            severity=severity,
            code=getattr(error, 'code', 'UNKNOWN'),
            message=str(error),
            context=context,
            details={"pattern_matched": pattern.name if pattern else None}
        )
        
        # Apply recovery strategy
        recovery_result = await self._apply_recovery_strategy(
            error, context, recovery_strategy or (pattern.recovery_strategy if pattern else None)
        )
        
        # Record recovery attempt
        recovery = ErrorRecovery(
            error_id=error_id,
            action=recovery_result["action"],
            result=recovery_result["result"],
            details=recovery_result["details"]
        )
        
        self.recoveries[recovery.id] = recovery
        
        return {
            "error_id": error_id,
            "pattern_detected": pattern.name if pattern else None,
            "recovery": recovery_result,
            "error": {
                "type": error_type.value,
                "severity": severity.value,
                "message": str(error),
                "code": getattr(error, 'code', 'UNKNOWN')
            }
        }
    
    def _classify_error(self, error: Exception) -> ErrorType:
        """Classify error type"""
        error_class = error.__class__.__name__.lower()
        
        if "validation" in error_class or "value" in error_class:
            return ErrorType.VALIDATION
        elif "auth" in error_class or "permission" in error_class:
            return ErrorType.AUTHENTICATION
        elif "notfound" in error_class or "doesnotexist" in error_class:
            return ErrorType.NOT_FOUND
        elif "timeout" in error_class:
            return ErrorType.TIMEOUT
        elif "connection" in error_class or "network" in error_class:
            return ErrorType.EXTERNAL_SERVICE
        elif "business" in error_class or "logic" in error_class:
            return ErrorType.BUSINESS_LOGIC
        else:
            return ErrorType.SYSTEM
    
    def _determine_severity(self, error: Exception, pattern: Optional[ErrorPattern]) -> ErrorSeverity:
        """Determine error severity"""
        if pattern:
            return pattern.severity
        
        # Default severity based on error type
        error_type = self._classify_error(error)
        
        severity_map = {
            ErrorType.VALIDATION: ErrorSeverity.LOW,
            ErrorType.NOT_FOUND: ErrorSeverity.MEDIUM,
            ErrorType.AUTHENTICATION: ErrorSeverity.HIGH,
            ErrorType.AUTHORIZATION: ErrorSeverity.HIGH,
            ErrorType.TIMEOUT: ErrorSeverity.MEDIUM,
            ErrorType.EXTERNAL_SERVICE: ErrorSeverity.HIGH,
            ErrorType.BUSINESS_LOGIC: ErrorSeverity.MEDIUM,
            ErrorType.SYSTEM: ErrorSeverity.CRITICAL,
            ErrorType.RATE_LIMIT: ErrorSeverity.MEDIUM
        }
        
        return severity_map.get(error_type, ErrorSeverity.MEDIUM)
    
    async def _apply_recovery_strategy(self, error: Exception, context: ErrorContext,
                                    strategy: str) -> Dict[str, Any]:
        """Apply recovery strategy based on error"""
        
        if strategy == "retry":
            return await self._retry_operation(error, context)
        elif strategy == "fallback":
            return await self._fallback_operation(error, context)
        elif strategy == "circuit_breaker":
            return await self._circuit_breaker_operation(error, context)
        elif strategy == "degrade":
            return await self._degrade_service(error, context)
        elif strategy == "notify":
            return await self._notify_error(error, context)
        else:
            return await self._default_recovery(error, context)
    
    async def _retry_operation(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Retry operation with exponential backoff"""
        max_retries = 3
        base_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                # Simulate retry operation
                delay = base_delay * (2 ** attempt)
                await asyncio.sleep(delay)
                
                # Simulate successful retry
                return {
                    "action": RecoveryAction.RETRY,
                    "result": "success",
                    "details": {
                        "attempt": attempt + 1,
                        "delay_seconds": delay,
                        "message": "Operation succeeded after retry"
                    }
                }
            except Exception as retry_error:
                if attempt == max_retries - 1:
                    return {
                        "action": RecoveryAction.RETRY,
                        "result": "failed",
                        "details": {
                            "attempts": max_retries,
                            "final_error": str(retry_error),
                            "message": "All retry attempts failed"
                        }
                    }
                continue
    
    async def _fallback_operation(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Execute fallback operation"""
        # Simulate fallback data or service
        fallback_data = {
            "status": "fallback_activated",
            "data": "Fallback response data",
            "message": "Primary service unavailable, using fallback"
        }
        
        return {
            "action": RecoveryAction.FALLBACK,
            "result": "success",
            "details": {
                "fallback_data": fallback_data,
                "original_error": str(error),
                "message": "Fallback operation completed"
            }
        }
    
    async def _circuit_breaker_operation(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Execute circuit breaker operation"""
        service_key = f"{context.endpoint}:{context.method}"
        
        if service_key not in self.circuit_breakers:
            self.circuit_breakers[service_key] = {
                "state": "closed",
                "failure_count": 0,
                "last_failure": None,
                "threshold": 5,
                "timeout": 60
            }
        
        breaker = self.circuit_breakers[service_key]
        
        # Update failure count
        breaker["failure_count"] += 1
        breaker["last_failure"] = datetime.now()
        
        # Check if circuit should open
        if breaker["failure_count"] >= breaker["threshold"]:
            breaker["state"] = "open"
            return {
                "action": RecoveryAction.CIRCUIT_BREAKER,
                "result": "circuit_opened",
                "details": {
                    "service": service_key,
                    "failure_count": breaker["failure_count"],
                    "threshold": breaker["threshold"],
                    "message": "Circuit breaker opened due to repeated failures"
                }
            }
        
        return {
            "action": RecoveryAction.CIRCUIT_BREAKER,
            "result": "circuit_closed",
            "details": {
                "service": service_key,
                "failure_count": breaker["failure_count"],
                "message": "Circuit breaker remains closed"
            }
        }
    
    async def _degrade_service(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Degrade service functionality"""
        degradation_level = "partial"
        
        # Determine degradation level based on error severity
        severity = self._determine_severity(error, None)
        if severity == ErrorSeverity.CRITICAL:
            degradation_level = "full"
        elif severity == ErrorSeverity.HIGH:
            degradation_level = "significant"
        
        degraded_response = {
            "status": "degraded",
            "level": degradation_level,
            "message": "Service operating in degraded mode",
            "limited_features": ["advanced_search", "real_time_updates"]
        }
        
        return {
            "action": RecoveryAction.DEGRADE,
            "result": "success",
            "details": {
                "degradation_level": degradation_level,
                "limited_features": degraded_response["limited_features"],
                "message": f"Service degraded to {degradation_level} level"
            }
        }
    
    async def _notify_error(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Notify about error"""
        # Simulate notification sending
        notification = {
            "error": str(error),
            "context": context.dict(),
            "timestamp": datetime.now().isoformat(),
            "severity": self._determine_severity(error, None).value
        }
        
        # Simulate sending to monitoring system
        await asyncio.sleep(0.01)
        
        return {
            "action": RecoveryAction.NOTIFY,
            "result": "notified",
            "details": {
                "notification_sent": True,
                "notification_data": notification,
                "message": "Error notification sent to monitoring system"
            }
        }
    
    async def _default_recovery(self, error: Exception, context: ErrorContext) -> Dict[str, Any]:
        """Default recovery action"""
        return {
            "action": RecoveryAction.RETRY,
            "result": "default",
            "details": {
                "message": "Default recovery action applied",
                "error": str(error)
            }
        }
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics"""
        if not self.errors:
            return {"total_errors": 0}
        
        # Count by type
        type_counts = {}
        for error in self.errors:
            error_type = error.error_type.value
            type_counts[error_type] = type_counts.get(error_type, 0) + 1
        
        # Count by severity
        severity_counts = {}
        for error in self.errors:
            severity = error.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by endpoint
        endpoint_counts = {}
        for error in self.errors:
            endpoint = error.context.endpoint
            endpoint_counts[endpoint] = endpoint_counts.get(endpoint, 0) + 1
        
        # Recent errors (last hour)
        one_hour_ago = datetime.now() - timedelta(hours=1)
        recent_errors = [e for e in self.errors if e.timestamp > one_hour_ago]
        
        return {
            "total_errors": len(self.errors),
            "error_types": type_counts,
            "error_severities": severity_counts,
            "error_endpoints": endpoint_counts,
            "recent_errors_1h": len(recent_errors),
            "recovery_attempts": len(self.recoveries),
            "active_circuit_breakers": len([
                cb for cb in self.circuit_breakers.values() 
                if cb["state"] == "open"
            ])
        }

# Initialize error handler
error_handler = AdvancedErrorHandler()

# Create default error patterns
error_handler.create_error_pattern(
    "Database Connection Error",
    "Detects database connection issues",
    ErrorType.EXTERNAL_SERVICE,
    "database.*connection.*failed|connection.*timeout",
    ErrorSeverity.HIGH,
    "retry"
)

error_handler.create_error_pattern(
    "Validation Error",
    "Detects input validation failures",
    ErrorType.VALIDATION,
    "validation.*failed|invalid.*input",
    ErrorSeverity.LOW,
    "fallback"
)

error_handler.create_error_pattern(
    "Service Timeout",
    "Detects service timeout errors",
    ErrorType.TIMEOUT,
    "timeout|timed out",
    ErrorSeverity.MEDIUM,
    "retry"
)

# Error handling middleware
@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    """Advanced error handling middleware"""
    
    # Generate request ID
    request_id = f"req_{int(datetime.now().timestamp() * 1000)}"
    
    # Create error context
    context = ErrorContext(
        request_id=request_id,
        endpoint=str(request.url.path),
        method=request.method,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None
    )
    
    try:
        response = await call_next(request)
        return response
    
    except HTTPException as http_error:
        # Handle HTTP exceptions
        await error_handler.handle_error_with_recovery(http_error, context)
        raise http_error
    
    except Exception as error:
        # Handle general exceptions
        recovery_result = await error_handler.handle_error_with_recovery(error, context)
        
        # Return appropriate error response
        error_response = {
            "error": {
                "id": recovery_result["error"]["id"],
                "type": recovery_result["error"]["type"],
                "severity": recovery_result["error"]["severity"],
                "message": recovery_result["error"]["message"],
                "code": recovery_result["error"]["code"]
            },
            "recovery": recovery_result["recovery"],
            "request_id": request_id,
            "timestamp": datetime.now().isoformat()
        }
        
        # Determine status code based on error type
        status_code = 500
        if recovery_result["error"]["type"] == ErrorType.VALIDATION.value:
            status_code = 400
        elif recovery_result["error"]["type"] == ErrorType.AUTHENTICATION.value:
            status_code = 401
        elif recovery_result["error"]["type"] == ErrorType.AUTHORIZATION.value:
            status_code = 403
        elif recovery_result["error"]["type"] == ErrorType.NOT_FOUND.value:
            status_code = 404
        
        raise HTTPException(status_code=status_code, detail=error_response)

# API Endpoints
@app.post("/errors/patterns")
async def create_error_pattern(name: str, description: str, error_type: ErrorType,
                           pattern: str, severity: ErrorSeverity, recovery_strategy: str):
    """Create error pattern"""
    pattern_id = error_handler.create_error_pattern(
        name, description, error_type, pattern, severity, recovery_strategy
    )
    return {"pattern_id": pattern_id, "message": "Error pattern created"}

@app.get("/errors/patterns")
async def list_error_patterns():
    """List all error patterns"""
    return {"patterns": [pattern.dict() for pattern in error_handler.patterns.values()]}

@app.get("/errors/statistics")
async def get_error_statistics():
    """Get error statistics"""
    return error_handler.get_error_statistics()

@app.get("/errors/recent")
async def get_recent_errors(hours: int = 24):
    """Get recent errors"""
    cutoff_time = datetime.now() - timedelta(hours=hours)
    recent_errors = [e for e in error_handler.errors if e.timestamp > cutoff_time]
    
    return {
        "hours": hours,
        "errors": [error.dict() for error in recent_errors],
        "count": len(recent_errors)
    }

@app.get("/errors/circuit-breakers")
async def get_circuit_breakers():
    """Get circuit breaker status"""
    return {"circuit_breakers": error_handler.circuit_breakers}

# Demo endpoints
@app.post("/demo/simulate-errors")
async def simulate_errors():
    """Simulate various error scenarios"""
    
    error_scenarios = [
        {
            "name": "Validation Error",
            "error": ValueError("Invalid input data"),
            "context": ErrorContext(
                request_id="demo_001",
                endpoint="/api/users",
                method="POST",
                user_id="demo_user"
            )
        },
        {
            "name": "Database Error",
            "error": Exception("Database connection failed"),
            "context": ErrorContext(
                request_id="demo_002",
                endpoint="/api/orders",
                method="GET",
                user_id="demo_user"
            )
        },
        {
            "name": "Timeout Error",
            "error": asyncio.TimeoutError("Service timeout"),
            "context": ErrorContext(
                request_id="demo_003",
                endpoint="/api/products",
                method="GET",
                user_id="demo_user"
            )
        },
        {
            "name": "Critical System Error",
            "error": RuntimeError("System memory exhausted"),
            "context": ErrorContext(
                request_id="demo_004",
                endpoint="/api/analytics",
                method="POST",
                user_id="demo_user"
            )
        }
    ]
    
    results = []
    
    for scenario in error_scenarios:
        recovery_result = await error_handler.handle_error_with_recovery(
            scenario["error"], scenario["context"]
        )
        
        results.append({
            "scenario": scenario["name"],
            "error": str(scenario["error"]),
            "recovery_result": recovery_result
        })
    
    return {
        "message": "Error simulation completed",
        "scenarios": results,
        "total_errors": len(error_handler.errors),
        "statistics": error_handler.get_error_statistics()
    }

@app.post("/demo/test-circuit-breaker")
async def test_circuit_breaker():
    """Test circuit breaker functionality"""
    
    service_key = "/api/test-service:GET"
    
    # Simulate multiple failures to trigger circuit breaker
    for i in range(6):
        error = Exception(f"Service failure #{i+1}")
        context = ErrorContext(
            request_id=f"cb_test_{i+1}",
            endpoint="/api/test-service",
            method="GET"
        )
        
        result = await error_handler.handle_error_with_recovery(
            error, context, "circuit_breaker"
        )
        
        if result["recovery"]["action"] == RecoveryAction.CIRCUIT_BREAKER:
            break
    
    return {
        "message": "Circuit breaker test completed",
        "final_state": error_handler.circuit_breakers.get(service_key, {}),
        "statistics": error_handler.get_error_statistics()
    }

@app.post("/demo/error-recovery-workflow")
async def error_recovery_workflow():
    """Demonstrate complete error recovery workflow"""
    
    # Step 1: Simulate error occurrence
    error = Exception("External API failure")
    context = ErrorContext(
        request_id="workflow_001",
        endpoint="/api/external",
        method="POST",
        user_id="test_user"
    )
    
    # Step 2: Handle error with recovery
    recovery_result = await error_handler.handle_error_with_recovery(
        error, context, "retry"
    )
    
    # Step 3: Get error statistics
    stats = error_handler.get_error_statistics()
    
    # Step 4: Get circuit breaker status
    circuit_status = error_handler.circuit_breakers
    
    return {
        "message": "Error recovery workflow demonstration",
        "steps": {
            "1_error_occurrence": {
                "error": str(error),
                "context": context.dict()
            },
            "2_error_handling": recovery_result,
            "3_statistics": stats,
            "4_circuit_breaker": circuit_status
        },
        "summary": {
            "total_errors": len(error_handler.errors),
            "recovery_attempts": len(error_handler.recoveries),
            "active_circuit_breakers": len([
                cb for cb in circuit_status.values() 
                if cb["state"] == "open"
            ])
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Error Handling",
        "error_types": [t.value for t in ErrorType],
        "error_severities": [s.value for s in ErrorSeverity],
        "recovery_actions": [a.value for a in RecoveryAction],
        "endpoints": {
            "patterns": {
                "create": "POST /errors/patterns",
                "list": "GET /errors/patterns"
            },
            "monitoring": {
                "statistics": "GET /errors/statistics",
                "recent": "GET /errors/recent",
                "circuit_breakers": "GET /errors/circuit-breakers"
            }
        },
        "demo": {
            "simulate_errors": "/demo/simulate-errors",
            "test_circuit_breaker": "/demo/test-circuit-breaker",
            "error_recovery_workflow": "/demo/error-recovery-workflow"
        },
        "features": [
            "Automatic error classification",
            "Pattern-based error detection",
            "Multiple recovery strategies",
            "Circuit breaker pattern",
            "Retry with exponential backoff",
            "Fallback mechanisms",
            "Service degradation",
            "Error statistics and monitoring"
        ],
        "error_handling_concepts": {
            "error_classification": "Categorize errors by type and severity",
            "recovery_strategies": "Automated recovery based on error patterns",
            "circuit_breaker": "Prevent cascading failures",
            "retry_patterns": "Intelligent retry with backoff",
            "fallback_mechanisms": "Alternative service responses"
        },
        "recovery_strategies": {
            "retry": "Retry failed operations with backoff",
            "fallback": "Use alternative data or services",
            "circuit_breaker": "Stop operations after repeated failures",
            "degrade": "Reduce functionality to maintain service",
            "notify": "Alert monitoring systems about errors"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
