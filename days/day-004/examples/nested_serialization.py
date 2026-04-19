"""
Example 3: Nested Response Serialization
Demonstrates how to handle nested objects in response models.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI()

# Nested models
class AuthorResponse(BaseModel):
    id: int
    name: str
    bio: str

class CommentResponse(BaseModel):
    id: int
    text: str
    author: AuthorResponse  # Nested author object

class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    comments: List[CommentResponse]  # List of nested comments

# Sample data
authors = {
    1: AuthorResponse(id=1, name="John Doe", bio="Tech writer and blogger"),
    2: AuthorResponse(id=2, name="Jane Smith", bio="Software developer")
}

comments = {
    1: CommentResponse(
        id=1,
        text="Great article! Very informative.",
        author=authors[1]
    ),
    2: CommentResponse(
        id=2,
        text="I disagree with some points, but well written.",
        author=authors[2]
    )
}

posts = {
    1: PostResponse(
        id=1,
        title="Introduction to FastAPI",
        content="FastAPI is a modern web framework for building APIs...",
        comments=[comments[1], comments[2]]
    ),
    2: PostResponse(
        id=2,
        title="Python Best Practices",
        content="Writing clean Python code is essential...",
        comments=[comments[2]]
    )
}

@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: int):
    """Get a post with all nested comments and authors"""
    post = posts.get(post_id)
    if not post:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@app.get("/posts/", response_model=List[PostResponse])
async def list_posts():
    """List all posts (without comments for brevity)"""
    return list(posts.values())

# To run: uvicorn nested_serialization:app --reload
