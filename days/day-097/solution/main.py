"""
Performance Optimization & Monitoring - Day 097
Comprehensive monitoring and performance optimization system
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import time
import psutil
import logging
import json
import asyncio
from datetime import datetime, timedelta
from enum import Enum
import uuid
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enums
class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class MetricCategory(str, Enum):
    APPLICATION = "application"
    SYSTEM = "system"
    DATABASE = "database"
    NETWORK = "network"

# Pydantic Models
class MetricBase(BaseModel):
    name: str
    metric_type: MetricType
    service: str
    value: float
    unit: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    environment: str = "production"

class MetricCreate(MetricBase):
    tenant_id: str

class Metric(MetricBase):
    id: str
    tenant_id: str
    timestamp: datetime

class PerformanceThresholdBase(BaseModel):
    metric_name: str
    service: str
    warning_threshold: Optional[float] = None
    critical_threshold: Optional[float] = None
    comparison_operator: str = ">"
    evaluation_window: int = 300
    consecutive_violations: int = 3

class PerformanceThresholdCreate(PerformanceThresholdBase):
    tenant_id: str

class PerformanceThreshold(PerformanceThresholdBase):
    id: str
    tenant_id: str
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

class AlertBase(BaseModel):
    alert_type: str
    severity: AlertSeverity
    title: str
    description: str
    metric_name: Optional[str] = None
    current_value: Optional[float] = None
    threshold_value: Optional[float] = None

class AlertCreate(AlertBase):
    tenant_id: str

class Alert(AlertBase):
    id: str
    tenant_id: str
    status: str = "open"
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    notification_channels: List[str] = []
    notification_sent: bool = False
    created_at: datetime
    updated_at: datetime

class PerformanceReportBase(BaseModel):
    report_type: str
    period_start: datetime
    period_end: datetime

class PerformanceReportCreate(PerformanceReportBase):
    tenant_id: str

class PerformanceReport(PerformanceReportBase):
    id: str
    tenant_id: str
    metrics_summary: Dict[str, Any]
    performance_trends: Dict[str, Any]
    identified_issues: List[Dict[str, Any]]
    recommendations: List[str]
    status: str = "generated"
    created_at: datetime
    generated_by: Optional[str] = None

# In-memory data stores
metrics_db: Dict[str, Dict] = {}
thresholds_db: Dict[str, Dict] = {}
alerts_db: Dict[str, Dict] = {}
reports_db: Dict[str, Dict] = {}

# Performance Service
class PerformanceService:
    def __init__(self):
        self.metrics_history = {}
        self.active_alerts = {}
    
    async def collect_metrics(self, metric_data: MetricCreate) -> Metric:
        """Collect and store performance metrics"""
        
        metric_id = str(uuid.uuid4())
        metric = {
            "id": metric_id,
            "tenant_id": metric_data.tenant_id,
            "name": metric_data.name,
            "metric_type": metric_data.metric_type,
            "service": metric_data.service,
            "value": metric_data.value,
            "unit": metric_data.unit,
            "tags": metric_data.tags,
            "environment": metric_data.environment,
            "timestamp": datetime.now()
        }
        
        metrics_db[metric_id] = metric
        
        # Store in history for trend analysis
        history_key = f"{metric_data.tenant_id}:{metric_data.service}:{metric_data.name}"
        if history_key not in self.metrics_history:
            self.metrics_history[history_key] = []
        
        self.metrics_history[history_key].append({
            "timestamp": metric["timestamp"],
            "value": metric_data.value
        })
        
        # Keep only last 1000 data points
        if len(self.metrics_history[history_key]) > 1000:
            self.metrics_history[history_key] = self.metrics_history[history_key][-1000:]
        
        # Check thresholds
        await self._check_thresholds(metric_data.tenant_id, metric_data)
        
        return Metric(**metric)
    
    async def collect_system_metrics(self, tenant_id: str) -> Dict[str, Any]:
        """Collect system performance metrics"""
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_io = psutil.disk_io_counters()
        
        # Network metrics
        network = psutil.net_io_counters()
        
        # Process metrics
        process_count = len(psutil.pids())
        
        system_metrics = {
            "cpu": {
                "usage_percent": cpu_percent,
                "count": cpu_count,
                "frequency_mhz": cpu_freq.current if cpu_freq else 0
            },
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "used": memory.used,
                "percent": memory.percent,
                "swap_total": swap.total,
                "swap_used": swap.used,
                "swap_percent": swap.percent
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100,
                "read_bytes": disk_io.read_bytes if disk_io else 0,
                "write_bytes": disk_io.write_bytes if disk_io else 0,
                "read_count": disk_io.read_count if disk_io else 0,
                "write_count": disk_io.write_count if disk_io else 0
            },
            "network": {
                "bytes_sent": network.bytes_sent if network else 0,
                "bytes_recv": network.bytes_recv if network else 0,
                "packets_sent": network.packets_sent if network else 0,
                "packets_recv": network.packets_recv if network else 0
            },
            "processes": {
                "count": process_count,
                "running": len([p for p in psutil.process_iter() if p.status() == 'running'])
            }
        }
        
        # Store system metrics
        for category, metrics in system_metrics.items():
            for metric_name, value in metrics.items():
                await self.collect_metrics(MetricCreate(
                    tenant_id=tenant_id,
                    name=f"system_{category}_{metric_name}",
                    metric_type=MetricType.GAUGE,
                    service="system",
                    value=float(value) if isinstance(value, (int, float)) else 0,
                    unit=self._get_system_metric_unit(metric_name),
                    tags={"category": category, "metric": metric_name}
                ))
        
        return system_metrics
    
    async def analyze_performance_trends(
        self,
        tenant_id: str,
        service_name: str,
        metric_name: str,
        period_hours: int = 24
    ) -> Dict[str, Any]:
        """Analyze performance trends over time"""
        
        history_key = f"{tenant_id}:{service_name}:{metric_name}"
        if history_key not in self.metrics_history:
            return {"error": "No data available for analysis"}
        
        # Get metrics for the specified period
        cutoff_time = datetime.now() - timedelta(hours=period_hours)
        recent_metrics = [
            metric for metric in self.metrics_history[history_key]
            if metric["timestamp"] > cutoff_time
        ]
        
        if len(recent_metrics) < 2:
            return {"error": "Insufficient data for trend analysis"}
        
        # Calculate statistics
        values = [metric["value"] for metric in recent_metrics]
        timestamps = [metric["timestamp"] for metric in recent_metrics]
        
        # Basic statistics
        avg_value = sum(values) / len(values)
        min_value = min(values)
        max_value = max(values)
        
        # Calculate trend
        if len(values) >= 4:
            mid_point = len(values) // 2
            first_half_avg = sum(values[:mid_point]) / mid_point
            second_half_avg = sum(values[mid_point:]) / (len(values) - mid_point)
            
            trend_percent = ((second_half_avg - first_half_avg) / first_half_avg) * 100 if first_half_avg != 0 else 0
        else:
            trend_percent = 0
        
        # Calculate standard deviation
        variance = sum((x - avg_value) ** 2 for x in values) / len(values)
        std_dev = variance ** 0.5
        
        return {
            "service": service_name,
            "metric": metric_name,
            "period_hours": period_hours,
            "data_points": len(recent_metrics),
            "statistics": {
                "current_value": values[-1],
                "average_value": avg_value,
                "min_value": min_value,
                "max_value": max_value,
                "std_deviation": std_dev
            },
            "trend": {
                "direction": "improving" if trend_percent < -5 else "degrading" if trend_percent > 5 else "stable",
                "percent_change": trend_percent,
                "slope": self._calculate_slope(timestamps, values)
            },
            "analysis": {
                "volatility": "high" if std_dev > avg_value * 0.3 else "medium" if std_dev > avg_value * 0.1 else "low",
                "performance": "excellent" if std_dev < avg_value * 0.05 else "good" if std_dev < avg_value * 0.15 else "needs_attention"
            }
        }
    
    async def generate_performance_report(
        self,
        tenant_id: str,
        report_type: str = "daily"
    ) -> PerformanceReport:
        """Generate comprehensive performance report"""
        
        # Determine time period
        if report_type == "daily":
            period_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            period_end = period_start + timedelta(days=1)
        elif report_type == "weekly":
            period_start = datetime.now() - timedelta(days=datetime.now().weekday())
            period_end = period_start + timedelta(days=7)
        elif report_type == "monthly":
            period_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if period_start.month == 12:
                period_end = period_start.replace(year=period_start.year + 1, month=1)
            else:
                period_end = period_start.replace(month=period_start.month + 1)
        else:
            raise ValueError("Invalid report type")
        
        # Get metrics for period
        period_metrics = [
            metric for metric in metrics_db.values()
            if (metric["tenant_id"] == tenant_id and
                period_start <= metric["timestamp"] < period_end)
        ]
        
        # Analyze performance
        summary = await self._analyze_performance_summary(period_metrics)
        trends = await self._analyze_performance_trends(period_metrics)
        issues = await self._identify_performance_issues(tenant_id, period_start, period_end)
        recommendations = await self._generate_performance_recommendations(summary, trends)
        
        # Create report
        report_id = str(uuid.uuid4())
        report = {
            "id": report_id,
            "tenant_id": tenant_id,
            "report_type": report_type,
            "period_start": period_start,
            "period_end": period_end,
            "metrics_summary": summary,
            "performance_trends": trends,
            "identified_issues": issues,
            "recommendations": recommendations,
            "status": "generated",
            "created_at": datetime.now()
        }
        
        reports_db[report_id] = report
        
        return PerformanceReport(**report)
    
    async def _check_thresholds(self, tenant_id: str, metric_data: MetricCreate):
        """Check metric against configured thresholds"""
        
        # Get active thresholds for this metric
        thresholds = [
            threshold for threshold in thresholds_db.values()
            if (threshold["tenant_id"] == tenant_id and
                threshold["metric_name"] == metric_data.name and
                threshold["service"] == metric_data.service and
                threshold["is_active"])
        ]
        
        for threshold in thresholds:
            await self._evaluate_threshold(threshold, metric_data)
    
    async def _evaluate_threshold(self, threshold: Dict[str, Any], metric_data: MetricCreate):
        """Evaluate single threshold against metric"""
        
        current_value = metric_data.value
        warning_threshold = threshold.get("warning_threshold")
        critical_threshold = threshold.get("critical_threshold")
        operator = threshold.get("comparison_operator", ">")
        
        # Check warning threshold
        if warning_threshold and self._compare_values(current_value, warning_threshold, operator):
            await self._create_alert(
                tenant_id=metric_data.tenant_id,
                threshold=threshold,
                current_value=current_value,
                severity=AlertSeverity.WARNING
            )
        
        # Check critical threshold
        elif critical_threshold and self._compare_values(current_value, critical_threshold, operator):
            await self._create_alert(
                tenant_id=metric_data.tenant_id,
                threshold=threshold,
                current_value=current_value,
                severity=AlertSeverity.CRITICAL
            )
    
    def _compare_values(self, current: float, threshold: float, operator: str) -> bool:
        """Compare values based on operator"""
        if operator == ">":
            return current > threshold
        elif operator == "<":
            return current < threshold
        elif operator == ">=":
            return current >= threshold
        elif operator == "<=":
            return current <= threshold
        return False
    
    async def _create_alert(
        self,
        tenant_id: str,
        threshold: Dict[str, Any],
        current_value: float,
        severity: AlertSeverity
    ):
        """Create performance alert"""
        
        alert_id = str(uuid.uuid4())
        alert = {
            "id": alert_id,
            "tenant_id": tenant_id,
            "alert_type": "performance",
            "severity": severity,
            "title": f"{severity.value.title()} Performance Alert",
            "description": f"Metric {threshold['metric_name']} has exceeded {severity.value} threshold",
            "metric_name": threshold["metric_name"],
            "current_value": current_value,
            "threshold_value": threshold.get("warning_threshold") if severity == AlertSeverity.WARNING else threshold.get("critical_threshold"),
            "status": "open",
            "notification_channels": ["email", "slack"],
            "notification_sent": False,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        alerts_db[alert_id] = alert
        self.active_alerts[f"{tenant_id}:{threshold['metric_name']}"] = alert
        
        logger.warning(f"Performance alert created: {alert['title']}")
    
    def _get_system_metric_unit(self, metric_name: str) -> str:
        """Get appropriate unit for system metric"""
        unit_mapping = {
            "usage_percent": "percent",
            "count": "count",
            "frequency_mhz": "mhz",
            "total": "bytes",
            "available": "bytes",
            "used": "bytes",
            "percent": "percent",
            "swap_total": "bytes",
            "swap_used": "bytes",
            "swap_percent": "percent",
            "read_bytes": "bytes",
            "write_bytes": "bytes",
            "read_count": "count",
            "write_count": "count",
            "bytes_sent": "bytes",
            "bytes_recv": "bytes",
            "packets_sent": "packets",
            "packets_recv": "packets",
            "running": "count"
        }
        return unit_mapping.get(metric_name, "count")
    
    def _calculate_slope(self, timestamps: List[datetime], values: List[float]) -> float:
        """Calculate slope of trend line"""
        if len(timestamps) < 2:
            return 0
        
        # Convert timestamps to numeric values (seconds since epoch)
        x = [(ts - timestamps[0]).total_seconds() for ts in timestamps]
        y = values
        
        n = len(x)
        if n == 0:
            return 0
        
        # Calculate slope using least squares method
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(xi * yi for xi, yi in zip(x, y))
        sum_x2 = sum(xi ** 2 for xi in x)
        
        denominator = n * sum_x2 - sum_x ** 2
        if denominator == 0:
            return 0
        
        slope = (n * sum_xy - sum_x * sum_y) / denominator
        return slope
    
    async def _analyze_performance_summary(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance summary from metrics"""
        
        if not metrics:
            return {}
        
        # Group by service
        service_metrics = {}
        for metric in metrics:
            service = metric["service"]
            if service not in service_metrics:
                service_metrics[service] = []
            service_metrics[service].append(metric)
        
        # Calculate summary for each service
        summary = {}
        for service, service_metrics_list in service_metrics.items():
            total_requests = 0
            avg_response_time = 0
            error_rate = 0
            
            for metric in service_metrics_list:
                if metric["name"] == "request_count":
                    total_requests += metric["value"]
                elif metric["name"] == "request_duration":
                    avg_response_time = metric["value"]
                elif metric["name"] == "error_rate":
                    error_rate = metric["value"]
            
            summary[service] = {
                "total_requests": total_requests,
                "avg_response_time": avg_response_time,
                "error_rate": error_rate,
                "health_score": max(0, 100 - error_rate * 100 - (avg_response_time / 1000) * 10)
            }
        
        return summary
    
    async def _analyze_performance_trends(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze performance trends"""
        
        # Group by metric name
        metric_groups = {}
        for metric in metrics:
            name = metric["name"]
            if name not in metric_groups:
                metric_groups[name] = []
            metric_groups[name].append(metric)
        
        trends = {}
        for name, metric_list in metric_groups.items():
            if len(metric_list) >= 2:
                values = [m["value"] for m in metric_list]
                timestamps = [m["timestamp"] for m in metric_list]
                
                # Simple trend calculation
                if len(values) >= 2:
                    first_value = values[0]
                    last_value = values[-1]
                    change_percent = ((last_value - first_value) / first_value) * 100 if first_value != 0 else 0
                    
                    trends[name] = {
                        "direction": "improving" if change_percent < -5 else "degrading" if change_percent > 5 else "stable",
                        "percent_change": change_percent,
                        "first_value": first_value,
                        "last_value": last_value
                    }
        
        return trends
    
    async def _identify_performance_issues(
        self,
        tenant_id: str,
        start_time: datetime,
        end_time: datetime
    ) -> List[Dict[str, Any]]:
        """Identify performance issues in time period"""
        
        issues = []
        
        # Get alerts for the period
        period_alerts = [
            alert for alert in alerts_db.values()
            if (alert["tenant_id"] == tenant_id and
                start_time <= alert["created_at"] < end_time)
        ]
        
        # Group alerts by severity
        critical_alerts = [a for a in period_alerts if a["severity"] == AlertSeverity.CRITICAL]
        warning_alerts = [a for a in period_alerts if a["severity"] == AlertSeverity.WARNING]
        
        if critical_alerts:
            issues.append({
                "type": "critical_performance",
                "count": len(critical_alerts),
                "description": f"{len(critical_alerts)} critical performance alerts detected",
                "severity": "high"
            })
        
        if warning_alerts:
            issues.append({
                "type": "performance_warnings",
                "count": len(warning_alerts),
                "description": f"{len(warning_alerts)} performance warnings detected",
                "severity": "medium"
            })
        
        return issues
    
    async def _generate_performance_recommendations(
        self,
        summary: Dict[str, Any],
        trends: Dict[str, Any]
    ) -> List[str]:
        """Generate performance optimization recommendations"""
        
        recommendations = []
        
        # Analyze response times
        high_response_services = [
            service for service, data in summary.items()
            if data.get("avg_response_time", 0) > 500  # 500ms threshold
        ]
        
        if high_response_services:
            recommendations.append(
                f"Optimize performance for services: {', '.join(high_response_services)}. "
                f"Consider implementing caching, database optimization, or code profiling."
            )
        
        # Analyze error rates
        high_error_services = [
            service for service, data in summary.items()
            if data.get("error_rate", 0) > 0.05  # 5% error rate threshold
        ]
        
        if high_error_services:
            recommendations.append(
                f"Address high error rates in services: {', '.join(high_error_services)}. "
                f"Review error logs, implement better error handling, and consider circuit breakers."
            )
        
        # Analyze trends
        degrading_metrics = [
            metric for metric, data in trends.items()
            if data.get("direction") == "degrading" and data.get("percent_change", 0) > 10
        ]
        
        if degrading_metrics:
            recommendations.append(
                f"Address degrading performance metrics: {', '.join(degrading_metrics)}. "
                f"Performance has declined by more than 10% - investigate root causes."
            )
        
        return recommendations

# Initialize performance service
performance_service = PerformanceService()

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Performance Monitoring Service")
    await initialize_sample_data()
    yield
    logger.info("Shutting down Performance Monitoring Service")

app = FastAPI(
    title="Performance Optimization & Monitoring Service",
    description="Comprehensive performance monitoring and optimization system",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize sample data
async def initialize_sample_data():
    """Initialize sample performance data"""
    tenant_id = str(uuid.uuid4())
    
    # Sample performance threshold
    threshold_id = str(uuid.uuid4())
    thresholds_db[threshold_id] = {
        "id": threshold_id,
        "tenant_id": tenant_id,
        "name": "Response Time Threshold",
        "metric_name": "request_duration",
        "service": "api-gateway",
        "warning_threshold": 500,
        "critical_threshold": 1000,
        "comparison_operator": ">",
        "evaluation_window": 300,
        "consecutive_violations": 3,
        "is_active": True,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }

# API Endpoints

@app.get("/")
async def root():
    """Performance monitoring service overview"""
    return {
        "service": "Performance Optimization & Monitoring",
        "version": "1.0.0",
        "capabilities": [
            "Metrics collection",
            "Performance monitoring",
            "Threshold-based alerting",
            "Trend analysis",
            "Performance reporting",
            "System monitoring"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Performance service health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "metrics_collected": len(metrics_db),
        "active_thresholds": len([t for t in thresholds_db.values() if t["is_active"]]),
        "open_alerts": len([a for a in alerts_db.values() if a["status"] == "open"])
    }

@app.post("/metrics", response_model=Metric)
async def create_metric(metric_data: MetricCreate):
    """Create performance metric"""
    metric = await performance_service.collect_metrics(metric_data)
    return metric

@app.get("/metrics")
async def list_metrics(
    tenant_id: str = Query(...),
    service: Optional[str] = None,
    metric_type: Optional[MetricType] = None,
    limit: int = 100
):
    """List performance metrics"""
    metrics = [
        Metric(**metric)
        for metric in metrics_db.values()
        if metric["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if service:
        metrics = [m for m in metrics if m.service == service]
    
    if metric_type:
        metrics = [m for m in metrics if m.metric_type == metric_type]
    
    return {"metrics": metrics[:limit]}

@app.post("/metrics/system")
async def collect_system_metrics(tenant_id: str = Query(...)):
    """Collect system performance metrics"""
    system_metrics = await performance_service.collect_system_metrics(tenant_id)
    return {
        "tenant_id": tenant_id,
        "system_metrics": system_metrics,
        "collected_at": datetime.now()
    }

@app.post("/thresholds", response_model=PerformanceThreshold)
async def create_threshold(threshold_data: PerformanceThresholdCreate):
    """Create performance threshold"""
    threshold_id = str(uuid.uuid4())
    threshold = {
        "id": threshold_id,
        **threshold_data.dict(),
        "is_active": True,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    thresholds_db[threshold_id] = threshold
    logger.info(f"Performance threshold created: {threshold_data.metric_name}")
    
    return PerformanceThreshold(**threshold)

@app.get("/thresholds")
async def list_thresholds(tenant_id: str = Query(...)):
    """List performance thresholds"""
    thresholds = [
        PerformanceThreshold(**threshold)
        for threshold in thresholds_db.values()
        if threshold["tenant_id"] == tenant_id
    ]
    
    return {"thresholds": thresholds}

@app.get("/alerts")
async def list_alerts(
    tenant_id: str = Query(...),
    severity: Optional[AlertSeverity] = None,
    status: Optional[str] = None,
    limit: int = 100
):
    """List performance alerts"""
    alerts = [
        Alert(**alert)
        for alert in alerts_db.values()
        if alert["tenant_id"] == tenant_id
    ]
    
    # Apply filters
    if severity:
        alerts = [a for a in alerts if a.severity == severity]
    
    if status:
        alerts = [a for a in alerts if a.status == status]
    
    return {"alerts": alerts[:limit]}

@app.get("/performance/trends")
async def get_performance_trends(
    tenant_id: str = Query(...),
    service_name: str = Query(...),
    metric_name: str = Query(...),
    period_hours: int = Query(default=24)
):
    """Get performance trends analysis"""
    trends = await performance_service.analyze_performance_trends(
        tenant_id, service_name, metric_name, period_hours
    )
    return trends

@app.post("/reports/performance", response_model=PerformanceReport)
async def generate_performance_report(report_data: PerformanceReportCreate):
    """Generate performance report"""
    report = await performance_service.generate_performance_report(
        report_data.tenant_id,
        report_data.report_type
    )
    return report

@app.get("/reports/performance")
async def list_performance_reports(
    tenant_id: str = Query(...),
    report_type: Optional[str] = None
):
    """List performance reports"""
    reports = [
        PerformanceReport(**report)
        for report in reports_db.values()
        if report["tenant_id"] == tenant_id
    ]
    
    if report_type:
        reports = [r for r in reports if r.report_type == report_type]
    
    return {"reports": reports}

@app.get("/analytics/performance")
async def get_performance_analytics(tenant_id: str = Query(...)):
    """Get comprehensive performance analytics"""
    
    # Get recent metrics
    recent_metrics = [
        metric for metric in metrics_db.values()
        if (metric["tenant_id"] == tenant_id and
            metric["timestamp"] > datetime.now() - timedelta(hours=24))
    ]
    
    # Get recent alerts
    recent_alerts = [
        alert for alert in alerts_db.values()
        if (alert["tenant_id"] == tenant_id and
            alert["created_at"] > datetime.now() - timedelta(hours=24))
    ]
    
    # Calculate analytics
    analytics = await performance_service._analyze_performance_summary(recent_metrics)
    trends = await performance_service._analyze_performance_trends(recent_metrics)
    
    return {
        "tenant_id": tenant_id,
        "period": "last_24_hours",
        "metrics_summary": analytics,
        "trends": trends,
        "alerts": {
            "total": len(recent_alerts),
            "critical": len([a for a in recent_alerts if a.severity == AlertSeverity.CRITICAL]),
            "warning": len([a for a in recent_alerts if a.severity == AlertSeverity.WARNING])
        },
        "active_thresholds": len([t for t in thresholds_db.values() 
                               if t["tenant_id"] == tenant_id and t["is_active"]]),
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
