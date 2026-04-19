# Day 005 - Tasks

## Task 1: Proper Status Codes

Refactor a basic CRUD API with correct status codes:

1. GET `/items/` → 200 OK
2. GET `/items/{id}` → 200 OK or 404 Not Found
3. POST `/items/` → 201 Created
4. PUT `/items/{id}` → 200 OK or 404
5. DELETE `/items/{id}` → 204 No Content

**Requirement:** Use `status_code` parameter in decorators

---

## Task 2: HTTPException Usage

Create an Order Management API:

1. Raise 404 if order not found
2. Raise 400 if order total is negative
3. Raise 403 if trying to cancel completed order
4. Raise 422 for invalid data (automatic)

**Test:** Trigger each error condition

---

## Task 3: Custom Error Response Format

Override FastAPI's default error format:

1. Create custom exception handler for 404 errors
2. Return format: `{"error": {"code": "NOT_FOUND", "message": "...", "path": "..."}}`
3. Register with `app.add_exception_handler()`

---

## Task 4: Validation Error Customization

Customize 422 validation error responses:

1. Catch `RequestValidationError`
2. Return user-friendly messages
3. Include field name and error type

Example:
```json
{
  "error": "Validation failed",
  "fields": [
    {"field": "email", "error": "Invalid email format"},
    {"field": "age", "error": "Must be >= 18"}
  ]
}
```

---

## Task 5: Global Exception Handler

Implement global error handling:

1. Catch all unhandled exceptions
2. Log full traceback internally
3. Return generic 500 error to client
4. Include error code for support reference

---

## 🧪 Assignment

Build a **Banking Transaction API** with comprehensive error handling:

**Endpoints:**
- `POST /accounts/` - Create account (initial_balance >= 0)
- `GET /accounts/{id}` - Get account
- `POST /transactions/` - Create transaction

**Error Scenarios:**
- Account not found → 404
- Insufficient funds → 400 with error code "INSUFFICIENT_FUNDS"
- Negative deposit amount → 400 "INVALID_AMOUNT"
- Transfer to same account → 400 "SAME_ACCOUNT"
- Overdraft > $100 without approval → 403 "OVERDRAFT_LIMIT_EXCEEDED"

**Custom Error Format:**
```json
{
  "error": {
    "code": "INSUFFICIENT_FUNDS",
    "message": "Account has $50 but transaction requires $100",
    "current_balance": 50,
    "required_amount": 100
  }
}
```

---

## 🚀 Advanced Challenge

Extend Banking API:

1. **Retry Logic**: For transient failures (simulate with random failures)
   - Return 503 "SERVICE_UNAVAILABLE" with `retry_after: 5` header
   
2. **Rate Limiting Simulation**:
   - Track requests per account
   - After 5 requests in 1 minute, return 429 "RATE_LIMIT_EXCEEDED"
   
3. **Cascading Errors**:
   - If transaction fails, rollback related operations
   - Log all errors with correlation ID

---

## Submission Checklist

- [ ] All 5 tasks completed
- [ ] Assignment implemented
- [ ] Tested all error scenarios
- [ ] Custom error format working
- [ ] Status codes verified in Swagger UI

**Next Day:** Dependency Injection Basics
