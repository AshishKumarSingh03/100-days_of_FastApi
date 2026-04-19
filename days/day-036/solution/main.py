"""
Day 036 Solution: Database Migrations & Schema Management
Demonstrates database migration strategies and schema versioning.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Database Migrations & Schema Management",
    description="Database migration and schema management system",
    version="1.0.0"
)

# Enums
class MigrationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"

class MigrationType(str, Enum):
    CREATE_TABLE = "create_table"
    ADD_COLUMN = "add_column"
    DROP_COLUMN = "drop_column"
    MODIFY_COLUMN = "modify_column"
    ADD_INDEX = "add_index"
    DROP_INDEX = "drop_index"
    ADD_CONSTRAINT = "add_constraint"
    DROP_CONSTRAINT = "drop_constraint"

# Models
class Migration(BaseModel):
    id: str
    name: str
    version: str
    description: str
    migration_type: MigrationType
    status: MigrationStatus = MigrationStatus.PENDING
    sql_up: str
    sql_down: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    executed_at: Optional[datetime] = None
    execution_time: Optional[float] = None
    checksum: str

class SchemaVersion(BaseModel):
    version: str
    applied_migrations: List[str]
    current_schema: Dict[str, Any]
    last_updated: datetime = Field(default_factory=datetime.now)

class MigrationPlan(BaseModel):
    migrations: List[Migration]
    target_version: str
    estimated_time: float
    rollback_available: bool

# Migration Engine
class MigrationEngine:
    def __init__(self):
        self.migrations = {}
        self.applied_migrations = []
        self.schema_version = "0.0.0"
        self.current_schema = {}
        self.next_migration_id = 1
    
    def create_migration(self, name: str, version: str, description: str,
                        migration_type: MigrationType, sql_up: str,
                        sql_down: str = None) -> Migration:
        """Create a new migration"""
        migration_id = f"migration_{self.next_migration_id:06d}"
        self.next_migration_id += 1
        
        # Generate checksum
        checksum = self._generate_checksum(sql_up)
        
        migration = Migration(
            id=migration_id,
            name=name,
            version=version,
            description=description,
            migration_type=migration_type,
            sql_up=sql_up,
            sql_down=sql_down,
            checksum=checksum
        )
        
        self.migrations[migration_id] = migration
        return migration
    
    def _generate_checksum(self, sql: str) -> str:
        """Generate checksum for SQL"""
        import hashlib
        return hashlib.md5(sql.encode()).hexdigest()
    
    async def apply_migration(self, migration_id: str) -> bool:
        """Apply a migration"""
        migration = self.migrations.get(migration_id)
        if not migration:
            return False
        
        if migration.status == MigrationStatus.COMPLETED:
            return True
        
        migration.status = MigrationStatus.RUNNING
        start_time = datetime.now()
        
        try:
            # Simulate SQL execution
            await self._execute_sql(migration.sql_up)
            
            # Update schema
            await self._update_schema(migration)
            
            migration.status = MigrationStatus.COMPLETED
            migration.executed_at = datetime.now()
            migration.execution_time = (migration.executed_at - start_time).total_seconds()
            
            self.applied_migrations.append(migration_id)
            self._update_schema_version()
            
            return True
        
        except Exception as e:
            migration.status = MigrationStatus.FAILED
            return False
    
    async def rollback_migration(self, migration_id: str) -> bool:
        """Rollback a migration"""
        migration = self.migrations.get(migration_id)
        if not migration or not migration.sql_down:
            return False
        
        if migration.status != MigrationStatus.COMPLETED:
            return False
        
        try:
            # Simulate rollback SQL execution
            await self._execute_sql(migration.sql_down)
            
            # Update schema
            await self._rollback_schema(migration)
            
            migration.status = MigrationStatus.ROLLED_BACK
            
            if migration_id in self.applied_migrations:
                self.applied_migrations.remove(migration_id)
            
            self._update_schema_version()
            return True
        
        except Exception as e:
            return False
    
    async def _execute_sql(self, sql: str):
        """Simulate SQL execution"""
        # In real implementation, this would execute actual SQL
        await asyncio.sleep(0.1)  # Simulate execution time
    
    async def _update_schema(self, migration: Migration):
        """Update schema based on migration"""
        if migration.migration_type == MigrationType.CREATE_TABLE:
            table_name = self._extract_table_name(migration.sql_up)
            self.current_schema[table_name] = {
                "columns": {},
                "indexes": [],
                "constraints": [],
                "created_at": datetime.now()
            }
        
        elif migration.migration_type == MigrationType.ADD_COLUMN:
            table_name, column_info = self._extract_column_info(migration.sql_up)
            if table_name in self.current_schema:
                self.current_schema[table_name]["columns"][column_info["name"]] = column_info
        
        elif migration.migration_type == MigrationType.ADD_INDEX:
            table_name, index_name = self._extract_index_info(migration.sql_up)
            if table_name in self.current_schema:
                self.current_schema[table_name]["indexes"].append(index_name)
    
    async def _rollback_schema(self, migration: Migration):
        """Rollback schema changes"""
        if migration.migration_type == MigrationType.CREATE_TABLE:
            table_name = self._extract_table_name(migration.sql_up)
            if table_name in self.current_schema:
                del self.current_schema[table_name]
        
        elif migration.migration_type == MigrationType.ADD_COLUMN:
            table_name, column_info = self._extract_column_info(migration.sql_up)
            if table_name in self.current_schema:
                if column_info["name"] in self.current_schema[table_name]["columns"]:
                    del self.current_schema[table_name]["columns"][column_info["name"]]
    
    def _extract_table_name(self, sql: str) -> str:
        """Extract table name from SQL"""
        # Simple extraction for demo
        if "CREATE TABLE" in sql:
            parts = sql.split("CREATE TABLE")[1].split("(")[0].strip()
            return parts.replace("`", "").replace('"', "").replace("'", "")
        return "unknown_table"
    
    def _extract_column_info(self, sql: str) -> tuple:
        """Extract column information from SQL"""
        # Simple extraction for demo
        if "ADD COLUMN" in sql:
            parts = sql.split("ADD COLUMN")[1].strip()
            column_def = parts.split()[0]
            return "users", {"name": column_def, "type": "VARCHAR"}
        return "users", {"name": "unknown", "type": "VARCHAR"}
    
    def _extract_index_info(self, sql: str) -> tuple:
        """Extract index information from SQL"""
        # Simple extraction for demo
        if "CREATE INDEX" in sql:
            parts = sql.split("CREATE INDEX")[1].split("ON")[0].strip()
            index_name = parts.replace("`", "").replace('"', "").replace("'", "")
            return "users", index_name
        return "users", "unknown_index"
    
    def _update_schema_version(self):
        """Update schema version based on applied migrations"""
        if self.applied_migrations:
            latest_migration = self.migrations[self.applied_migrations[-1]]
            self.schema_version = latest_migration.version
        else:
            self.schema_version = "0.0.0"
    
    def get_migration(self, migration_id: str) -> Optional[Migration]:
        """Get migration by ID"""
        return self.migrations.get(migration_id)
    
    def list_migrations(self) -> List[Migration]:
        """List all migrations"""
        return list(self.migrations.values())
    
    def get_pending_migrations(self) -> List[Migration]:
        """Get pending migrations"""
        return [m for m in self.migrations.values() if m.status == MigrationStatus.PENDING]
    
    def get_applied_migrations(self) -> List[Migration]:
        """Get applied migrations"""
        return [self.migrations[mid] for mid in self.applied_migrations]
    
    def get_schema_version(self) -> SchemaVersion:
        """Get current schema version"""
        return SchemaVersion(
            version=self.schema_version,
            applied_migrations=self.applied_migrations.copy(),
            current_schema=self.current_schema.copy()
        )
    
    async def migrate_to_version(self, target_version: str) -> MigrationPlan:
        """Create migration plan for target version"""
        pending = self.get_pending_migrations()
        
        # Filter migrations that need to be applied
        migrations_to_apply = []
        for migration in pending:
            if self._compare_versions(migration.version, target_version) <= 0:
                migrations_to_apply.append(migration)
        
        # Sort by version
        migrations_to_apply.sort(key=lambda m: m.version)
        
        estimated_time = len(migrations_to_apply) * 0.5  # 0.5 seconds per migration
        rollback_available = all(m.sql_down for m in migrations_to_apply)
        
        return MigrationPlan(
            migrations=migrations_to_apply,
            target_version=target_version,
            estimated_time=estimated_time,
            rollback_available=rollback_available
        )
    
    def _compare_versions(self, v1: str, v2: str) -> int:
        """Compare version strings"""
        parts1 = [int(p) for p in v1.split('.')]
        parts2 = [int(p) for p in v2.split('.')]
        
        # Pad shorter version
        max_len = max(len(parts1), len(parts2))
        parts1.extend([0] * (max_len - len(parts1)))
        parts2.extend([0] * (max_len - len(parts2)))
        
        for p1, p2 in zip(parts1, parts2):
            if p1 < p2:
                return -1
            elif p1 > p2:
                return 1
        
        return 0

# Initialize migration engine
migration_engine = MigrationEngine()

# API Endpoints
@app.post("/migrations", response_model=Migration)
async def create_migration(
    name: str,
    version: str,
    description: str,
    migration_type: MigrationType,
    sql_up: str,
    sql_down: Optional[str] = None
):
    """Create a new migration"""
    migration = migration_engine.create_migration(
        name, version, description, migration_type, sql_up, sql_down
    )
    return migration

@app.get("/migrations", response_model=List[Migration])
async def list_migrations():
    """List all migrations"""
    return migration_engine.list_migrations()

@app.get("/migrations/pending", response_model=List[Migration])
async def get_pending_migrations():
    """Get pending migrations"""
    return migration_engine.get_pending_migrations()

@app.get("/migrations/applied", response_model=List[Migration])
async def get_applied_migrations():
    """Get applied migrations"""
    return migration_engine.get_applied_migrations()

@app.post("/migrations/{migration_id}/apply")
async def apply_migration(migration_id: str):
    """Apply a migration"""
    success = await migration_engine.apply_migration(migration_id)
    
    if not success:
        migration = migration_engine.get_migration(migration_id)
        if not migration:
            raise HTTPException(status_code=404, detail="Migration not found")
        else:
            raise HTTPException(status_code=400, detail="Migration failed to apply")
    
    return {"message": f"Migration {migration_id} applied successfully"}

@app.post("/migrations/{migration_id}/rollback")
async def rollback_migration(migration_id: str):
    """Rollback a migration"""
    success = await migration_engine.rollback_migration(migration_id)
    
    if not success:
        migration = migration_engine.get_migration(migration_id)
        if not migration:
            raise HTTPException(status_code=404, detail="Migration not found")
        else:
            raise HTTPException(status_code=400, detail="Migration cannot be rolled back")
    
    return {"message": f"Migration {migration_id} rolled back successfully"}

@app.get("/schema/version", response_model=SchemaVersion)
async def get_schema_version():
    """Get current schema version"""
    return migration_engine.get_schema_version()

@app.post("/migrations/plan")
async def create_migration_plan(target_version: str):
    """Create migration plan for target version"""
    plan = await migration_engine.migrate_to_version(target_version)
    return plan

@app.post("/migrations/execute")
async def execute_migration_plan(target_version: str):
    """Execute migration plan"""
    plan = await migration_engine.migrate_to_version(target_version)
    
    results = []
    
    for migration in plan.migrations:
        success = await migration_engine.apply_migration(migration.id)
        results.append({
            "migration_id": migration.id,
            "version": migration.version,
            "success": success
        })
        
        if not success:
            break  # Stop on first failure
    
    return {
        "message": f"Migration execution completed",
        "target_version": target_version,
        "results": results,
        "final_version": migration_engine.schema_version
    }

# Demo endpoints
@app.post("/demo/create-sample-migrations")
async def create_sample_migrations():
    """Create sample migrations for demonstration"""
    
    migrations = []
    
    # Create users table
    migration1 = migration_engine.create_migration(
        name="create_users_table",
        version="1.0.0",
        description="Create users table with basic fields",
        migration_type=MigrationType.CREATE_TABLE,
        sql_up="CREATE TABLE users (id INTEGER PRIMARY KEY, username VARCHAR(50) UNIQUE, email VARCHAR(100), created_at TIMESTAMP)",
        sql_down="DROP TABLE users"
    )
    migrations.append(migration1)
    
    # Add profile column
    migration2 = migration_engine.create_migration(
        name="add_profile_column",
        version="1.1.0",
        description="Add profile column to users table",
        migration_type=MigrationType.ADD_COLUMN,
        sql_up="ALTER TABLE users ADD COLUMN profile TEXT",
        sql_down="ALTER TABLE users DROP COLUMN profile"
    )
    migrations.append(migration2)
    
    # Add email index
    migration3 = migration_engine.create_migration(
        name="add_email_index",
        version="1.2.0",
        description="Add index on email column for performance",
        migration_type=MigrationType.ADD_INDEX,
        sql_up="CREATE INDEX idx_users_email ON users(email)",
        sql_down="DROP INDEX idx_users_email"
    )
    migrations.append(migration3)
    
    # Add posts table
    migration4 = migration_engine.create_migration(
        name="create_posts_table",
        version="2.0.0",
        description="Create posts table with foreign key to users",
        migration_type=MigrationType.CREATE_TABLE,
        sql_up="CREATE TABLE posts (id INTEGER PRIMARY KEY, title VARCHAR(200), content TEXT, user_id INTEGER, created_at TIMESTAMP, FOREIGN KEY (user_id) REFERENCES users(id))",
        sql_down="DROP TABLE posts"
    )
    migrations.append(migration4)
    
    return {
        "message": f"Created {len(migrations)} sample migrations",
        "migrations": [m.dict() for m in migrations],
        "next_steps": [
            "Apply migrations with POST /migrations/{migration_id}/apply",
            "Check schema version with GET /schema/version",
            "Create migration plan with POST /migrations/plan"
        ]
    }

@app.post("/demo/run-full-migration")
async def run_full_migration():
    """Run complete migration demonstration"""
    
    # Create sample migrations first
    await create_sample_migrations()
    
    # Apply all pending migrations
    pending = migration_engine.get_pending_migrations()
    results = []
    
    for migration in pending:
        success = await migration_engine.apply_migration(migration.id)
        results.append({
            "migration_id": migration.id,
            "name": migration.name,
            "version": migration.version,
            "success": success,
            "execution_time": migration.execution_time
        })
    
    schema_version = migration_engine.get_schema_version()
    
    return {
        "message": "Full migration completed",
        "results": results,
        "schema_version": schema_version.dict(),
        "summary": {
            "total_migrations": len(results),
            "successful": len([r for r in results if r["success"]]),
            "failed": len([r for r in results if not r["success"]]),
            "final_version": schema_version.version
        }
    }

@app.post("/demo/rollback-demo")
async def rollback_demo():
    """Demonstrate migration rollback"""
    
    # Apply a migration first
    await create_sample_migrations()
    pending = migration_engine.get_pending_migrations()
    
    if pending:
        migration = pending[0]
        await migration_engine.apply_migration(migration.id)
        
        # Now rollback
        success = await migration_engine.rollback_migration(migration.id)
        
        return {
            "message": "Rollback demonstration completed",
            "migration": migration.dict(),
            "rollback_success": success,
            "schema_version": migration_engine.get_schema_version().dict()
        }
    
    return {"message": "No migrations available for rollback demo"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Database Migrations & Schema Management",
        "migration_statuses": [s.value for s in MigrationStatus],
        "migration_types": [t.value for t in MigrationType],
        "endpoints": {
            "migrations": {
                "create": "POST /migrations",
                "list": "GET /migrations",
                "pending": "GET /migrations/pending",
                "applied": "GET /migrations/applied",
                "apply": "POST /migrations/{migration_id}/apply",
                "rollback": "POST /migrations/{migration_id}/rollback"
            },
            "schema": {
                "version": "GET /schema/version",
                "plan": "POST /migrations/plan",
                "execute": "POST /migrations/execute"
            }
        },
        "demo": {
            "create_migrations": "/demo/create-sample-migrations",
            "run_migration": "/demo/run-full-migration",
            "rollback": "/demo/rollback-demo"
        },
        "features": [
            "Migration creation and management",
            "Version-controlled schema changes",
            "Migration rollback support",
            "Schema version tracking",
            "Migration planning",
            "Execution monitoring"
        ],
        "migration_concepts": {
            "up_migration": "SQL to apply the change",
            "down_migration": "SQL to rollback the change",
            "checksum": "Integrity check for migration SQL",
            "version": "Semantic versioning for schema"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
