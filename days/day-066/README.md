# Day 066 - Microservices Communication Patterns

🎯 **Objective**
Learn patterns for effective communication between microservices.

📚 **Concepts Covered**
- Synchronous vs asynchronous communication
- API Gateway pattern
- Service mesh basics
- Circuit breaker in distributed systems
- Distributed tracing
- Health checks and readiness probes

## Implementation

**API Gateway:**
```python
from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI()

@app.api_route("/api/{service:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def gateway(service: str, request: Request):
    # Route to appropriate service
    service_url = f"http://{service}-service:8000"
    
    async with httpx.AsyncClient() as client:
        try:
            # Forward request
            response = await client.request(
                method=request.method,
                url=f"{service_url}/{request.url.path}",
                headers=dict(request.headers),
                content=await request.body(),
                params=request.query_params,
                timeout=30.0
            )
            
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except httpx.TimeoutException:
            raise HTTPException(504, "Service timeout")
        except httpx.ConnectError:
            raise HTTPException(503, "Service unavailable")

# Health check aggregation
@app.get("/health")
async def health():
    services = ["user-service", "order-service", "payment-service"]
    health_status = {}
    
    async with httpx.AsyncClient() as client:
        for service in services:
            try:
                response = await client.get(
                    f"http://{service}:8000/health",
                    timeout=5.0
                )
                health_status[service] = response.json()
            except Exception as e:
                health_status[service] = {"status": "unhealthy", "error": str(e)}
    
    return health_status
```

🔍 **Real-World Context**
Microservices architectures, distributed systems, cloud-native applications, service orchestration
