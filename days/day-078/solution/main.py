"""
Day 078 Solution: Advanced API Performance Monitoring
Demonstrates sophisticated performance monitoring and optimization.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Performance Monitoring",
    description="Sophisticated performance monitoring and optimization demonstration",
    version="1.0.0"
)

# Enums
class MetricType(str, Enum):
    RESPONSE_TIME = "response_time"
    THROUGHPUT = "throughput"
    ERROR_RATE = "error_rate"
    CPU_USAGE = "cpu_usage"
    MEMORY_USAGE = "memory_usage"
    DATABASE_QUERIES = "database_queries"

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class OptimizationType(str, Enum):
    CACHING = "caching"
    DATABASE = "database"
    CODE = "code"
    INFRASTRUCTURE = "infrastructure"

# Models
class PerformanceMetric(BaseModel):
    id: str
    metric_type: MetricType
    value: float
    unit: str
    timestamp: datetime = Field(default_factory=datetime.now)
    endpoint: str
    method: str
    status_code: Optional[int] = None
    tags: Dict[str, str] = {}

class PerformanceAlert(BaseModel):
    id: str
    metric_type: MetricType
    severity: AlertSeverity
    threshold: float
    current_value: float
    message: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None

class PerformanceReport(BaseModel):
    id: str
    title: str
    time_range: str
    metrics: List[Dict[str, Any]]
    summary: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    created_at: datetime = Field(default_factory=datetime.now)

class OptimizationSuggestion(BaseModel):
    id: str
    optimization_type: OptimizationType
    title: str
    description: str
    impact_score: float
    effort_score: float
    implementation_steps: List[str]
    created_at: datetime = Field(default_factory=datetime.now)

# Performance Monitor Manager
class PerformanceMonitorManager:
    def __init__(self):
        self.metrics = []
        self.alerts = {}
        self.reports = {}
        self.optimizations = {}
        self.next_metric_id = 1
        self.next_alert_id = 1
        self.next_report_id = 1
        self.next_optimization_id = 1
        
        # Initialize default alerts
        self._initialize_default_alerts()
    
    def _initialize_default_alerts(self):
        """Initialize default performance alerts"""
        default_alerts = [
            {
                "metric_type": MetricType.RESPONSE_TIME,
                "severity": AlertSeverity.HIGH,
                "threshold": 1000.0,
                "message": "Response time exceeds 1000ms"
            },
            {
                "metric_type": MetricType.ERROR_RATE,
                "severity": AlertSeverity.HIGH,
                "threshold": 5.0,
                "message": "Error rate exceeds 5%"
            },
            {
                "metric_type": MetricType.CPU_USAGE,
                "severity": AlertSeverity.MEDIUM,
                "threshold": 80.0,
                "message": "CPU usage exceeds 80%"
            },
            {
                "metric_type": MetricType.MEMORY_USAGE,
                "severity": AlertSeverity.MEDIUM,
                "threshold": 85.0,
                "message": "Memory usage exceeds 85%"
            }
        ]
        
        for alert_config in default_alerts:
            self.create_alert(**alert_config)
    
    def record_metric(self, metric_type: MetricType, value: float, unit: str,
                     endpoint: str, method: str, status_code: int = None,
                     tags: Dict[str, str] = None) -> str:
        """Record performance metric"""
        metric_id = f"metric_{self.next_metric_id:06d}"
        self.next_metric_id += 1
        
        metric = PerformanceMetric(
            id=metric_id,
            metric_type=metric_type,
            value=value,
            unit=unit,
            endpoint=endpoint,
            method=method,
            status_code=status_code,
            tags=tags or {}
        )
        
        self.metrics.append(metric)
        
        # Check alerts
        self._check_alerts(metric)
        
        return metric_id
    
    def create_alert(self, metric_type: MetricType, severity: AlertSeverity,
                     threshold: float, message: str) -> str:
        """Create performance alert"""
        alert_id = f"alert_{self.next_alert_id:06d}"
        self.next_alert_id += 1
        
        alert = PerformanceAlert(
            id=alert_id,
            metric_type=metric_type,
            severity=severity,
            threshold=threshold,
            message=message
        )
        
        self.alerts[alert_id] = alert
        return alert_id
    
    def _check_alerts(self, metric: PerformanceMetric):
        """Check if any alerts are triggered"""
        for alert in self.alerts.values():
            if not alert.is_active or alert.metric_type != metric.metric_type:
                continue
            
            # Check threshold
            should_trigger = False
            
            if alert.metric_type in [MetricType.RESPONSE_TIME, MetricType.ERROR_RATE, 
                                   MetricType.CPU_USAGE, MetricType.MEMORY_USAGE]:
                should_trigger = metric.value > alert.threshold
            else:
                # For other metrics, we might have different logic
                should_trigger = metric.value > alert.threshold
            
            if should_trigger:
                alert.current_value = metric.value
                alert.is_active = True
                print(f"ALERT TRIGGERED: {alert.message} - Current: {metric.value}{metric.unit}")
    
    def get_metrics_by_time_range(self, metric_type: MetricType, 
                               time_range_hours: int = 24) -> List[PerformanceMetric]:
        """Get metrics within time range"""
        cutoff_time = datetime.now() - timedelta(hours=time_range_hours)
        
        return [
            metric for metric in self.metrics
            if metric.metric_type == metric_type and metric.timestamp > cutoff_time
        ]
    
    def get_performance_summary(self, time_range_hours: int = 24) -> Dict[str, Any]:
        """Get performance summary for time range"""
        cutoff_time = datetime.now() - timedelta(hours=time_range_hours)
        recent_metrics = [m for m in self.metrics if m.timestamp > cutoff_time]
        
        # Group by metric type
        metrics_by_type = {}
        for metric in recent_metrics:
            if metric.metric_type not in metrics_by_type:
                metrics_by_type[metric.metric_type] = []
            metrics_by_type[metric.metric_type].append(metric)
        
        summary = {}
        
        for metric_type, metrics in metrics_by_type.items():
            values = [m.value for m in metrics]
            
            if values:
                summary[metric_type.value] = {
                    "count": len(values),
                    "average": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                    "latest": values[-1] if values else 0,
                    "unit": metrics[0].unit if metrics else ""
                }
        
        # Calculate overall performance score
        performance_score = self._calculate_performance_score(summary)
        
        return {
            "time_range_hours": time_range_hours,
            "summary": summary,
            "performance_score": performance_score,
            "total_metrics": len(recent_metrics),
            "active_alerts": len([a for a in self.alerts.values() if a.is_active])
        }
    
    def _calculate_performance_score(self, summary: Dict[str, Any]) -> float:
        """Calculate overall performance score"""
        score = 100.0
        
        # Response time impact
        if "response_time" in summary:
            avg_response_time = summary["response_time"]["average"]
            if avg_response_time > 1000:
                score -= 30
            elif avg_response_time > 500:
                score -= 15
            elif avg_response_time > 200:
                score -= 5
        
        # Error rate impact
        if "error_rate" in summary:
            avg_error_rate = summary["error_rate"]["average"]
            if avg_error_rate > 10:
                score -= 40
            elif avg_error_rate > 5:
                score -= 20
            elif avg_error_rate > 1:
                score -= 10
        
        # CPU usage impact
        if "cpu_usage" in summary:
            avg_cpu = summary["cpu_usage"]["average"]
            if avg_cpu > 90:
                score -= 20
            elif avg_cpu > 80:
                score -= 10
            elif avg_cpu > 70:
                score -= 5
        
        # Memory usage impact
        if "memory_usage" in summary:
            avg_memory = summary["memory_usage"]["average"]
            if avg_memory > 90:
                score -= 20
            elif avg_memory > 85:
                score -= 10
            elif avg_memory > 80:
                score -= 5
        
        return max(0, score)
    
    def generate_optimization_suggestions(self) -> List[OptimizationSuggestion]:
        """Generate performance optimization suggestions"""
        suggestions = []
        
        # Get recent metrics
        recent_metrics = [m for m in self.metrics if m.timestamp > datetime.now() - timedelta(hours=24)]
        
        # Analyze response times
        response_time_metrics = [m for m in recent_metrics if m.metric_type == MetricType.RESPONSE_TIME]
        if response_time_metrics:
            avg_response_time = sum(m.value for m in response_time_metrics) / len(response_time_metrics)
            
            if avg_response_time > 500:
                suggestions.append(OptimizationSuggestion(
                    id=f"opt_{self.next_optimization_id:06d}",
                    optimization_type=OptimizationType.CACHING,
                    title="Implement Response Caching",
                    description="Add caching layer to reduce response times",
                    impact_score=8.0,
                    effort_score=5.0,
                    implementation_steps=[
                        "Identify cacheable endpoints",
                        "Implement Redis cache",
                        "Add cache headers",
                        "Monitor cache hit rates"
                    ]
                ))
                self.next_optimization_id += 1
        
        # Analyze error rates
        error_rate_metrics = [m for m in recent_metrics if m.metric_type == MetricType.ERROR_RATE]
        if error_rate_metrics:
            avg_error_rate = sum(m.value for m in error_rate_metrics) / len(error_rate_metrics)
            
            if avg_error_rate > 5:
                suggestions.append(OptimizationSuggestion(
                    id=f"opt_{self.next_optimization_id:06d}",
                    optimization_type=OptimizationType.CODE,
                    title="Improve Error Handling",
                    description="Reduce error rate through better error handling and validation",
                    impact_score=7.0,
                    effort_score=4.0,
                    implementation_steps=[
                        "Add input validation",
                        "Improve exception handling",
                        "Add circuit breakers",
                        "Implement retry logic"
                    ]
                ))
                self.next_optimization_id += 1
        
        # Analyze database queries
        db_metrics = [m for m in recent_metrics if m.metric_type == MetricType.DATABASE_QUERIES]
        if db_metrics:
            avg_db_queries = sum(m.value for m in db_metrics) / len(db_metrics)
            
            if avg_db_queries > 10:
                suggestions.append(OptimizationSuggestion(
                    id=f"opt_{self.next_optimization_id:06d}",
                    optimization_type=OptimizationType.DATABASE,
                    title="Optimize Database Queries",
                    description="Reduce database query count and improve performance",
                    impact_score=9.0,
                    effort_score=6.0,
                    implementation_steps=[
                        "Add database indexes",
                        "Optimize slow queries",
                        "Implement query batching",
                        "Add connection pooling"
                    ]
                ))
                self.next_optimization_id += 1
        
        return suggestions
    
    def create_performance_report(self, title: str, time_range: str) -> str:
        """Create performance report"""
        report_id = f"report_{self.next_report_id:06d}"
        self.next_report_id += 1
        
        # Get metrics for time range
        hours = 24 if time_range == "24h" else 168 if time_range == "7d" else 720
        summary = self.get_performance_summary(hours)
        suggestions = self.generate_optimization_suggestions()
        
        report = PerformanceReport(
            id=report_id,
            title=title,
            time_range=time_range,
            metrics=summary["summary"],
            summary={
                "performance_score": summary["performance_score"],
                "total_metrics": summary["total_metrics"],
                "active_alerts": summary["active_alerts"]
            },
            recommendations=[s.dict() for s in suggestions]
        )
        
        self.reports[report_id] = report
        return report_id

# Initialize performance monitor
performance_monitor = PerformanceMonitorManager()

# API Endpoints
@app.post("/performance/metrics")
async def record_performance_metric(metric_type: MetricType, value: float, unit: str,
                               endpoint: str, method: str, status_code: int = None,
                               tags: Dict[str, str] = None):
    """Record performance metric"""
    metric_id = performance_monitor.record_metric(
        metric_type, value, unit, endpoint, method, status_code, tags
    )
    return {"metric_id": metric_id, "message": "Metric recorded successfully"}

@app.get("/performance/metrics/{metric_type}")
async def get_metrics(metric_type: MetricType, time_range_hours: int = 24):
    """Get metrics by type and time range"""
    metrics = performance_monitor.get_metrics_by_time_range(metric_type, time_range_hours)
    return {
        "metric_type": metric_type.value,
        "time_range_hours": time_range_hours,
        "metrics": [m.dict() for m in metrics],
        "count": len(metrics)
    }

@app.get("/performance/summary")
async def get_performance_summary(time_range_hours: int = 24):
    """Get performance summary"""
    return performance_monitor.get_performance_summary(time_range_hours)

@app.post("/performance/alerts")
async def create_alert(metric_type: MetricType, severity: AlertSeverity,
                     threshold: float, message: str):
    """Create performance alert"""
    alert_id = performance_monitor.create_alert(metric_type, severity, threshold, message)
    return {"alert_id": alert_id, "message": "Alert created successfully"}

@app.get("/performance/alerts")
async def list_alerts():
    """List all performance alerts"""
    return {"alerts": [alert.dict() for alert in performance_monitor.alerts.values()]}

@app.get("/performance/optimizations")
async def get_optimization_suggestions():
    """Get optimization suggestions"""
    suggestions = performance_monitor.generate_optimization_suggestions()
    return {"suggestions": [s.dict() for s in suggestions]}

@app.post("/performance/reports")
async def create_performance_report(title: str, time_range: str):
    """Create performance report"""
    report_id = performance_monitor.create_performance_report(title, time_range)
    return {"report_id": report_id, "message": "Report created successfully"}

@app.get("/performance/reports")
async def list_reports():
    """List all performance reports"""
    return {"reports": [report.dict() for report in performance_monitor.reports.values()]}

# Demo endpoints
@app.post("/demo/performance-simulation")
async def performance_simulation():
    """Simulate various performance scenarios"""
    
    # Simulate different performance scenarios
    scenarios = [
        {
            "name": "Normal Performance",
            "response_time": 150,
            "error_rate": 0.5,
            "cpu_usage": 45,
            "memory_usage": 60
        },
        {
            "name": "High Load",
            "response_time": 800,
            "error_rate": 2.0,
            "cpu_usage": 75,
            "memory_usage": 80
        },
        {
            "name": "Performance Issue",
            "response_time": 1500,
            "error_rate": 8.0,
            "cpu_usage": 90,
            "memory_usage": 88
        },
        {
            "name": "Optimized Performance",
            "response_time": 80,
            "error_rate": 0.2,
            "cpu_usage": 35,
            "memory_usage": 50
        }
    ]
    
    recorded_metrics = []
    
    for scenario in scenarios:
        # Record metrics for this scenario
        metric_data = [
            (MetricType.RESPONSE_TIME, scenario["response_time"], "ms"),
            (MetricType.ERROR_RATE, scenario["error_rate"], "%"),
            (MetricType.CPU_USAGE, scenario["cpu_usage"], "%"),
            (MetricType.MEMORY_USAGE, scenario["memory_usage"], "%")
        ]
        
        for metric_type, value, unit in metric_data:
            metric_id = performance_monitor.record_metric(
                metric_type, value, unit, "/api/demo", "GET", 200
            )
            recorded_metrics.append({
                "scenario": scenario["name"],
                "metric_type": metric_type.value,
                "value": value,
                "unit": unit
            })
    
    # Get performance summary
    summary = performance_monitor.get_performance_summary(1)
    
    return {
        "message": "Performance simulation completed",
        "scenarios": scenarios,
        "recorded_metrics": recorded_metrics,
        "performance_summary": summary
    }

@app.post("/demo/optimization-workflow")
async def optimization_workflow():
    """Demonstrate complete optimization workflow"""
    
    # Simulate poor performance
    poor_metrics = [
        (MetricType.RESPONSE_TIME, 1200, "ms"),
        (MetricType.ERROR_RATE, 7.5, "%"),
        (MetricType.DATABASE_QUERIES, 25, "count"),
        (MetricType.CPU_USAGE, 85, "%")
    ]
    
    for metric_type, value, unit in poor_metrics:
        performance_monitor.record_metric(
            metric_type, value, unit, "/api/slow", "POST", 200
        )
    
    # Generate optimization suggestions
    suggestions = performance_monitor.generate_optimization_suggestions()
    
    # Simulate applying optimizations
    applied_optimizations = []
    
    for suggestion in suggestions:
        applied_optimizations.append({
            "optimization": suggestion.title,
            "type": suggestion.optimization_type.value,
            "impact_score": suggestion.impact_score,
            "effort_score": suggestion.effort_score
        })
    
    # Simulate improved performance
    improved_metrics = [
        (MetricType.RESPONSE_TIME, 250, "ms"),
        (MetricType.ERROR_RATE, 1.2, "%"),
        (MetricType.DATABASE_QUERIES, 8, "count"),
        (MetricType.CPU_USAGE, 55, "%")
    ]
    
    for metric_type, value, unit in improved_metrics:
        performance_monitor.record_metric(
            metric_type, value, unit, "/api/fast", "POST", 200
        )
    
    # Get final performance summary
    final_summary = performance_monitor.get_performance_summary(1)
    
    return {
        "message": "Optimization workflow completed",
        "initial_issues": len(poor_metrics),
        "optimization_suggestions": len(suggestions),
        "applied_optimizations": applied_optimizations,
        "performance_improvement": {
            "before": {"avg_response_time": 1200, "error_rate": 7.5},
            "after": {"avg_response_time": 250, "error_rate": 1.2},
            "improvement_percentage": {
                "response_time": 79.2,
                "error_rate": 84.0
            }
        },
        "final_performance_score": final_summary["performance_score"]
    }

@app.post("/demo/alert-monitoring")
async def alert_monitoring_demo():
    """Demonstrate alert monitoring system"""
    
    # Create custom alerts
    custom_alerts = [
        {
            "metric_type": MetricType.THROUGHPUT,
            "severity": AlertSeverity.LOW,
            "threshold": 100.0,
            "message": "Throughput below 100 req/min"
        },
        {
            "metric_type": MetricType.RESPONSE_TIME,
            "severity": AlertSeverity.CRITICAL,
            "threshold": 2000.0,
            "message": "Critical response time detected"
        }
    ]
    
    created_alerts = []
    for alert_config in custom_alerts:
        alert_id = performance_monitor.create_alert(**alert_config)
        created_alerts.append({
            "alert_id": alert_id,
            "metric_type": alert_config["metric_type"].value,
            "threshold": alert_config["threshold"]
        })
    
    # Simulate metrics that trigger alerts
    alert_triggering_metrics = [
        (MetricType.THROUGHPUT, 50, "req/min"),  # Below threshold
        (MetricType.RESPONSE_TIME, 2500, "ms"),  # Above threshold
        (MetricType.ERROR_RATE, 12.0, "%"),  # Above default threshold
    ]
    
    triggered_alerts = []
    for metric_type, value, unit in alert_triggering_metrics:
        metric_id = performance_monitor.record_metric(
            metric_type, value, unit, "/api/problem", "GET", 500
        )
        
        # Check which alerts were triggered
        active_alerts = [
            alert for alert in performance_monitor.alerts.values()
            if alert.is_active and alert.metric_type == metric_type
        ]
        
        triggered_alerts.append({
            "metric_type": metric_type.value,
            "value": value,
            "triggered_alerts": len(active_alerts)
        })
    
    # Get current alert status
    current_alerts = [alert for alert in performance_monitor.alerts.values() if alert.is_active]
    
    return {
        "message": "Alert monitoring demonstration completed",
        "created_alerts": created_alerts,
        "triggered_alerts": triggered_alerts,
        "active_alerts": [alert.dict() for alert in current_alerts],
        "total_active_alerts": len(current_alerts)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Performance Monitoring",
        "metric_types": [t.value for t in MetricType],
        "alert_severities": [s.value for s in AlertSeverity],
        "optimization_types": [t.value for t in OptimizationType],
        "endpoints": {
            "metrics": {
                "record": "POST /performance/metrics",
                "get": "GET /performance/metrics/{metric_type}"
            },
            "alerts": {
                "create": "POST /performance/alerts",
                "list": "GET /performance/alerts"
            },
            "optimizations": "GET /performance/optimizations",
            "reports": {
                "create": "POST /performance/reports",
                "list": "GET /performance/reports"
            },
            "summary": "GET /performance/summary"
        },
        "demo": {
            "performance_simulation": "/demo/performance-simulation",
            "optimization_workflow": "/demo/optimization-workflow",
            "alert_monitoring": "/demo/alert-monitoring"
        },
        "features": [
            "Real-time metric collection",
            "Performance alerting",
            "Optimization suggestions",
            "Performance scoring",
            "Historical analysis",
            "Custom dashboards",
            "Automated reporting",
            "Trend analysis"
        ],
        "monitoring_concepts": {
            "response_time": "Time to process requests",
            "throughput": "Requests per time unit",
            "error_rate": "Percentage of failed requests",
            "resource_usage": "CPU, memory, disk usage",
            "availability": "Uptime and accessibility"
        },
        "optimization_strategies": {
            "caching": "Reduce database load and response times",
            "database": "Optimize queries and indexing",
            "code": "Improve algorithms and logic",
            "infrastructure": "Scale resources and architecture"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
