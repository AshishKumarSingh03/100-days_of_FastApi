# Day 097 - Performance Optimization & Monitoring

🎯 **Objective**
Implement comprehensive performance optimization and monitoring system for enterprise ERP to ensure high availability, optimal performance, and proactive issue detection.

📚 **Concepts Covered**
- Metrics collection and aggregation
- Performance monitoring and alerting
- Real-time analytics and dashboards
- Load testing and optimization
- Performance benchmarking
- Distributed tracing
- Log aggregation and analysis
- System resource monitoring
- Business performance metrics
- Alerting and notification systems

🧠 **Theory**

## Performance Architecture

### Monitoring Stack
```
[Applications] -> [Metrics Collection] -> [Prometheus] -> [Grafana Dashboards]
               |                    |              |
[Logs] -> [Log Aggregation] -> [Elasticsearch] -> [Kibana]
               |                    |              |
[Traces] -> [Distributed Tracing] -> [Jaeger] -> [Trace Analysis]
               |                    |              |
[Alerts] -> [Alert Manager] -> [Notification Service] -> [Teams/Email/Slack]
```

### Performance Layers
1. **Application Performance**: Response times, throughput, error rates
2. **Infrastructure Performance**: CPU, memory, disk, network utilization
3. **Database Performance**: Query performance, connection pools, indexing
4. **Network Performance**: Latency, bandwidth, packet loss
5. **Business Performance**: Transaction rates, user engagement, conversion

### Metrics Collection
**Application Metrics:**
- Request/response times
- Error rates and types
- Throughput and concurrency
- Resource utilization
- Business KPIs

**System Metrics:**
- CPU and memory usage
- Disk I/O and space
- Network bandwidth
- Process counts
- Load averages

**Database Metrics:**
- Query execution times
- Connection pool usage
- Index performance
- Cache hit rates
- Transaction rates

### Performance Optimization Strategies
**Code Optimization:**
- Algorithm efficiency
- Memory usage optimization
- I/O operations optimization
- Concurrency patterns
- Caching strategies

**Infrastructure Optimization:**
- Resource allocation
- Load balancing
- Auto-scaling policies
- Network optimization
- Storage optimization

**Database Optimization:**
- Query optimization
- Index tuning
- Connection pooling
- Partitioning strategies
- Caching layers

## When to Use Performance Monitoring

**Use for:**
- Production systems requiring high availability
- Applications with performance SLAs
- Systems with complex architectures
- High-traffic applications
- Critical business systems

**Performance Thresholds:**
- Response times: P95 < 200ms, P99 < 500ms
- Error rates: < 0.1%
- Throughput: Based on business requirements
- Resource utilization: CPU < 80%, Memory < 85%
- Availability: > 99.9%

**Trade-offs:**
- ✅ Comprehensive visibility into system health
- ✅ Proactive issue detection
- ✅ Performance optimization insights
- ✅ Business impact analysis
- ⚠️ Monitoring infrastructure overhead
- ⚠️ Alert fatigue if not configured properly
- ⚠️ Storage requirements for metrics
- ⚠️ Complexity in distributed systems

🔍 **Real-World Context**

Performance monitoring is critical in:
- **E-commerce**: Real-time inventory updates, checkout performance, search optimization
- **Financial Services**: Transaction processing, risk calculations, compliance reporting
- **Healthcare**: Patient data processing, real-time monitoring, regulatory compliance
- **Social Media**: Feed processing, content delivery, user interaction tracking
- **IoT Platforms**: Device telemetry, real-time analytics, predictive maintenance

**Performance Impact:**
- User experience and satisfaction
- Revenue and conversion rates
- System reliability and availability
- Operational costs and efficiency
- Competitive advantage
- Customer retention

**Monitoring Challenges:**
- Distributed system complexity
- High volume data processing
- Real-time analysis requirements
- Alert noise vs. real issues
- Cross-service correlation
- Performance baseline establishment

---

## 🚀 Advanced Challenge

Build a comprehensive performance monitoring system with:

1. **Multi-Layer Monitoring**:
   - Application performance metrics
   - Infrastructure resource monitoring
   - Database performance tracking
   - Network performance analysis
   - Business KPI monitoring

2. **Real-Time Analytics**:
   - Live dashboards
   - Real-time alerting
   - Performance trend analysis
   - Anomaly detection
   - Predictive scaling

3. **Advanced Optimization**:
   - Automated performance tuning
   - Resource optimization
   - Load balancing strategies
   - Caching optimization
   - Database query optimization

---

**Next Day:** Testing & Quality Assurance - Deep dive into comprehensive testing frameworks, quality assurance processes, and automated testing strategies
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime

class Metric(Base):
    __tablename__ = "metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Metric Identification
    name = Column(String(255), nullable=False)
    metric_type = Column(String(100), nullable=False)  # counter, gauge, histogram, timer
    service = Column(String(100), nullable=False)
    endpoint = Column(String(255))
    
    # Metric Values
    value = Column(Float, nullable=False)
    unit = Column(String(50))  # ms, bytes, requests, percent
    
    # Context Information
    tags = Column(JSON)  # Additional context labels
    environment = Column(String(50))  # development, staging, production
    
    # Metadata
    timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class PerformanceThreshold(Base):
    __tablename__ = "performance_thresholds"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Threshold Configuration
    metric_name = Column(String(255), nullable=False)
    service = Column(String(100), nullable=False)
    
    # Threshold Values
    warning_threshold = Column(Float)
    critical_threshold = Column(Float)
    comparison_operator = Column(String(10), default=">")  # >, <, >=, <=
    
    # Threshold Conditions
    evaluation_window = Column(Integer, default=300)  # seconds
    consecutive_violations = Column(Integer, default=3)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Alert Details
    alert_type = Column(String(100), nullable=False)  # performance, availability, error_rate
    severity = Column(String(20), nullable=False)  # info, warning, critical
    
    # Alert Content
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    metric_name = Column(String(255))
    current_value = Column(Float)
    threshold_value = Column(Float)
    
    # Alert Status
    status = Column(String(50), default="open")  # open, acknowledged, resolved
    acknowledged_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    
    # Notification Information
    notification_channels = Column(ARRAY(String))  # email, slack, teams, sms
    notification_sent = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PerformanceReport(Base):
    __tablename__ = "performance_reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    
    # Report Details
    report_type = Column(String(100), nullable=False)  # daily, weekly, monthly, custom
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Report Data
    metrics_summary = Column(JSON, nullable=False)
    performance_trends = Column(JSON)
    identified_issues = Column(JSON)
    recommendations = Column(JSON)
    
    # Report Status
    status = Column(String(50), default="generated")  # generated, sent, reviewed
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    generated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
```

### Performance Monitoring Service
```python
# services/monitoring-service/app/services/performance_service.py
from typing import Dict, Any, List, Optional
import time
import psutil
import asyncio
from datetime import datetime, timedelta
import aiohttp
from prometheus_client import CollectorRegistry, Gauge, Counter, Histogram, push_to_gateway

class PerformanceService:
    def __init__(self, db: Session, redis_client):
        self.db = db
        self.redis = redis_client
        self.registry = CollectorRegistry()
        self.metrics = {}
        self._setup_prometheus_metrics()
    
    def _setup_prometheus_metrics(self):
        """Setup Prometheus metrics collection"""
        
        # Application metrics
        self.metrics['request_count'] = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status'],
            registry=self.registry
        )
        
        self.metrics['request_duration'] = Histogram(
            'http_request_duration_seconds',
            'HTTP request duration',
            ['method', 'endpoint'],
            registry=self.registry
        )
        
        self.metrics['active_connections'] = Gauge(
            'active_connections',
            'Active connections',
            registry=self.registry
        )
        
        # System metrics
        self.metrics['cpu_usage'] = Gauge(
            'cpu_usage_percent',
            'CPU usage percentage',
            registry=self.registry
        )
        
        self.metrics['memory_usage'] = Gauge(
            'memory_usage_bytes',
            'Memory usage in bytes',
            registry=self.registry
        )
        
        self.metrics['disk_usage'] = Gauge(
            'disk_usage_percent',
            'Disk usage percentage',
            ['device'],
            registry=self.registry
        )
    
    async def collect_application_metrics(
        self,
        tenant_id: str,
        service_name: str,
        metrics_data: Dict[str, Any]
    ):
        """Collect application performance metrics"""
        
        timestamp = datetime.utcnow()
        
        for metric_name, value in metrics_data.items():
            # Store in database
            metric = Metric(
                tenant_id=tenant_id,
                name=metric_name,
                metric_type=self._determine_metric_type(metric_name, value),
                service=service_name,
                value=float(value),
                unit=self._get_metric_unit(metric_name),
                tags={"source": "application"},
                environment=metrics_data.get("environment", "production"),
                timestamp=timestamp
            )
            
            self.db.add(metric)
            
            # Update Prometheus metrics
            if metric_name == "request_count":
                self.metrics['request_count'].labels(
                    method=metrics_data.get("method", "GET"),
                    endpoint=metrics_data.get("endpoint", "/"),
                    status=metrics_data.get("status", "200")
                ).inc(value)
            elif metric_name == "request_duration":
                self.metrics['request_duration'].labels(
                    method=metrics_data.get("method", "GET"),
                    endpoint=metrics_data.get("endpoint", "/")
                ).observe(value)
        
        self.db.commit()
        
        # Check performance thresholds
        await self._check_performance_thresholds(tenant_id, service_name, metrics_data)
    
    async def collect_system_metrics(self, tenant_id: str):
        """Collect system performance metrics"""
        
        # CPU metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory metrics
        memory = psutil.virtual_memory()
        
        # Disk metrics
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        
        # Network metrics
        network = psutil.net_io_counters()
        
        system_metrics = {
            "cpu_usage": cpu_percent,
            "cpu_cores": cpu_count,
            "memory_total": memory.total,
            "memory_used": memory.used,
            "memory_percent": memory.percent,
            "disk_total": disk.total,
            "disk_used": disk.used,
            "disk_percent": disk_percent,
            "network_bytes_sent": network.bytes_sent,
            "network_bytes_recv": network.bytes_recv,
            "load_average": psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0
        }
        
        timestamp = datetime.utcnow()
        
        # Store system metrics
        for metric_name, value in system_metrics.items():
            metric = Metric(
                tenant_id=tenant_id,
                name=metric_name,
                metric_type="gauge",
                service="system",
                value=float(value),
                unit=self._get_metric_unit(metric_name),
                tags={"source": "system"},
                environment="production",
                timestamp=timestamp
            )
            
            self.db.add(metric)
        
        # Update Prometheus metrics
        self.metrics['cpu_usage'].set(cpu_percent)
        self.metrics['memory_usage'].set(memory.used)
        
        # Update disk usage for each device
        disk_partitions = psutil.disk_partitions()
        for partition in disk_partitions:
            try:
                disk_usage = psutil.disk_usage(partition.mountpoint)
                device_percent = (disk_usage.used / disk_usage.total) * 100
                self.metrics['disk_usage'].labels(device=partition.device).set(device_percent)
            except:
                pass
        
        self.db.commit()
        
        # Check system thresholds
        await self._check_system_thresholds(tenant_id, system_metrics)
    
    async def collect_database_metrics(self, tenant_id: str, db_connection):
        """Collect database performance metrics"""
        
        try:
            # Connection pool metrics
            pool_size = db_connection.pool.size()
            pool_checked_in = db_connection.pool.checkedin()
            pool_checked_out = db_connection.pool.checkedout()
            
            # Query performance metrics
            slow_queries = await self._get_slow_query_count(db_connection)
            query_cache_hit_rate = await self._get_query_cache_hit_rate(db_connection)
            
            # Database size metrics
            db_size = await self._get_database_size(db_connection)
            
            db_metrics = {
                "connection_pool_size": pool_size,
                "active_connections": pool_checked_out,
                "idle_connections": pool_checked_in - pool_checked_out,
                "slow_queries": slow_queries,
                "query_cache_hit_rate": query_cache_hit_rate,
                "database_size": db_size
            }
            
            timestamp = datetime.utcnow()
            
            # Store database metrics
            for metric_name, value in db_metrics.items():
                metric = Metric(
                    tenant_id=tenant_id,
                    name=metric_name,
                    metric_type="gauge" if "count" not in metric_name else "counter",
                    service="database",
                    value=float(value),
                    unit=self._get_metric_unit(metric_name),
                    tags={"source": "database"},
                    environment="production",
                    timestamp=timestamp
                )
                
                self.db.add(metric)
            
            self.db.commit()
            
            # Check database thresholds
            await self._check_database_thresholds(tenant_id, db_metrics)
            
        except Exception as e:
            logger.error(f"Error collecting database metrics: {e}")
    
    async def analyze_performance_trends(
        self,
        tenant_id: str,
        service_name: str,
        period_hours: int = 24
    ) -> Dict[str, Any]:
        """Analyze performance trends over time"""
        
        start_time = datetime.utcnow() - timedelta(hours=period_hours)
        
        # Get metrics for the period
        metrics = self.db.query(Metric).filter(
            Metric.tenant_id == tenant_id,
            Metric.service == service_name,
            Metric.timestamp >= start_time
        ).all()
        
        # Group by metric name
        metric_groups = {}
        for metric in metrics:
            if metric.name not in metric_groups:
                metric_groups[metric.name] = []
            metric_groups[metric.name].append(metric)
        
        # Calculate trends
        trends = {}
        for metric_name, metric_list in metric_groups.items():
            if len(metric_list) < 2:
                continue
            
            # Sort by timestamp
            metric_list.sort(key=lambda x: x.timestamp)
            
            values = [m.value for m in metric_list]
            
            # Calculate trend
            if len(values) >= 2:
                first_half = values[:len(values)//2]
                second_half = values[len(values)//2:]
                
                first_avg = sum(first_half) / len(first_half)
                second_avg = sum(second_half) / len(second_half)
                
                trend_percent = ((second_avg - first_avg) / first_avg) * 100 if first_avg != 0 else 0
                
                trends[metric_name] = {
                    "current_value": values[-1],
                    "average_value": sum(values) / len(values),
                    "min_value": min(values),
                    "max_value": max(values),
                    "trend_percent": trend_percent,
                    "trend_direction": "improving" if trend_percent < 0 else "degrading" if trend_percent > 5 else "stable",
                    "data_points": len(values)
                }
        
        return {
            "service": service_name,
            "period_hours": period_hours,
            "trends": trends,
            "analyzed_at": datetime.utcnow()
        }
    
    async def generate_performance_report(
        self,
        tenant_id: str,
        report_type: str = "daily"
    ) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        
        # Determine time period
        if report_type == "daily":
            period_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            period_end = period_start + timedelta(days=1)
        elif report_type == "weekly":
            period_start = datetime.utcnow() - timedelta(days=datetime.utcnow().weekday())
            period_end = period_start + timedelta(days=7)
        elif report_type == "monthly":
            period_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            # Calculate end of month
            next_month = period_start.replace(day=28) + timedelta(days=4)
            period_end = next_month - timedelta(days=next_month.day)
        else:
            raise ValueError("Invalid report type")
        
        # Get metrics for period
        metrics = self.db.query(Metric).filter(
            Metric.tenant_id == tenant_id,
            Metric.timestamp >= period_start,
            Metric.timestamp < period_end
        ).all()
        
        # Analyze performance
        analysis = await self._analyze_performance_data(metrics)
        
        # Identify issues
        issues = await self._identify_performance_issues(tenant_id, period_start, period_end)
        
        # Generate recommendations
        recommendations = await self._generate_performance_recommendations(analysis, issues)
        
        # Create report
        report = PerformanceReport(
            tenant_id=tenant_id,
            report_type=report_type,
            period_start=period_start,
            period_end=period_end,
            metrics_summary=analysis["summary"],
            performance_trends=analysis["trends"],
            identified_issues=issues,
            recommendations=recommendations,
            status="generated"
        )
        
        self.db.add(report)
        self.db.commit()
        
        return {
            "report_id": str(report.id),
            "report_type": report_type,
            "period": {
                "start": period_start,
                "end": period_end
            },
            "summary": analysis["summary"],
            "trends": analysis["trends"],
            "issues": issues,
            "recommendations": recommendations,
            "generated_at": datetime.utcnow()
        }
    
    async def _check_performance_thresholds(
        self,
        tenant_id: str,
        service_name: str,
        metrics_data: Dict[str, Any]
    ):
        """Check performance against configured thresholds"""
        
        # Get active thresholds
        thresholds = self.db.query(PerformanceThreshold).filter(
            PerformanceThreshold.tenant_id == tenant_id,
            PerformanceThreshold.service == service_name,
            PerformanceThreshold.is_active == True
        ).all()
        
        for threshold in thresholds:
            if threshold.metric_name in metrics_data:
                current_value = metrics_data[threshold.metric_name]
                
                # Check if threshold is violated
                if self._evaluate_threshold(
                    current_value,
                    threshold.warning_threshold,
                    threshold.comparison_operator
                ):
                    await self._create_performance_alert(
                        tenant_id,
                        threshold,
                        current_value,
                        "warning"
                    )
                
                elif self._evaluate_threshold(
                    current_value,
                    threshold.critical_threshold,
                    threshold.comparison_operator
                ):
                    await self._create_performance_alert(
                        tenant_id,
                        threshold,
                        current_value,
                        "critical"
                    )
    
    def _determine_metric_type(self, metric_name: str, value: Any) -> str:
        """Determine metric type based on name and value"""
        if "count" in metric_name or "total" in metric_name:
            return "counter"
        elif "duration" in metric_name or "time" in metric_name:
            return "histogram"
        else:
            return "gauge"
    
    def _get_metric_unit(self, metric_name: str) -> str:
        """Get appropriate unit for metric"""
        unit_mapping = {
            "request_count": "requests",
            "request_duration": "ms",
            "cpu_usage": "percent",
            "memory_usage": "bytes",
            "disk_usage": "percent",
            "error_rate": "percent",
            "throughput": "requests/sec"
        }
        return unit_mapping.get(metric_name, "count")
    
    def _evaluate_threshold(self, value: float, threshold: float, operator: str) -> bool:
        """Evaluate threshold condition"""
        if operator == ">":
            return value > threshold
        elif operator == "<":
            return value < threshold
        elif operator == ">=":
            return value >= threshold
        elif operator == "<=":
            return value <= threshold
        return False
```

## **Real-World Context**
Enterprise performance monitoring requires comprehensive collection of metrics across all system layers, intelligent analysis of trends, and proactive alerting to prevent performance degradation.

## **Learning Outcomes**
- Comprehensive metrics collection
- Performance threshold monitoring
- Trend analysis and prediction
- Alerting and notification systems
- Performance optimization strategies
- Business impact analysis
