"""
Example 1: Basic Migration Operations
Demonstrates fundamental Alembic migration patterns.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

app = FastAPI(title="Basic Alembic Migrations")

# Models
class Migration(BaseModel):
    id: str
    description: str
    created_at: datetime
    upgrade_sql: str
    downgrade_sql: str

class MigrationRequest(BaseModel):
    description: str
    upgrade_sql: str
    downgrade_sql: str

# Mock migration system
class MockAlembic:
    def __init__(self):
        self.migrations: Dict[str, Migration] = {}
        self.applied_migrations: List[str] = []
        self.next_id = 1
    
    def create_migration(self, request: MigrationRequest) -> Migration:
        """Create new migration"""
        migration_id = f"{self.next_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_id += 1
        
        migration = Migration(
            id=migration_id,
            description=request.description,
            created_at=datetime.now(),
            upgrade_sql=request.upgrade_sql,
            downgrade_sql=request.downgrade_sql
        )
        
        self.migrations[migration_id] = migration
        return migration
    
    def apply_migration(self, migration_id: str) -> bool:
        """Apply migration"""
        if migration_id not in self.migrations:
            return False
        
        if migration_id in self.applied_migrations:
            return False
        
        migration = self.migrations[migration_id]
        print(f"Applying migration {migration_id}: {migration.description}")
        print(f"SQL: {migration.upgrade_sql}")
        
        self.applied_migrations.append(migration_id)
        return True
    
    def rollback_migration(self, migration_id: str) -> bool:
        """Rollback migration"""
        if migration_id not in self.migrations:
            return False
        
        if migration_id not in self.applied_migrations:
            return False
        
        migration = self.migrations[migration_id]
        print(f"Rolling back migration {migration_id}: {migration.description}")
        print(f"SQL: {migration.downgrade_sql}")
        
        self.applied_migrations.remove(migration_id)
        return True

# Initialize system
alembic = MockAlembic()

# Endpoints
@app.post("/migrations", response_model=Migration)
async def create_migration(request: MigrationRequest):
    """Create new migration"""
    return alembic.create_migration(request)

@app.get("/migrations")
async def list_migrations():
    """List all migrations"""
    return {
        "migrations": list(alembic.migrations.values()),
        "applied": alembic.applied_migrations,
        "pending": [mid for mid in alembic.migrations.keys() if mid not in alembic.applied_migrations]
    }

@app.post("/migrations/{migration_id}/apply")
async def apply_migration(migration_id: str):
    """Apply migration"""
    success = alembic.apply_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to apply migration")
    
    return {"message": f"Migration {migration_id} applied successfully"}

@app.post("/migrations/{migration_id}/rollback")
async def rollback_migration(migration_id: str):
    """Rollback migration"""
    success = alembic.rollback_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to rollback migration")
    
    return {"message": f"Migration {migration_id} rolled back successfully"}

@app.post("/demo/create-users-table")
async def create_users_table():
    """Create users table migration"""
    request = MigrationRequest(
        description="Create users table",
        upgrade_sql="""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,
        downgrade_sql="DROP TABLE users;"
    )
    
    migration = alembic.create_migration(request)
    return migration

@app.post("/demo/create-posts-table")
async def create_posts_table():
    """Create posts table migration"""
    request = MigrationRequest(
        description="Create posts table",
        upgrade_sql="""
        CREATE TABLE posts (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            content TEXT,
            user_id INTEGER REFERENCES users(id),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX idx_posts_user_id ON posts(user_id);
        """,
        downgrade_sql="""
        DROP INDEX IF EXISTS idx_posts_user_id;
        DROP TABLE posts;
        """
    )
    
    migration = alembic.create_migration(request)
    return migration

@app.post("/demo/add-bio-column")
async def add_bio_column():
    """Add bio column to users table"""
    request = MigrationRequest(
        description="Add bio column to users table",
        upgrade_sql="ALTER TABLE users ADD COLUMN bio TEXT;",
        downgrade_sql="ALTER TABLE users DROP COLUMN bio;"
    )
    
    migration = alembic.create_migration(request)
    return migration

@app.post("/demo/apply-all")
async def apply_all_migrations():
    """Apply all pending migrations"""
    pending = [mid for mid in alembic.migrations.keys() if mid not in alembic.applied_migrations]
    applied = []
    
    for migration_id in pending:
        if alembic.apply_migration(migration_id):
            applied.append(migration_id)
    
    return {
        "message": f"Applied {len(applied)} migrations",
        "applied_migrations": applied
    }

@app.post("/demo/rollback-all")
async def rollback_all_migrations():
    """Rollback all applied migrations"""
    applied = alembic.applied_migrations.copy()
    rolled_back = []
    
    # Rollback in reverse order
    for migration_id in reversed(applied):
        if alembic.rollback_migration(migration_id):
            rolled_back.append(migration_id)
    
    return {
        "message": f"Rolled back {len(rolled_back)} migrations",
        "rolled_back_migrations": rolled_back
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Basic Alembic Migrations",
        "demo_flow": [
            "POST /demo/create-users-table",
            "POST /demo/create-posts-table", 
            "POST /demo/add-bio-column",
            "POST /demo/apply-all",
            "POST /demo/rollback-all"
        ],
        "endpoints": {
            "create": "/migrations (POST)",
            "list": "/migrations",
            "apply": "/migrations/{id}/apply",
            "rollback": "/migrations/{id}/rollback"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
