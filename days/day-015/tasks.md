# Day 015 - Tasks

## Task 1: API Key Authentication

Implement API key security:

1. Create `security/api_key.py`
2. Add `APIKeyHeader` security scheme
3. Create endpoint to generate API keys for users
4. Protect routes with API key requirement
5. Test with header `X-API-Key: your-key`

---

## Task 2: Role-Based Access Control

Add user roles:

1. Add `role` field to User model (Enum: admin, user, moderator)
2. Create `require_role()` dependency
3. Protect admin routes with role requirement
4. Test different role access levels

---

## Task 3: GitHub OAuth Login

Implement social login:

1. Register OAuth app on GitHub
2. Install `authlib` and `httpx`
3. Create `/auth/github/login` endpoint
4. Create `/auth/github/callback` endpoint
5. Handle user creation/linking

---

## Task 4: Permission System

Granular permissions:

1. Define permissions: create, read, update, delete
2. Assign permissions to roles
3. Create `has_permission()` decorator
4. Apply to specific endpoints

```python
@router.post("/")
@require_permission("posts:create")
async def create_post(): ...
```

---

## Task 5: Multiple Auth Methods

Support different auth types:

1. Accept either JWT or API key
2. Union dependency: `Union[User, APIKey]`
3. Different response based on auth type
4. Log which method was used

---

## 🧪 Assignment

Build **Multi-Tenant Authorization System**:

**Requirements:**
- Three roles: Admin, Manager, Employee
- API key authentication for external services
- GitHub OAuth for internal users
- Permission matrix (role × action)
- Audit log of all actions

**Test Scenarios:**
- Admin can do everything
- Manager can approve but not delete
- Employee can only create/read
- External API limited to specific endpoints

---

## 🚀 Advanced Challenge

1. **Dynamic Permissions**: Runtime permission assignment
2. **Resource-Based Authorization**: Owner-specific permissions
3. **Time-Limited Access**: Temporary elevated permissions
4. **SSO Integration**: SAML/OIDC for enterprise

**Next Day:** Testing FastAPI Applications (Pytest)
