# Day 016 - Tasks

## Task 1: Initialize Alembic

Set up Alembic in your project:

1. Install Alembic: `pip install alembic`
2. Initialize: `alembic init alembic`
3. Review created structure:
   - `alembic/versions/` - migration files
   - `alembic/env.py` - environment config
   - `alembic.ini` - main config

---

## Task 2: Configure Alembic

Connect Alembic to your database:

1. Update `alembic.ini`:
   ```ini
   sqlalchemy.url = sqlite+aiosqlite:///./app.db
   ```

2. Update `alembic/env.py`:
   ```python
   from your_project.database import Base
   from your_project.models import User, Post
   
   target_metadata = Base.metadata
   ```

3. Test connection by running: `alembic current`

---

## Task 3: Create First Migration

Generate migration from models:

1. Ensure your models are imported in env.py
2. Run: `alembic revision --autogenerate -m "Create users and posts tables"`
3. Review generated migration file in `alembic/versions/`
4. Apply migration: `alembic upgrade head`
5. Verify tables created in database

---

## Task 4: Schema Evolution

Add new field to existing model:

1. Add `age` column to User model
2. Create migration: `alembic revision --autogenerate -m "Add age to users"`
3. Review auto-generated migration
4. Apply: `alembic upgrade head`
5. Check current version: `alembic current`

---

## Task 5: Migration Operations

Practice manual migrations:

1. **Add Index**:
   ```python
   def upgrade():
       op.create_index('ix_users_email', 'users', ['email'])
   
   def downgrade():
       op.drop_index('ix_users_email', 'users')
   ```

2. **Create New Table** manually (not from model)
3. **Alter Column** type
4. Test downgrade for each

---

## 🧪 Assignment

Build **Complete Migration History**:

**Scenario:** You're building a blog platform. Create migrations for:

1. **Migration 1**: Create `users` table
2. **Migration 2**: Create `posts` table with FK to users
3. **Migration 3**: Create `comments` table with FKs to user and post
4. **Migration 4**: Add `tags` table and many-to-many relationship
5. **Migration 5**: Add indexes on frequently queried columns

**Requirements:**
- Each migration should have proper upgrade/downgrade
- Test full cycle: upgrade head → downgrade base → upgrade head
- Verify data integrity after migrations

---

## 🚀 Advanced Challenge

1. **Data Migration**: Migrate existing data to new schema
   ```python
   def upgrade():
       # Add new column
       op.add_column('users', sa.Column('full_name', sa.String()))
       
       # Migrate data
       conn = op.get_bind()
       conn.execute(
           "UPDATE users SET full_name = CONCAT(name, ' ', last_name)"
       )
   ```

2. **Conditional Migration**: Only run if column doesn't exist

3. **Raw SQL Migration**: Use `op.execute()` for complex operations

4. **Multi-database**: Manage migrations for multiple databases

---

## Submission Checklist

- [ ] Alembic initialized and configured
- [ ] At least 3 migration files created
- [ ] Upgrade/downgrade tested successfully
- [ ] Can see migration history
- [ ] Database schema matches models

**Next Day:** Managing Schema Changes with Alembic
