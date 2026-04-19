# Day 057 - Tasks

## Task 1: Specification Pattern

Implement composable specs:
1. Create specification interface
2. Build age range spec
3. Combine multiple specs with AND/OR
4. Use in repository queries

---

## Task 2: Unit of Work

Transaction management:
1. Implement UoW context manager
2. Multiple repositories in one transaction
3. Rollback on failure
4. Test atomicity

---

## Task 3: CQRS Basics

Separate read/write:
1. Write model (commands) - full validation
2. Read model (queries) - lightweight DTOs
3. Different repositories for each
4. Test eventual consistency

---

## Task 4: Optimistic Locking

Handle concurrent updates:
1. Add version column to model
2. Increment on each update
3. Check version before update
4. Raise conflict error if mismatch

---

## Task 5: Soft Deletes

Non-destructive deletion:
1. Add deleted_at column
2. Filter out deleted in queries
3. Add restore method
4. Hard delete for cleanup

---

## 🧪 Assignment

Build **Enterprise Repository System**:

**Requirements:**
- Specification pattern implementation:
  - Composable query builders
  - Complex business rules as specs
  - Reusable across services
- Unit of Work with proper transactions
- CQRS separation:
  - Command side: validation, business logic
  - Query side: optimized reads, projections
- Audit trail:
  - Track created_at, updated_at, deleted_at
  - Who made changes (user_id)
  - What changed (diff storage)
- Soft deletes throughout
- Optimistic locking for concurrent updates

**Example CQRS:**
```python
# Commands (Write)
class CreateUserCommand(BaseModel):
    email: EmailStr
    password: str
    name: str

# Queries (Read)
class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    created_at: datetime

# Write repository
class UserCommandRepository:
    async def create(self, command: CreateUserCommand):
        # Full validation, hashing, business logic
        pass

# Read repository  
class UserQueryRepository:
    async def get_by_id(self, id: int) -> UserResponse:
        # Fast, cached, no business logic
        pass
```

---

## 🚀 Advanced Challenge

1. **Event Sourcing**: Store events, rebuild state
2. **Saga Pattern**: Distributed transactions
3. **Change Tracking**: Automatic diff detection
4. **Multi-Tenancy**: Tenant isolation at repo level

**Next Day:** Service Layer Architecture
