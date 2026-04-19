# Day 017 - Tasks

## Task 1: Handle Migration Conflicts

Simulate and resolve conflicts:

1. Create two branches from same point
2. Add different columns in each
3. Try to upgrade - see conflict
4. Create merge migration
5. Resolve successfully

---

## Task 2: Data Migration

Migrate existing data:

1. Add `display_name` column to users
2. Copy data from `name` to `display_name`
3. Verify data copied correctly
4. Test rollback restores original state

---

## Task 3: Safe Column Removal

Practice zero-downtime pattern:

1. Mark column as deprecated (add comment)
2. Create migration removing it
3. Ensure no code references it
4. Document removal in migration message

---

## Task 4: Conditional Operations

Add safety checks:

1. Check if column exists before adding
2. Check if index exists before creating
3. Use try/except for risky operations
4. Log what was changed

---

## Task 5: Migration Testing

Create test script:

1. Script that runs all migrations up
2. Script that runs all migrations down
3. Verify data integrity after each
4. Time how long migrations take

---

## 🧪 Assignment

Build **Safe Production Migration**:

**Scenario:** Rename user table column from `name` to `full_name`

**Requirements:**
- Phase 1: Add new column, keep old (dual write)
- Phase 2: Migrate existing data
- Phase 3: Switch reads to new column
- Phase 4: Remove old column
- Each phase is separate migration
- Can rollback at any phase

---

## 🚀 Advanced Challenge

1. **Online Schema Change**: Alter large table without locking
2. **Partitioned Tables**: Migrate to partitioned schema
3. **Cross-database**: Sync migrations across multiple DBs
4. **Automated Testing**: CI pipeline tests migrations

**Next Day:** PostgreSQL Integration & Optimization Basics
