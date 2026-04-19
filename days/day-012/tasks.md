# Day 012 - Tasks

## Task 1: Create Operation

Implement user creation:

1. Create `services/user_service.py`
2. Add `create_user()` function
3. Handle duplicate email validation
4. Return created user with schema

---

## Task 2: Read Operations

Implement retrieval:

1. `get_user_by_id()` - single user
2. `get_users()` - list with pagination
3. `get_user_by_email()` - lookup by email
4. Handle 404 errors properly

---

## Task 3: Update Operation

Implement updates:

1. `update_user()` with partial updates
2. Only update provided fields
3. Validate user exists first
4. Return updated user

---

## Task 4: Delete Operation

Implement deletion:

1. `delete_user()` function
2. Handle cascade deletes
3. Return success/failure
4. Test with related data

---

## Task 5: Service Layer Integration

Connect to routers:

1. Import service in router
2. Replace direct DB calls with service methods
3. Proper error handling
4. Dependency injection for service

---

## 🧪 Assignment

Build **Complete Blog API CRUD**:

**Models:** User, Post, Comment

**Requirements:**
- Full CRUD for each resource
- Service layer for business logic
- Proper error handling
- Transaction management
- Pagination for lists

**Endpoints:**
- Users: CRUD
- Posts: CRUD (with author relationship)
- Comments: CRUD (with post and user relationships)

---

## 🚀 Advanced Challenge

1. **Repository Pattern**: Abstract database operations
2. **Unit of Work**: Transaction wrapper
3. **Bulk Operations**: Import/export features
4. **Audit Trail**: Log all changes

**Next Day:** FastAPI Router Organization & Modular Architecture
