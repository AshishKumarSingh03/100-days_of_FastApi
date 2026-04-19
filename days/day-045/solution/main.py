"""
Day 045 Solution: Advanced Logging & Monitoring
Demonstrates comprehensive logging and monitoring strategies.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import uuid

app = FastAPI(
    title="Advanced Logging & Monitoring",
    description="Comprehensive logging and monitoring demonstration",
    version="1.0.0"
)

# Enums
class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class LogCategory(str, Enum):
    APPLICATION = "application"
    SECURITY = "security"
    PERFORMANCE = "performance"
    BUSINESS = "business"
    SYSTEM = "system"

class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

# Models
class LogEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    level: LogLevel
    category: LogCategory
    message: str
    context: Dict[str, Any] = {}
    request_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    duration_ms: Optional[float] = None
    error_trace: Optional[str] = None

class Metric(BaseModel):
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime = Field(default_factory=datetime.now)
    tags: Dict[str, str] = {}
    unit: Optional[str] = None
    description: Optional[str] = None

class Alert(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    severity: AlertSeverity
    metric_name: str
    condition: str
    threshold: float
    current_value: float
    timestamp: datetime = Field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None

class Dashboard(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    widgets: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

# Advanced Logger
class AdvancedLogger:
    def __init__(self):
        self.logs = []
        self.max_logs = 10000
        self.log_filters = {}
        self.log_subscriptions = []
        self.log_stats = {
            "total_logs": 0,
            "by_level": {},
            "by_category": {},
            "error_rate": 0.0
        }
    
    async def log(self, level: LogLevel, category: LogCategory, message: str,
                  context: Dict[str, Any] = None, request: Request = None,
                  duration_ms: float = None, error_trace: str = None):
        """Log an event with full context"""
        
        log_entry = LogEntry(
            level=level,
            category=category,
            message=message,
            context=context or {},
            request_id=getattr(request.state, 'request_id', None) if request else None,
            user_id=getattr(request.state, 'user_id', None) if request else None,
            session_id=getattr(request.state, 'session_id', None) if request else None,
            ip_address=self._get_client_ip(request) if request else None,
            user_agent=request.headers.get("user-agent") if request else None,
            duration_ms=duration_ms,
            error_trace=error_trace
        )
        
        self.logs.append(log_entry)
        self._maintain_log_limit()
        self._update_stats(log_entry)
        
        # Notify subscribers
        await self._notify_subscribers(log_entry)
        
        return log_entry
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        if not request:
            return "unknown"
        
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def _maintain_log_limit(self):
        """Maintain maximum log limit"""
        if len(self.logs) > self.max_logs:
            self.logs = self.logs[-self.max_logs:]
    
    def _update_stats(self, log_entry: LogEntry):
        """Update log statistics"""
        self.log_stats["total_logs"] += 1
        
        # Update by level
        level_key = log_entry.level.value
        self.log_stats["by_level"][level_key] = self.log_stats["by_level"].get(level_key, 0) + 1
        
        # Update by category
        category_key = log_entry.category.value
        self.log_stats["by_category"][category_key] = self.log_stats["by_category"].get(category_key, 0) + 1
        
        # Update error rate (last 1000 logs)
        recent_logs = self.logs[-1000:]
        error_count = len([l for l in recent_logs if l.level in [LogLevel.ERROR, LogLevel.CRITICAL]])
        self.log_stats["error_rate"] = error_count / len(recent_logs) if recent_logs else 0
    
    async def _notify_subscribers(self, log_entry: LogEntry):
        """Notify log subscribers"""
        for subscription in self.log_subscriptions:
            if self._matches_subscription(log_entry, subscription):
                try:
                    # In real implementation, send to webhook or WebSocket
                    pass
                except:
                    pass
    
    def _matches_subscription(self, log_entry: LogEntry, subscription: Dict[str, Any]) -> bool:
        """Check if log entry matches subscription criteria"""
        if "level" in subscription and log_entry.level != subscription["level"]:
            return False
        
        if "category" in subscription and log_entry.category != subscription["category"]:
            return False
        
        if "message_pattern" in subscription:
            import re
            pattern = subscription["message_pattern"]
            if not re.search(pattern, log_entry.message, re.IGNORECASE):
                return False
        
        return True
    
    def query_logs(self, level: Optional[LogLevel] = None, category: Optional[LogCategory] = None,
                   start_time: Optional[datetime] = None, end_time: Optional[datetime] = None,
                   search: Optional[str] = None, limit: int = 100) -> List[LogEntry]:
        """Query logs with filters"""
        
        filtered_logs = self.logs
        
        # Apply filters
        if level:
            filtered_logs = [log for log in filtered_logs if log.level == level]
        
        if category:
            filtered_logs = [log for log in filtered_logs if log.category == category]
        
        if start_time:
            filtered_logs = [log for log in filtered_logs if log.timestamp >= start_time]
        
        if end_time:
            filtered_logs = [log for log in filtered_logs if log.timestamp <= end_time]
        
        if search:
            search_lower = search.lower()
            filtered_logs = [log for log in filtered_logs 
                           if search_lower in log.message.lower() or 
                           search_lower in json.dumps(log.context).lower()]
        
        # Return most recent logs
        return filtered_logs[-limit:]
    
    def subscribe(self, criteria: Dict[str, Any]) -> str:
        """Subscribe to log notifications"""
        subscription_id = str(uuid.uuid4())
        subscription = {
            "id": subscription_id,
            "criteria": criteria,
            "created_at": datetime.now()
        }
        self.log_subscriptions.append(subscription)
        return subscription_id
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        return self.log_stats.copy()

# Metrics Collector
class MetricsCollector:
    def __init__(self):
        self.metrics = {}
        self.counters = {}
        self.gauges = {}
        self.histograms = {}
        self.timers = {}
    
    def increment_counter(self, name: str, value: float = 1.0, tags: Dict[str, str] = None):
        """Increment counter metric"""
        key = self._make_key(name, tags)
        self.counters[key] = self.counters.get(key, 0) + value
        
        metric = Metric(
            name=name,
            value=self.counters[key],
            metric_type=MetricType.COUNTER,
            tags=tags or {},
            unit="count"
        )
        self._store_metric(key, metric)
    
    def set_gauge(self, name: str, value: float, tags: Dict[str, str] = None):
        """Set gauge metric"""
        key = self._make_key(name, tags)
        self.gauges[key] = value
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=MetricType.GAUGE,
            tags=tags or {}
        )
        self._store_metric(key, metric)
    
    def record_histogram(self, name: str, value: float, tags: Dict[str, str] = None):
        """Record histogram metric"""
        key = self._make_key(name, tags)
        if key not in self.histograms:
            self.histograms[key] = []
        
        self.histograms[key].append(value)
        
        # Keep only last 1000 values
        if len(self.histograms[key]) > 1000:
            self.histograms[key] = self.histograms[key][-1000:]
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=MetricType.HISTOGRAM,
            tags=tags or {}
        )
        self._store_metric(key, metric)
    
    def record_timer(self, name: str, duration_ms: float, tags: Dict[str, str] = None):
        """Record timer metric"""
        key = self._make_key(name, tags)
        if key not in self.timers:
            self.timers[key] = []
        
        self.timers[key].append(duration_ms)
        
        # Keep only last 1000 values
        if len(self.timers[key]) > 1000:
            self.timers[key] = self.timers[key][-1000:]
        
        metric = Metric(
            name=name,
            value=duration_ms,
            metric_type=MetricType.TIMER,
            tags=tags or {},
            unit="ms"
        )
        self._store_metric(key, metric)
    
    def _make_key(self, name: str, tags: Dict[str, str] = None) -> str:
        """Make metric key with tags"""
        if not tags:
            return name
        
        tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
        return f"{name}{{{tag_str}}}"
    
    def _store_metric(self, key: str, metric: Metric):
        """Store metric"""
        if key not in self.metrics:
            self.metrics[key] = []
        
        self.metrics[key].append(metric)
        
        # Keep only last 1000 metrics
        if len(self.metrics[key]) > 1000:
            self.metrics[key] = self.metrics[key][-1000:]
    
    def get_metrics(self, name: Optional[str] = None, tags: Dict[str, str] = None) -> List[Metric]:
        """Get metrics with optional filtering"""
        if name:
            # Find matching keys
            matching_keys = [k for k in self.metrics.keys() if k.startswith(name)]
            if tags:
                tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
                matching_keys = [k for k in matching_keys if tag_str in k]
            
            metrics = []
            for key in matching_keys:
                metrics.extend(self.metrics[key])
            
            return sorted(metrics, key=lambda m: m.timestamp, reverse=True)
        
        # Return all metrics
        all_metrics = []
        for metric_list in self.metrics.values():
            all_metrics.extend(metric_list)
        
        return sorted(all_metrics, key=lambda m: m.timestamp, reverse=True)[:1000]
    
    def get_histogram_stats(self, name: str, tags: Dict[str, str] = None) -> Dict[str, float]:
        """Get histogram statistics"""
        key = self._make_key(name, tags)
        values = self.histograms.get(key, [])
        
        if not values:
            return {}
        
        sorted_values = sorted(values)
        count = len(sorted_values)
        
        return {
            "count": count,
            "min": sorted_values[0],
            "max": sorted_values[-1],
            "mean": sum(sorted_values) / count,
            "p50": sorted_values[int(count * 0.5)],
            "p95": sorted_values[int(count * 0.95)],
            "p99": sorted_values[int(count * 0.99)]
        }
    
    def get_timer_stats(self, name: str, tags: Dict[str, str] = None) -> Dict[str, float]:
        """Get timer statistics"""
        return self.get_histogram_stats(name, tags)

# Alert Manager
class AlertManager:
    def __init__(self):
        self.alerts = []
        self.alert_rules = {}
        self.alert_subscriptions = []
    
    def add_alert_rule(self, name: str, metric_name: str, condition: str, 
                      threshold: float, severity: AlertSeverity):
        """Add alert rule"""
        rule = {
            "id": str(uuid.uuid4()),
            "name": name,
            "metric_name": metric_name,
            "condition": condition,
            "threshold": threshold,
            "severity": severity,
            "enabled": True,
            "created_at": datetime.now()
        }
        
        self.alert_rules[name] = rule
        return rule
    
    def check_alerts(self, metrics: List[Metric]):
        """Check metrics against alert rules"""
        for rule in self.alert_rules.values():
            if not rule["enabled"]:
                continue
            
            matching_metrics = [m for m in metrics if m.name == rule["metric_name"]]
            
            for metric in matching_metrics:
                if self._evaluate_condition(metric.value, rule["condition"], rule["threshold"]):
                    # Create alert
                    alert = Alert(
                        name=rule["name"],
                        description=f"Metric {rule['metric_name']} {rule['condition']} {rule['threshold']}",
                        severity=rule["severity"],
                        metric_name=rule["metric_name"],
                        condition=rule["condition"],
                        threshold=rule["threshold"],
                        current_value=metric.value
                    )
                    
                    self.alerts.append(alert)
                    self._notify_alert_subscribers(alert)
    
    def _evaluate_condition(self, value: float, condition: str, threshold: float) -> bool:
        """Evaluate alert condition"""
        if condition == ">":
            return value > threshold
        elif condition == "<":
            return value < threshold
        elif condition == ">=":
            return value >= threshold
        elif condition == "<=":
            return value <= threshold
        elif condition == "==":
            return value == threshold
        elif condition == "!=":
            return value != threshold
        
        return False
    
    def _notify_alert_subscribers(self, alert: Alert):
        """Notify alert subscribers"""
        for subscription in self.alert_subscriptions:
            # In real implementation, send to webhook, email, Slack, etc.
            pass
    
    def get_active_alerts(self) -> List[Alert]:
        """Get active (unresolved) alerts"""
        return [alert for alert in self.alerts if not alert.resolved]
    
    def resolve_alert(self, alert_id: str, acknowledged_by: str):
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                alert.resolved_at = datetime.now()
                alert.acknowledged_by = acknowledged_by
                return True
        
        return False

# Initialize components
logger = AdvancedLogger()
metrics_collector = MetricsCollector()
alert_manager = AlertManager()

# Add default alert rules
alert_manager.add_alert_rule("High Error Rate", "error_rate", ">", 5.0, AlertSeverity.WARNING)
alert_manager.add_alert_rule("Critical Error Rate", "error_rate", ">", 10.0, AlertSeverity.CRITICAL)
alert_manager.add_alert_rule("Slow Response Time", "response_time", ">", 1000.0, AlertSeverity.WARNING)

# Middleware for logging
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Logging middleware"""
    start_time = datetime.now()
    
    # Generate request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    try:
        response = await call_next(request)
        
        # Calculate duration
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        # Log request
        await logger.log(
            level=LogLevel.INFO,
            category=LogCategory.APPLICATION,
            message=f"{request.method} {request.url.path} - {response.status_code}",
            context={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "user_agent": request.headers.get("user-agent"),
                "content_length": response.headers.get("content-length")
            },
            request=request,
            duration_ms=duration_ms
        )
        
        # Record metrics
        metrics_collector.increment_counter("http_requests", tags={
            "method": request.method,
            "status": str(response.status_code)
        })
        
        metrics_collector.record_timer("response_time", duration_ms, tags={
            "method": request.method,
            "path": request.url.path
        })
        
        # Check alerts
        metrics = metrics_collector.get_metrics()
        alert_manager.check_alerts(metrics)
        
        return response
    
    except Exception as e:
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        # Log error
        await logger.log(
            level=LogLevel.ERROR,
            category=LogCategory.APPLICATION,
            message=f"Request failed: {str(e)}",
            context={
                "method": request.method,
                "path": request.url.path,
                "error": str(e)
            },
            request=request,
            duration_ms=duration_ms,
            error_trace=str(e)
        )
        
        # Record error metrics
        metrics_collector.increment_counter("http_errors", tags={
            "method": request.method,
            "path": request.url.path
        })
        
        raise

# API Endpoints
@app.post("/logs")
async def create_log(level: LogLevel, category: LogCategory, message: str,
                    context: Dict[str, Any] = None, request_id: str = None,
                    user_id: str = None, duration_ms: float = None):
    """Create log entry"""
    log_entry = await logger.log(
        level=level,
        category=category,
        message=message,
        context=context,
        duration_ms=duration_ms
    )
    
    return {"log_id": log_entry.id, "message": "Log created successfully"}

@app.get("/logs")
async def query_logs(level: Optional[LogLevel] = None, category: Optional[LogCategory] = None,
                   start_time: Optional[datetime] = None, end_time: Optional[datetime] = None,
                   search: Optional[str] = None, limit: int = 100):
    """Query logs"""
    logs = logger.query_logs(level, category, start_time, end_time, search, limit)
    return {"logs": [log.dict() for log in logs], "total": len(logs)}

@app.get("/logs/stats")
async def get_log_stats():
    """Get logging statistics"""
    return logger.get_stats()

@app.post("/metrics/counter")
async def increment_counter(name: str, value: float = 1.0, tags: Dict[str, str] = None):
    """Increment counter metric"""
    metrics_collector.increment_counter(name, value, tags)
    return {"message": f"Counter {name} incremented by {value}"}

@app.post("/metrics/gauge")
async def set_gauge(name: str, value: float, tags: Dict[str, str] = None):
    """Set gauge metric"""
    metrics_collector.set_gauge(name, value, tags)
    return {"message": f"Gauge {name} set to {value}"}

@app.post("/metrics/histogram")
async def record_histogram(name: str, value: float, tags: Dict[str, str] = None):
    """Record histogram metric"""
    metrics_collector.record_histogram(name, value, tags)
    return {"message": f"Histogram {name} recorded value {value}"}

@app.post("/metrics/timer")
async def record_timer(name: str, duration_ms: float, tags: Dict[str, str] = None):
    """Record timer metric"""
    metrics_collector.record_timer(name, duration_ms, tags)
    return {"message": f"Timer {name} recorded {duration_ms}ms"}

@app.get("/metrics")
async def get_metrics(name: Optional[str] = None, tags: Dict[str, str] = None):
    """Get metrics"""
    metrics = metrics_collector.get_metrics(name, tags)
    return {"metrics": [metric.dict() for metric in metrics]}

@app.get("/metrics/histogram/{name}/stats")
async def get_histogram_stats(name: str, tags: Dict[str, str] = None):
    """Get histogram statistics"""
    stats = metrics_collector.get_histogram_stats(name, tags)
    return {"name": name, "stats": stats}

@app.get("/alerts")
async def get_alerts(active_only: bool = False):
    """Get alerts"""
    alerts = alert_manager.get_active_alerts() if active_only else alert_manager.alerts
    return {"alerts": [alert.dict() for alert in alerts[-100:]]}

@app.post("/alerts/rules")
async def add_alert_rule(name: str, metric_name: str, condition: str, 
                       threshold: float, severity: AlertSeverity):
    """Add alert rule"""
    rule = alert_manager.add_alert_rule(name, metric_name, condition, threshold, severity)
    return rule

# Demo endpoints
@app.post("/demo/generate-logs")
async def generate_demo_logs():
    """Generate demo logs"""
    
    log_levels = [LogLevel.DEBUG, LogLevel.INFO, LogLevel.WARNING, LogLevel.ERROR, LogLevel.CRITICAL]
    categories = list(LogCategory)
    
    messages = [
        "User logged in successfully",
        "Database connection established",
        "API request processed",
        "Cache miss for key",
        "Authentication failed",
        "Database query timeout",
        "Memory usage high",
        "Disk space low",
        "Network connection lost",
        "Service restarted"
    ]
    
    generated_logs = []
    
    for i in range(50):
        level = log_levels[i % len(log_levels)]
        category = categories[i % len(categories)]
        message = messages[i % len(messages)]
        
        log_entry = await logger.log(
            level=level,
            category=category,
            message=f"Demo log #{i+1}: {message}",
            context={
                "demo": True,
                "iteration": i + 1,
                "random_data": f"data_{i}"
            },
            duration_ms=100 + (i % 500)
        )
        
        generated_logs.append(log_entry.dict())
    
    return {
        "message": f"Generated {len(generated_logs)} demo logs",
        "logs": generated_logs[:10],  # Show first 10
        "total_generated": len(generated_logs)
    }

@app.post("/demo/generate-metrics")
async def generate_demo_metrics():
    """Generate demo metrics"""
    
    # Generate counter metrics
    for i in range(10):
        metrics_collector.increment_counter("demo_counter", i + 1, {"source": "demo"})
    
    # Generate gauge metrics
    metrics_collector.set_gauge("cpu_usage", 45.5 + (i % 20), {"host": "server1"})
    metrics_collector.set_gauge("memory_usage", 67.2 + (i % 15), {"host": "server1"})
    
    # Generate histogram metrics
    for i in range(20):
        response_time = 50 + (i % 200)
        metrics_collector.record_histogram("response_times", response_time, {"endpoint": "/api/demo"})
    
    # Generate timer metrics
    for i in range(15):
        duration = 10 + (i % 100)
        metrics_collector.record_timer("processing_time", duration, {"task": "demo_task"})
    
    return {
        "message": "Generated demo metrics",
        "metrics_created": {
            "counters": 10,
            "gauges": 2,
            "histograms": 20,
            "timers": 15
        }
    }

@app.post("/demo/test-alerts")
async def test_alert_system():
    """Test alert system"""
    
    # Generate metrics that should trigger alerts
    metrics_collector.set_gauge("error_rate", 7.5, {"service": "api"})  # Should trigger warning
    metrics_collector.set_gauge("response_time", 1500.0, {"endpoint": "/slow"})  # Should trigger warning
    
    # Check alerts
    metrics = metrics_collector.get_metrics()
    alert_manager.check_alerts(metrics)
    
    active_alerts = alert_manager.get_active_alerts()
    
    return {
        "message": "Alert system tested",
        "active_alerts": len(active_alerts),
        "alerts": [alert.dict() for alert in active_alerts]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Logging & Monitoring",
        "log_levels": [level.value for level in LogLevel],
        "log_categories": [category.value for category in LogCategory],
        "metric_types": [mtype.value for mtype in MetricType],
        "alert_severities": [severity.value for severity in AlertSeverity],
        "endpoints": {
            "logs": {
                "create": "POST /logs",
                "query": "GET /logs",
                "stats": "GET /logs/stats"
            },
            "metrics": {
                "counter": "POST /metrics/counter",
                "gauge": "POST /metrics/gauge",
                "histogram": "POST /metrics/histogram",
                "timer": "POST /metrics/timer",
                "list": "GET /metrics",
                "histogram_stats": "GET /metrics/histogram/{name}/stats"
            },
            "alerts": {
                "list": "GET /alerts",
                "add_rule": "POST /alerts/rules"
            }
        },
        "demo": {
            "generate_logs": "/demo/generate-logs",
            "generate_metrics": "/demo/generate-metrics",
            "test_alerts": "/demo/test-alerts"
        },
        "features": [
            "Structured logging",
            "Log filtering and search",
            "Metrics collection",
            "Alert management",
            "Real-time monitoring",
            "Performance tracking",
            "Error tracking",
            "Dashboard integration"
        ],
        "monitoring_concepts": {
            "structured_logging": "Logs with consistent format and context",
            "metrics_collection": "Numerical data over time",
            "alerting": "Automatic notification on thresholds",
            "observability": "Understanding system behavior"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
