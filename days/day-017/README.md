# Day 017 - Managing Schema Changes with Alembic

🎯 **Objective**
Learn advanced Alembic techniques for managing complex schema changes and production deployments.

📚 **Concepts Covered**
- Branching migrations
- Merging migration heads
- Data migrations vs schema migrations
- Conditional migrations
- Production deployment strategies
- Troubleshooting migration conflicts

🧠 **Theory**

## Migration Conflicts

When multiple developers create migrations simultaneously:
```
Branch A: 001 → 002 → 004
                    ↘
Branch B: 001 → 003
```

Solution: Merge migrations
```bash
alembic merge -m "Merge branch A and B"
```

## Data Migrations

Transform existing data:
```python
def upgrade():
    # Add new column
    op.add_column('users', 
        sa.Column('full_name', sa.String(100))
    )
    
    # Populate from existing data
    connection = op.get_bind()
    connection.execute("""
        UPDATE users 
        SET full_name = CONCAT(first_name, ' ', last_name)
    """)
```

## Zero-Downtime Deployments

**Multi-stage migration:**

Stage 1 (Backward compatible):
```python
# Keep both old and new columns
op.add_column('users', sa.Column('email_new'))
# Code reads from old, writes to both
```

Stage 2 (After deployment):
```python
# Migrate data
# Switch reads to new
# Remove old column
```

## Common Issues & Solutions

**Issue:** Column doesn't exist during migration
```python
from sqlalchemy.exc import OperationalError

try:
    op.drop_column('table', 'column')
except OperationalError:
    pass  # Column already removed
```

**Issue:** Table already exists
```python
if not op.get_context().autogenerate_compare_type:
    # Check if table exists first
```

🔍 **Real-World Context**

Production scenarios:
- **Blue-Green Deployments**: Both versions run simultaneously
- **Rollback Strategy**: Always test downgrade path
- **Database Backups**: Before running migrations in production
- **Monitoring**: Track migration duration and impact
