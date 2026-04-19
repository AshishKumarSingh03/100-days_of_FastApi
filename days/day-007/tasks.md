# Day 007 - Tasks

## Task 1: Create Modular Structure

Refactor a monolithic app into modules:

1. Create directory structure:
   ```
   app/
   ├── main.py
   ├── routers/
   │   ├── users.py
   │   └── products.py
   └── schemas/
       ├── user.py
       └── product.py
   ```

2. Move routes to separate files using APIRouter
3. Include routers in main.py

---

## Task 2: Service Layer

Add service layer between routers and data:

1. Create `services/user_service.py`
2. Move business logic from routers to service
3. Inject service into routers via DI

---

## Task 3: Router Tags & Prefixes

Organize API documentation:

1. Add `prefix="/api/v1"` to all routers
2. Add descriptive `tags` for each router
3. Verify Swagger UI groups endpoints correctly

---

## Task 4: Cross-module Imports

Handle imports between modules:

1. Router imports service
2. Service imports schema
3. Avoid circular imports

**Test:** All modules importable without errors

---

## Task 5: Configuration Module

Create config module:

1. `config/database.py` - DB settings
2. `config/app.py` - App settings
3. Import in services/routers as needed

---

## 🧪 Assignment

Build a **modular E-commerce API**:

**Structure:**
```
app/
├── main.py
├── routers/
│   ├── products.py
│   ├── orders.py
│   └── customers.py
├── services/
│   ├── product_service.py
│   ├── order_service.py
│   └── customer_service.py
└── schemas/
    ├── product.py
    ├── order.py
    └── customer.py
```

**Requirements:**
- Each resource has own router
- Business logic in services
- Schemas define request/response models
- Main app includes all routers

---

## 🚀 Advanced Challenge

1. **API Versioning**: Add `/api/v1/` prefix to all routes
2. **Dependency Injection**: Services injected into routers
3. **Shared Utilities**: Create `utils/` module with common helpers

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] No circular imports
- [ ] Swagger UI shows grouped endpoints
- [ ] Services contain business logic (not routers)

**Next Day:** Environment Variables & Configuration Management
