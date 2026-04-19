# Day 019 - MongoDB Integration with Motor

🎯 **Objective**
Learn to integrate FastAPI with NoSQL databases using MongoDB and Motor async driver.

📚 **Concepts Covered**
- SQL vs NoSQL databases
- MongoDB document structure
- Motor async driver
- ODM with Beanie or Motor
- Schema-less data modeling
- When to use MongoDB vs PostgreSQL

🧠 **Theory**

## SQL vs NoSQL

**PostgreSQL (Relational):**
```
Users Table:
id | name | email
1  | Alice| alice@example.com
```

Fixed schema, relationships via foreign keys.

**MongoDB (Document):**
```json
{
  "_id": ObjectId("..."),
  "name": "Alice",
  "email": "alice@example.com",
  "posts": [
    {"title": "Post 1", "content": "..."}
  ]
}
```

Flexible schema, embedded documents.

## Motor Setup

```python
from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URL = "mongodb://localhost:27017"
client = AsyncIOMotorClient(MONGODB_URL)
db = client["fastapi_db"]
```

## Document Operations

**Insert:**
```python
result = await db.users.insert_one({
    "name": "Alice",
    "email": "alice@example.com"
})
created_id = result.inserted_id
```

**Find:**
```python
user = await db.users.find_one({"_id": user_id})
users = await db.users.find({"active": True}).to_list(100)
```

**Update:**
```python
await db.users.update_one(
    {"_id": user_id},
    {"$set": {"name": "New Name"}}
)
```

## Beanie ODM (Optional)

Type-safe MongoDB with Pydantic:
```python
from beanie import Document, init_beanie

class User(Document):
    name: str
    email: str
    
    class Settings:
        name = "users"

# Initialize
await init_beanie(database=db, document_models=[User])
```

🔍 **Real-World Context**

MongoDB use cases:
- **Content Management**: Articles, blogs, comments
- **Catalogs**: Products with varying attributes
- **Real-time Analytics**: Time-series data
- **IoT Applications**: Device data streams
- **Social Networks**: User profiles, activity feeds
