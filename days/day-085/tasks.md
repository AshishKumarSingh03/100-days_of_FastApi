# Day 085 - Tasks

## Task 1: Prometheus Setup

Install and configure Prometheus:
1. Deploy Prometheus server
2. Configure scrape targets
3. Add FastAPI app as target
4. Query metrics with PromQL

---

## Task 2: Grafana Dashboards

Create monitoring dashboards:
1. Install Grafana
2. Add Prometheus data source
3. Create API metrics dashboard
4. Setup alerting rules

---

## Task 3: Structured Logging

Implement JSON logging:
1. Use structlog or loguru
2. Add contextual information
3. Include request IDs
4. Ship logs to ELK

---

## Task 4: Distributed Tracing

Add Jaeger/OpenTelemetry:
1. Instrument with OpenTelemetry
2. Export traces to Jaeger
3. View trace waterfall
4. Identify bottlenecks

---

## Task 5: Alert Configuration

Setup monitoring alerts:
1. Error rate > threshold
2. Latency P95 > SLA
3. Resource exhaustion
4. Service down detection

---

## 🧪 Assignment

Build **Complete Observability Stack**:

**Requirements:**
- Metrics collection:
  - Prometheus server
  - Node exporter (system metrics)
  - Custom business metrics
  - Service level indicators (SLIs)
- Visualization:
  - Grafana dashboards
  - Real-time metrics
  - Historical trends
  - Service health overview
- Logging:
  - Structured JSON logs
  - Log aggregation (Loki or ELK)
  - Log correlation with traces
  - Search and analysis
- Tracing:
  - Distributed tracing
  - Span annotations
  - Service dependency map
  - Latency breakdown
- Alerting:
  - PagerDuty/OpsGenie integration
  - Slack notifications
  - Email alerts
  - On-call rotation
- SLO/SLI tracking:
  - Define service level objectives
  - Track error budgets
  - Burn rate monitoring
  - Availability reporting

**Example docker-compose for observability:**
```yaml
version: '3.11'

services:
  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"  # UI
      - "14268:14268"  # Collector

  loki:
    image: grafana/loki:latest
    ports:
      - "3100:3100"

  promtail:
    image: grafana/promtail:latest
    volumes:
      - /var/log:/var/log
      - ./promtail-config.yml:/etc/promtail/config.yml

volumes:
  grafana_data:
```

---

## 🚀 Advanced Challenge

1. **Custom Metrics**: Business KPIs tracking
2. **Anomaly Detection**: ML-based alerting
3. **Synthetic Monitoring**: Uptime checks from multiple locations
4. **Cost Monitoring**: Track cloud spend in real-time

**Next Day:** Scaling Strategies
