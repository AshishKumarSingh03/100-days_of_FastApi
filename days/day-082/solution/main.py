"""
Day 082 Solution: Advanced API Logging and Observability
Demonstrates sophisticated logging patterns and observability strategies.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Logging and Observability",
    description="Sophisticated logging patterns and observability strategies demonstration",
    version="1.0.0"
)

# Enums
class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class LogFormat(str, Enum):
    JSON = "json"
    STRUCTURED = "structured"
    PLAIN = "plain"

class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class TraceStatus(str, Enum):
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

# Models
class LogEntry(BaseModel):
    id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    level: LogLevel
    message: str
    service: str
    endpoint: Optional[str] = None
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    duration_ms: Optional[float] = None
    metadata: Dict[str, Any] = {}

class Metric(BaseModel):
    id: str
    name: str
    metric_type: MetricType
    value: float
    labels: Dict[str, str] = {}
    timestamp: datetime = Field(default_factory=datetime.now)

class Trace(BaseModel):
    id: str
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    operation_name: str
    service: str
    status: TraceStatus
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    tags: Dict[str, str] = {}

class Alert(BaseModel):
    id: str
    name: str
    severity: LogLevel
    condition: str
    message: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None

# Observability Manager
class ObservabilityManager:
    def __init__(self):
        self.logs = []
        self.metrics = {}
        self.traces = {}
        self.alerts = {}
        self.next_log_id = 1
        self.next_metric_id = 1
        self.next_trace_id = 1
        self.next_alert_id = 1
        
        # Initialize default alerts
        self._initialize_default_alerts()
    
    def _initialize_default_alerts(self):
        """Initialize default monitoring alerts"""
        default_alerts = [
            {
                "name": "High Error Rate",
                "severity": LogLevel.ERROR,
                "condition": "error_rate > 5%",
                "message": "Error rate exceeds 5%"
            },
            {
                "name": "Slow Response Time",
                "severity": LogLevel.WARNING,
                "condition": "avg_response_time > 1000ms",
                "message": "Average response time exceeds 1000ms"
            },
            {
                "name": "Service Down",
                "severity": LogLevel.CRITICAL,
                "condition": "service_health != 'healthy'",
                "message": "Service health check failed"
            }
        ]
        
        for alert_config in default_alerts:
            self.create_alert(**alert_config)
    
    def log(self, level: LogLevel, message: str, service: str,
             endpoint: str = None, user_id: str = None,
             request_id: str = None, duration_ms: float = None,
             metadata: Dict[str, Any] = None) -> str:
        """Create a log entry"""
        log_id = f"log_{self.next_log_id:06d}"
        self.next_log_id += 1
        
        log_entry = LogEntry(
            id=log_id,
            level=level,
            message=message,
            service=service,
            endpoint=endpoint,
            user_id=user_id,
            request_id=request_id,
            duration_ms=duration_ms,
            metadata=metadata or {}
        )
        
        self.logs.append(log_entry)
        
        # Check for alerts
        self._check_alerts(log_entry)
        
        return log_id
    
    def record_metric(self, name: str, metric_type: MetricType,
                    value: float, labels: Dict[str, str] = None) -> str:
        """Record a metric"""
        metric_id = f"metric_{self.next_metric_id:06d}"
        self.next_metric_id += 1
        
        metric = Metric(
            id=metric_id,
            name=name,
            metric_type=metric_type,
            value=value,
            labels=labels or {}
        )
        
        self.metrics[metric_id] = metric
        return metric_id
    
    def start_trace(self, trace_id: str, span_id: str, operation_name: str,
                   service: str, parent_span_id: str = None,
                   tags: Dict[str, str] = None) -> str:
        """Start a distributed trace"""
        trace_id_full = f"trace_{self.next_trace_id:06d}"
        self.next_trace_id += 1
        
        trace = Trace(
            id=trace_id_full,
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            operation_name=operation_name,
            service=service,
            status=TraceStatus.STARTED,
            tags=tags or {}
        )
        
        self.traces[trace_id_full] = trace
        return trace_id_full
    
    def end_trace(self, trace_id: str, status: TraceStatus = TraceStatus.COMPLETED):
        """End a distributed trace"""
        trace = self.traces.get(trace_id)
        if not trace:
            return False
        
        trace.status = status
        trace.end_time = datetime.now()
        trace.duration_ms = (trace.end_time - trace.start_time).total_seconds() * 1000
        
        return True
    
    def create_alert(self, name: str, severity: LogLevel,
                   condition: str, message: str) -> str:
        """Create a monitoring alert"""
        alert_id = f"alert_{self.next_alert_id:06d}"
        self.next_alert_id += 1
        
        alert = Alert(
            id=alert_id,
            name=name,
            severity=severity,
            condition=condition,
            message=message
        )
        
        self.alerts[alert_id] = alert
        return alert_id
    
    def _check_alerts(self, log_entry: LogEntry):
        """Check if any alerts should be triggered"""
        for alert in self.alerts.values():
            if not alert.is_active:
                continue
            
            # Simple alert checking logic
            should_trigger = False
            
            if "error_rate" in alert.condition and log_entry.level == LogLevel.ERROR:
                # Count recent errors
                recent_errors = [
                    log for log in self.logs[-100:]  # Last 100 logs
                    if log.level == LogLevel.ERROR and log.timestamp > datetime.now() - timedelta(minutes=5)
                ]
                error_rate = len(recent_errors) / 100 * 5  # Simplified calculation
                should_trigger = error_rate > 5
            
            elif "response_time" in alert.condition and log_entry.duration_ms:
                should_trigger = log_entry.duration_ms > 1000
            
            elif "service_health" in alert.condition:
                should_trigger = log_entry.level == LogLevel.CRITICAL
            
            if should_trigger:
                print(f"ALERT TRIGGERED: {alert.name} - {alert.message}")
    
    def get_logs_by_level(self, level: LogLevel, time_window_minutes: int = 60) -> List[LogEntry]:
        """Get logs by level within time window"""
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        
        return [
            log for log in self.logs
            if log.level == level and log.timestamp > cutoff_time
        ]
    
    def get_metrics_by_name(self, metric_name: str, time_window_minutes: int = 60) -> List[Metric]:
        """Get metrics by name within time window"""
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        
        return [
            metric for metric in self.metrics.values()
            if metric.name == metric_name and metric.timestamp > cutoff_time
        ]
    
    def get_trace_by_id(self, trace_id: str) -> Optional[Trace]:
        """Get trace by trace ID"""
        for trace in self.traces.values():
            if trace.trace_id == trace_id:
                return trace
        return None
    
    def get_observability_dashboard(self) -> Dict[str, Any]:
        """Get comprehensive observability dashboard data"""
        total_logs = len(self.logs)
        total_metrics = len(self.metrics)
        total_traces = len(self.traces)
        total_alerts = len(self.alerts)
        
        # Log level distribution
        level_counts = {}
        for log in self.logs:
            level = log.level.value
            level_counts[level] = level_counts.get(level, 0) + 1
        
        # Recent activity (last hour)
        cutoff_time = datetime.now() - timedelta(hours=1)
        recent_logs = [log for log in self.logs if log.timestamp > cutoff_time]
        recent_metrics = [m for m in self.metrics.values() if m.timestamp > cutoff_time]
        recent_traces = [t for t in self.traces.values() if t.start_time > cutoff_time]
        
        # Active alerts
        active_alerts = [alert for alert in self.alerts.values() if alert.is_active]
        
        # Calculate average response time from logs
        response_times = [log.duration_ms for log in self.logs if log.duration_ms]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        return {
            "overview": {
                "total_logs": total_logs,
                "total_metrics": total_metrics,
                "total_traces": total_traces,
                "total_alerts": total_alerts
            },
            "log_analysis": {
                "level_distribution": level_counts,
                "recent_logs_1h": len(recent_logs),
                "average_response_time_ms": avg_response_time
            },
            "metrics_analysis": {
                "recent_metrics_1h": len(recent_metrics),
                "metric_types": list(set(m.metric_type.value for m in recent_metrics))
            },
            "trace_analysis": {
                "recent_traces_1h": len(recent_traces),
                "average_trace_duration_ms": sum(t.duration_ms or 0 for t in recent_traces) / len(recent_traces) if recent_traces else 0
            },
            "alerts": {
                "active_alerts": len(active_alerts),
                "alert_severities": [alert.severity.value for alert in active_alerts]
            }
        }

# Initialize observability manager
observability_manager = ObservabilityManager()

# API Endpoints
@app.post("/observability/logs")
async def create_log(level: LogLevel, message: str, service: str,
                   endpoint: str = None, user_id: str = None,
                   request_id: str = None, duration_ms: float = None,
                   metadata: Dict[str, Any] = None):
    """Create a log entry"""
    log_id = observability_manager.log(
        level, message, service, endpoint, user_id, request_id, duration_ms, metadata
    )
    return {"log_id": log_id, "message": "Log entry created successfully"}

@app.get("/observability/logs")
async def list_logs(level: LogLevel = None, time_window_minutes: int = 60):
    """List logs with optional filtering"""
    if level:
        logs = observability_manager.get_logs_by_level(level, time_window_minutes)
    else:
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        logs = [log for log in observability_manager.logs if log.timestamp > cutoff_time]
    
    return {"logs": [log.dict() for log in logs], "count": len(logs)}

@app.post("/observability/metrics")
async def record_metric(name: str, metric_type: MetricType,
                    value: float, labels: Dict[str, str] = None):
    """Record a metric"""
    metric_id = observability_manager.record_metric(name, metric_type, value, labels)
    return {"metric_id": metric_id, "message": "Metric recorded successfully"}

@app.get("/observability/metrics/{metric_name}")
async def get_metrics(metric_name: str, time_window_minutes: int = 60):
    """Get metrics by name"""
    metrics = observability_manager.get_metrics_by_name(metric_name, time_window_minutes)
    return {"metric_name": metric_name, "metrics": [metric.dict() for metric in metrics], "count": len(metrics)}

@app.post("/observability/traces")
async def start_trace(trace_id: str, span_id: str, operation_name: str,
                   service: str, parent_span_id: str = None,
                   tags: Dict[str, str] = None):
    """Start a distributed trace"""
    trace_id_full = observability_manager.start_trace(
        trace_id, span_id, operation_name, service, parent_span_id, tags
    )
    return {"trace_id": trace_id_full, "message": "Trace started successfully"}

@app.post("/observability/traces/{trace_id}/end")
async def end_trace(trace_id: str, status: TraceStatus = TraceStatus.COMPLETED):
    """End a distributed trace"""
    success = observability_manager.end_trace(trace_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="Trace not found")
    
    return {"message": "Trace ended successfully"}

@app.get("/observability/traces/{trace_id}")
async def get_trace(trace_id: str):
    """Get trace details"""
    trace = observability_manager.get_trace_by_id(trace_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    
    return trace.dict()

@app.post("/observability/alerts")
async def create_alert(name: str, severity: LogLevel,
                   condition: str, message: str):
    """Create a monitoring alert"""
    alert_id = observability_manager.create_alert(name, severity, condition, message)
    return {"alert_id": alert_id, "message": "Alert created successfully"}

@app.get("/observability/alerts")
async def list_alerts():
    """List all alerts"""
    return {"alerts": [alert.dict() for alert in observability_manager.alerts.values()]}

@app.get("/observability/dashboard")
async def get_observability_dashboard():
    """Get observability dashboard"""
    return observability_manager.get_observability_dashboard()

# Demo endpoints
@app.post("/demo/logging-workflow")
async def logging_workflow_demo():
    """Demonstrate complete logging workflow"""
    
    # Simulate different log levels
    log_entries = [
        {
            "level": LogLevel.INFO,
            "message": "User login successful",
            "service": "auth-service",
            "user_id": "user_123",
            "metadata": {"ip": "192.168.1.100", "user_agent": "Mozilla/5.0"}
        },
        {
            "level": LogLevel.WARNING,
            "message": "High memory usage detected",
            "service": "api-gateway",
            "metadata": {"memory_usage": "85%", "threshold": "80%"}
        },
        {
            "level": LogLevel.ERROR,
            "message": "Database connection failed",
            "service": "user-service",
            "endpoint": "/api/users",
            "request_id": "req_456",
            "duration_ms": 2500,
            "metadata": {"error_code": "DB_CONN_FAILED", "retry_count": 3}
        },
        {
            "level": LogLevel.CRITICAL,
            "message": "Service health check failed",
            "service": "payment-service",
            "metadata": {"health_check": "failed", "last_check": "2023-01-01T10:00:00Z"}
        }
    ]
    
    created_logs = []
    for log_config in log_entries:
        log_id = observability_manager.log(**log_config)
        created_logs.append({
            "log_id": log_id,
            "level": log_config["level"].value,
            "message": log_config["message"],
            "service": log_config["service"]
        })
    
    return {
        "message": "Logging workflow demonstration completed",
        "created_logs": created_logs,
        "total_logs": len(created_logs),
        "log_distribution": {
            level: len([log for log in created_logs if log["level"] == level])
            for level in set(log["level"] for log in created_logs)
        }
    }

@app.post("/demo/distributed-tracing")
async def distributed_tracing_demo():
    """Demonstrate distributed tracing"""
    
    # Simulate a distributed request flow
    trace_id = "request_789"
    
    # Start root span
    root_span_id = observability_manager.start_trace(
        trace_id, "span_1", "HTTP Request", "api-gateway"
    )
    
    await asyncio.sleep(0.1)  # Simulate processing
    
    # Start auth service span
    auth_span_id = observability_manager.start_trace(
        trace_id, "span_2", "Authenticate User", "auth-service", "span_1"
    )
    
    await asyncio.sleep(0.2)  # Simulate auth processing
    
    observability_manager.end_trace(auth_span_id, TraceStatus.COMPLETED)
    
    # Start user service span
    user_span_id = observability_manager.start_trace(
        trace_id, "span_3", "Get User Data", "user-service", "span_1"
    )
    
    await asyncio.sleep(0.3)  # Simulate user data processing
    
    observability_manager.end_trace(user_span_id, TraceStatus.COMPLETED)
    
    # End root span
    observability_manager.end_trace(root_span_id, TraceStatus.COMPLETED)
    
    # Get trace details
    trace_details = []
    for trace_id_full in [root_span_id, auth_span_id, user_span_id]:
        trace = observability_manager.traces.get(trace_id_full)
        if trace:
            trace_details.append({
                "trace_id": trace.trace_id,
                "span_id": trace.span_id,
                "operation": trace.operation_name,
                "service": trace.service,
                "duration_ms": trace.duration_ms,
                "status": trace.status.value
            })
    
    return {
        "message": "Distributed tracing demonstration completed",
        "trace_id": trace_id,
        "trace_spans": trace_details,
        "total_duration_ms": sum(span["duration_ms"] for span in trace_details),
        "services_involved": list(set(span["service"] for span in trace_details))
    }

@app.post("/demo/metrics-collection")
async def metrics_collection_demo():
    """Demonstrate metrics collection"""
    
    # Simulate different metric types
    metrics_data = [
        {
            "name": "http_requests_total",
            "metric_type": MetricType.COUNTER,
            "value": 1250,
            "labels": {"method": "GET", "endpoint": "/api/users", "status": "200"}
        },
        {
            "name": "response_time_ms",
            "metric_type": MetricType.HISTOGRAM,
            "value": 245.5,
            "labels": {"endpoint": "/api/users", "method": "GET"}
        },
        {
            "name": "active_connections",
            "metric_type": MetricType.GAUGE,
            "value": 45,
            "labels": {"service": "websocket-service"}
        },
        {
            "name": "database_query_duration",
            "metric_type": MetricType.TIMER,
            "value": 125.3,
            "labels": {"query_type": "SELECT", "table": "users"}
        }
    ]
    
    created_metrics = []
    for metric_config in metrics_data:
        metric_id = observability_manager.record_metric(**metric_config)
        created_metrics.append({
            "metric_id": metric_id,
            "name": metric_config["name"],
            "type": metric_config["metric_type"].value,
            "value": metric_config["value"]
        })
    
    return {
        "message": "Metrics collection demonstration completed",
        "created_metrics": created_metrics,
        "metric_types": list(set(metric["type"] for metric in created_metrics)),
        "total_metrics": len(created_metrics)
    }

@app.post("/demo/observability-dashboard")
async def observability_dashboard_demo():
    """Generate comprehensive observability dashboard"""
    
    # Generate sample data for dashboard
    dashboard_data = observability_manager.get_observability_dashboard()
    
    return {
        "message": "Observability dashboard generated",
        "dashboard_data": dashboard_data,
        "generated_at": datetime.now().isoformat()
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Logging and Observability",
        "log_levels": [l.value for l in LogLevel],
        "log_formats": [f.value for f in LogFormat],
        "metric_types": [t.value for t in MetricType],
        "trace_statuses": [s.value for s in TraceStatus],
        "endpoints": {
            "logs": {
                "create": "POST /observability/logs",
                "list": "GET /observability/logs"
            },
            "metrics": {
                "record": "POST /observability/metrics",
                "get": "GET /observability/metrics/{metric_name}"
            },
            "traces": {
                "start": "POST /observability/traces",
                "end": "POST /observability/traces/{trace_id}/end",
                "get": "GET /observability/traces/{trace_id}"
            },
            "alerts": {
                "create": "POST /observability/alerts",
                "list": "GET /observability/alerts"
            },
            "dashboard": "GET /observability/dashboard"
        },
        "demo": {
            "logging_workflow": "/demo/logging-workflow",
            "distributed_tracing": "/demo/distributed-tracing",
            "metrics_collection": "/demo/metrics-collection",
            "observability_dashboard": "/demo/observability-dashboard"
        },
        "features": [
            "Structured logging",
            "Distributed tracing",
            "Metrics collection",
            "Alert management",
            "Real-time monitoring",
            "Dashboard analytics",
            "Log aggregation",
            "Performance tracking"
        ],
        "observability_concepts": {
            "logs": "Structured event records",
            "metrics": "Numerical measurements",
            "traces": "Request flow tracking",
            "alerts": "Threshold-based notifications",
            "dashboards": "Visual monitoring interfaces"
        },
        "logging_patterns": {
            "structured_logging": "Consistent log format with metadata",
            "correlation_ids": "Track requests across services",
            "log_levels": "Categorize log importance",
            "contextual_logging": "Include relevant context"
        },
        "observability_pillars": {
            "logs": "What happened",
            "metrics": "How much/many",
            "traces": "Where did it happen",
            "alerts": "When to notify"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
