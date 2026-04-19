"""
Day 043 Solution: Real-time Analytics & Data Processing
Demonstrates real-time analytics and stream data processing.
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import uuid

app = FastAPI(
    title="Real-time Analytics & Data Processing",
    description="Real-time analytics and stream data processing demonstration",
    version="1.0.0"
)

# Enums
class EventType(str, Enum):
    PAGE_VIEW = "page_view"
    CLICK = "click"
    PURCHASE = "purchase"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    ERROR = "error"
    PERFORMANCE = "performance"

class AggregationType(str, Enum):
    COUNT = "count"
    SUM = "sum"
    AVERAGE = "average"
    MIN = "min"
    MAX = "max"
    UNIQUE = "unique"

class TimeWindow(str, Enum):
    SECOND = "1s"
    MINUTE = "1m"
    HOUR = "1h"
    DAY = "1d"

# Models
class AnalyticsEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    user_id: Optional[str] = None
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    properties: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}

class Metric(BaseModel):
    name: str
    value: float
    timestamp: datetime = Field(default_factory=datetime.now)
    tags: Dict[str, str] = {}
    dimensions: Dict[str, Any] = {}

class AggregatedMetric(BaseModel):
    metric_name: str
    aggregation_type: AggregationType
    time_window: TimeWindow
    value: float
    timestamp: datetime
    sample_count: int
    tags: Dict[str, str] = {}

class Alert(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metric_name: str
    condition: str
    threshold: float
    current_value: float
    severity: str = "warning"
    timestamp: datetime = Field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None

class Dashboard(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    widgets: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

# Event Stream Processor
class EventStreamProcessor:
    def __init__(self):
        self.events = []
        self.metrics = []
        self.aggregations = {}
        self.alerts = []
        self.rules = {}
        self.subscribers = []
        self.max_events = 10000
    
    async def process_event(self, event: AnalyticsEvent):
        """Process incoming analytics event"""
        # Store event
        self.events.append(event)
        
        # Maintain event limit
        if len(self.events) > self.max_events:
            self.events = self.events[-self.max_events:]
        
        # Extract metrics
        await self._extract_metrics(event)
        
        # Update aggregations
        await self._update_aggregations(event)
        
        # Check alerts
        await self._check_alerts(event)
        
        # Notify subscribers
        await self._notify_subscribers(event)
    
    async def _extract_metrics(self, event: AnalyticsEvent):
        """Extract metrics from event"""
        if event.event_type == EventType.PAGE_VIEW:
            metric = Metric(
                name="page_views",
                value=1,
                tags={"event_type": event.event_type.value},
                dimensions={"page": event.properties.get("page", "unknown")}
            )
            self.metrics.append(metric)
        
        elif event.event_type == EventType.CLICK:
            metric = Metric(
                name="clicks",
                value=1,
                tags={"event_type": event.event_type.value},
                dimensions={"element": event.properties.get("element", "unknown")}
            )
            self.metrics.append(metric)
        
        elif event.event_type == EventType.PURCHASE:
            metric = Metric(
                name="revenue",
                value=float(event.properties.get("amount", 0)),
                tags={"event_type": event.event_type.value},
                dimensions={"product": event.properties.get("product", "unknown")}
            )
            self.metrics.append(metric)
    
    async def _update_aggregations(self, event: AnalyticsEvent):
        """Update time-based aggregations"""
        now = datetime.now()
        
        # Update different time windows
        for window in TimeWindow:
            window_start = self._get_window_start(now, window)
            window_key = f"{event.event_type.value}_{window.value}"
            
            if window_key not in self.aggregations:
                self.aggregations[window_key] = {}
            
            time_key = window_start.isoformat()
            if time_key not in self.aggregations[window_key]:
                self.aggregations[window_key][time_key] = {
                    "count": 0,
                    "sum": 0,
                    "values": []
                }
            
            self.aggregations[window_key][time_key]["count"] += 1
            
            # Add value for numeric properties
            if "amount" in event.properties:
                amount = float(event.properties["amount"])
                self.aggregations[window_key][time_key]["sum"] += amount
                self.aggregations[window_key][time_key]["values"].append(amount)
    
    def _get_window_start(self, timestamp: datetime, window: TimeWindow) -> datetime:
        """Get window start time"""
        if window == TimeWindow.SECOND:
            return timestamp.replace(microsecond=0)
        elif window == TimeWindow.MINUTE:
            return timestamp.replace(second=0, microsecond=0)
        elif window == TimeWindow.HOUR:
            return timestamp.replace(minute=0, second=0, microsecond=0)
        elif window == TimeWindow.DAY:
            return timestamp.replace(hour=0, minute=0, second=0, microsecond=0)
        return timestamp
    
    async def _check_alerts(self, event: AnalyticsEvent):
        """Check alert conditions"""
        for rule_name, rule in self.rules.items():
            if await self._evaluate_rule(rule, event):
                alert = Alert(
                    metric_name=rule["metric"],
                    condition=rule["condition"],
                    threshold=rule["threshold"],
                    current_value=rule["current_value"]
                )
                self.alerts.append(alert)
    
    async def _evaluate_rule(self, rule: Dict[str, Any], event: AnalyticsEvent) -> bool:
        """Evaluate alert rule"""
        # Simple rule evaluation for demo
        if rule["metric"] == "error_rate" and event.event_type == EventType.ERROR:
            return True
        elif rule["metric"] == "page_views" and event.event_type == EventType.PAGE_VIEW:
            # Check if page views exceeded threshold in last minute
            recent_events = [e for e in self.events 
                          if e.event_type == EventType.PAGE_VIEW 
                          and e.timestamp > datetime.now() - timedelta(minutes=1)]
            rule["current_value"] = len(recent_events)
            return len(recent_events) > rule["threshold"]
        
        return False
    
    async def _notify_subscribers(self, event: AnalyticsEvent):
        """Notify WebSocket subscribers"""
        message = {
            "type": "event",
            "data": event.dict()
        }
        
        for subscriber in self.subscribers:
            try:
                await subscriber.send_text(json.dumps(message))
            except:
                pass  # Connection closed
    
    def add_alert_rule(self, name: str, metric: str, condition: str, threshold: float):
        """Add alert rule"""
        self.rules[name] = {
            "metric": metric,
            "condition": condition,
            "threshold": threshold,
            "current_value": 0
        }
    
    def get_aggregated_metrics(self, metric_name: str, time_window: TimeWindow, 
                            aggregation_type: AggregationType) -> List[AggregatedMetric]:
        """Get aggregated metrics"""
        results = []
        window_key = f"{metric_name}_{time_window.value}"
        
        if window_key in self.aggregations:
            for time_key, data in self.aggregations[window_key].items():
                if aggregation_type == AggregationType.COUNT:
                    value = data["count"]
                elif aggregation_type == AggregationType.SUM:
                    value = data["sum"]
                elif aggregation_type == AggregationType.AVERAGE:
                    value = data["sum"] / data["count"] if data["count"] > 0 else 0
                elif aggregation_type == AggregationType.MIN:
                    value = min(data["values"]) if data["values"] else 0
                elif aggregation_type == AggregationType.MAX:
                    value = max(data["values"]) if data["values"] else 0
                else:
                    value = data["count"]
                
                aggregated = AggregatedMetric(
                    metric_name=metric_name,
                    aggregation_type=aggregation_type,
                    time_window=time_window,
                    value=value,
                    timestamp=datetime.fromisoformat(time_key),
                    sample_count=data["count"]
                )
                results.append(aggregated)
        
        return sorted(results, key=lambda x: x.timestamp, reverse=True)
    
    def get_real_time_stats(self) -> Dict[str, Any]:
        """Get real-time statistics"""
        now = datetime.now()
        last_minute = now - timedelta(minutes=1)
        last_hour = now - timedelta(hours=1)
        
        recent_events = [e for e in self.events if e.timestamp > last_minute]
        hourly_events = [e for e in self.events if e.timestamp > last_hour]
        
        # Count by event type
        event_counts = {}
        for event in recent_events:
            event_counts[event.event_type.value] = event_counts.get(event.event_type.value, 0) + 1
        
        # Active users
        active_users = set()
        for event in hourly_events:
            if event.user_id:
                active_users.add(event.user_id)
        
        return {
            "events_last_minute": len(recent_events),
            "events_last_hour": len(hourly_events),
            "active_users": len(active_users),
            "event_types": event_counts,
            "total_events": len(self.events),
            "total_metrics": len(self.metrics),
            "active_alerts": len([a for a in self.alerts if not a.resolved])
        }

# Dashboard Manager
class DashboardManager:
    def __init__(self):
        self.dashboards = {}
        self.widget_types = {
            "counter": {"title": "Counter", "description": "Display a single metric"},
            "chart": {"title": "Chart", "description": "Display time series data"},
            "table": {"title": "Table", "description": "Display tabular data"},
            "gauge": {"title": "Gauge", "description": "Display gauge meter"}
        }
    
    def create_dashboard(self, name: str, description: str) -> Dashboard:
        """Create new dashboard"""
        dashboard = Dashboard(name=name, description=description)
        self.dashboards[dashboard.id] = dashboard
        return dashboard
    
    def add_widget(self, dashboard_id: str, widget_type: str, config: Dict[str, Any]) -> bool:
        """Add widget to dashboard"""
        dashboard = self.dashboards.get(dashboard_id)
        if not dashboard:
            return False
        
        widget = {
            "id": str(uuid.uuid4()),
            "type": widget_type,
            "config": config,
            "created_at": datetime.now()
        }
        
        dashboard.widgets.append(widget)
        dashboard.updated_at = datetime.now()
        return True
    
    def get_dashboard(self, dashboard_id: str) -> Optional[Dashboard]:
        """Get dashboard by ID"""
        return self.dashboards.get(dashboard_id)
    
    def list_dashboards(self) -> List[Dashboard]:
        """List all dashboards"""
        return list(self.dashboards.values())

# Initialize components
event_processor = EventStreamProcessor()
dashboard_manager = DashboardManager()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        event_processor.subscribers.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in event_processor.subscribers:
            event_processor.subscribers.remove(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# API Endpoints
@app.post("/events")
async def track_event(event: AnalyticsEvent):
    """Track analytics event"""
    await event_processor.process_event(event)
    return {"status": "tracked", "event_id": event.id}

@app.get("/events")
async def get_events(limit: int = 100, event_type: Optional[EventType] = None):
    """Get analytics events"""
    events = event_processor.events
    
    if event_type:
        events = [e for e in events if e.event_type == event_type]
    
    return {"events": events[-limit:], "total": len(events)}

@app.get("/metrics/aggregated")
async def get_aggregated_metrics(
    metric_name: str,
    time_window: TimeWindow = TimeWindow.MINUTE,
    aggregation_type: AggregationType = AggregationType.COUNT
):
    """Get aggregated metrics"""
    metrics = event_processor.get_aggregated_metrics(metric_name, time_window, aggregation_type)
    return {"metrics": [m.dict() for m in metrics]}

@app.get("/stats/realtime")
async def get_real_time_stats():
    """Get real-time statistics"""
    return event_processor.get_real_time_stats()

@app.post("/alerts/rules")
async def add_alert_rule(name: str, metric: str, condition: str, threshold: float):
    """Add alert rule"""
    event_processor.add_alert_rule(name, metric, condition, threshold)
    return {"message": f"Alert rule '{name}' added"}

@app.get("/alerts")
async def get_alerts(active_only: bool = False):
    """Get alerts"""
    alerts = event_processor.alerts
    if active_only:
        alerts = [a for a in alerts if not a.resolved]
    
    return {"alerts": [a.dict() for a in alerts[-50:]]}

@app.post("/dashboards")
async def create_dashboard(name: str, description: str):
    """Create dashboard"""
    dashboard = dashboard_manager.create_dashboard(name, description)
    return dashboard.dict()

@app.get("/dashboards")
async def list_dashboards():
    """List dashboards"""
    dashboards = dashboard_manager.list_dashboards()
    return {"dashboards": [d.dict() for d in dashboards]}

@app.post("/dashboards/{dashboard_id}/widgets")
async def add_widget(dashboard_id: str, widget_type: str, config: Dict[str, Any]):
    """Add widget to dashboard"""
    success = dashboard_manager.add_widget(dashboard_id, widget_type, config)
    if not success:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    
    return {"message": "Widget added successfully"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Demo endpoints
@app.post("/demo/generate-events")
async def generate_demo_events():
    """Generate demo analytics events"""
    
    event_types = [EventType.PAGE_VIEW, EventType.CLICK, EventType.PURCHASE, EventType.USER_LOGIN]
    pages = ["/home", "/products", "/about", "/contact"]
    products = ["laptop", "mouse", "keyboard", "monitor"]
    
    generated_events = []
    
    for i in range(100):
        event_type = event_types[i % len(event_types)]
        
        properties = {}
        if event_type == EventType.PAGE_VIEW:
            properties["page"] = pages[i % len(pages)]
        elif event_type == EventType.CLICK:
            properties["element"] = f"button_{i % 5}"
        elif event_type == EventType.PURCHASE:
            properties["product"] = products[i % len(products)]
            properties["amount"] = (i % 10 + 1) * 10.0
        
        event = AnalyticsEvent(
            event_type=event_type,
            user_id=f"user_{i % 20}",
            session_id=f"session_{i % 10}",
            properties=properties
        )
        
        await event_processor.process_event(event)
        generated_events.append(event.dict())
    
    return {
        "message": f"Generated {len(generated_events)} demo events",
        "event_types": list(set(e["event_type"] for e in generated_events))
    }

@app.post("/demo/setup-dashboard")
async def setup_demo_dashboard():
    """Setup demo dashboard with widgets"""
    
    # Create dashboard
    dashboard = dashboard_manager.create_dashboard(
        "Analytics Overview",
        "Real-time analytics dashboard with key metrics"
    )
    
    # Add widgets
    widgets = [
        {
            "type": "counter",
            "config": {
                "title": "Total Events",
                "metric": "events_last_minute",
                "refresh_interval": 5
            }
        },
        {
            "type": "chart",
            "config": {
                "title": "Page Views Over Time",
                "metric": "page_views",
                "time_window": "1h",
                "chart_type": "line"
            }
        },
        {
            "type": "gauge",
            "config": {
                "title": "Active Users",
                "metric": "active_users",
                "max_value": 1000
            }
        },
        {
            "type": "table",
            "config": {
                "title": "Recent Events",
                "limit": 10,
                "columns": ["event_type", "timestamp", "user_id"]
            }
        }
    ]
    
    for widget in widgets:
        dashboard_manager.add_widget(dashboard.id, widget["type"], widget["config"])
    
    return {
        "message": "Demo dashboard created",
        "dashboard": dashboard.dict(),
        "widgets_added": len(widgets)
    }

@app.post("/demo/setup-alerts")
async def setup_demo_alerts():
    """Setup demo alert rules"""
    
    rules = [
        {"name": "high_error_rate", "metric": "error_rate", "condition": ">", "threshold": 5},
        {"name": "high_page_views", "metric": "page_views", "condition": ">", "threshold": 50},
        {"name": "low_revenue", "metric": "revenue", "condition": "<", "threshold": 100}
    ]
    
    for rule in rules:
        event_processor.add_alert_rule(
            rule["name"], 
            rule["metric"], 
            rule["condition"], 
            rule["threshold"]
        )
    
    return {
        "message": f"Setup {len(rules)} demo alert rules",
        "rules": rules
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Real-time Analytics & Data Processing",
        "event_types": [t.value for t in EventType],
        "aggregation_types": [t.value for t in AggregationType],
        "time_windows": [w.value for w in TimeWindow],
        "endpoints": {
            "events": {
                "track": "POST /events",
                "list": "GET /events"
            },
            "metrics": {
                "aggregated": "GET /metrics/aggregated"
            },
            "stats": {
                "realtime": "GET /stats/realtime"
            },
            "alerts": {
                "add_rule": "POST /alerts/rules",
                "list": "GET /alerts"
            },
            "dashboards": {
                "create": "POST /dashboards",
                "list": "GET /dashboards",
                "add_widget": "POST /dashboards/{dashboard_id}/widgets"
            },
            "websocket": "WS /ws"
        },
        "demo": {
            "generate_events": "/demo/generate-events",
            "setup_dashboard": "/demo/setup-dashboard",
            "setup_alerts": "/demo/setup-alerts"
        },
        "features": [
            "Real-time event processing",
            "Stream analytics",
            "Time-based aggregations",
            "Alert management",
            "Dashboard creation",
            "WebSocket streaming",
            "Metric extraction"
        ],
        "analytics_concepts": {
            "event_streaming": "Process events as they arrive",
            "time_windows": "Aggregate data over time periods",
            "real_time_alerts": "Trigger alerts on conditions",
            "live_dashboards": "Display real-time metrics"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
