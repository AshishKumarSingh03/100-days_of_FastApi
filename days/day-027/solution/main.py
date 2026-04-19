"""
Day 027 Solution: GraphQL Integration with FastAPI
Demonstrates GraphQL API implementation with FastAPI.
"""

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
import json

app = FastAPI(
    title="GraphQL Integration with FastAPI",
    description="GraphQL API implementation with FastAPI",
    version="1.0.0"
)

# Enums
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"

class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

# GraphQL-like Models
class User(BaseModel):
    id: str
    username: str
    email: str
    role: UserRole
    created_at: datetime
    profile: Dict[str, Any] = {}

class Post(BaseModel):
    id: str
    title: str
    content: str
    author_id: str
    status: PostStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[str] = []

class Comment(BaseModel):
    id: str
    post_id: str
    author_id: str
    content: str
    created_at: datetime
    parent_id: Optional[str] = None

# GraphQL Query Types
class GraphQLQuery(BaseModel):
    query: str
    variables: Optional[Dict[str, Any]] = None
    operation_name: Optional[str] = None

class GraphQLResponse(BaseModel):
    data: Optional[Dict[str, Any]] = None
    errors: Optional[List[Dict[str, Any]]] = None

# Mock Data Store
class GraphQLDataStore:
    def __init__(self):
        self.users = {}
        self.posts = {}
        self.comments = {}
        self.next_id = 1
    
    def create_user(self, username: str, email: str, role: UserRole = UserRole.USER) -> User:
        user_id = f"user_{self.next_id:06d}"
        self.next_id += 1
        
        user = User(
            id=user_id,
            username=username,
            email=email,
            role=role,
            created_at=datetime.now(),
            profile={}
        )
        
        self.users[user_id] = user
        return user
    
    def create_post(self, title: str, content: str, author_id: str, status: PostStatus = PostStatus.DRAFT) -> Post:
        post_id = f"post_{self.next_id:06d}"
        self.next_id += 1
        
        post = Post(
            id=post_id,
            title=title,
            content=content,
            author_id=author_id,
            status=status,
            created_at=datetime.now(),
            tags=[]
        )
        
        self.posts[post_id] = post
        return post
    
    def create_comment(self, post_id: str, author_id: str, content: str, parent_id: Optional[str] = None) -> Comment:
        comment_id = f"comment_{self.next_id:06d}"
        self.next_id += 1
        
        comment = Comment(
            id=comment_id,
            post_id=post_id,
            author_id=author_id,
            content=content,
            created_at=datetime.now(),
            parent_id=parent_id
        )
        
        self.comments[comment_id] = comment
        return comment
    
    def get_user(self, user_id: str) -> Optional[User]:
        return self.users.get(user_id)
    
    def get_post(self, post_id: str) -> Optional[Post]:
        return self.posts.get(post_id)
    
    def get_comment(self, comment_id: str) -> Optional[Comment]:
        return self.comments.get(comment_id)
    
    def get_users(self, limit: int = 10, offset: int = 0) -> List[User]:
        users = list(self.users.values())
        return users[offset:offset + limit]
    
    def get_posts(self, status: Optional[PostStatus] = None, author_id: Optional[str] = None, limit: int = 10, offset: int = 0) -> List[Post]:
        posts = list(self.posts.values())
        
        if status:
            posts = [p for p in posts if p.status == status]
        
        if author_id:
            posts = [p for p in posts if p.author_id == author_id]
        
        return sorted(posts, key=lambda x: x.created_at, reverse=True)[offset:offset + limit]
    
    def get_comments(self, post_id: Optional[str] = None, author_id: Optional[str] = None, limit: int = 10, offset: int = 0) -> List[Comment]:
        comments = list(self.comments.values())
        
        if post_id:
            comments = [c for c in comments if c.post_id == post_id]
        
        if author_id:
            comments = [c for c in comments if c.author_id == author_id]
        
        return sorted(comments, key=lambda x: x.created_at, reverse=True)[offset:offset + limit]

# GraphQL Resolver
class GraphQLResolver:
    def __init__(self, data_store: GraphQLDataStore):
        self.data_store = data_store
    
    def resolve_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> GraphQLResponse:
        """Resolve GraphQL query"""
        try:
            # Simple GraphQL parser (mock implementation)
            if query.strip().startswith("query"):
                return self._resolve_query_operation(query, variables)
            elif query.strip().startswith("mutation"):
                return self._resolve_mutation_operation(query, variables)
            else:
                return GraphQLResponse(errors=[{"message": "Invalid GraphQL operation"}])
        
        except Exception as e:
            return GraphQLResponse(errors=[{"message": str(e)}])
    
    def _resolve_query_operation(self, query: str, variables: Optional[Dict[str, Any]] = None) -> GraphQLResponse:
        """Resolve query operations"""
        
        # Mock GraphQL query parsing
        if "user" in query and "id" in query:
            # Query: user(id: $id)
            user_id = variables.get("id", "user_000001") if variables else "user_000001"
            user = self.data_store.get_user(user_id)
            
            if user:
                return GraphQLResponse(data={"user": user.dict()})
            else:
                return GraphQLResponse(errors=[{"message": "User not found"}])
        
        elif "users" in query:
            # Query: users(limit: $limit, offset: $offset)
            limit = variables.get("limit", 10) if variables else 10
            offset = variables.get("offset", 0) if variables else 0
            
            users = self.data_store.get_users(limit, offset)
            return GraphQLResponse(data={"users": [user.dict() for user in users]})
        
        elif "post" in query and "id" in query:
            # Query: post(id: $id)
            post_id = variables.get("id", "post_000001") if variables else "post_000001"
            post = self.data_store.get_post(post_id)
            
            if post:
                # Include author information
                author = self.data_store.get_user(post.author_id)
                post_data = post.dict()
                post_data["author"] = author.dict() if author else None
                
                return GraphQLResponse(data={"post": post_data})
            else:
                return GraphQLResponse(errors=[{"message": "Post not found"}])
        
        elif "posts" in query:
            # Query: posts(status: $status, authorId: $authorId, limit: $limit, offset: $offset)
            status_str = variables.get("status") if variables else None
            author_id = variables.get("authorId") if variables else None
            limit = variables.get("limit", 10) if variables else 10
            offset = variables.get("offset", 0) if variables else 0
            
            status = None
            if status_str:
                try:
                    status = PostStatus(status_str)
                except ValueError:
                    return GraphQLResponse(errors=[{"message": f"Invalid status: {status_str}"}])
            
            posts = self.data_store.get_posts(status, author_id, limit, offset)
            
            # Include author information for each post
            posts_data = []
            for post in posts:
                author = self.data_store.get_user(post.author_id)
                post_dict = post.dict()
                post_dict["author"] = author.dict() if author else None
                posts_data.append(post_dict)
            
            return GraphQLResponse(data={"posts": posts_data})
        
        elif "comments" in query:
            # Query: comments(postId: $postId, authorId: $authorId, limit: $limit, offset: $offset)
            post_id = variables.get("postId") if variables else None
            author_id = variables.get("authorId") if variables else None
            limit = variables.get("limit", 10) if variables else 10
            offset = variables.get("offset", 0) if variables else 0
            
            comments = self.data_store.get_comments(post_id, author_id, limit, offset)
            
            # Include author information for each comment
            comments_data = []
            for comment in comments:
                author = self.data_store.get_user(comment.author_id)
                comment_dict = comment.dict()
                comment_dict["author"] = author.dict() if author else None
                comments_data.append(comment_dict)
            
            return GraphQLResponse(data={"comments": comments_data})
        
        else:
            return GraphQLResponse(errors=[{"message": "Unknown query"}])
    
    def _resolve_mutation_operation(self, query: str, variables: Optional[Dict[str, Any]] = None) -> GraphQLResponse:
        """Resolve mutation operations"""
        
        if "createUser" in query:
            # Mutation: createUser(username: $username, email: $email, role: $role)
            username = variables.get("username") if variables else "new_user"
            email = variables.get("email") if variables else "new_user@example.com"
            role_str = variables.get("role", "user") if variables else "user"
            
            try:
                role = UserRole(role_str)
            except ValueError:
                return GraphQLResponse(errors=[{"message": f"Invalid role: {role_str}"}])
            
            user = self.data_store.create_user(username, email, role)
            return GraphQLResponse(data={"createUser": user.dict()})
        
        elif "createPost" in query:
            # Mutation: createPost(title: $title, content: $content, authorId: $authorId, status: $status)
            title = variables.get("title") if variables else "New Post"
            content = variables.get("content") if variables else "Post content"
            author_id = variables.get("authorId") if variables else "user_000001"
            status_str = variables.get("status", "draft") if variables else "draft"
            
            try:
                status = PostStatus(status_str)
            except ValueError:
                return GraphQLResponse(errors=[{"message": f"Invalid status: {status_str}"}])
            
            # Check if author exists
            author = self.data_store.get_user(author_id)
            if not author:
                return GraphQLResponse(errors=[{"message": "Author not found"}])
            
            post = self.data_store.create_post(title, content, author_id, status)
            return GraphQLResponse(data={"createPost": post.dict()})
        
        elif "createComment" in query:
            # Mutation: createComment(postId: $postId, authorId: $authorId, content: $content, parentId: $parentId)
            post_id = variables.get("postId") if variables else "post_000001"
            author_id = variables.get("authorId") if variables else "user_000001"
            content = variables.get("content") if variables else "New comment"
            parent_id = variables.get("parentId") if variables else None
            
            # Check if post and author exist
            post = self.data_store.get_post(post_id)
            if not post:
                return GraphQLResponse(errors=[{"message": "Post not found"}])
            
            author = self.data_store.get_user(author_id)
            if not author:
                return GraphQLResponse(errors=[{"message": "Author not found"}])
            
            comment = self.data_store.create_comment(post_id, author_id, content, parent_id)
            return GraphQLResponse(data={"createComment": comment.dict()})
        
        else:
            return GraphQLResponse(errors=[{"message": "Unknown mutation"}])

# Initialize data store and resolver
data_store = GraphQLDataStore()
resolver = GraphQLResolver(data_store)

# GraphQL Endpoint
@app.post("/graphql", response_model=GraphQLResponse)
async def graphql_endpoint(request: GraphQLQuery):
    """GraphQL endpoint"""
    response = resolver.resolve_query(request.query, request.variables)
    return response

# REST endpoints for comparison
@app.get("/rest/users")
async def get_users_rest(limit: int = 10, offset: int = 0):
    """REST endpoint for users"""
    users = data_store.get_users(limit, offset)
    return {"users": [user.dict() for user in users]}

@app.get("/rest/users/{user_id}")
async def get_user_rest(user_id: str):
    """REST endpoint for single user"""
    user = data_store.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.dict()

@app.get("/rest/posts")
async def get_posts_rest(status: Optional[PostStatus] = None, author_id: Optional[str] = None, limit: int = 10, offset: int = 0):
    """REST endpoint for posts"""
    posts = data_store.get_posts(status, author_id, limit, offset)
    return {"posts": [post.dict() for post in posts]}

# Demo endpoints
@app.post("/demo/create-sample-data")
async def create_sample_data():
    """Create sample data for GraphQL testing"""
    
    # Create users
    alice = data_store.create_user("alice", "alice@example.com", UserRole.USER)
    bob = data_store.create_user("bob", "bob@example.com", UserRole.ADMIN)
    charlie = data_store.create_user("charlie", "charlie@example.com", UserRole.MODERATOR)
    
    # Create posts
    post1 = data_store.create_post("First Post", "This is my first post", alice.id, PostStatus.PUBLISHED)
    post2 = data_store.create_post("GraphQL Tutorial", "Learn GraphQL with FastAPI", bob.id, PostStatus.PUBLISHED)
    post3 = data_store.create_post("Draft Post", "This is a draft", charlie.id, PostStatus.DRAFT)
    
    # Create comments
    comment1 = data_store.create_comment(post1.id, bob.id, "Great post!")
    comment2 = data_store.create_comment(post1.id, charlie.id, "Thanks for sharing!")
    comment3 = data_store.create_comment(post2.id, alice.id, "Very helpful tutorial")
    
    return {
        "message": "Sample data created",
        "users": [alice.dict(), bob.dict(), charlie.dict()],
        "posts": [post1.dict(), post2.dict(), post3.dict()],
        "comments": [comment1.dict(), comment2.dict(), comment3.dict()]
    }

@app.post("/demo/graphql-examples")
async def graphql_examples():
    """Provide example GraphQL queries"""
    
    examples = {
        "queries": {
            "get_user": {
                "query": "query GetUser($id: ID!) { user(id: $id) { id username email role createdAt } }",
                "variables": {"id": "user_000001"}
            },
            "get_users": {
                "query": "query GetUsers($limit: Int, $offset: Int) { users(limit: $limit, offset: $offset) { id username email role } }",
                "variables": {"limit": 10, "offset": 0}
            },
            "get_post_with_author": {
                "query": "query GetPost($id: ID!) { post(id: $id) { id title content status createdAt author { id username email } } }",
                "variables": {"id": "post_000001"}
            },
            "get_posts": {
                "query": "query GetPosts($status: String, $authorId: ID, $limit: Int, $offset: Int) { posts(status: $status, authorId: $authorId, limit: $limit, offset: $offset) { id title status createdAt author { id username } } }",
                "variables": {"status": "published", "limit": 5}
            }
        },
        "mutations": {
            "create_user": {
                "query": "mutation CreateUser($username: String!, $email: String!, $role: String!) { createUser(username: $username, email: $email, role: $role) { id username email role createdAt } }",
                "variables": {"username": "newuser", "email": "newuser@example.com", "role": "user"}
            },
            "create_post": {
                "query": "mutation CreatePost($title: String!, $content: String!, $authorId: ID!, $status: String!) { createPost(title: $title, content: $content, authorId: $authorId, status: $status) { id title status createdAt } }",
                "variables": {"title": "New Post", "content": "Post content", "authorId": "user_000001", "status": "draft"}
            },
            "create_comment": {
                "query": "mutation CreateComment($postId: ID!, $authorId: ID!, $content: String!) { createComment(postId: $postId, authorId: $authorId, content: $content) { id content createdAt } }",
                "variables": {"postId": "post_000001", "authorId": "user_000001", "content": "Great post!"}
            }
        }
    }
    
    return examples

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "GraphQL Integration with FastAPI",
        "endpoints": {
            "graphql": "/graphql",
            "rest_users": "/rest/users",
            "rest_user": "/rest/users/{user_id}",
            "rest_posts": "/rest/posts",
            "demo_data": "/demo/create-sample-data",
            "examples": "/demo/graphql-examples"
        },
        "features": [
            "GraphQL query and mutation support",
            "Variable substitution",
            "Nested data resolution",
            "Error handling",
            "REST comparison endpoints"
        ],
        "graphql_types": {
            "User": "id, username, email, role, createdAt, profile",
            "Post": "id, title, content, authorId, status, createdAt, updatedAt, tags",
            "Comment": "id, postId, authorId, content, createdAt, parentId"
        },
        "usage": {
            "query": "POST /graphql with {query: \"...\", variables: {...}}",
            "comparison": "Compare with REST endpoints at /rest/*"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
