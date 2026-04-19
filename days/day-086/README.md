# Day 086 - Scaling Strategies

🎯 **Objective**
Master horizontal and vertical scaling strategies for high-traffic FastAPI applications.

📚 **Concepts Covered**
- Horizontal vs vertical scaling
- Auto-scaling configurations
- Load balancing algorithms
- Database scaling (read replicas, sharding)
- Caching at scale
- Queue-based scaling
- Performance testing under load

## Implementation

**Kubernetes HPA:**
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: fastapi-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: fastapi-app
  minReplicas: 2
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
      - type: Percent
        value: 100
        periodSeconds: 60
      - type: Pods
        value: 4
        periodSeconds: 60
      selectPolicy: Max
```

**Database Read Replicas:**
```python
from databases import Database
from sqlalchemy import create_engine

# Primary database (writes)
primary_db = Database(DATABASE_URL_PRIMARY)

# Read replicas (reads)
replica_1 = Database(DATABASE_URL_REPLICA_1)
replica_2 = Database(DATABASE_URL_REPLICA_2)

class DatabaseRouter:
    def __init__(self):
        self.read_counter = 0
    
    def get_read_database(self) -> Database:
        # Round-robin across replicas
        replicas = [replica_1, replica_2]
        db = replicas[self.read_counter % len(replicas)]
        self.read_counter += 1
        return db

router = DatabaseRouter()

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    # Read from replica
    db = router.get_read_database()
    return await db.fetch_one(query, {"id": user_id})

@app.post("/users")
async def create_user(user: UserCreate):
    # Write to primary
    await primary_db.execute(insert_query, user.dict())
```

🔍 **Real-World Context**
High-traffic systems, handling millions of requests, elastic scaling, cost-effective growth
