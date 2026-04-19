"""
Day 030 Solution: Performance Monitoring & Metrics
Demonstrates comprehensive monitoring, metrics collection, and performance tracking.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import time
import asyncio
import psutil
from collections import defaultdict, deque

app = FastAPI(
    title="Performance Monitoring & Metrics",
    description="Comprehensive monitoring and metrics collection system",
    version="1.0.0"
)

# Enums
class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class AlertLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

# Models
class Metric(BaseModel):
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime
    labels: Dict[str, str] = {}

class PerformanceMetric(BaseModel):
    endpoint: str
    method: str
    status_code: int
    response_time: float
    timestamp: datetime
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None

class SystemMetrics(BaseModel):
    cpu_percent: float
    memory_percent: float
    memory_available: int
    disk_usage: float
    active_connections: int
    timestamp: datetime

class Alert(BaseModel):
    id: str
    level: AlertLevel
    message: str
    metric_name: str
    threshold: float
    current_value: float
    timestamp: datetime
    resolved: bool = False

# Metrics Collection System
class MetricsCollector:
    def __init__(self):
        self.metrics = defaultdict(list)  # metric_name -> [values]
        self.counters = defaultdict(int)   # counter_name -> value
        self.gauges = defaultdict(float)   # gauge_name -> value
        self.histograms = defaultdict(lambda: defaultdict(int))  # histogram_name -> bucket -> count
        self.timers = defaultdict(deque)   # timer_name -> [response_times]
        self.performance_metrics = deque(maxlen=1000)  # Last 1000 performance metrics
        self.alerts = []
        self.next_alert_id = 1
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Dict[str, str] = None):
        """Increment counter metric"""
        self.counters[name] += value
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=MetricType.COUNTER,
            timestamp=datetime.now(),
            labels=labels or {}
        )
        
        self.metrics[name].append(metric)
    
    def set_gauge(self, name: str, value: float, labels: Dict[str, str] = None):
        """Set gauge metric"""
        self.gauges[name] = value
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=MetricType.GAUGE,
            timestamp=datetime.now(),
            labels=labels or {}
        )
        
        self.metrics[name].append(metric)
    
    def record_histogram(self, name: str, value: float, buckets: List[float] = None, labels: Dict[str, str] = None):
        """Record histogram metric"""
        if buckets is None:
            buckets = [0.1, 0.5, 1.0, 2.5, 5.0, 10.0]
        
        # Find appropriate bucket
        bucket = None
        for b in buckets:
            if value <= b:
                bucket = f"le_{b}"
                break
        
        if bucket is None:
            bucket = "le_inf"
        
        self.histograms[name][bucket] += 1
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=MetricType.HISTOGRAM,
            timestamp=datetime.now(),
            labels=labels or {}
        )
        
        self.metrics[name].append(metric)
    
    def record_timer(self, name: str, duration: float, labels: Dict[str, str] = None):
        """Record timer metric"""
        self.timers[name].append(duration)
        
        # Keep only last 1000 measurements
        if len(self.timers[name]) > 1000:
            self.timers[name].popleft()
        
        metric = Metric(
            name=name,
            value=duration,
            metric_type=MetricType.TIMER,
            timestamp=datetime.now(),
            labels=labels or {}
        )
        
        self.metrics[name].append(metric)
    
    def record_performance_metric(self, metric: PerformanceMetric):
        """Record performance metric"""
        self.performance_metrics.append(metric)
        
        # Record derived metrics
        self.record_timer(f"http_request_duration_{metric.endpoint}_{metric.method}", metric.response_time)
        self.increment_counter(f"http_requests_total_{metric.endpoint}_{metric.method}", labels={"status": str(metric.status_code)})
    
    def get_metric_summary(self, name: str, minutes: int = 5) -> Dict[str, Any]:
        """Get metric summary for the last N minutes"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        
        if name in self.metrics:
            recent_metrics = [m for m in self.metrics[name] if m.timestamp >= cutoff_time]
            
            if recent_metrics:
                values = [m.value for m in recent_metrics]
                return {
                    "name": name,
                    "count": len(values),
                    "min": min(values),
                    "max": max(values),
                    "avg": sum(values) / len(values),
                    "latest": values[-1] if values else None
                }
        
        return {"name": name, "count": 0}
    
    def get_timer_stats(self, name: str) -> Dict[str, Any]:
        """Get timer statistics"""
        if name in self.timers and self.timers[name]:
            durations = list(self.timers[name])
            
            return {
                "name": name,
                "count": len(durations),
                "min": min(durations),
                "max": max(durations),
                "avg": sum(durations) / len(durations),
                "p50": sorted(durations)[len(durations)//2],
                "p95": sorted(durations)[int(len(durations)*0.95)],
                "p99": sorted(durations)[int(len(durations)*0.99)]
            }
        
        return {"name": name, "count": 0}
    
    def create_alert(self, level: AlertLevel, message: str, metric_name: str, threshold: float, current_value: float):
        """Create alert"""
        alert = Alert(
            id=f"alert_{self.next_alert_id:06d}",
            level=level,
            message=message,
            metric_name=metric_name,
            threshold=threshold,
            current_value=current_value,
            timestamp=datetime.now()
        )
        
        self.alerts.append(alert)
        self.next_alert_id += 1
        
        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
        
        return alert

# System Monitor
class SystemMonitor:
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.monitoring = False
    
    async def start_monitoring(self):
        """Start system monitoring"""
        self.monitoring = True
        
        while self.monitoring:
            await self.collect_system_metrics()
            await asyncio.sleep(10)  # Collect every 10 seconds
    
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring = False
    
    async def collect_system_metrics(self):
        """Collect system metrics"""
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        self.metrics_collector.set_gauge("system_cpu_percent", cpu_percent)
        
        # Memory metrics
        memory = psutil.virtual_memory()
        self.metrics_collector.set_gauge("system_memory_percent", memory.percent)
        self.metrics_collector.set_gauge("system_memory_available", memory.available)
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        self.metrics_collector.set_gauge("system_disk_usage_percent", disk_percent)
        
        # Network connections
        connections = len(psutil.net_connections())
        self.metrics_collector.set_gauge("system_active_connections", connections)
        
        # Check for alerts
        if cpu_percent > 80:
            self.metrics_collector.create_alert(
                AlertLevel.WARNING,
                "High CPU usage detected",
                "system_cpu_percent",
                80.0,
                cpu_percent
            )
        
        if memory.percent > 85:
            self.metrics_collector.create_alert(
                AlertLevel.WARNING,
                "High memory usage detected",
                "system_memory_percent",
                85.0,
                memory.percent
            )
        
        if disk_percent > 90:
            self.metrics_collector.create_alert(
                AlertLevel.ERROR,
                "High disk usage detected",
                "system_disk_usage_percent",
                90.0,
                disk_percent
            )

# Performance Monitoring Middleware
class PerformanceMiddleware:
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
    
    async def __call__(self, request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # Record performance metric
        performance_metric = PerformanceMetric(
            endpoint=request.url.path,
            method=request.method,
            status_code=response.status_code,
            response_time=response_time,
            timestamp=datetime.now(),
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None
        )
        
        self.metrics_collector.record_performance_metric(performance_metric)
        
        # Add performance headers
        response.headers["X-Response-Time"] = f"{response_time:.3f}s"
        response.headers["X-Metrics-Endpoint"] = "/metrics"
        
        return response

# Initialize components
metrics_collector = MetricsCollector()
system_monitor = SystemMonitor(metrics_collector)
performance_middleware = PerformanceMiddleware(metrics_collector)

# Add middleware
app.middleware("http")(performance_middleware)

# Start system monitoring
@app.on_event("startup")
async def startup_event():
    """Start background monitoring"""
    asyncio.create_task(system_monitor.start_monitoring())

@app.on_event("shutdown")
async def shutdown_event():
    """Stop monitoring"""
    system_monitor.stop_monitoring()

# API Endpoints
@app.get("/metrics")
async def get_metrics():
    """Get all metrics"""
    metrics_summary = {}
    
    # Counters
    for name, value in metrics_collector.counters.items():
        metrics_summary[f"counter_{name}"] = value
    
    # Gauges
    for name, value in metrics_collector.gauges.items():
        metrics_summary[f"gauge_{name}"] = value
    
    # Timer stats
    for name in metrics_collector.timers:
        stats = metrics_collector.get_timer_stats(name)
        metrics_summary[f"timer_{name}"] = stats
    
    return {
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics_summary
    }

@app.get("/metrics/{metric_name}")
async def get_metric(metric_name: str, minutes: int = 5):
    """Get specific metric summary"""
    summary = metrics_collector.get_metric_summary(metric_name, minutes)
    return summary

@app.get("/metrics/performance")
async def get_performance_metrics(limit: int = 100):
    """Get recent performance metrics"""
    metrics = list(metrics_collector.performance_metrics)[-limit:]
    return {
        "metrics": [m.dict() for m in metrics],
        "total_count": len(metrics_collector.performance_metrics)
    }

@app.get("/metrics/system")
async def get_system_metrics():
    """Get current system metrics"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    connections = len(psutil.net_connections())
    
    system_metrics = SystemMetrics(
        cpu_percent=cpu_percent,
        memory_percent=memory.percent,
        memory_available=memory.available,
        disk_usage=(disk.used / disk.total) * 100,
        active_connections=connections,
        timestamp=datetime.now()
    )
    
    return system_metrics.dict()

@app.get("/alerts")
async def get_alerts(resolved: Optional[bool] = None, level: Optional[AlertLevel] = None):
    """Get alerts with optional filtering"""
    alerts = metrics_collector.alerts
    
    if resolved is not None:
        alerts = [a for a in alerts if a.resolved == resolved]
    
    if level is not None:
        alerts = [a for a in alerts if a.level == level]
    
    return {
        "alerts": [alert.dict() for alert in alerts[-50:]],  # Last 50 alerts
        "total_count": len(alerts)
    }

@app.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """Resolve an alert"""
    for alert in metrics_collector.alerts:
        if alert.id == alert_id:
            alert.resolved = True
            return {"message": f"Alert {alert_id} resolved"}
    
    raise HTTPException(status_code=404, detail="Alert not found")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    
    status = "healthy"
    if cpu_percent > 90 or memory.percent > 90:
        status = "degraded"
    
    return {
        "status": status,
        "timestamp": datetime.now().isoformat(),
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "version": "1.0.0"
    }

# Demo endpoints for testing
@app.get("/api/test/fast")
async def fast_endpoint():
    """Fast endpoint for testing"""
    return {"message": "Fast response", "timestamp": datetime.now()}

@app.get("/api/test/slow")
async def slow_endpoint():
    """Slow endpoint for testing"""
    await asyncio.sleep(0.5)  # Simulate slow operation
    return {"message": "Slow response", "timestamp": datetime.now()}

@app.get("/api/test/error")
async def error_endpoint():
    """Error endpoint for testing"""
    raise HTTPException(status_code=500, detail="Test error")

@app.post("/api/test/load")
async def load_test_endpoint(items: int = 100):
    """Load test endpoint"""
    # Simulate CPU load
    result = sum(i * i for i in range(items))
    return {"message": "Load test completed", "result": result, "items": items}

# Demo endpoint
@app.post("/demo/generate-load")
async def generate_load(duration_seconds: int = 60):
    """Generate load for testing metrics"""
    
    async def load_generator():
        end_time = time.time() + duration_seconds
        
        while time.time() < end_time:
            # Generate different types of requests
            await fast_endpoint()
            await asyncio.sleep(0.1)
            
            await slow_endpoint()
            await asyncio.sleep(0.2)
            
            metrics_collector.increment_counter("demo_requests")
            metrics_collector.set_gauge("demo_load_active", 1)
        
        metrics_collector.set_gauge("demo_load_active", 0)
    
    # Start load generation in background
    asyncio.create_task(load_generator())
    
    return {
        "message": f"Load generation started for {duration_seconds} seconds",
        "endpoints": [
            "/api/test/fast",
            "/api/test/slow",
            "/api/test/load"
        ],
        "monitoring": {
            "metrics": "/metrics",
            "performance": "/metrics/performance",
            "system": "/metrics/system",
            "alerts": "/alerts"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Performance Monitoring & Metrics",
        "features": [
            "Real-time metrics collection",
            "Performance monitoring",
            "System resource monitoring",
            "Alert generation",
            "Custom metrics (counters, gauges, histograms, timers)",
            "Health checks"
        ],
        "endpoints": {
            "metrics": "/metrics",
            "specific_metric": "/metrics/{metric_name}",
            "performance": "/metrics/performance",
            "system": "/metrics/system",
            "alerts": "/alerts",
            "health": "/health"
        },
        "demo": {
            "generate_load": "/demo/generate-load",
            "test_endpoints": [
                "/api/test/fast",
                "/api/test/slow", 
                "/api/test/error",
                "/api/test/load"
            ]
        },
        "metric_types": [t.value for t in MetricType],
        "alert_levels": [l.value for l in AlertLevel],
        "monitoring": {
            "system_resources": "CPU, memory, disk, network",
            "application_metrics": "Response times, request counts",
            "custom_metrics": "Business logic metrics",
            "alerts": "Threshold-based alerting"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
