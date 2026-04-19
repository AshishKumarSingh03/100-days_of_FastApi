"""
Example 3: Nested Schemas for Relationships
Demonstrates how to handle relationships with nested schemas.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Mock ORM classes
class MockORMUser:
    def __init__(self, id: int, name: str, email: str):
        self.id = id
        self.name = name
        self.email = email
        self.created_at = datetime.now()

class MockORMPost:
    def __init__(self, id: int, title: str, content: str, user_id: int):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = datetime.now()

# Base schemas
class UserBase(BaseModel):
    name: str
    email: str

class PostBase(BaseModel):
    title: str
    content: str

# Response schemas
class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class PostResponse(PostBase):
    id: int
    created_at: datetime
    user_id: int
    
    model_config = ConfigDict(from_attributes=True)

# Nested schemas
class PostWithAuthor(PostResponse):
    """Post schema with nested author information"""
    author: UserResponse
    
    model_config = ConfigDict(from_attributes=True)

class UserWithPosts(UserResponse):
    """User schema with nested posts"""
    posts: List[PostResponse] = []
    
    model_config = ConfigDict(from_attributes=True)

# Mock databases
users_db = {}
posts_db = {}
next_user_id = 1
next_post_id = 1

@app.post("/users/", response_model=UserResponse, status_code=201)
async def create_user(user_data: UserBase):
    """Create user"""
    global next_user_id
    
    user = MockORMUser(
        id=next_user_id,
        name=user_data.name,
        email=user_data.email
    )
    
    users_db[next_user_id] = user
    next_user_id += 1
    
    return UserResponse.model_validate(user)

@app.post("/posts/", response_model=PostWithAuthor, status_code=201)
async def create_post(post_data: PostBase, user_id: int):
    """Create post with nested author"""
    global next_post_id
    
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    post = MockORMPost(
        id=next_post_id,
        title=post_data.title,
        content=post_data.content,
        user_id=user_id
    )
    
    posts_db[next_post_id] = post
    next_post_id += 1
    
    # Create response with nested author
    author = users_db[user_id]
    post_response = PostWithAuthor.model_validate(post)
    post_response.author = UserResponse.model_validate(author)
    
    return post_response

@app.get("/posts/", response_model=List[PostWithAuthor])
async def list_posts():
    """List all posts with nested authors"""
    posts_with_authors = []
    
    for post in posts_db.values():
        author = users_db[post.user_id]
        post_response = PostWithAuthor.model_validate(post)
        post_response.author = UserResponse.model_validate(author)
        posts_with_authors.append(post_response)
    
    return posts_with_authors

@app.get("/users/{user_id}/posts", response_model=UserWithPosts)
async def get_user_with_posts(user_id: int):
    """Get user with their posts (nested relationship)"""
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's posts
    user_posts = [post for post in posts_db.values() if post.user_id == user_id]
    
    # Create user response with nested posts
    user_response = UserWithPosts.model_validate(user)
    user_response.posts = [PostResponse.model_validate(post) for post in user_posts]
    
    return user_response

@app.get("/posts/{post_id}", response_model=PostWithAuthor)
async def get_post_with_author(post_id: int):
    """Get single post with nested author"""
    post = posts_db.get(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    author = users_db[post.user_id]
    post_response = PostWithAuthor.model_validate(post)
    post_response.author = UserResponse.model_validate(author)
    
    return post_response

# To run: uvicorn nested_schemas:app --reload
