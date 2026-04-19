# Day 004 - Tasks

## Task 1: Basic Response Model

Create a Product API with separate request/response models:

1. `ProductCreate`: name, price, cost (internal)
2. `ProductResponse`: id, name, price, created_at (exclude cost)
3. POST `/products/` - Create product
4. GET `/products/{id}` - Get product (should not expose cost)

---

## Task 2: Computed Fields

Build a Shopping Cart API:

1. `CartItem`: product_name, unit_price, quantity
2. Add computed field `total` = unit_price × quantity
3. `CartResponse`: items (list), subtotal, tax (8%), total

**Test:** Create cart with multiple items

---

## Task 3: Nested Response Serialization

Create a Blog API:

1. `AuthorResponse`: id, name, bio
2. `CommentResponse`: id, text, author (nested AuthorResponse)
3. `PostResponse`: id, title, content, comments (list of CommentResponse)

**Endpoint:** GET `/posts/{id}` with full nested structure

---

## Task 4: Different Responses per Endpoint

Implement User API with two response models:

1. `UserSummary`: id, name (for list view)
2. `UserDetail`: id, name, email, bio, created_at (for detail view)

**Endpoints:**
- GET `/users/` → List[UserSummary]
- GET `/users/{id}` → UserDetail

---

## Task 5: Field Exclusion Patterns

Create an Admin Dashboard API:

1. Database model has: id, name, email, password_hash, is_admin, last_login
2. Public response excludes: password_hash, is_admin, last_login
3. Admin response includes all fields

**Hint:** Use `exclude` parameter in response_model

---

## 🧪 Assignment

Build a **Movie Streaming API** with:

**Models:**
- `MovieCreate`: title, director, duration_minutes, release_year, budget, revenue
- `MovieResponse`: id, title, director, duration_formatted (e.g., "2h 15m"), release_year, profit (computed)
- `ActorResponse`: id, name, role, movie_id

**Requirements:**
- Exclude budget from public response (business secret)
- Compute profit = revenue - budget
- Format duration as human-readable string
- GET `/movies/` returns list with basic info
- GET `/movies/{id}` returns full details including actors

---

## 🚀 Advanced Challenge

Extend Movie API:

1. Add `rating` field (0-10)
2. Compute `rating_category`: "Poor" (<5), "Average" (5-7), "Good" (7-9), "Excellent" (9-10)
3. Add conditional field: only show `revenue` if user is admin (simulate with query param `?admin=true`)
4. Add `cast` list to movie response with all actors

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] Verified sensitive fields excluded
- [ ] Computed fields working correctly
- [ ] Nested serialization tested

**Next Day:** Status Codes & Error Handling
