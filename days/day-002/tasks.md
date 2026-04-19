# Day 002 - Tasks

## Task 1: Create Multi-Method API

Build a Product Management API with all HTTP methods:

1. `GET /products/` - List all products (query params: `skip`, `limit`)
2. `GET /products/{product_id}` - Get specific product
3. `POST /products/` - Create new product
4. `PUT /products/{product_id}` - Replace entire product
5. `PATCH /products/{product_id}` - Partial update
6. `DELETE /products/{product_id}` - Delete product

**Requirements:**
- Use in-memory list as database
- Each product has: `id`, `name`, `price`, `description`, `category`
- Proper status codes for each operation

---

## Task 2: Implement Route Ordering

Create a Users API demonstrating route specificity:

1. Add route `GET /users/me` → Returns current user info
2. Add route `GET /users/{user_id}` → Returns user by ID
3. Test that `/users/me` doesn't get treated as user_id="me"

**Expected Behavior:**
- `/users/me` → `{"id": "current", "name": "Current User"}`
- `/users/123` → `{"id": 123, "name": "User 123"}`

---

## Task 3: Advanced Query Parameters

Enhance the Products API with filtering:

1. Add query param `category` to filter by category
2. Add query param `min_price` and `max_price` for price range
3. Add query param `in_stock` (boolean) to filter available products
4. Add sorting: `sort_by` (name, price, created_at) and `order` (asc, desc)

**Test URLs:**
- `/products?category=electronics&min_price=100&max_price=500`
- `/products?in_stock=true&sort_by=price&order=desc`

---

## Task 4: Path Parameter Validation

Create an Orders API with validated path parameters:

1. `GET /orders/{order_id}` where order_id must be positive integer
2. Add validation: order_id > 0
3. Return 422 if invalid, 404 if not found

**Hint:** Use `Path()` from FastAPI with `gt=0`

---

## Task 5: Nested Routes

Build a hierarchical API for blog posts and comments:

1. `GET /posts/{post_id}/comments` - List comments for a post
2. `POST /posts/{post_id}/comments` - Add comment to post
3. `GET /posts/{post_id}/comments/{comment_id}` - Get specific comment

**Requirements:**
- Validate both post_id and comment_id
- Ensure comment belongs to correct post

---

## 🧪 Assignment

Build a **Task Management API** with:

**Endpoints:**
- `POST /tasks/` - Create task (title, description, status, priority)
- `GET /tasks/` - List tasks (filter by status, priority, pagination)
- `GET /tasks/{task_id}` - Get task details
- `PATCH /tasks/{task_id}` - Update task status/priority
- `DELETE /tasks/{task_id}` - Delete task

**Features:**
- Status: "pending", "in_progress", "completed"
- Priority: 1-5 (1=lowest, 5=highest)
- Query filters: `status`, `min_priority`, `limit`
- Proper error handling

---

## 🚀 Advanced Challenge

Extend Task API with:

1. Add endpoint `GET /tasks/stats` returning:
   - Total tasks
   - Tasks by status (count per status)
   - Average priority
   
2. Add bulk operations:
   - `PATCH /tasks/bulk/status` - Update multiple tasks at once
   - Accepts list of task_ids and new status

3. Add sub-tasks:
   - `POST /tasks/{task_id}/subtasks` - Add subtask to task
   - `GET /tasks/{task_id}/subtasks` - List subtasks

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] Tested all endpoints in Swagger UI
- [ ] Verified route ordering works correctly
- [ ] Error handling tested (invalid IDs, missing resources)

**Next Day:** Request Body & Pydantic Validation - Deep dive into data validation
