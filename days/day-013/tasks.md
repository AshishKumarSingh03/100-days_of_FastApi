# Day 013 - Tasks

## Task 1: Router with Prefix & Tags

Organize existing routers:

1. Add `/api/v1` prefix to all routers
2. Add descriptive tags
3. Verify Swagger UI grouping
4. Test endpoints work correctly

---

## Task 2: Router-Level Dependencies

Add shared dependencies:

1. Create router that requires auth
2. Add `get_current_user` dependency to router
3. All routes inherit requirement
4. Test unauthorized access blocked

---

## Task 3: Nested Router Structure

Create hierarchical organization:

1. Create `routers/api_v1.py` as parent
2. Include user/post routers under it
3. Main app includes only api_v1
4. Verify paths resolve correctly

---

## Task 4: Cross-Router Imports

Handle dependencies between modules:

1. Users router needs PostService
2. Posts router needs UserService
3. Avoid circular imports
4. Test all imports work

---

## Task 5: Router Events

Add startup/shutdown logic:

1. `@router.on_event("startup")`
2. Initialize resources
3. Cleanup on shutdown
4. Test lifecycle events

---

## 🧪 Assignment

Build **Modular E-commerce API**:

**Structure:**
```
routers/
├── products.py (tag: Products)
├── orders.py (tag: Orders)
├── customers.py (tag: Customers)
└── payments.py (tag: Payments)
```

**Requirements:**
- Each router has prefix and tags
- Shared auth dependency on all
- Service layer injected via DI
- Clean module separation

---

## 🚀 Advanced Challenge

1. **API Versioning**: Support /v1/ and /v2/ simultaneously
2. **Feature Flags**: Conditionally include routers
3. **Plugin System**: Dynamically load routers from directory

**Next Day:** Authentication & JWT Tokens Basics
