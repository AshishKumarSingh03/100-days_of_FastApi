# Day 002 - Routing Basics (GET, POST, Path, Query Params)

🎯 **Objective**
Master FastAPI's routing system and understand when to use different HTTP methods and parameter types in RESTful API design.

📚 **Concepts Covered**
- HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Route decorators and path operations
- Path parameters with advanced validation
- Query parameters with constraints
- Request body vs path vs query parameters
- Multiple routes in a single application
- Route ordering and specificity

🧠 **Theory**

## Why Different HTTP Methods Matter

RESTful APIs use HTTP methods to indicate the **intent** of an operation:

**GET** - Retrieve data
- Safe operation (doesn't modify server state)
- Idempotent (multiple requests have same effect as one)
- Should never have side effects
- Data sent via URL parameters
- Example: `GET /users/123`

**POST** - Create new resource
- Can modify server state
- Not idempotent (creating same user twice creates two users)
- Data sent in request body
- Example: `POST /users/` with user data

**PUT** - Replace entire resource
- Modifies server state
- Idempotent (replacing same resource multiple times has same effect)
- Requires complete resource representation
- Example: `PUT /users/123` with full user object

**PATCH** - Partial update
- Modifies server state
- Only sends fields that need updating
- More efficient than PUT for partial changes
- Example: `PATCH /users/123` with `{email: "new@example.com"}`

**DELETE** - Remove resource
- Modifies server state
- Idempotent (deleting already deleted resource is no-op)
- Example: `DELETE /users/123`

**Trade-offs:**
- ✅ Using correct methods makes API self-documenting
- ✅ Enables proper caching strategies (GET can be cached)
- ✅ Prevents accidental data modification
- ⚠️ Requires careful consideration of idempotency

## Route Ordering & Specificity

FastAPI matches routes **top-to-bottom**. More specific routes should come before generic ones:

```python
@app.get("/users/me")        # ✓ Specific - checked first
async def get_current_user(): ...

@app.get("/users/{user_id}")  # ✓ Generic - checked second
async def get_user(user_id: int): ...
```

If reversed, `/users/me` would match `{user_id}` with value `"me"` (string), causing type validation error.

## When to Use Path vs Query Parameters

**Use Path Parameters when:**
- Identifying a specific resource (`/users/{id}`)
- The parameter is required
- Building hierarchical paths (`/users/{id}/posts/{post_id}`)

**Use Query Parameters when:**
- Filtering results (`/users?active=true`)
- Pagination (`/users?skip=0&limit=10`)
- Sorting (`/users?sort=name&order=asc`)
- Optional parameters

🔍 **Real-World Context**

Proper routing is critical in:
- **E-commerce APIs**: `GET /products/{id}`, `POST /cart/items`, `DELETE /cart/items/{id}`
- **Social Media**: `GET /users/{id}/posts`, `POST /posts/{id}/comments`
- **Payment Systems**: `POST /payments`, `GET /payments/{id}`, `PATCH /payments/{id}/refund`

Incorrect method usage can lead to:
- Security vulnerabilities (using GET for operations that modify state)
- Caching issues
- Unclear API semantics
- Accidental duplicate resources
