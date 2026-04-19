# Day 067 - Tasks

## Task 1: Security Headers

Add security headers:
1. HSTS header
2. Content Security Policy
3. X-Frame-Options
4. X-Content-Type-Options

---

## Task 2: Input Validation

Validate all inputs:
1. Pydantic validators
2. Custom validation logic
3. Sanitize HTML/bio fields
4. Validate email format

---

## Task 3: SQL Injection Prevention

Prevent SQL injection:
1. Use parameterized queries
2. Never concatenate strings
3. ORM usage only
4. Test with malicious input

---

## Task 4: Audit Logging

Log all actions:
1. Who did what when
2. Old vs new values
3. IP address tracking
4. Query audit logs

---

## Task 5: Rate Limiting by User

User-based rate limits:
1. Authenticated vs anonymous
2. Different tiers (free vs premium)
3. Per-endpoint limits
4. Dynamic adjustment

---

## 🧪 Assignment

Build **Secure Banking API**:

**Requirements:**
- Authentication & Authorization:
  - JWT with short expiry (15 min)
  - Refresh tokens (7 days)
  - MFA support (TOTP)
  - Session management
- Input Security:
  - All inputs validated
  - HTML sanitization
  - SQL injection prevention
  - Amount validation (no negatives)
- Data Protection:
  - Encrypt sensitive fields (account numbers)
  - Hash passwords (bcrypt)
  - Mask data in logs
  - Secure token storage
- Audit & Compliance:
  - Log every transaction
  - Login attempt tracking
  - Failed auth logging
  - Data access logs
  - Export audit trail
- Rate Limiting:
  - Login: 5 attempts/hour
  - Transfers: 10/minute
  - Balance checks: 60/minute
  - Account creation: 3/hour
- Security Headers:
  - All standard headers
  - CORS configuration
  - Cookie security flags

**Example transaction:**
```python
@app.post("/transfers")
@rate_limit("10/minute")
async def transfer_funds(
    transfer: TransferRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Audit log start
    await log_audit(
        session=db,
        action="TRANSFER_INITIATED",
        resource="transactions",
        user_id=current_user.id,
        new_value=transfer.dict(),
        ip_address=get_client_ip()
    )
    
    # Validate sufficient funds
    if current_user.balance < transfer.amount:
        raise HTTPException(400, "Insufficient funds")
    
    # Execute transfer
    current_user.balance -= transfer.amount
    recipient.balance += transfer.amount
    
    # Audit log completion
    await log_audit(
        session=db,
        action="TRANSFER_COMPLETED",
        resource="transactions",
        resource_id=transaction.id,
        old_value=transfer.dict(),
        new_value={"status": "completed"}
    )
```

---

## 🚀 Advanced Challenge

1. **Penetration Testing**: Test your own API
2. **Security Scanning**: Automated vulnerability scanning
3. **Compliance**: PCI-DSS, GDPR requirements
4. **Throttling**: Adaptive rate limiting based on behavior

**Next Day:** Testing Strategies
