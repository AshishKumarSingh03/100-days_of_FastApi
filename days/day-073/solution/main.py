"""
Day 073 Solution: Advanced API Real-time Analytics
Demonstrates sophisticated real-time analytics and stream processing.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Real-time Analytics",
    description="Sophisticated real-time analytics and stream processing demonstration",
    version="1.0.0"
)

# Enums
class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class AggregationType(str, Enum):
    SUM = "sum"
    AVERAGE = "average"
    MIN = "min"
    MAX = "max"
    COUNT = "count"
    PERCENTILE = "percentile"

class EventType(str, Enum):
    USER_ACTION = "user_action"
    SYSTEM_EVENT = "system_event"
    BUSINESS_EVENT = "business_event"
    ERROR_EVENT = "error_event"
    PERFORMANCE_EVENT = "performance_event"

# Models
class Metric(BaseModel):
    id: str
    name: str
    metric_type: MetricType
    value: float
    tags: Dict[str, str] = {}
    timestamp: datetime = Field(default_factory=datetime.now)
    unit: Optional[str] = None
    description: Optional[str] = None

class Event(BaseModel):
    id: str
    event_type: EventType
    source: str
    data: Dict[str, Any]
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    processed: bool = False

class Dashboard(BaseModel):
    id: str
    name: str
    description: str
    widgets: List[Dict[str, Any]] = []
    refresh_interval_seconds: int = 30
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class Alert(BaseModel):
    id: str
    name: str
    condition: Dict[str, Any]
    threshold: float
    metric_name: str
    is_active: bool = True
    triggered_count: int = 0
    last_triggered: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)

class Aggregation(BaseModel):
    id: str
    name: str
    metric_name: str
    aggregation_type: AggregationType
    time_window_seconds: int
    group_by: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)

# Real-time Analytics Manager
class RealTimeAnalyticsManager:
    def __init__(self):
        self.metrics = {}
        self.events = {}
        self.dashboards = {}
        self.alerts = {}
        self.aggregations = {}
        self.metric_buffers = {}  # For time-based aggregations
        self.next_metric_id = 1
        self.next_event_id = 1
        self.next_dashboard_id = 1
        self.next_alert_id = 1
        self.next_aggregation_id = 1
        
        # Initialize default aggregations
        self._initialize_default_aggregations()
    
    def _initialize_default_aggregations(self):
        """Initialize default real-time aggregations"""
        default_aggregations = [
            {
                "name": "Total Requests",
                "metric_name": "http_requests_total",
                "aggregation_type": AggregationType.SUM,
                "time_window_seconds": 60,
                "group_by": ["method", "status"]
            },
            {
                "name": "Average Response Time",
                "metric_name": "response_time_ms",
                "aggregation_type": AggregationType.AVERAGE,
                "time_window_seconds": 60,
                "group_by": ["endpoint"]
            },
            {
                "name": "Error Rate",
                "metric_name": "error_count",
                "aggregation_type": AggregationType.SUM,
                "time_window_seconds": 300,
                "group_by": ["service"]
            }
        ]
        
        for agg_config in default_aggregations:
            self.create_aggregation(**agg_config)
    
    def record_metric(self, name: str, metric_type: MetricType, value: float,
                     tags: Dict[str, str] = None, unit: str = None,
                     description: str = None) -> str:
        """Record a metric"""
        metric_id = f"metric_{self.next_metric_id:06d}"
        self.next_metric_id += 1
        
        metric = Metric(
            id=metric_id,
            name=name,
            metric_type=metric_type,
            value=value,
            tags=tags or {},
            unit=unit,
            description=description
        )
        
        self.metrics[metric_id] = metric
        
        # Update buffers for real-time aggregations
        self._update_metric_buffers(metric)
        
        # Check alerts
        asyncio.create_task(self._check_alerts(name, value, tags))
        
        return metric_id
    
    def record_event(self, event_type: EventType, source: str, data: Dict[str, Any],
                   user_id: str = None, session_id: str = None) -> str:
        """Record an event"""
        event_id = f"event_{self.next_event_id:06d}"
        self.next_event_id += 1
        
        event = Event(
            id=event_id,
            event_type=event_type,
            source=source,
            data=data,
            user_id=user_id,
            session_id=session_id
        )
        
        self.events[event_id] = event
        
        # Process event asynchronously
        asyncio.create_task(self._process_event(event))
        
        return event_id
    
    def create_dashboard(self, name: str, description: str,
                      widgets: List[Dict[str, Any]] = None,
                      refresh_interval_seconds: int = 30) -> str:
        """Create a dashboard"""
        dashboard_id = f"dashboard_{self.next_dashboard_id:06d}"
        self.next_dashboard_id += 1
        
        dashboard = Dashboard(
            id=dashboard_id,
            name=name,
            description=description,
            widgets=widgets or [],
            refresh_interval_seconds=refresh_interval_seconds
        )
        
        self.dashboards[dashboard_id] = dashboard
        return dashboard_id
    
    def create_alert(self, name: str, condition: Dict[str, Any],
                   threshold: float, metric_name: str) -> str:
        """Create an alert"""
        alert_id = f"alert_{self.next_alert_id:06d}"
        self.next_alert_id += 1
        
        alert = Alert(
            id=alert_id,
            name=name,
            condition=condition,
            threshold=threshold,
            metric_name=metric_name
        )
        
        self.alerts[alert_id] = alert
        return alert_id
    
    def create_aggregation(self, name: str, metric_name: str,
                         aggregation_type: AggregationType,
                         time_window_seconds: int,
                         group_by: List[str] = None) -> str:
        """Create a real-time aggregation"""
        aggregation_id = f"agg_{self.next_aggregation_id:06d}"
        self.next_aggregation_id += 1
        
        aggregation = Aggregation(
            id=aggregation_id,
            name=name,
            metric_name=metric_name,
            aggregation_type=aggregation_type,
            time_window_seconds=time_window_seconds,
            group_by=group_by or []
        )
        
        self.aggregations[aggregation_id] = aggregation
        
        # Initialize buffer for this aggregation
        buffer_key = f"{metric_name}_{aggregation_type.value}_{time_window_seconds}"
        if buffer_key not in self.metric_buffers:
            self.metric_buffers[buffer_key] = []
        
        return aggregation_id
    
    def _update_metric_buffers(self, metric: Metric):
        """Update metric buffers for real-time aggregations"""
        for aggregation in self.aggregations.values():
            if aggregation.metric_name == metric.name:
                buffer_key = f"{metric.name}_{aggregation.aggregation_type.value}_{aggregation.time_window_seconds}"
                
                if buffer_key not in self.metric_buffers:
                    self.metric_buffers[buffer_key] = []
                
                # Add metric to buffer
                self.metric_buffers[buffer_key].append({
                    "value": metric.value,
                    "timestamp": metric.timestamp,
                    "tags": metric.tags
                })
                
                # Clean old entries
                cutoff_time = datetime.now() - timedelta(seconds=aggregation.time_window_seconds)
                self.metric_buffers[buffer_key] = [
                    entry for entry in self.metric_buffers[buffer_key]
                    if entry["timestamp"] > cutoff_time
                ]
    
    async def _process_event(self, event: Event):
        """Process an event asynchronously"""
        # Simulate event processing
        await asyncio.sleep(0.1)
        
        # Mark as processed
        event.processed = True
        
        # Extract metrics from event
        if event.event_type == EventType.USER_ACTION:
            action = event.data.get("action", "")
            if action == "login":
                await self._extract_login_metrics(event)
            elif action == "purchase":
                await self._extract_purchase_metrics(event)
        
        elif event.event_type == EventType.PERFORMANCE_EVENT:
            await self._extract_performance_metrics(event)
    
    async def _extract_login_metrics(self, event: Event):
        """Extract metrics from login event"""
        self.record_metric(
            "user_logins_total",
            MetricType.COUNTER,
            1,
            tags={"source": event.source},
            description="Total user logins"
        )
    
    async def _extract_purchase_metrics(self, event: Event):
        """Extract metrics from purchase event"""
        purchase_amount = event.data.get("amount", 0)
        
        self.record_metric(
            "purchases_total",
            MetricType.COUNTER,
            1,
            tags={"source": event.source},
            description="Total purchases"
        )
        
        self.record_metric(
            "purchase_amount_total",
            MetricType.COUNTER,
            purchase_amount,
            tags={"source": event.source},
            unit="currency",
            description="Total purchase amount"
        )
    
    async def _extract_performance_metrics(self, event: Event):
        """Extract metrics from performance event"""
        response_time = event.data.get("response_time_ms", 0)
        
        self.record_metric(
            "response_time_ms",
            MetricType.TIMER,
            response_time,
            tags={"endpoint": event.data.get("endpoint", "unknown")},
            unit="ms",
            description="Response time in milliseconds"
        )
    
    async def _check_alerts(self, metric_name: str, value: float, tags: Dict[str, str]):
        """Check if any alerts are triggered"""
        for alert in self.alerts.values():
            if not alert.is_active or alert.metric_name != metric_name:
                continue
            
            # Simple threshold check (can be extended for complex conditions)
            if value > alert.threshold:
                alert.triggered_count += 1
                alert.last_triggered = datetime.now()
                
                # In real system, this would send notifications
                print(f"ALERT TRIGGERED: {alert.name} - Value {value} exceeds threshold {alert.threshold}")
    
    def get_real_time_aggregations(self) -> Dict[str, Any]:
        """Get current real-time aggregations"""
        results = {}
        
        for aggregation in self.aggregations.values():
            buffer_key = f"{aggregation.metric_name}_{aggregation.aggregation_type.value}_{aggregation.time_window_seconds}"
            buffer = self.metric_buffers.get(buffer_key, [])
            
            if not buffer:
                continue
            
            # Calculate aggregation
            values = [entry["value"] for entry in buffer]
            
            if aggregation.aggregation_type == AggregationType.SUM:
                result = sum(values)
            elif aggregation.aggregation_type == AggregationType.AVERAGE:
                result = sum(values) / len(values) if values else 0
            elif aggregation.aggregation_type == AggregationType.MIN:
                result = min(values) if values else 0
            elif aggregation.aggregation_type == AggregationType.MAX:
                result = max(values) if values else 0
            elif aggregation.aggregation_type == AggregationType.COUNT:
                result = len(values)
            elif aggregation.aggregation_type == AggregationType.PERCENTILE:
                # Simplified 95th percentile
                sorted_values = sorted(values)
                index = int(len(sorted_values) * 0.95)
                result = sorted_values[min(index, len(sorted_values) - 1)] if sorted_values else 0
            else:
                result = 0
            
            # Group by tags if specified
            if aggregation.group_by:
                grouped_results = {}
                for entry in buffer:
                    group_key = "_".join([entry["tags"].get(tag, "default") for tag in aggregation.group_by])
                    
                    if group_key not in grouped_results:
                        grouped_results[group_key] = []
                    grouped_results[group_key].append(entry["value"])
                
                # Calculate aggregation for each group
                final_results = {}
                for group_key, group_values in grouped_results.items():
                    if aggregation.aggregation_type == AggregationType.SUM:
                        final_results[group_key] = sum(group_values)
                    elif aggregation.aggregation_type == AggregationType.AVERAGE:
                        final_results[group_key] = sum(group_values) / len(group_values) if group_values else 0
                    elif aggregation.aggregation_type == AggregationType.COUNT:
                        final_results[group_key] = len(group_values)
                    else:
                        final_results[group_key] = result  # Use overall result for simplicity
                
                results[aggregation.name] = final_results
            else:
                results[aggregation.name] = {
                    "value": result,
                    "time_window_seconds": aggregation.time_window_seconds,
                    "sample_count": len(buffer),
                    "last_updated": datetime.now().isoformat()
                }
        
        return results
    
    def get_metrics_by_name(self, metric_name: str, time_window_seconds: int = 300) -> List[Metric]:
        """Get metrics by name within time window"""
        cutoff_time = datetime.now() - timedelta(seconds=time_window_seconds)
        
        return [
            metric for metric in self.metrics.values()
            if metric.name == metric_name and metric.timestamp > cutoff_time
        ]
    
    def get_events_by_type(self, event_type: EventType, time_window_seconds: int = 300) -> List[Event]:
        """Get events by type within time window"""
        cutoff_time = datetime.now() - timedelta(seconds=time_window_seconds)
        
        return [
            event for event in self.events.values()
            if event.event_type == event_type and event.timestamp > cutoff_time
        ]
    
    def get_analytics_statistics(self) -> Dict[str, Any]:
        """Get analytics statistics"""
        total_metrics = len(self.metrics)
        total_events = len(self.events)
        total_dashboards = len(self.dashboards)
        total_alerts = len(self.alerts)
        total_aggregations = len(self.aggregations)
        
        # Metric type distribution
        metric_type_counts = {}
        for metric in self.metrics.values():
            metric_type = metric.metric_type.value
            metric_type_counts[metric_type] = metric_type_counts.get(metric_type, 0) + 1
        
        # Event type distribution
        event_type_counts = {}
        for event in self.events.values():
            event_type = event.event_type.value
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
        
        # Alert statistics
        active_alerts = len([a for a in self.alerts.values() if a.is_active])
        triggered_alerts = len([a for a in self.alerts.values() if a.triggered_count > 0])
        
        return {
            "total_metrics": total_metrics,
            "total_events": total_events,
            "total_dashboards": total_dashboards,
            "total_alerts": total_alerts,
            "total_aggregations": total_aggregations,
            "metric_type_distribution": metric_type_counts,
            "event_type_distribution": event_type_counts,
            "active_alerts": active_alerts,
            "triggered_alerts": triggered_alerts,
            "real_time_aggregations": len(self.get_real_time_aggregations())
        }

# Initialize analytics manager
analytics_manager = RealTimeAnalyticsManager()

# Create sample dashboard
sample_widgets = [
    {
        "type": "metric",
        "title": "Total Requests",
        "metric": "http_requests_total",
        "aggregation": "sum",
        "time_window": 60
    },
    {
        "type": "chart",
        "title": "Response Time Trend",
        "metric": "response_time_ms",
        "aggregation": "average",
        "time_window": 300
    },
    {
        "type": "alert",
        "title": "Error Rate Alert",
        "alert_id": "error_rate_alert"
    }
]

analytics_manager.create_dashboard(
    "Main Analytics Dashboard",
    "Real-time system analytics and monitoring",
    sample_widgets,
    refresh_interval_seconds=15
)

# Create sample alerts
analytics_manager.create_alert(
    "High Response Time",
    {"operator": "greater_than"},
    1000.0,
    "response_time_ms"
)

analytics_manager.create_alert(
    "Error Rate Spike",
    {"operator": "greater_than"},
    10.0,
    "error_count"
)

# API Endpoints
@app.post("/metrics")
async def record_metric(name: str, metric_type: MetricType, value: float,
                     tags: Dict[str, str] = None, unit: str = None,
                     description: str = None):
    """Record a metric"""
    metric_id = analytics_manager.record_metric(name, metric_type, value, tags, unit, description)
    return {"metric_id": metric_id, "message": "Metric recorded successfully"}

@app.post("/events")
async def record_event(event_type: EventType, source: str, data: Dict[str, Any],
                   user_id: str = None, session_id: str = None):
    """Record an event"""
    event_id = analytics_manager.record_event(event_type, source, data, user_id, session_id)
    return {"event_id": event_id, "message": "Event recorded successfully"}

@app.post("/dashboards")
async def create_dashboard(name: str, description: str,
                      widgets: List[Dict[str, Any]] = None,
                      refresh_interval_seconds: int = 30):
    """Create a dashboard"""
    dashboard_id = analytics_manager.create_dashboard(name, description, widgets, refresh_interval_seconds)
    return {"dashboard_id": dashboard_id, "message": "Dashboard created successfully"}

@app.get("/dashboards")
async def list_dashboards():
    """List all dashboards"""
    return {"dashboards": [dashboard.dict() for dashboard in analytics_manager.dashboards.values()]}

@app.post("/alerts")
async def create_alert(name: str, condition: Dict[str, Any],
                   threshold: float, metric_name: str):
    """Create an alert"""
    alert_id = analytics_manager.create_alert(name, condition, threshold, metric_name)
    return {"alert_id": alert_id, "message": "Alert created successfully"}

@app.get("/alerts")
async def list_alerts():
    """List all alerts"""
    return {"alerts": [alert.dict() for alert in analytics_manager.alerts.values()]}

@app.post("/aggregations")
async def create_aggregation(name: str, metric_name: str,
                         aggregation_type: AggregationType,
                         time_window_seconds: int,
                         group_by: List[str] = None):
    """Create a real-time aggregation"""
    aggregation_id = analytics_manager.create_aggregation(name, metric_name, aggregation_type, time_window_seconds, group_by)
    return {"aggregation_id": aggregation_id, "message": "Aggregation created successfully"}

@app.get("/aggregations/real-time")
async def get_real_time_aggregations():
    """Get current real-time aggregations"""
    return analytics_manager.get_real_time_aggregations()

@app.get("/metrics/{metric_name}")
async def get_metrics_by_name(metric_name: str, time_window_seconds: int = 300):
    """Get metrics by name within time window"""
    metrics = analytics_manager.get_metrics_by_name(metric_name, time_window_seconds)
    return {"metric_name": metric_name, "metrics": [metric.dict() for metric in metrics], "count": len(metrics)}

@app.get("/events/{event_type}")
async def get_events_by_type(event_type: EventType, time_window_seconds: int = 300):
    """Get events by type within time window"""
    events = analytics_manager.get_events_by_type(event_type, time_window_seconds)
    return {"event_type": event_type.value, "events": [event.dict() for event in events], "count": len(events)}

@app.get("/statistics")
async def get_analytics_statistics():
    """Get analytics statistics"""
    return analytics_manager.get_analytics_statistics()

# Demo endpoints
@app.post("/demo/real-time-metrics")
async def real_time_metrics_demo():
    """Demonstrate real-time metrics collection"""
    
    # Simulate real-time metrics
    metrics_data = [
        {"name": "cpu_usage", "type": MetricType.GAUGE, "value": 45.5, "unit": "percent"},
        {"name": "memory_usage", "type": MetricType.GAUGE, "value": 67.2, "unit": "percent"},
        {"name": "requests_per_second", "type": MetricType.COUNTER, "value": 125, "unit": "req/s"},
        {"name": "response_time_p95", "type": MetricType.HISTOGRAM, "value": 234, "unit": "ms"},
        {"name": "error_rate", "type": MetricType.GAUGE, "value": 0.02, "unit": "percent"}
    ]
    
    recorded_metrics = []
    for metric_data in metrics_data:
        metric_id = analytics_manager.record_metric(
            metric_data["name"],
            metric_data["type"],
            metric_data["value"],
            unit=metric_data.get("unit"),
            description=f"Real-time {metric_data['name']}"
        )
        recorded_metrics.append({
            "metric_id": metric_id,
            "name": metric_data["name"],
            "value": metric_data["value"]
        })
    
    # Get real-time aggregations
    aggregations = analytics_manager.get_real_time_aggregations()
    
    return {
        "message": "Real-time metrics demonstration completed",
        "recorded_metrics": recorded_metrics,
        "real_time_aggregations": aggregations,
        "total_metrics_recorded": len(recorded_metrics)
    }

@app.post("/demo/event-streaming")
async def event_streaming_demo():
    """Demonstrate event streaming and processing"""
    
    # Simulate user events
    user_events = [
        {
            "event_type": EventType.USER_ACTION,
            "source": "web_app",
            "data": {"action": "login", "user_id": "user_123"},
            "user_id": "user_123",
            "session_id": "session_456"
        },
        {
            "event_type": EventType.USER_ACTION,
            "source": "web_app",
            "data": {"action": "page_view", "page": "/dashboard"},
            "user_id": "user_123",
            "session_id": "session_456"
        },
        {
            "event_type": EventType.USER_ACTION,
            "source": "web_app",
            "data": {"action": "purchase", "amount": 99.99, "product": "premium_plan"},
            "user_id": "user_123",
            "session_id": "session_456"
        },
        {
            "event_type": EventType.PERFORMANCE_EVENT,
            "source": "api_server",
            "data": {"endpoint": "/api/users", "response_time_ms": 245, "status": 200}
        },
        {
            "event_type": EventType.BUSINESS_EVENT,
            "source": "billing_service",
            "data": {"event": "subscription_created", "plan": "premium", "amount": 99.99}
        }
    ]
    
    recorded_events = []
    for event_data in user_events:
        event_id = analytics_manager.record_event(**event_data)
        recorded_events.append({
            "event_id": event_id,
            "event_type": event_data["event_type"].value,
            "source": event_data["source"]
        })
    
    # Wait for events to be processed
    await asyncio.sleep(1)
    
    # Get processed events
    processed_events = [event for event in analytics_manager.events.values() if event.processed]
    
    return {
        "message": "Event streaming demonstration completed",
        "recorded_events": recorded_events,
        "processed_events": len(processed_events),
        "event_types": list(set(event.event_type.value for event in processed_events))
    }

@app.post("/demo/dashboard-analytics")
async def dashboard_analytics_demo():
    """Demonstrate dashboard analytics and widgets"""
    
    # Create comprehensive dashboard
    analytics_widgets = [
        {
            "type": "metric_card",
            "title": "Active Users",
            "metric": "active_users_total",
            "format": "number"
        },
        {
            "type": "time_series_chart",
            "title": "Request Rate",
            "metric": "requests_per_second",
            "time_range": "1h",
            "aggregation": "average"
        },
        {
            "type": "pie_chart",
            "title": "Event Distribution",
            "breakdown": "event_type",
            "time_range": "24h"
        },
        {
            "type": "heatmap",
            "title": "API Response Times",
            "x_axis": "hour",
            "y_axis": "endpoint",
            "metric": "response_time_ms"
        },
        {
            "type": "alert_panel",
            "title": "Active Alerts",
            "show_only_triggered": True
        }
    ]
    
    dashboard_id = analytics_manager.create_dashboard(
        "Analytics Dashboard",
        "Comprehensive real-time analytics dashboard",
        analytics_widgets,
        refresh_interval_seconds=10
    )
    
    # Generate some sample data
    sample_metrics = [
        ("active_users_total", MetricType.GAUGE, 1234),
        ("requests_per_second", MetricType.COUNTER, 567),
        ("response_time_ms", MetricType.TIMER, 123),
        ("error_count", MetricType.COUNTER, 2)
    ]
    
    for name, metric_type, value in sample_metrics:
        analytics_manager.record_metric(name, metric_type, value)
    
    # Get dashboard and real-time data
    dashboard = analytics_manager.dashboards.get(dashboard_id)
    real_time_data = analytics_manager.get_real_time_aggregations()
    
    return {
        "message": "Dashboard analytics demonstration completed",
        "dashboard": dashboard.dict() if dashboard else None,
        "real_time_data": real_time_data,
        "widget_count": len(analytics_widgets),
        "refresh_interval": 10
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Real-time Analytics",
        "metric_types": [t.value for t in MetricType],
        "aggregation_types": [t.value for t in AggregationType],
        "event_types": [t.value for t in EventType],
        "endpoints": {
            "metrics": {
                "record": "POST /metrics",
                "get_by_name": "GET /metrics/{metric_name}"
            },
            "events": {
                "record": "POST /events",
                "get_by_type": "GET /events/{event_type}"
            },
            "dashboards": {
                "create": "POST /dashboards",
                "list": "GET /dashboards"
            },
            "alerts": {
                "create": "POST /alerts",
                "list": "GET /alerts"
            },
            "aggregations": {
                "create": "POST /aggregations",
                "real_time": "GET /aggregations/real-time"
            },
            "statistics": "GET /statistics"
        },
        "demo": {
            "real_time_metrics": "/demo/real-time-metrics",
            "event_streaming": "/demo/event-streaming",
            "dashboard_analytics": "/demo/dashboard-analytics"
        },
        "features": [
            "Real-time metric collection",
            "Event streaming and processing",
            "Live aggregations",
            "Custom dashboards",
            "Alert management",
            "Time-based aggregations",
            "Group-by functionality",
            "Multiple metric types"
        ],
        "analytics_concepts": {
            "metrics": "Numerical measurements over time",
            "events": "Discrete occurrences with context",
            "aggregations": "Real-time calculations on metrics",
            "dashboards": "Visual representation of data",
            "alerts": "Threshold-based notifications"
        },
        "metric_types": {
            "counter": "Cumulative value that only increases",
            "gauge": "Value that can go up or down",
            "histogram": "Distribution of values",
            "timer": "Duration measurements"
        },
        "real_time_features": {
            "stream_processing": "Process data as it arrives",
            "windowed_aggregations": "Calculate over time windows",
            "alerting": "Immediate threshold checking",
            "live_dashboards": "Auto-refreshing visualizations"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
