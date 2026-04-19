"""
Day 016 Solution: Alembic Setup & Migrations
Demonstrates database schema version control and migration patterns.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import json

app = FastAPI(
    title="Alembic Migration System",
    description="Database schema version control and migration management",
    version="1.0.0"
)

# Enums
class MigrationStatus(str, Enum):
    PENDING = "pending"
    APPLIED = "applied"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"

class OperationType(str, Enum):
    CREATE_TABLE = "create_table"
    ADD_COLUMN = "add_column"
    DROP_COLUMN = "drop_column"
    CREATE_INDEX = "create_index"
    DROP_INDEX = "drop_index"
    ADD_FOREIGN_KEY = "add_foreign_key"
    DROP_FOREIGN_KEY = "drop_foreign_key"

# Pydantic Models
class Migration(BaseModel):
    id: str
    description: str
    created_at: datetime
    status: MigrationStatus
    upgrade_sql: str
    downgrade_sql: str

class MigrationRequest(BaseModel):
    description: str = Field(..., min_length=1, max_length=200)
    auto_generate: bool = True
    upgrade_operations: Optional[List[Dict[str, Any]]] = None
    downgrade_operations: Optional[List[Dict[str, Any]]] = None

class DatabaseSchema(BaseModel):
    tables: Dict[str, Dict[str, Any]]
    indexes: Dict[str, Dict[str, Any]]
    foreign_keys: Dict[str, Dict[str, Any]]

class MigrationHistory(BaseModel):
    applied: List[Migration]
    pending: List[Migration]
    failed: List[Migration]
    current_version: Optional[str]

# Mock Alembic System
class MockAlembicSystem:
    """Mock Alembic migration system"""
    
    def __init__(self):
        self.migrations: Dict[str, Migration] = {}
        self.applied_migrations: List[str] = []
        self.database_schema = DatabaseSchema(tables={}, indexes={}, foreign_keys={})
        self.next_migration_id = 1
    
    def generate_migration_id(self) -> str:
        """Generate unique migration ID"""
        migration_id = f"{self.next_migration_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_migration_id += 1
        return migration_id
    
    def create_migration(self, request: MigrationRequest) -> Migration:
        """Create new migration"""
        migration_id = self.generate_migration_id()
        
        if request.auto_generate:
            # Auto-generate migration from model changes (mock)
            upgrade_sql = self._generate_auto_upgrade_sql(migration_id, request.description)
            downgrade_sql = self._generate_auto_downgrade_sql(migration_id, request.description)
        else:
            # Manual migration from provided operations
            upgrade_sql = self._generate_sql_from_operations(request.upgrade_operations or [])
            downgrade_sql = self._generate_sql_from_operations(request.downgrade_operations or [])
        
        migration = Migration(
            id=migration_id,
            description=request.description,
            created_at=datetime.now(),
            status=MigrationStatus.PENDING,
            upgrade_sql=upgrade_sql,
            downgrade_sql=downgrade_sql
        )
        
        self.migrations[migration_id] = migration
        return migration
    
    def _generate_auto_upgrade_sql(self, migration_id: str, description: str) -> str:
        """Generate auto upgrade SQL (mock)"""
        if "create users" in description.lower():
            return """
            CREATE TABLE users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        elif "create posts" in description.lower():
            return """
            CREATE TABLE posts (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                content TEXT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                is_published BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX idx_posts_user_id ON posts(user_id);
            """
        elif "add bio" in description.lower():
            return """
            ALTER TABLE users ADD COLUMN bio TEXT;
            """
        else:
            return "-- Auto-generated SQL for: " + description
    
    def _generate_auto_downgrade_sql(self, migration_id: str, description: str) -> str:
        """Generate auto downgrade SQL (mock)"""
        if "create users" in description.lower():
            return "DROP TABLE users;"
        elif "create posts" in description.lower():
            return "DROP TABLE posts;"
        elif "add bio" in description.lower():
            return "ALTER TABLE users DROP COLUMN bio;"
        else:
            return "-- Auto-generated downgrade SQL for: " + description
    
    def _generate_sql_from_operations(self, operations: List[Dict[str, Any]]) -> str:
        """Generate SQL from operation definitions"""
        sql_statements = []
        
        for op in operations:
            op_type = op.get("type")
            
            if op_type == OperationType.CREATE_TABLE:
                table_name = op["table_name"]
                columns = op["columns"]
                columns_sql = ", ".join([f"{col['name']} {col['type']} {'PRIMARY KEY' if col.get('primary_key') else ''}" for col in columns])
                sql_statements.append(f"CREATE TABLE {table_name} ({columns_sql});")
            
            elif op_type == OperationType.ADD_COLUMN:
                table_name = op["table_name"]
                column_name = op["column_name"]
                column_type = op["column_type"]
                sql_statements.append(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type};")
            
            elif op_type == OperationType.DROP_COLUMN:
                table_name = op["table_name"]
                column_name = op["column_name"]
                sql_statements.append(f"ALTER TABLE {table_name} DROP COLUMN {column_name};")
            
            elif op_type == OperationType.CREATE_INDEX:
                index_name = op["index_name"]
                table_name = op["table_name"]
                columns = op["columns"]
                sql_statements.append(f"CREATE INDEX {index_name} ON {table_name} ({', '.join(columns)});")
            
            elif op_type == OperationType.DROP_INDEX:
                index_name = op["index_name"]
                sql_statements.append(f"DROP INDEX {index_name};")
        
        return "\n".join(sql_statements)
    
    def apply_migration(self, migration_id: str) -> bool:
        """Apply migration"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        
        if migration.status != MigrationStatus.PENDING:
            return False
        
        try:
            # Execute upgrade SQL (mock)
            print(f"Executing SQL:\n{migration.upgrade_sql}")
            
            # Update migration status
            migration.status = MigrationStatus.APPLIED
            self.applied_migrations.append(migration_id)
            
            # Update database schema (mock)
            self._update_schema_from_sql(migration.upgrade_sql)
            
            return True
        
        except Exception as e:
            migration.status = MigrationStatus.FAILED
            print(f"Migration failed: {e}")
            return False
    
    def rollback_migration(self, migration_id: str) -> bool:
        """Rollback migration"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        
        if migration.status != MigrationStatus.APPLIED:
            return False
        
        try:
            # Execute downgrade SQL (mock)
            print(f"Rolling back SQL:\n{migration.downgrade_sql}")
            
            # Update migration status
            migration.status = MigrationStatus.ROLLED_BACK
            self.applied_migrations.remove(migration_id)
            
            # Update database schema (mock)
            self._update_schema_from_sql(migration.downgrade_sql)
            
            return True
        
        except Exception as e:
            print(f"Rollback failed: {e}")
            return False
    
    def _update_schema_from_sql(self, sql: str):
        """Update database schema from SQL (mock)"""
        # This is a simplified mock - real implementation would parse SQL
        if "CREATE TABLE users" in sql:
            self.database_schema.tables["users"] = {
                "id": "SERIAL PRIMARY KEY",
                "username": "VARCHAR(50) UNIQUE NOT NULL",
                "email": "VARCHAR(100) UNIQUE NOT NULL",
                "password_hash": "VARCHAR(255) NOT NULL",
                "is_active": "BOOLEAN DEFAULT TRUE",
                "created_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            }
        
        elif "CREATE TABLE posts" in sql:
            self.database_schema.tables["posts"] = {
                "id": "SERIAL PRIMARY KEY",
                "title": "VARCHAR(200) NOT NULL",
                "content": "TEXT",
                "user_id": "INTEGER REFERENCES users(id)",
                "is_published": "BOOLEAN DEFAULT FALSE",
                "created_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            }
        
        elif "ALTER TABLE users ADD COLUMN bio" in sql:
            if "users" in self.database_schema.tables:
                self.database_schema.tables["users"]["bio"] = "TEXT"
        
        elif "DROP TABLE users" in sql:
            if "users" in self.database_schema.tables:
                del self.database_schema.tables["users"]
        
        elif "DROP TABLE posts" in sql:
            if "posts" in self.database_schema.tables:
                del self.database_schema.tables["posts"]
    
    def get_migration_history(self) -> MigrationHistory:
        """Get migration history"""
        applied = [m for m in self.migrations.values() if m.status == MigrationStatus.APPLIED]
        pending = [m for m in self.migrations.values() if m.status == MigrationStatus.PENDING]
        failed = [m for m in self.migrations.values() if m.status == MigrationStatus.FAILED]
        
        current_version = self.applied_migrations[-1] if self.applied_migrations else None
        
        return MigrationHistory(
            applied=sorted(applied, key=lambda x: x.created_at),
            pending=sorted(pending, key=lambda x: x.created_at),
            failed=sorted(failed, key=lambda x: x.created_at),
            current_version=current_version
        )
    
    def get_current_version(self) -> Optional[str]:
        """Get current migration version"""
        return self.applied_migrations[-1] if self.applied_migrations else None

# Initialize mock Alembic system
alembic_system = MockAlembicSystem()

# Migration Endpoints
@app.post("/migrations", response_model=Migration)
async def create_migration(request: MigrationRequest):
    """Create new migration"""
    migration = alembic_system.create_migration(request)
    return migration

@app.get("/migrations", response_model=MigrationHistory)
async def get_migration_history():
    """Get migration history"""
    return alembic_system.get_migration_history()

@app.get("/migrations/{migration_id}", response_model=Migration)
async def get_migration(migration_id: str):
    """Get specific migration"""
    migration = alembic_system.migrations.get(migration_id)
    if not migration:
        raise HTTPException(status_code=404, detail="Migration not found")
    return migration

@app.post("/migrations/{migration_id}/apply")
async def apply_migration(migration_id: str):
    """Apply migration"""
    success = alembic_system.apply_migration(migration_id)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Failed to apply migration. Check if migration exists and is pending."
        )
    
    return {"message": f"Migration {migration_id} applied successfully"}

@app.post("/migrations/{migration_id}/rollback")
async def rollback_migration(migration_id: str):
    """Rollback migration"""
    success = alembic_system.rollback_migration(migration_id)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Failed to rollback migration. Check if migration exists and is applied."
        )
    
    return {"message": f"Migration {migration_id} rolled back successfully"}

@app.post("/migrations/upgrade/head")
async def upgrade_to_head():
    """Apply all pending migrations"""
    history = alembic_system.get_migration_history()
    applied_count = 0
    failed_migrations = []
    
    for migration in history.pending:
        if alembic_system.apply_migration(migration.id):
            applied_count += 1
        else:
            failed_migrations.append(migration.id)
    
    return {
        "message": f"Applied {applied_count} migrations",
        "failed_migrations": failed_migrations
    }

@app.post("/migrations/downgrade/base")
async def downgrade_to_base():
    """Rollback all migrations"""
    applied_migrations = alembic_system.applied_migrations.copy()
    rolled_back_count = 0
    failed_migrations = []
    
    # Rollback in reverse order
    for migration_id in reversed(applied_migrations):
        if alembic_system.rollback_migration(migration_id):
            rolled_back_count += 1
        else:
            failed_migrations.append(migration_id)
    
    return {
        "message": f"Rolled back {rolled_back_count} migrations",
        "failed_migrations": failed_migrations
    }

# Schema Endpoints
@app.get("/schema", response_model=DatabaseSchema)
async def get_database_schema():
    """Get current database schema"""
    return alembic_system.database_schema

@app.get("/schema/tables")
async def get_database_tables():
    """Get database tables"""
    return {
        "tables": list(alembic_system.database_schema.tables.keys()),
        "table_count": len(alembic_system.database_schema.tables)
    }

@app.get("/schema/tables/{table_name}")
async def get_table_schema(table_name: str):
    """Get specific table schema"""
    if table_name not in alembic_system.database_schema.tables:
        raise HTTPException(status_code=404, detail="Table not found")
    
    return {
        "table_name": table_name,
        "columns": alembic_system.database_schema.tables[table_name]
    }

# Utility Endpoints
@app.get("/migrations/current")
async def get_current_version():
    """Get current migration version"""
    current_version = alembic_system.get_current_version()
    
    return {
        "current_version": current_version,
        "applied_migrations": len(alembic_system.applied_migrations),
        "total_migrations": len(alembic_system.migrations)
    }

@app.get("/migrations/status")
async def get_migration_status():
    """Get migration status summary"""
    history = alembic_system.get_migration_history()
    
    return {
        "total_migrations": len(alembic_system.migrations),
        "applied_count": len(history.applied),
        "pending_count": len(history.pending),
        "failed_count": len(history.failed),
        "current_version": history.current_version,
        "status": "up_to_date" if len(history.pending) == 0 else "pending_migrations"
    }

# Demo Endpoints
@app.post("/demo/create-sample-migrations")
async def create_sample_migrations():
    """Create sample migrations for demonstration"""
    sample_migrations = [
        MigrationRequest(description="Create users table", auto_generate=True),
        MigrationRequest(description="Create posts table", auto_generate=True),
        MigrationRequest(description="Add bio column to users", auto_generate=True)
    ]
    
    created_migrations = []
    for request in sample_migrations:
        migration = alembic_system.create_migration(request)
        created_migrations.append(migration)
    
    return {
        "message": f"Created {len(created_migrations)} sample migrations",
        "migrations": created_migrations
    }

@app.post("/demo/apply-all")
async def apply_all_demo_migrations():
    """Apply all demo migrations"""
    history = alembic_system.get_migration_history()
    
    applied_migrations = []
    for migration in history.pending:
        if alembic_system.apply_migration(migration.id):
            applied_migrations.append(migration.id)
    
    return {
        "message": f"Applied {len(applied_migrations)} migrations",
        "applied_migrations": applied_migrations,
        "current_schema": alembic_system.database_schema
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Alembic Migration System",
        "features": [
            "Create migrations (auto-generate or manual)",
            "Apply and rollback migrations",
            "Migration history tracking",
            "Database schema management",
            "Migration status monitoring"
        ],
        "endpoints": {
            "migrations": "/migrations",
            "create": "/migrations (POST)",
            "apply": "/migrations/{id}/apply (POST)",
            "rollback": "/migrations/{id}/rollback (POST)",
            "upgrade_all": "/migrations/upgrade/head (POST)",
            "downgrade_all": "/migrations/downgrade/base (POST)",
            "schema": "/schema",
            "status": "/migrations/status",
            "demo": {
                "create_samples": "/demo/create-sample-migrations",
                "apply_all": "/demo/apply-all"
            }
        },
        "usage": "1. Create sample migrations, 2. Apply them to see schema changes"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
