"""
Example 1: Basic MongoDB Operations
Demonstrates fundamental MongoDB CRUD operations with Motor.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId

app = FastAPI(title="Basic MongoDB Operations")

# Models
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

class User(BaseModel):
    id: PyObjectId
    username: str
    email: str
    created_at: datetime

class UserCreate(BaseModel):
    username: str
    email: str

# Mock MongoDB with Motor
class MockMotorClient:
    def __init__(self):
        self.collections = {
            "users": {}
        }
    
    def get_database(self, db_name: str):
        return MockDatabase(self.collections)

class MockDatabase:
    def __init__(self, collections: Dict[str, Dict]):
        self.collections = collections
    
    def __getitem__(self, collection_name: str):
        return MockCollection(self.collections[collection_name])

class MockCollection:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
    
    async def insert_one(self, document: Dict[str, Any]) -> MockInsertOneResult:
        doc_id = ObjectId()
        document["_id"] = doc_id
        document["created_at"] = datetime.now()
        self.data[str(doc_id)] = document
        return MockInsertOneResult(doc_id)
    
    async def find_one(self, filter_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                return doc
        return None
    
    async def find(self, filter_dict: Dict[str, Any] = None) -> MockCursor:
        if filter_dict is None:
            filter_dict = {}
        
        docs = []
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                docs.append(doc)
        
        return MockCursor(docs)
    
    async def update_one(self, filter_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> MockUpdateResult:
        updated = 0
        for doc in self.data.values():
            if self._matches(doc, filter_dict):
                if "$set" in update_dict:
                    doc.update(update_dict["$set"])
                updated += 1
                break
        return MockUpdateResult(updated)
    
    async def delete_one(self, filter_dict: Dict[str, Any]) -> MockDeleteResult:
        doc_id_to_delete = None
        for doc_id, doc in self.data.items():
            if self._matches(doc, filter_dict):
                doc_id_to_delete = doc_id
                break
        
        if doc_id_to_delete:
            del self.data[doc_id_to_delete]
            return MockDeleteResult(1)
        
        return MockDeleteResult(0)
    
    def _matches(self, doc: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        for key, value in filter_dict.items():
            if key not in doc or doc[key] != value:
                return False
        return True

class MockCursor:
    def __init__(self, documents: List[Dict[str, Any]]):
        self.documents = documents
    
    async def to_list(self, length: int = None):
        if length:
            return self.documents[:length]
        return self.documents

class MockInsertOneResult:
    def __init__(self, inserted_id: ObjectId):
        self.inserted_id = inserted_id

class MockUpdateResult:
    def __init__(self, modified_count: int):
        self.modified_count = modified_count

class MockDeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count

# Initialize MongoDB
client = MockMotorClient()
db = client["fastapi_db"]
users_collection = db["users"]

# CRUD endpoints
@app.post("/users/", response_model=User, status_code=201)
async def create_user(user_data: UserCreate):
    """Create user"""
    # Check if email exists
    existing = await users_collection.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # Insert user
    result = await users_collection.insert_one(user_data.dict())
    
    # Get created user
    created_user = await users_collection.find_one({"_id": result.inserted_id})
    
    return User(
        id=created_user["_id"],
        username=created_user["username"],
        email=created_user["email"],
        created_at=created_user["created_at"]
    )

@app.get("/users/", response_model=List[User])
async def list_users():
    """List all users"""
    users = await users_collection.find().to_list()
    
    return [
        User(
            id=user["_id"],
            username=user["username"],
            email=user["email"],
            created_at=user["created_at"]
        )
        for user in users
    ]

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: PyObjectId):
    """Get user by ID"""
    user = await users_collection.find_one({"_id": user_id})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user["_id"],
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"]
    )

@app.get("/users/email/{email}", response_model=User)
async def get_user_by_email(email: str):
    """Get user by email"""
    user = await users_collection.find_one({"email": email})
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        id=user["_id"],
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"]
    )

@app.patch("/users/{user_id}", response_model=User)
async def update_user(user_id: PyObjectId, user_data: Dict[str, Any]):
    """Update user"""
    if not user_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    # Update user
    result = await users_collection.update_one(
        {"_id": user_id},
        {"$set": user_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get updated user
    updated_user = await users_collection.find_one({"_id": user_id})
    
    return User(
        id=updated_user["_id"],
        username=updated_user["username"],
        email=updated_user["email"],
        created_at=updated_user["created_at"]
    )

@app.delete("/users/{user_id}")
async def delete_user(user_id: PyObjectId):
    """Delete user"""
    result = await users_collection.delete_one({"_id": user_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# Demo endpoints
@app.post("/demo/create-sample-users")
async def create_sample_users():
    """Create sample users"""
    sample_users = [
        UserCreate(username="alice", email="alice@example.com"),
        UserCreate(username="bob", email="bob@example.com"),
        UserCreate(username="charlie", email="charlie@example.com")
    ]
    
    created_users = []
    for user_data in sample_users:
        try:
            user = await create_user(user_data)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    return {
        "message": f"Created {len(created_users)} sample users",
        "users": created_users
    }

@app.get("/demo/collection-stats")
async def get_collection_stats():
    """Get collection statistics"""
    users = await users_collection.find().to_list()
    
    return {
        "collection": "users",
        "total_documents": len(users),
        "sample_users": users[:3],
        "document_structure": {
            "_id": "ObjectId",
            "username": "String",
            "email": "String",
            "created_at": "DateTime"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Basic MongoDB Operations",
        "operations": {
            "create": "POST /users/",
            "list": "GET /users/",
            "get_by_id": "GET /users/{user_id}",
            "get_by_email": "GET /users/email/{email}",
            "update": "PATCH /users/{user_id}",
            "delete": "DELETE /users/{user_id}"
        },
        "demo": {
            "create_users": "/demo/create-sample-users",
            "collection_stats": "/demo/collection-stats"
        },
        "mongodb_features": [
            "Document storage",
            "Flexible schema",
            "ObjectId primary keys",
            "Async operations"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
