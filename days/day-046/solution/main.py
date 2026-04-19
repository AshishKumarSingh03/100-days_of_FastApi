"""
Day 046 Solution: GraphQL Integration with FastAPI
Demonstrates GraphQL API integration and advanced GraphQL patterns.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="GraphQL Integration with FastAPI",
    description="GraphQL API integration and advanced patterns demonstration",
    version="1.0.0"
)

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

# GraphQL-like Models (simplified for demo)
class User(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.USER
    created_at: datetime = Field(default_factory=datetime.now)
    posts: List['Post'] = []

class Post(BaseModel):
    id: str
    title: str
    content: str
    status: PostStatus = PostStatus.DRAFT
    author_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    tags: List[str] = []
    comments: List['Comment'] = []

class Comment(BaseModel):
    id: str
    content: str
    author_id: str
    post_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    parent_id: Optional[str] = None

# GraphQL Query Models
class GraphQLQuery(BaseModel):
    query: str
    variables: Optional[Dict[str, Any]] = {}
    operation_name: Optional[str] = None

class GraphQLField(BaseModel):
    name: str
    field_type: str
    description: Optional[str] = None
    args: Dict[str, str] = {}

class GraphQLType(BaseModel):
    name: str
    kind: str  # OBJECT, SCALAR, INTERFACE, UNION, ENUM
    description: Optional[str] = None
    fields: List[GraphQLField] = []

# GraphQL Schema
class GraphQLSchema:
    def __init__(self):
        self.types = {}
        self.queries = {}
        self.mutations = {}
        self.subscriptions = {}
        self._build_schema()
    
    def _build_schema(self):
        """Build GraphQL schema"""
        
        # User type
        self.types["User"] = GraphQLType(
            name="User",
            kind="OBJECT",
            description="User account information",
            fields=[
                GraphQLField("id", "ID!", "Unique identifier"),
                GraphQLField("username", "String!", "Username"),
                GraphQLField("email", "String!", "Email address"),
                GraphQLField("full_name", "String", "Full name"),
                GraphQLField("role", "UserRole", "User role"),
                GraphQLField("created_at", "DateTime", "Account creation date"),
                GraphQLField("posts", "[Post!]", "User's posts")
            ]
        )
        
        # Post type
        self.types["Post"] = GraphQLType(
            name="Post",
            kind="OBJECT",
            description="Blog post",
            fields=[
                GraphQLField("id", "ID!", "Unique identifier"),
                GraphQLField("title", "String!", "Post title"),
                GraphQLField("content", "String!", "Post content"),
                GraphQLField("status", "PostStatus", "Post status"),
                GraphQLField("author_id", "ID!", "Author ID"),
                GraphQLField("created_at", "DateTime", "Creation date"),
                GraphQLField("updated_at", "DateTime", "Last update date"),
                GraphQLField("tags", "[String!]", "Post tags"),
                GraphQLField("comments", "[Comment!]", "Post comments")
            ]
        )
        
        # Comment type
        self.types["Comment"] = GraphQLType(
            name="Comment",
            kind="OBJECT",
            description="Post comment",
            fields=[
                GraphQLField("id", "ID!", "Unique identifier"),
                GraphQLField("content", "String!", "Comment content"),
                GraphQLField("author_id", "ID!", "Author ID"),
                GraphQLField("post_id", "ID!", "Post ID"),
                GraphQLField("created_at", "DateTime", "Creation date"),
                GraphQLField("parent_id", "ID", "Parent comment ID")
            ]
        )
        
        # Queries
        self.queries = {
            "user": {
                "type": "User",
                "args": {"id": "ID!", "username": "String"},
                "description": "Get user by ID or username"
            },
            "users": {
                "type": "[User!]",
                "args": {"limit": "Int", "offset": "Int", "role": "UserRole"},
                "description": "Get list of users"
            },
            "post": {
                "type": "Post",
                "args": {"id": "ID!", "slug": "String"},
                "description": "Get post by ID or slug"
            },
            "posts": {
                "type": "[Post!]",
                "args": {"limit": "Int", "offset": "Int", "status": "PostStatus", "author_id": "ID"},
                "description": "Get list of posts"
            }
        }
        
        # Mutations
        self.mutations = {
            "createUser": {
                "type": "User",
                "args": {"username": "String!", "email": "String!", "full_name": "String", "role": "UserRole"},
                "description": "Create new user"
            },
            "updateUser": {
                "type": "User",
                "args": {"id": "ID!", "username": "String", "email": "String", "full_name": "String"},
                "description": "Update user"
            },
            "createPost": {
                "type": "Post",
                "args": {"title": "String!", "content": "String!", "author_id": "ID!", "tags": "[String!]"},
                "description": "Create new post"
            },
            "updatePost": {
                "type": "Post",
                "args": {"id": "ID!", "title": "String", "content": "String", "status": "PostStatus", "tags": "[String!]"},
                "description": "Update post"
            },
            "createComment": {
                "type": "Comment",
                "args": {"content": "String!", "author_id": "ID!", "post_id": "ID!", "parent_id": "ID"},
                "description": "Create comment"
            }
        }

# GraphQL Resolver
class GraphQLResolver:
    def __init__(self):
        self.users = {}
        self.posts = {}
        self.comments = {}
        self.next_user_id = 1
        self.next_post_id = 1
        self.next_comment_id = 1
    
    def resolve_query(self, query_name: str, args: Dict[str, Any]) -> Any:
        """Resolve GraphQL query"""
        
        if query_name == "user":
            return self._resolve_user(args)
        elif query_name == "users":
            return self._resolve_users(args)
        elif query_name == "post":
            return self._resolve_post(args)
        elif query_name == "posts":
            return self._resolve_posts(args)
        else:
            raise ValueError(f"Unknown query: {query_name}")
    
    def resolve_mutation(self, mutation_name: str, args: Dict[str, Any]) -> Any:
        """Resolve GraphQL mutation"""
        
        if mutation_name == "createUser":
            return self._create_user(args)
        elif mutation_name == "updateUser":
            return self._update_user(args)
        elif mutation_name == "createPost":
            return self._create_post(args)
        elif mutation_name == "updatePost":
            return self._update_post(args)
        elif mutation_name == "createComment":
            return self._create_comment(args)
        else:
            raise ValueError(f"Unknown mutation: {mutation_name}")
    
    def _resolve_user(self, args: Dict[str, Any]) -> Optional[User]:
        """Resolve user query"""
        if "id" in args:
            return self.users.get(args["id"])
        elif "username" in args:
            for user in self.users.values():
                if user.username == args["username"]:
                    return user
        return None
    
    def _resolve_users(self, args: Dict[str, Any]) -> List[User]:
        """Resolve users query"""
        users = list(self.users.values())
        
        # Apply filters
        if "role" in args:
            users = [u for u in users if u.role == args["role"]]
        
        # Apply pagination
        if "offset" in args:
            offset = args["offset"]
            users = users[offset:]
        
        if "limit" in args:
            limit = args["limit"]
            users = users[:limit]
        
        return users
    
    def _resolve_post(self, args: Dict[str, Any]) -> Optional[Post]:
        """Resolve post query"""
        if "id" in args:
            return self.posts.get(args["id"])
        elif "slug" in args:
            for post in self.posts.values():
                if post.title.lower().replace(" ", "-") == args["slug"]:
                    return post
        return None
    
    def _resolve_posts(self, args: Dict[str, Any]) -> List[Post]:
        """Resolve posts query"""
        posts = list(self.posts.values())
        
        # Apply filters
        if "status" in args:
            posts = [p for p in posts if p.status == args["status"]]
        
        if "author_id" in args:
            posts = [p for p in posts if p.author_id == args["author_id"]]
        
        # Sort by creation date (newest first)
        posts.sort(key=lambda p: p.created_at, reverse=True)
        
        # Apply pagination
        if "offset" in args:
            offset = args["offset"]
            posts = posts[offset:]
        
        if "limit" in args:
            limit = args["limit"]
            posts = posts[:limit]
        
        return posts
    
    def _create_user(self, args: Dict[str, Any]) -> User:
        """Create user mutation"""
        user_id = f"user_{self.next_user_id:06d}"
        self.next_user_id += 1
        
        user = User(
            id=user_id,
            username=args["username"],
            email=args["email"],
            full_name=args.get("full_name"),
            role=args.get("role", UserRole.USER)
        )
        
        self.users[user_id] = user
        return user
    
    def _update_user(self, args: Dict[str, Any]) -> Optional[User]:
        """Update user mutation"""
        user_id = args["id"]
        user = self.users.get(user_id)
        
        if not user:
            return None
        
        if "username" in args:
            user.username = args["username"]
        if "email" in args:
            user.email = args["email"]
        if "full_name" in args:
            user.full_name = args["full_name"]
        
        return user
    
    def _create_post(self, args: Dict[str, Any]) -> Post:
        """Create post mutation"""
        post_id = f"post_{self.next_post_id:06d}"
        self.next_post_id += 1
        
        post = Post(
            id=post_id,
            title=args["title"],
            content=args["content"],
            author_id=args["author_id"],
            tags=args.get("tags", [])
        )
        
        self.posts[post_id] = post
        return post
    
    def _update_post(self, args: Dict[str, Any]) -> Optional[Post]:
        """Update post mutation"""
        post_id = args["id"]
        post = self.posts.get(post_id)
        
        if not post:
            return None
        
        if "title" in args:
            post.title = args["title"]
        if "content" in args:
            post.content = args["content"]
        if "status" in args:
            post.status = args["status"]
        if "tags" in args:
            post.tags = args["tags"]
        
        post.updated_at = datetime.now()
        return post
    
    def _create_comment(self, args: Dict[str, Any]) -> Comment:
        """Create comment mutation"""
        comment_id = f"comment_{self.next_comment_id:06d}"
        self.next_comment_id += 1
        
        comment = Comment(
            id=comment_id,
            content=args["content"],
            author_id=args["author_id"],
            post_id=args["post_id"],
            parent_id=args.get("parent_id")
        )
        
        self.comments[comment_id] = comment
        return comment

# GraphQL Executor
class GraphQLExecutor:
    def __init__(self, schema: GraphQLSchema, resolver: GraphQLResolver):
        self.schema = schema
        self.resolver = resolver
    
    def execute_query(self, query: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute GraphQL query"""
        
        # Parse query (simplified for demo)
        if query.strip().startswith("query"):
            return self._execute_query_operation(query, variables)
        elif query.strip().startswith("mutation"):
            return self._execute_mutation_operation(query, variables)
        else:
            return {"errors": [{"message": "Invalid operation"}]}
    
    def _execute_query_operation(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Execute query operation"""
        
        # Simple query parsing (in real implementation, use proper GraphQL parser)
        if "user(" in query:
            # Extract arguments
            args = self._extract_arguments(query, variables)
            user = self.resolver.resolve_query("user", args)
            return {"data": {"user": user.dict() if user else None}}
        
        elif "users(" in query or "users {" in query:
            args = self._extract_arguments(query, variables)
            users = self.resolver.resolve_query("users", args)
            return {"data": {"users": [u.dict() for u in users]}}
        
        elif "post(" in query:
            args = self._extract_arguments(query, variables)
            post = self.resolver.resolve_query("post", args)
            return {"data": {"post": post.dict() if post else None}}
        
        elif "posts(" in query or "posts {" in query:
            args = self._extract_arguments(query, variables)
            posts = self.resolver.resolve_query("posts", args)
            return {"data": {"posts": [p.dict() for p in posts]}}
        
        return {"data": {}}
    
    def _execute_mutation_operation(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Execute mutation operation"""
        
        if "createUser(" in query:
            args = self._extract_arguments(query, variables)
            user = self.resolver.resolve_mutation("createUser", args)
            return {"data": {"createUser": user.dict()}}
        
        elif "createPost(" in query:
            args = self._extract_arguments(query, variables)
            post = self.resolver.resolve_mutation("createPost", args)
            return {"data": {"createPost": post.dict()}}
        
        elif "createComment(" in query:
            args = self._extract_arguments(query, variables)
            comment = self.resolver.resolve_mutation("createComment", args)
            return {"data": {"createComment": comment.dict()}}
        
        return {"data": {}}
    
    def _extract_arguments(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        """Extract arguments from query"""
        import re
        
        # Find arguments in parentheses
        arg_match = re.search(r'\((.*?)\)', query)
        if not arg_match:
            return {}
        
        args_str = arg_match.group(1)
        args = {}
        
        # Parse arguments
        for arg in args_str.split(','):
            arg = arg.strip()
            if ':' in arg:
                name, value = arg.split(':', 1)
                name = name.strip()
                value = value.strip()
                
                # Handle variables
                if value.startswith('$'):
                    var_name = value[1:]
                    if var_name in variables:
                        args[name] = variables[var_name]
                else:
                    # Handle literal values
                    if value.startswith('"') and value.endswith('"'):
                        args[name] = value[1:-1]  # Remove quotes
                    elif value.isdigit():
                        args[name] = int(value)
        
        return args

# Initialize GraphQL components
schema = GraphQLSchema()
resolver = GraphQLResolver()
executor = GraphQLExecutor(schema, resolver)

# API Endpoints
@app.post("/graphql")
async def graphql_endpoint(graphql_query: GraphQLQuery):
    """GraphQL endpoint"""
    try:
        result = executor.execute_query(
            graphql_query.query,
            graphql_query.variables
        )
        return result
    except Exception as e:
        return {"errors": [{"message": str(e)}]}

@app.get("/graphql/schema")
async def get_graphql_schema():
    """Get GraphQL schema"""
    return {
        "types": {name: type_obj.dict() for name, type_obj in schema.types.items()},
        "queries": schema.queries,
        "mutations": schema.mutations
    }

@app.get("/graphql/introspection")
async def get_introspection():
    """GraphQL introspection"""
    return {
        "__schema": {
            "types": [
                {
                    "name": name,
                    "kind": type_obj.kind,
                    "description": type_obj.description,
                    "fields": [
                        {
                            "name": field.name,
                            "type": field.field_type,
                            "description": field.description
                        }
                        for field in type_obj.fields
                    ]
                }
                for name, type_obj in schema.types.items()
            ],
            "queryType": {"name": "Query"},
            "mutationType": {"name": "Mutation"}
        }
    }

# REST-like endpoints for comparison
@app.get("/rest/users/{user_id}")
async def get_user_rest(user_id: str):
    """REST endpoint for getting user"""
    user = resolver._resolve_user({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.dict()

@app.get("/rest/posts")
async def get_posts_rest(limit: int = 10, offset: int = 0, status: Optional[PostStatus] = None):
    """REST endpoint for getting posts"""
    args = {"limit": limit, "offset": offset}
    if status:
        args["status"] = status
    
    posts = resolver._resolve_posts(args)
    return {"posts": [p.dict() for p in posts], "total": len(posts)}

@app.post("/rest/posts")
async def create_post_rest(title: str, content: str, author_id: str, tags: List[str] = None):
    """REST endpoint for creating post"""
    args = {
        "title": title,
        "content": content,
        "author_id": author_id,
        "tags": tags or []
    }
    
    post = resolver._create_post(args)
    return post.dict()

# Demo endpoints
@app.post("/demo/populate-data")
async def populate_demo_data():
    """Populate with demo data"""
    
    # Create users
    users = []
    user_data = [
        {"username": "alice", "email": "alice@example.com", "full_name": "Alice Smith", "role": UserRole.ADMIN},
        {"username": "bob", "email": "bob@example.com", "full_name": "Bob Johnson", "role": UserRole.USER},
        {"username": "charlie", "email": "charlie@example.com", "full_name": "Charlie Brown", "role": UserRole.USER}
    ]
    
    for data in user_data:
        user = resolver._create_user(data)
        users.append(user)
    
    # Create posts
    posts = []
    post_data = [
        {"title": "Getting Started with FastAPI", "content": "FastAPI is a modern web framework...", "author_id": users[0].id, "tags": ["fastapi", "python", "tutorial"]},
        {"title": "GraphQL vs REST", "content": "Both GraphQL and REST have their advantages...", "author_id": users[1].id, "tags": ["graphql", "rest", "api"]},
        {"title": "Advanced Python Patterns", "content": "Python offers many advanced patterns...", "author_id": users[2].id, "tags": ["python", "patterns", "advanced"]}
    ]
    
    for data in post_data:
        post = resolver._create_post(data)
        post.status = PostStatus.PUBLISHED
        posts.append(post)
    
    return {
        "message": "Demo data populated",
        "users_created": len(users),
        "posts_created": len(posts),
        "users": [u.dict() for u in users],
        "posts": [p.dict() for p in posts]
    }

@app.post("/demo/graphql-examples")
async def demonstrate_graphql_queries():
    """Demonstrate GraphQL queries"""
    
    examples = {
        "queries": [
            {
                "name": "Get user by ID",
                "query": """
                query GetUser($id: ID!) {
                    user(id: $id) {
                        id
                        username
                        email
                        full_name
                        role
                        created_at
                    }
                }
                """,
                "variables": {"id": "user_000001"}
            },
            {
                "name": "Get all users",
                "query": """
                query GetUsers($limit: Int) {
                    users(limit: $limit) {
                        id
                        username
                        email
                        role
                    }
                }
                """,
                "variables": {"limit": 10}
            },
            {
                "name": "Get posts with filters",
                "query": """
                query GetPosts($status: PostStatus, $limit: Int) {
                    posts(status: $status, limit: $limit) {
                        id
                        title
                        status
                        created_at
                        author_id
                        tags
                    }
                }
                """,
                "variables": {"status": "published", "limit": 5}
            }
        ],
        "mutations": [
            {
                "name": "Create user",
                "query": """
                mutation CreateUser($username: String!, $email: String!, $full_name: String) {
                    createUser(username: $username, email: $email, full_name: $full_name) {
                        id
                        username
                        email
                        full_name
                        created_at
                    }
                }
                """,
                "variables": {"username": "newuser", "email": "newuser@example.com", "full_name": "New User"}
            },
            {
                "name": "Create post",
                "query": """
                mutation CreatePost($title: String!, $content: String!, $author_id: ID!, $tags: [String!]) {
                    createPost(title: $title, content: $content, author_id: $author_id, tags: $tags) {
                        id
                        title
                        content
                        status
                        created_at
                        tags
                    }
                }
                """,
                "variables": {
                    "title": "New Post",
                    "content": "This is a new post created via GraphQL",
                    "author_id": "user_000001",
                    "tags": ["graphql", "demo"]
                }
            }
        ]
    }
    
    # Execute example queries
    results = {}
    
    for example in examples["queries"]:
        try:
            result = executor.execute_query(example["query"], example["variables"])
            results[example["name"]] = {
                "success": True,
                "result": result
            }
        except Exception as e:
            results[example["name"]] = {
                "success": False,
                "error": str(e)
            }
    
    return {
        "message": "GraphQL examples demonstrated",
        "examples": examples,
        "results": results
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "GraphQL Integration with FastAPI",
        "endpoints": {
            "graphql": {
                "query": "POST /graphql",
                "schema": "GET /graphql/schema",
                "introspection": "GET /graphql/introspection"
            },
            "rest_comparison": {
                "get_user": "GET /rest/users/{user_id}",
                "get_posts": "GET /rest/posts",
                "create_post": "POST /rest/posts"
            }
        },
        "demo": {
            "populate_data": "/demo/populate-data",
            "graphql_examples": "/demo/graphql-examples"
        },
        "features": [
            "GraphQL schema definition",
            "Query and mutation resolvers",
            "Type system",
            "Introspection",
            "Variable handling",
            "REST comparison endpoints",
            "Demo data population"
        ],
        "graphql_concepts": {
            "schema": "Type system definition",
            "queries": "Data fetching operations",
            "mutations": "Data modification operations",
            "resolvers": "Field value resolution logic",
            "introspection": "Schema discovery"
        },
        "comparison": {
            "graphql": "Single endpoint, flexible queries",
            "rest": "Multiple endpoints, fixed responses"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
