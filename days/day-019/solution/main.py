"""
Day 019 Solution: MongoDB Integration with Motor
Demonstrates MongoDB integration with Motor async driver and document operations.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio
from bson import ObjectId

app = FastAPI(
    title="MongoDB Integration with Motor",
    description="FastAPI with MongoDB using Motor async driver",
    version="1.0.0"
)

# Enums
class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

# Pydantic Models
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class BaseDocument(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True

class User(BaseDocument):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    status: UserStatus = UserStatus.ACTIVE
    profile_image: Optional[str] = None
    social_links: Dict[str, str] = Field(default_factory=dict)
    preferences: Dict[str, Any] = Field(default_factory=dict)

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    profile_image: Optional[str] = None
    social_links: Dict[str, str] = Field(default_factory=dict)
    preferences: Dict[str, Any] = Field(default_factory=dict)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = Field(None, min_length=5, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    status: Optional[UserStatus] = None
    profile_image: Optional[str] = None
    social_links: Optional[Dict[str, str]] = None
    preferences: Optional[Dict[str, Any]] = None

class Post(BaseDocument):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    author_id: PyObjectId
    status: PostStatus = PostStatus.DRAFT
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0

class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    status: PostStatus = PostStatus.DRAFT
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    status: Optional[PostStatus] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class Comment(BaseDocument):
    post_id: PyObjectId
    author_id: PyObjectId
    content: str = Field(..., min_length=1)
    parent_id: Optional[PyObjectId] = None
    like_count: int = 0

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1)
    parent_id: Optional[PyObjectId] = None

# Mock MongoDB System with Motor
class MockMotorClient:
    def __init__(self):
        self.collections = {
            "users": {},
            "posts": {},
            "comments": {}
        }
        self.next_id = 1
    
    def get_database(self, db_name: str):
        return MockDatabase(self.collections, db_name)

class MockDatabase:
    def __init__(self, collections: Dict[str, Dict], db_name: str):
        self.collections = collections
        self.db_name = db_name
    
    def __getitem__(self, collection_name: str):
        return MockCollection(self.collections.get(collection_name, {}))

class MockCollection:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
    
    async def insert_one(self, document: Dict[str, Any]) -> MockInsertOneResult:
        doc_id = ObjectId()
        document["_id"] = doc_id
        document["created_at"] = datetime.utcnow()
        document["updated_at"] = datetime.utcnow()
        self.data[str(doc_id)] = document.copy()
        return MockInsertOneResult(doc_id)
    
    async def find_one(self, filter_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for doc in self.data.values():
            if self._matches_filter(doc, filter_dict):
                return doc.copy()
        return None
    
    async def find(self, filter_dict: Dict[str, Any] = None, limit: int = None, skip: int = 0, sort: List[tuple] = None) -> MockCursor:
        if filter_dict is None:
            filter_dict = {}
        
        docs = []
        for doc in self.data.values():
            if self._matches_filter(doc, filter_dict):
                docs.append(doc.copy())
        
        # Apply sorting
        if sort:
            for field, direction in sort:
                docs.sort(key=lambda x: x.get(field, ""), reverse=direction == -1)
        
        # Apply skip and limit
        if skip:
            docs = docs[skip:]
        if limit:
            docs = docs[:limit]
        
        return MockCursor(docs)
    
    async def update_one(self, filter_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> MockUpdateResult:
        updated_count = 0
        for doc_id, doc in self.data.items():
            if self._matches_filter(doc, filter_dict):
                # Apply $set operations
                if "$set" in update_dict:
                    doc.update(update_dict["$set"])
                doc["updated_at"] = datetime.utcnow()
                updated_count += 1
                break
        
        return MockUpdateResult(updated_count)
    
    async def update_many(self, filter_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> MockUpdateResult:
        updated_count = 0
        for doc_id, doc in self.data.items():
            if self._matches_filter(doc, filter_dict):
                # Apply $set operations
                if "$set" in update_dict:
                    doc.update(update_dict["$set"])
                doc["updated_at"] = datetime.utcnow()
                updated_count += 1
        
        return MockUpdateResult(updated_count)
    
    async def delete_one(self, filter_dict: Dict[str, Any]) -> MockDeleteResult:
        deleted_count = 0
        doc_id_to_delete = None
        
        for doc_id, doc in self.data.items():
            if self._matches_filter(doc, filter_dict):
                doc_id_to_delete = doc_id
                deleted_count += 1
                break
        
        if doc_id_to_delete:
            del self.data[doc_id_to_delete]
        
        return MockDeleteResult(deleted_count)
    
    async def delete_many(self, filter_dict: Dict[str, Any]) -> MockDeleteResult:
        deleted_count = 0
        doc_ids_to_delete = []
        
        for doc_id, doc in self.data.items():
            if self._matches_filter(doc, filter_dict):
                doc_ids_to_delete.append(doc_id)
                deleted_count += 1
        
        for doc_id in doc_ids_to_delete:
            del self.data[doc_id]
        
        return MockDeleteResult(deleted_count)
    
    async def count_documents(self, filter_dict: Dict[str, Any] = None) -> int:
        if filter_dict is None:
            filter_dict = {}
        
        count = 0
        for doc in self.data.values():
            if self._matches_filter(doc, filter_dict):
                count += 1
        
        return count
    
    def _matches_filter(self, doc: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        """Check if document matches filter"""
        for key, value in filter_dict.items():
            if key not in doc:
                return False
            
            if isinstance(value, dict) and "$in" in value:
                if doc[key] not in value["$in"]:
                    return False
            elif doc[key] != value:
                return False
        
        return True

class MockCursor:
    def __init__(self, documents: List[Dict[str, Any]]):
        self.documents = documents
    
    async def to_list(self, length: int = None):
        if length:
            return self.documents[:length]
        return self.documents
    
    def sort(self, key_or_list, direction=None):
        if isinstance(key_or_list, list):
            for field, dir_val in key_or_list:
                self.documents.sort(key=lambda x: x.get(field, ""), reverse=dir_val == -1)
        else:
            self.documents.sort(key=lambda x: x.get(key_or_list, ""), reverse=direction == -1)
        return self

class MockInsertOneResult:
    def __init__(self, inserted_id: ObjectId):
        self.inserted_id = inserted_id

class MockUpdateResult:
    def __init__(self, modified_count: int):
        self.modified_count = modified_count

class MockDeleteResult:
    def __init__(self, deleted_count: int):
        self.deleted_count = deleted_count

# Initialize MongoDB client
client = MockMotorClient()
db = client["fastapi_db"]

# Database dependency
async def get_database():
    """Get database connection"""
    return db

# User CRUD Operations
@app.post("/users/", response_model=User, status_code=201)
async def create_user(user_data: UserCreate, database = Depends(get_database)):
    """Create new user"""
    # Check if email already exists
    existing_user = await database.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check if username already exists
    existing_username = await database.users.find_one({"username": user_data.username})
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create user document
    user_dict = user_data.dict()
    user_dict["status"] = UserStatus.ACTIVE.value
    
    result = await database.users.insert_one(user_dict)
    
    # Get created user
    created_user = await database.users.find_one({"_id": result.inserted_id})
    return User(**created_user)

@app.get("/users/", response_model=List[User])
async def list_users(
    skip: int = 0,
    limit: int = 10,
    status: Optional[UserStatus] = None,
    database = Depends(get_database)
):
    """List users with pagination and filtering"""
    filter_dict = {}
    if status:
        filter_dict["status"] = status.value
    
    users_cursor = database.users.find(filter_dict).skip(skip).limit(limit)
    users = await users_cursor.to_list()
    
    return [User(**user) for user in users]

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: PyObjectId, database = Depends(get_database)):
    """Get user by ID"""
    user = await database.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**user)

@app.get("/users/email/{email}", response_model=User)
async def get_user_by_email(email: str, database = Depends(get_database)):
    """Get user by email"""
    user = await database.users.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(**user)

@app.patch("/users/{user_id}", response_model=User)
async def update_user(
    user_id: PyObjectId,
    user_update: UserUpdate,
    database = Depends(get_database)
):
    """Update user"""
    update_data = user_update.dict(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Check email uniqueness if updating email
    if "email" in update_data:
        existing_user = await database.users.find_one({
            "email": update_data["email"],
            "_id": {"$ne": user_id}
        })
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check username uniqueness if updating username
    if "username" in update_data:
        existing_username = await database.users.find_one({
            "username": update_data["username"],
            "_id": {"$ne": user_id}
        })
        if existing_username:
            raise HTTPException(status_code=400, detail="Username already taken")
    
    # Update user
    await database.users.update_one(
        {"_id": user_id},
        {"$set": update_data}
    )
    
    # Get updated user
    updated_user = await database.users.find_one({"_id": user_id})
    return User(**updated_user)

@app.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: PyObjectId, database = Depends(get_database)):
    """Delete user"""
    # Check if user exists
    user = await database.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Delete user's posts and comments
    await database.posts.delete_many({"author_id": user_id})
    await database.comments.delete_many({"author_id": user_id})
    
    # Delete user
    await database.users.delete_one({"_id": user_id})
    
    return None

# Post CRUD Operations
@app.post("/posts/", response_model=Post, status_code=201)
async def create_post(post_data: PostCreate, author_id: PyObjectId, database = Depends(get_database)):
    """Create new post"""
    # Check if author exists
    author = await database.users.find_one({"_id": author_id})
    if not author:
        raise HTTPException(status_code=400, detail="Author not found")
    
    # Create post document
    post_dict = post_data.dict()
    post_dict["author_id"] = author_id
    post_dict["view_count"] = 0
    post_dict["like_count"] = 0
    post_dict["comment_count"] = 0
    
    result = await database.posts.insert_one(post_dict)
    
    # Get created post
    created_post = await database.posts.find_one({"_id": result.inserted_id})
    return Post(**created_post)

@app.get("/posts/", response_model=List[Post])
async def list_posts(
    skip: int = 0,
    limit: int = 10,
    status: Optional[PostStatus] = None,
    author_id: Optional[PyObjectId] = None,
    tags: Optional[List[str]] = None,
    database = Depends(get_database)
):
    """List posts with pagination and filtering"""
    filter_dict = {}
    
    if status:
        filter_dict["status"] = status.value
    if author_id:
        filter_dict["author_id"] = author_id
    if tags:
        filter_dict["tags"] = {"$in": tags}
    
    posts_cursor = database.posts.find(filter_dict).sort("created_at", -1).skip(skip).limit(limit)
    posts = await posts_cursor.to_list()
    
    return [Post(**post) for post in posts]

@app.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: PyObjectId, database = Depends(get_database)):
    """Get post by ID"""
    post = await database.posts.find_one({"_id": post_id})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Increment view count
    await database.posts.update_one(
        {"_id": post_id},
        {"$set": {"view_count": post.get("view_count", 0) + 1}}
    )
    
    return Post(**post)

@app.patch("/posts/{post_id}", response_model=Post)
async def update_post(
    post_id: PyObjectId,
    post_update: PostUpdate,
    database = Depends(get_database)
):
    """Update post"""
    update_data = post_update.dict(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Update post
    await database.posts.update_one(
        {"_id": post_id},
        {"$set": update_data}
    )
    
    # Get updated post
    updated_post = await database.posts.find_one({"_id": post_id})
    return Post(**updated_post)

@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(post_id: PyObjectId, database = Depends(get_database)):
    """Delete post"""
    # Check if post exists
    post = await database.posts.find_one({"_id": post_id})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Delete post's comments
    await database.comments.delete_many({"post_id": post_id})
    
    # Delete post
    await database.posts.delete_one({"_id": post_id})
    
    return None

# Comment Operations
@app.post("/posts/{post_id}/comments", response_model=Comment, status_code=201)
async def create_comment(
    post_id: PyObjectId,
    comment_data: CommentCreate,
    author_id: PyObjectId,
    database = Depends(get_database)
):
    """Create comment on post"""
    # Check if post exists
    post = await database.posts.find_one({"_id": post_id})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check if author exists
    author = await database.users.find_one({"_id": author_id})
    if not author:
        raise HTTPException(status_code=400, detail="Author not found")
    
    # Create comment document
    comment_dict = comment_data.dict()
    comment_dict["post_id"] = post_id
    comment_dict["author_id"] = author_id
    comment_dict["like_count"] = 0
    
    result = await database.comments.insert_one(comment_dict)
    
    # Update post comment count
    await database.posts.update_one(
        {"_id": post_id},
        {"$set": {"comment_count": post.get("comment_count", 0) + 1}}
    )
    
    # Get created comment
    created_comment = await database.comments.find_one({"_id": result.inserted_id})
    return Comment(**created_comment)

@app.get("/posts/{post_id}/comments", response_model=List[Comment])
async def get_post_comments(
    post_id: PyObjectId,
    skip: int = 0,
    limit: int = 50,
    database = Depends(get_database)
):
    """Get comments for a post"""
    # Check if post exists
    post = await database.posts.find_one({"_id": post_id})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    comments_cursor = database.comments.find({"post_id": post_id}).sort("created_at", 1).skip(skip).limit(limit)
    comments = await comments_cursor.to_list()
    
    return [Comment(**comment) for comment in comments]

# Analytics and Aggregation
@app.get("/analytics/users/stats")
async def get_user_stats(database = Depends(get_database)):
    """Get user statistics"""
    total_users = await database.users.count_documents()
    active_users = await database.users.count_documents({"status": UserStatus.ACTIVE.value})
    inactive_users = await database.users.count_documents({"status": UserStatus.INACTIVE.value})
    suspended_users = await database.users.count_documents({"status": UserStatus.SUSPENDED.value})
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users,
        "suspended_users": suspended_users,
        "active_percentage": (active_users / total_users * 100) if total_users > 0 else 0
    }

@app.get("/analytics/posts/stats")
async def get_post_stats(database = Depends(get_database)):
    """Get post statistics"""
    total_posts = await database.posts.count_documents()
    published_posts = await database.posts.count_documents({"status": PostStatus.PUBLISHED.value})
    draft_posts = await database.posts.count_documents({"status": PostStatus.DRAFT.value})
    archived_posts = await database.posts.count_documents({"status": PostStatus.ARCHIVED.value})
    
    return {
        "total_posts": total_posts,
        "published_posts": published_posts,
        "draft_posts": draft_posts,
        "archived_posts": archived_posts,
        "published_percentage": (published_posts / total_posts * 100) if total_posts > 0 else 0
    }

@app.get("/analytics/popular-tags")
async def get_popular_tags(database = Depends(get_database)):
    """Get most popular tags"""
    pipeline = [
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    
    # Mock aggregation result
    popular_tags = [
        {"_id": "python", "count": 45},
        {"_id": "fastapi", "count": 38},
        {"_id": "mongodb", "count": 32},
        {"_id": "tutorial", "count": 28},
        {"_id": "web", "count": 25}
    ]
    
    return popular_tags

# Demo endpoints
@app.post("/demo/create-sample-data")
async def create_sample_data(database = Depends(get_database)):
    """Create sample data for demonstration"""
    # Create sample users
    users_data = [
        UserCreate(
            username="alice",
            email="alice@example.com",
            full_name="Alice Johnson",
            bio="FastAPI developer",
            social_links={"github": "alice123", "twitter": "@alice_dev"}
        ),
        UserCreate(
            username="bob",
            email="bob@example.com",
            full_name="Bob Smith",
            bio="MongoDB expert",
            preferences={"theme": "dark", "notifications": True}
        ),
        UserCreate(
            username="charlie",
            email="charlie@example.com",
            full_name="Charlie Brown",
            bio="Full-stack developer"
        )
    ]
    
    created_users = []
    for user_data in users_data:
        try:
            user = await create_user(user_data, database)
            created_users.append(user)
        except HTTPException:
            pass  # User might already exist
    
    # Create sample posts
    posts_data = [
        PostCreate(
            title="Getting Started with FastAPI",
            content="FastAPI is a modern web framework for building APIs...",
            status=PostStatus.PUBLISHED,
            tags=["fastapi", "python", "tutorial"]
        ),
        PostCreate(
            title="MongoDB Best Practices",
            content="MongoDB is a powerful NoSQL database...",
            status=PostStatus.PUBLISHED,
            tags=["mongodb", "database", "nosql"]
        ),
        PostCreate(
            title="Async Programming in Python",
            content="Async programming is essential for high-performance applications...",
            status=PostStatus.DRAFT,
            tags=["python", "async", "performance"]
        )
    ]
    
    created_posts = []
    for i, post_data in enumerate(posts_data):
        if i < len(created_users):
            try:
                post = await create_post(post_data, created_users[i].id, database)
                created_posts.append(post)
            except HTTPException:
                pass  # Post might already exist
    
    return {
        "message": "Sample data created",
        "users": len(created_users),
        "posts": len(created_posts),
        "user_ids": [str(user.id) for user in created_users],
        "post_ids": [str(post.id) for post in created_posts]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MongoDB Integration with Motor",
        "features": [
            "Document-based CRUD operations",
            "Flexible schema design",
            "Embedded documents",
            "Aggregation pipelines",
            "Async operations with Motor"
        ],
        "endpoints": {
            "users": {
                "create": "/users/",
                "list": "/users/",
                "get": "/users/{user_id}",
                "get_by_email": "/users/email/{email}",
                "update": "/users/{user_id}",
                "delete": "/users/{user_id}"
            },
            "posts": {
                "create": "/posts/",
                "list": "/posts/",
                "get": "/posts/{post_id}",
                "update": "/posts/{post_id}",
                "delete": "/posts/{post_id}",
                "comments": "/posts/{post_id}/comments"
            },
            "analytics": {
                "user_stats": "/analytics/users/stats",
                "post_stats": "/analytics/posts/stats",
                "popular_tags": "/analytics/popular-tags"
            },
            "demo": "/demo/create-sample-data"
        },
        "mongodb_features": [
            "Document-oriented storage",
            "Flexible schema",
            "Rich query language",
            "Aggregation framework",
            "Text search",
            "Geospatial queries"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
