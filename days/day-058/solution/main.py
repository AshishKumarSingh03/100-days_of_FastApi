"""
Day 058 Solution: Advanced API Monitoring & Observability
Demonstrates comprehensive monitoring, logging, and observability patterns.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import time

app = FastAPI(
    title="Advanced API Monitoring & Observability",
    description="Comprehensive monitoring, logging, and observability patterns demonstration",
    version="1.0.0"
)

# Enums
class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TraceStatus(str, Enum):
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"

# Models
class Metric(BaseModel):
    id: str
    name: str
    metric_type: MetricType
    value: float
    labels: Dict[str, str] = {}
    timestamp: datetime = Field(default_factory=datetime.now)

class LogEntry(BaseModel):
    id: str
    level: LogLevel
    message: str
    service: str
    endpoint: str
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    duration_ms: Optional[float] = None
    error_details: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = {}
    timestamp: datetime = Field(default_factory=datetime.now)

class Alert(BaseModel):
    id: str
    name: str
    description: str
    severity: AlertSeverity
    metric_name: str
    condition: str
    threshold: float
    current_value: float
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None

class Trace(BaseModel):
    id: str
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    operation_name: str
    service_name: str
    status: TraceStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    tags: Dict[str, str] = {}
    logs: List[str] = []

class HealthCheck(BaseModel):
    service_name: str
    status: str
    checks: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)

# Monitoring System
class MonitoringSystem:
    def __init__(self):
        self.metrics = []
        self.logs = []
        self.alerts = {}
        self.traces = {}
        self.health_checks = {}
        self.next_metric_id = 1
        self.next_log_id = 1
        self.next_alert_id = 1
        self.next_trace_id = 1
        self.metric_aggregates = {}
        self.alert_rules = {}
    
    def record_metric(self, name: str, metric_type: MetricType, value: float,
                     labels: Dict[str, str] = None) -> str:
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
        
        self.metrics.append(metric)
        self._update_aggregates(metric)
        self._check_alert_conditions(metric)
        
        return metric_id
    
    def log_event(self, level: LogLevel, message: str, service: str, endpoint: str = None,
                  user_id: str = None, request_id: str = None, duration_ms: float = None,
                  error_details: Dict[str, Any] = None, metadata: Dict[str, Any] = None):
        """Log an event"""
        log_id = f"log_{self.next_log_id:06d}"
        self.next_log_id += 1
        
        log_entry = LogEntry(
            id=log_id,
            level=level,
            message=message,
            service=service,
            endpoint=endpoint or "",
            user_id=user_id,
            request_id=request_id,
            duration_ms=duration_ms,
            error_details=error_details,
            metadata=metadata or {}
        )
        
        self.logs.append(log_entry)
        
        # Create alert for critical errors
        if level in [LogLevel.ERROR, LogLevel.CRITICAL]:
            self._create_error_alert(log_entry)
    
    def create_trace(self, trace_id: str, span_id: str, operation_name: str,
                    service_name: str, parent_span_id: str = None,
                    tags: Dict[str, str] = None) -> str:
        """Create a trace span"""
        trace_span_id = f"trace_{self.next_trace_id:06d}"
        self.next_trace_id += 1
        
        trace = Trace(
            id=trace_span_id,
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            operation_name=operation_name,
            service_name=service_name,
            status=TraceStatus.STARTED,
            start_time=datetime.now(),
            tags=tags or {}
        )
        
        self.traces[trace_span_id] = trace
        return trace_span_id
    
    def complete_trace(self, trace_span_id: str, status: TraceStatus = TraceStatus.COMPLETED,
                       logs: List[str] = None):
        """Complete a trace span"""
        if trace_span_id not in self.traces:
            return False
        
        trace = self.traces[trace_span_id]
        trace.status = status
        trace.end_time = datetime.now()
        trace.duration_ms = (trace.end_time - trace.start_time).total_seconds() * 1000
        
        if logs:
            trace.logs.extend(logs)
        
        return True
    
    def create_alert_rule(self, name: str, metric_name: str, condition: str,
                        threshold: float, severity: AlertSeverity) -> str:
        """Create alert rule"""
        alert_id = f"alert_rule_{name}"
        
        self.alert_rules[alert_id] = {
            "name": name,
            "metric_name": metric_name,
            "condition": condition,
            "threshold": threshold,
            "severity": severity
        }
        
        return alert_id
    
    def _update_aggregates(self, metric: Metric):
        """Update metric aggregates"""
        key = f"{metric.name}:{json.dumps(metric.labels, sort_keys=True)}"
        
        if key not in self.metric_aggregates:
            self.metric_aggregates[key] = {
                "count": 0,
                "sum": 0.0,
                "min": float('inf'),
                "max": float('-inf'),
                "last_updated": datetime.now()
            }
        
        agg = self.metric_aggregates[key]
        agg["count"] += 1
        agg["sum"] += metric.value
        agg["min"] = min(agg["min"], metric.value)
        agg["max"] = max(agg["max"], metric.value)
        agg["last_updated"] = datetime.now()
    
    def _check_alert_conditions(self, metric: Metric):
        """Check if metric triggers any alert conditions"""
        for rule_id, rule in self.alert_rules.items():
            if rule["metric_name"] != metric.name:
                continue
            
            should_alert = self._evaluate_condition(
                metric.value, rule["condition"], rule["threshold"]
            )
            
            if should_alert:
                self._create_alert(rule, metric)
    
    def _evaluate_condition(self, value: float, condition: str, threshold: float) -> bool:
        """Evaluate alert condition"""
        if condition == "greater_than":
            return value > threshold
        elif condition == "less_than":
            return value < threshold
        elif condition == "equals":
            return value == threshold
        elif condition == "not_equals":
            return value != threshold
        elif condition == "percentage_change":
            # Simplified percentage change check
            return abs(value - threshold) / threshold > 0.1
        
        return False
    
    def _create_alert(self, rule: Dict[str, Any], metric: Metric):
        """Create alert"""
        alert_id = f"alert_{self.next_alert_id:06d}"
        self.next_alert_id += 1
        
        alert = Alert(
            id=alert_id,
            name=rule["name"],
            description=f"Alert: {metric.name} {rule['condition']} {rule['threshold']}",
            severity=rule["severity"],
            metric_name=metric.name,
            condition=rule["condition"],
            threshold=rule["threshold"],
            current_value=metric.value
        )
        
        self.alerts[alert_id] = alert
    
    def _create_error_alert(self, log_entry: LogEntry):
        """Create error alert from log entry"""
        alert_id = f"error_alert_{self.next_alert_id:06d}"
        self.next_alert_id += 1
        
        severity = AlertSeverity.CRITICAL if log_entry.level == LogLevel.CRITICAL else AlertSeverity.HIGH
        
        alert = Alert(
            id=alert_id,
            name=f"Error Alert: {log_entry.service}",
            description=f"Error in {log_entry.service}: {log_entry.message}",
            severity=severity,
            metric_name="error_rate",
            condition="greater_than",
            threshold=0,
            current_value=1
        )
        
        self.alerts[alert_id] = alert
    
    def health_check(self, service_name: str) -> HealthCheck:
        """Perform health check for service"""
        checks = {}
        overall_status = "healthy"
        
        # Check database connectivity
        checks["database"] = {
            "status": "healthy",
            "response_time_ms": 45,
            "last_check": datetime.now().isoformat()
        }
        
        # Check external services
        checks["external_api"] = {
            "status": "healthy",
            "response_time_ms": 120,
            "last_check": datetime.now().isoformat()
        }
        
        # Check memory usage
        memory_usage = 65.5  # Simulated
        checks["memory"] = {
            "status": "healthy" if memory_usage < 80 else "warning",
            "usage_percent": memory_usage,
            "threshold_percent": 80
        }
        
        # Check CPU usage
        cpu_usage = 42.3  # Simulated
        checks["cpu"] = {
            "status": "healthy" if cpu_usage < 70 else "warning",
            "usage_percent": cpu_usage,
            "threshold_percent": 70
        }
        
        # Determine overall status
        if any(check["status"] == "unhealthy" for check in checks.values()):
            overall_status = "unhealthy"
        elif any(check["status"] == "warning" for check in checks.values()):
            overall_status = "warning"
        
        health_check = HealthCheck(
            service_name=service_name,
            status=overall_status,
            checks=checks
        )
        
        self.health_checks[service_name] = health_check
        return health_check
    
    def get_metrics_summary(self, metric_name: str = None, time_window_minutes: int = 60) -> Dict[str, Any]:
        """Get metrics summary"""
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        
        filtered_metrics = [m for m in self.metrics if m.timestamp > cutoff_time]
        
        if metric_name:
            filtered_metrics = [m for m in filtered_metrics if m.name == metric_name]
        
        if not filtered_metrics:
            return {}
        
        # Group by metric name
        summary = {}
        for metric in filtered_metrics:
            if metric.name not in summary:
                summary[metric.name] = {
                    "count": 0,
                    "sum": 0.0,
                    "min": float('inf'),
                    "max": float('-inf'),
                    "latest": None
                }
            
            stats = summary[metric.name]
            stats["count"] += 1
            stats["sum"] += metric.value
            stats["min"] = min(stats["min"], metric.value)
            stats["max"] = max(stats["max"], metric.value)
            
            if not stats["latest"] or metric.timestamp > stats["latest"]["timestamp"]:
                stats["latest"] = {
                    "value": metric.value,
                    "timestamp": metric.timestamp
                }
        
        # Calculate averages
        for name, stats in summary.items():
            if stats["count"] > 0:
                stats["average"] = stats["sum"] / stats["count"]
        
        return summary
    
    def get_logs_summary(self, level: LogLevel = None, service: str = None,
                       time_window_minutes: int = 60) -> Dict[str, Any]:
        """Get logs summary"""
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        
        filtered_logs = [l for l in self.logs if l.timestamp > cutoff_time]
        
        if level:
            filtered_logs = [l for l in filtered_logs if l.level == level]
        
        if service:
            filtered_logs = [l for l in filtered_logs if l.service == service]
        
        # Count by level
        level_counts = {}
        for log in filtered_logs:
            level_name = log.level.value
            level_counts[level_name] = level_counts.get(level_name, 0) + 1
        
        # Count by service
        service_counts = {}
        for log in filtered_logs:
            service_counts[log.service] = service_counts.get(log.service, 0) + 1
        
        return {
            "total_logs": len(filtered_logs),
            "level_distribution": level_counts,
            "service_distribution": service_counts,
            "time_window_minutes": time_window_minutes
        }
    
    def get_alerts_summary(self) -> Dict[str, Any]:
        """Get alerts summary"""
        active_alerts = [a for a in self.alerts.values() if a.is_active]
        resolved_alerts = [a for a in self.alerts.values() if not a.is_active]
        
        # Count by severity
        severity_counts = {}
        for alert in active_alerts:
            severity = alert.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            "total_alerts": len(self.alerts),
            "active_alerts": len(active_alerts),
            "resolved_alerts": len(resolved_alerts),
            "severity_distribution": severity_counts,
            "critical_alerts": len([a for a in active_alerts if a.severity == AlertSeverity.CRITICAL])
        }

# Initialize monitoring system
monitoring = MonitoringSystem()

# Create default alert rules
monitoring.create_alert_rule(
    "High Response Time",
    "response_time",
    "greater_than",
    1000.0,
    AlertSeverity.HIGH
)

monitoring.create_alert_rule(
    "High Error Rate",
    "error_rate",
    "greater_than",
    5.0,
    AlertSeverity.CRITICAL
)

monitoring.create_alert_rule(
    "Low Memory",
    "memory_usage",
    "less_than",
    20.0,
    AlertSeverity.MEDIUM
)

# Monitoring middleware
@app.middleware("http")
async def monitoring_middleware(request: Request, call_next):
    """Monitoring middleware"""
    start_time = time.time()
    
    # Generate request ID
    request_id = f"req_{int(time.time() * 1000)}"
    
    try:
        # Log request start
        monitoring.log_event(
            level=LogLevel.INFO,
            message=f"Request started: {request.method} {request.url.path}",
            service="api",
            endpoint=str(request.url.path),
            request_id=request_id
        )
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        end_time = time.time()
        duration_ms = (end_time - start_time) * 1000
        
        # Record metrics
        monitoring.record_metric(
            name="response_time",
            metric_type=MetricType.HISTOGRAM,
            value=duration_ms,
            labels={"endpoint": str(request.url.path), "method": request.method}
        )
        
        monitoring.record_metric(
            name="request_count",
            metric_type=MetricType.COUNTER,
            value=1,
            labels={"endpoint": str(request.url.path), "status_code": str(response.status_code)}
        )
        
        # Log request completion
        monitoring.log_event(
            level=LogLevel.INFO,
            message=f"Request completed: {request.method} {request.url.path} - {response.status_code}",
            service="api",
            endpoint=str(request.url.path),
            request_id=request_id,
            duration_ms=duration_ms
        )
        
        # Add monitoring headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
        
        return response
    
    except Exception as e:
        # Calculate duration for failed request
        end_time = time.time()
        duration_ms = (end_time - start_time) * 1000
        
        # Log error
        monitoring.log_event(
            level=LogLevel.ERROR,
            message=f"Request failed: {str(e)}",
            service="api",
            endpoint=str(request.url.path),
            request_id=request_id,
            duration_ms=duration_ms,
            error_details={"error": str(e), "type": type(e).__name__}
        )
        
        # Record error metric
        monitoring.record_metric(
            name="error_count",
            metric_type=MetricType.COUNTER,
            value=1,
            labels={"endpoint": str(request.url.path), "error_type": type(e).__name__}
        )
        
        raise

# API Endpoints
@app.post("/monitoring/metrics")
async def record_metric(name: str, metric_type: MetricType, value: float,
                       labels: Dict[str, str] = None):
    """Record a metric"""
    metric_id = monitoring.record_metric(name, metric_type, value, labels)
    return {"metric_id": metric_id, "message": "Metric recorded"}

@app.get("/monitoring/metrics")
async def get_metrics(metric_name: str = None, time_window_minutes: int = 60):
    """Get metrics summary"""
    return monitoring.get_metrics_summary(metric_name, time_window_minutes)

@app.post("/monitoring/logs")
async def log_event(level: LogLevel, message: str, service: str, endpoint: str = None,
                   user_id: str = None, request_id: str = None, duration_ms: float = None,
                   error_details: Dict[str, Any] = None, metadata: Dict[str, Any] = None):
    """Log an event"""
    monitoring.log_event(
        level, message, service, endpoint, user_id, request_id,
        duration_ms, error_details, metadata
    )
    return {"message": "Event logged"}

@app.get("/monitoring/logs")
async def get_logs(level: LogLevel = None, service: str = None,
                 time_window_minutes: int = 60):
    """Get logs summary"""
    return monitoring.get_logs_summary(level, service, time_window_minutes)

@app.post("/monitoring/traces")
async def create_trace(trace_id: str, span_id: str, operation_name: str,
                    service_name: str, parent_span_id: str = None,
                    tags: Dict[str, str] = None):
    """Create a trace span"""
    trace_span_id = monitoring.create_trace(
        trace_id, span_id, operation_name, service_name, parent_span_id, tags
    )
    return {"trace_span_id": trace_span_id, "message": "Trace created"}

@app.post("/monitoring/traces/{trace_span_id}/complete")
async def complete_trace(trace_span_id: str, status: TraceStatus = TraceStatus.COMPLETED,
                       logs: List[str] = None):
    """Complete a trace span"""
    success = monitoring.complete_trace(trace_span_id, status, logs)
    return {"success": success, "message": "Trace completed"}

@app.get("/monitoring/health/{service_name}")
async def get_health_check(service_name: str):
    """Get health check for service"""
    health_check = monitoring.health_check(service_name)
    return health_check.dict()

@app.get("/monitoring/alerts")
async def get_alerts():
    """Get alerts summary"""
    return monitoring.get_alerts_summary()

@app.post("/monitoring/alert-rules")
async def create_alert_rule(name: str, metric_name: str, condition: str,
                        threshold: float, severity: AlertSeverity):
    """Create alert rule"""
    rule_id = monitoring.create_alert_rule(name, metric_name, condition, threshold, severity)
    return {"rule_id": rule_id, "message": "Alert rule created"}

# Demo endpoints
@app.post("/demo/simulate-load")
async def simulate_load():
    """Simulate load for monitoring demonstration"""
    
    # Simulate multiple requests
    endpoints = ["/api/users", "/api/orders", "/api/products"]
    response_times = [150, 300, 800, 1200, 2000, 500, 100]
    
    for i in range(50):
        endpoint = endpoints[i % len(endpoints)]
        response_time = response_times[i % len(response_times)]
        
        # Record metrics
        monitoring.record_metric(
            name="response_time",
            metric_type=MetricType.HISTOGRAM,
            value=response_time,
            labels={"endpoint": endpoint, "method": "GET"}
        )
        
        monitoring.record_metric(
            name="request_count",
            metric_type=MetricType.COUNTER,
            value=1,
            labels={"endpoint": endpoint, "status_code": "200"}
        )
        
        # Simulate some errors
        if i % 10 == 0:
            monitoring.log_event(
                level=LogLevel.ERROR,
                message=f"Simulated error for {endpoint}",
                service="api",
                endpoint=endpoint,
                duration_ms=response_time,
                error_details={"error": "Simulated error", "code": 500}
            )
    
    return {
        "message": "Load simulation completed",
        "requests_simulated": 50,
        "metrics_recorded": len(monitoring.metrics),
        "logs_created": len(monitoring.logs)
    }

@app.post("/demo/generate-traces")
async def generate_traces():
    """Generate sample traces for demonstration"""
    
    trace_id = f"trace_{int(time.time())}"
    
    # Create parent span
    parent_span_id = monitoring.create_trace(
        trace_id, "span_1", "api_request", "user_service",
        tags={"user_id": "123", "operation": "get_user_profile"}
    )
    
    await asyncio.sleep(0.1)
    
    # Create child spans
    child_span_1 = monitoring.create_trace(
        trace_id, "span_2", "database_query", "user_service",
        parent_span_id="span_1",
        tags={"query": "SELECT * FROM users WHERE id = 123"}
    )
    
    await asyncio.sleep(0.05)
    monitoring.complete_trace(child_span_1, TraceStatus.COMPLETED, ["Query executed successfully"])
    
    child_span_2 = monitoring.create_trace(
        trace_id, "span_3", "cache_lookup", "user_service",
        parent_span_id="span_1",
        tags={"cache_key": "user_profile_123"}
    )
    
    await asyncio.sleep(0.02)
    monitoring.complete_trace(child_span_2, TraceStatus.COMPLETED, ["Cache hit"])
    
    # Complete parent span
    monitoring.complete_trace(parent_span_id, TraceStatus.COMPLETED, ["User profile retrieved"])
    
    return {
        "message": "Sample traces generated",
        "trace_id": trace_id,
        "spans_created": 3,
        "total_traces": len(monitoring.traces)
    }

@app.post("/demo/comprehensive-monitoring")
async def comprehensive_monitoring_demo():
    """Comprehensive monitoring demonstration"""
    
    # Simulate various monitoring scenarios
    scenarios = [
        {
            "name": "Normal Operation",
            "response_time": 150,
            "status_code": 200,
            "log_level": LogLevel.INFO
        },
        {
            "name": "Slow Response",
            "response_time": 1800,
            "status_code": 200,
            "log_level": LogLevel.WARNING
        },
        {
            "name": "Error Scenario",
            "response_time": 500,
            "status_code": 500,
            "log_level": LogLevel.ERROR
        },
        {
            "name": "Critical Error",
            "response_time": 200,
            "status_code": 503,
            "log_level": LogLevel.CRITICAL
        }
    ]
    
    for scenario in scenarios:
        # Record metrics
        monitoring.record_metric(
            name="response_time",
            metric_type=MetricType.HISTOGRAM,
            value=scenario["response_time"],
            labels={"scenario": scenario["name"]}
        )
        
        monitoring.record_metric(
            name="request_count",
            metric_type=MetricType.COUNTER,
            value=1,
            labels={"scenario": scenario["name"], "status_code": str(scenario["status_code"])}
        )
        
        # Log events
        monitoring.log_event(
            level=scenario["log_level"],
            message=f"Scenario: {scenario['name']} - Response time: {scenario['response_time']}ms",
            service="api",
            endpoint=f"/demo/{scenario['name'].lower().replace(' ', '_')}",
            duration_ms=scenario["response_time"],
            metadata={"scenario": scenario["name"], "status_code": scenario["status_code"]}
        )
        
        if scenario["log_level"] in [LogLevel.ERROR, LogLevel.CRITICAL]:
            monitoring.record_metric(
                name="error_count",
                metric_type=MetricType.COUNTER,
                value=1,
                labels={"scenario": scenario["name"]}
            )
    
    # Get health check
    health_check = monitoring.health_check("api_service")
    
    # Get summaries
    metrics_summary = monitoring.get_metrics_summary()
    logs_summary = monitoring.get_logs_summary()
    alerts_summary = monitoring.get_alerts_summary()
    
    return {
        "message": "Comprehensive monitoring demo completed",
        "scenarios_simulated": len(scenarios),
        "health_check": health_check.dict(),
        "metrics_summary": metrics_summary,
        "logs_summary": logs_summary,
        "alerts_summary": alerts_summary,
        "total_metrics": len(monitoring.metrics),
        "total_logs": len(monitoring.logs),
        "total_alerts": len(monitoring.alerts)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Monitoring & Observability",
        "metric_types": [t.value for t in MetricType],
        "log_levels": [l.value for l in LogLevel],
        "alert_severities": [s.value for s in AlertSeverity],
        "trace_statuses": [s.value for s in TraceStatus],
        "endpoints": {
            "metrics": {
                "record": "POST /monitoring/metrics",
                "get": "GET /monitoring/metrics"
            },
            "logs": {
                "record": "POST /monitoring/logs",
                "get": "GET /monitoring/logs"
            },
            "traces": {
                "create": "POST /monitoring/traces",
                "complete": "POST /monitoring/traces/{trace_span_id}/complete"
            },
            "health": {
                "check": "GET /monitoring/health/{service_name}"
            },
            "alerts": {
                "get": "GET /monitoring/alerts",
                "create_rule": "POST /monitoring/alert-rules"
            }
        },
        "demo": {
            "simulate_load": "/demo/simulate-load",
            "generate_traces": "/demo/generate-traces",
            "comprehensive": "/demo/comprehensive-monitoring"
        },
        "features": [
            "Metrics collection and aggregation",
            "Structured logging",
            "Distributed tracing",
            "Health checks",
            "Alert management",
            "Real-time monitoring",
            "Performance tracking",
            "Error tracking"
        ],
        "monitoring_concepts": {
            "observability": "Understanding system behavior from external signals",
            "metrics": "Numerical measurements of system behavior",
            "logs": "Timestamped records of discrete events",
            "traces": "Request paths through distributed systems",
            "alerts": "Automated notifications of issues"
        },
        "three_pillars": {
            "metrics": "Quantitative data about system performance",
            "logs": "Detailed event records for debugging",
            "traces": "Request flow visualization across services"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
