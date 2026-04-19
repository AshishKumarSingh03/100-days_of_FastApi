# Day 016 - Alembic Setup & Migrations

🎯 **Objective**
Master database schema version control with Alembic for managing evolutionary database changes.

📚 **Concepts Covered**
- What is Alembic and why use it
- Alembic configuration (alembic.ini, env.py)
- Creating migrations (revisions)
- Migration operations (Create, Alter, Drop)
- Upgrade/downgrade workflows
- Migration best practices

🧠 **Theory**

## Why Alembic?

**Without Migrations (Problems):**
- Manual SQL schema changes
- No version history
- Team members have different schemas
- Can't rollback changes easily
- Production deployments are risky

**With Alembic (Solution):**
- Version-controlled schema changes
- Automatic migration generation from models
- Easy upgrade/downgrade commands
- Team synchronization
- Safe production deployments

## Alembic Structure

```
alembic/
├── versions/           # Migration files
│   ├── 001_create_users.py
│   └── 002_add_email_column.py
├── env.py             # Migration environment
└── script.py.mako     # Migration template

alembic.ini            # Configuration
```

## Creating Migrations

**Auto-generate from models:**
```bash
alembic revision --autogenerate -m "Create users table"
```

**Manual empty migration:**
```bash
alembic revision -m "Add index on email"
```

## Migration File Structure

```python
"""Create users table

Revision ID: abc123
Revises: 
Create Date: 2024-01-01

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = 'abc123'
down_revision = None  # First migration
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('name', sa.String()),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('users')
```

## Common Operations

**Create Table:**
```python
def upgrade():
    op.create_table('posts',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(100)),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'))
    )
```

**Add Column:**
```python
def upgrade():
    op.add_column('users', 
        sa.Column('age', sa.Integer(), nullable=True)
    )
```

**Create Index:**
```python
def upgrade():
    op.create_index('ix_users_email', 'users', ['email'])
```

**Drop Column:**
```python
def downgrade():
    op.drop_column('users', 'age')
```

## Migration Workflow

```bash
# Check current version
alembic current

# See all migrations
alembic history

# Apply all migrations
alembic upgrade head

# Upgrade to specific version
alembic upgrade abc123

# Downgrade one version
alembic downgrade -1

# Downgrade to beginning
alembic downgrade base
```

🔍 **Real-World Context**

Migration strategies in production:
- **Zero-downtime deployments**: Backward-compatible migrations
- **Multi-stage migrations**: Add column → deploy code → remove old column
- **Data migrations**: Transform existing data
- **Rollback plans**: Always test downgrade path
