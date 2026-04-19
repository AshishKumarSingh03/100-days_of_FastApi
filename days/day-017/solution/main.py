"""
Day 017 Solution: Managing Schema Changes with Alembic
Demonstrates advanced Alembic techniques for complex schema changes.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
import json

app = FastAPI(
    title="Advanced Alembic Schema Management",
    description="Complex schema changes, branching, and production deployment strategies",
    version="1.0.0"
)

# Enums
class MigrationType(str, Enum):
    SCHEMA = "schema"
    DATA = "data"
    MIXED = "mixed"

class MigrationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    MERGED = "merged"

class DeploymentStrategy(str, Enum):
    IMMEDIATE = "immediate"
    ZERO_DOWNTIME = "zero_downtime"
    BLUE_GREEN = "blue_green"
    CANARY = "canary"

# Pydantic Models
class Migration(BaseModel):
    id: str
    description: str
    migration_type: MigrationType
    branch: Optional[str] = None
    parents: List[str] = []
    children: List[str] = []
    created_at: datetime
    status: MigrationStatus
    upgrade_sql: str
    downgrade_sql: str
    metadata: Dict[str, Any] = {}

class MigrationBranch(BaseModel):
    name: str
    head_migration: str
    migrations: List[str]
    created_at: datetime

class MigrationMerge(BaseModel):
    id: str
    description: str
    parent_migrations: List[str]
    child_migrations: List[str]
    created_at: datetime
    status: MigrationStatus

class DataMigration(BaseModel):
    table_name: str
    operation: str  # "transform", "populate", "cleanup"
    sql: str
    batch_size: Optional[int] = 1000
    depends_on_schema: bool = True

class ZeroDowntimePlan(BaseModel):
    migration_id: str
    stages: List[Dict[str, Any]]
    estimated_duration_minutes: int
    rollback_strategy: str

# Advanced Alembic Management System
class AdvancedAlembicManager:
    def __init__(self):
        self.migrations: Dict[str, Migration] = {}
        self.branches: Dict[str, MigrationBranch] = {}
        self.merges: Dict[str, MigrationMerge] = {}
        self.next_migration_id = 1
        self.current_heads: List[str] = []
    
    def create_migration(
        self, 
        description: str, 
        migration_type: MigrationType,
        branch: Optional[str] = None,
        parents: Optional[List[str]] = None,
        data_migrations: Optional[List[DataMigration]] = None
    ) -> Migration:
        """Create migration with branching support"""
        migration_id = f"{self.next_migration_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_migration_id += 1
        
        # Generate SQL based on type
        if migration_type == MigrationType.SCHEMA:
            upgrade_sql, downgrade_sql = self._generate_schema_sql(description)
        elif migration_type == MigrationType.DATA:
            upgrade_sql, downgrade_sql = self._generate_data_sql(description, data_migrations or [])
        else:  # MIXED
            schema_up, schema_down = self._generate_schema_sql(description)
            data_up, data_down = self._generate_data_sql(description, data_migrations or [])
            upgrade_sql = schema_up + "\n" + data_up
            downgrade_sql = schema_down + "\n" + data_down
        
        migration = Migration(
            id=migration_id,
            description=description,
            migration_type=migration_type,
            branch=branch,
            parents=parents or [],
            children=[],
            created_at=datetime.now(),
            status=MigrationStatus.PENDING,
            upgrade_sql=upgrade_sql,
            downgrade_sql=downgrade_sql,
            metadata={"data_migrations": [dm.model_dump() for dm in (data_migrations or [])]}
        )
        
        self.migrations[migration_id] = migration
        
        # Update parent-child relationships
        for parent_id in migration.parents:
            if parent_id in self.migrations:
                self.migrations[parent_id].children.append(migration_id)
        
        # Update branch
        if branch:
            if branch not in self.branches:
                self.branches[branch] = MigrationBranch(
                    name=branch,
                    head_migration=migration_id,
                    migrations=[migration_id],
                    created_at=datetime.now()
                )
            else:
                self.branches[branch].head_migration = migration_id
                self.branches[branch].migrations.append(migration_id)
        
        # Update current heads
        self._update_current_heads()
        
        return migration
    
    def _generate_schema_sql(self, description: str) -> tuple[str, str]:
        """Generate schema migration SQL"""
        if "create users" in description.lower():
            upgrade_sql = """
            CREATE TABLE users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
            downgrade_sql = "DROP TABLE users;"
        
        elif "add email_new" in description.lower():
            upgrade_sql = "ALTER TABLE users ADD COLUMN email_new VARCHAR(100);"
            downgrade_sql = "ALTER TABLE users DROP COLUMN email_new;"
        
        elif "migrate email" in description.lower():
            upgrade_sql = "UPDATE users SET email_new = email;"
            downgrade_sql = "UPDATE users SET email = email_new;"
        
        elif "drop old email" in description.lower():
            upgrade_sql = "ALTER TABLE users DROP COLUMN email;"
            downgrade_sql = "ALTER TABLE users ADD COLUMN email VARCHAR(100);"
        
        elif "rename email" in description.lower():
            upgrade_sql = "ALTER TABLE users RENAME COLUMN email_new TO email;"
            downgrade_sql = "ALTER TABLE users RENAME COLUMN email TO email_new;"
        
        else:
            upgrade_sql = f"-- Schema migration: {description}"
            downgrade_sql = f"-- Rollback: {description}"
        
        return upgrade_sql, downgrade_sql
    
    def _generate_data_sql(self, description: str, data_migrations: List[DataMigration]) -> tuple[str, str]:
        """Generate data migration SQL"""
        if not data_migrations:
            upgrade_sql = f"-- Data migration: {description}"
            downgrade_sql = f"-- Rollback data: {description}"
        else:
            upgrade_sql = "-- Data migrations:\n"
            downgrade_sql = "-- Rollback data migrations:\n"
            
            for dm in data_migrations:
                upgrade_sql += f"-- {dm.operation} on {dm.table_name}\n"
                upgrade_sql += dm.sql + "\n"
                
                if dm.operation == "populate":
                    downgrade_sql += f"-- Cleanup {dm.table_name}\n"
                    downgrade_sql += f"DELETE FROM {dm.table_name} WHERE migrated = TRUE;\n"
                else:
                    downgrade_sql += f"-- Reverse {dm.operation} on {dm.table_name}\n"
        
        return upgrade_sql, downgrade_sql
    
    def create_merge_migration(self, parent_migrations: List[str], description: str) -> MigrationMerge:
        """Create merge migration to resolve conflicts"""
        merge_id = f"merge_{len(self.merges) + 1:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Verify all parent migrations exist
        for parent_id in parent_migrations:
            if parent_id not in self.migrations:
                raise ValueError(f"Parent migration {parent_id} not found")
        
        merge = MigrationMerge(
            id=merge_id,
            description=description,
            parent_migrations=parent_migrations,
            child_migrations=[],
            created_at=datetime.now(),
            status=MigrationStatus.PENDING
        )
        
        self.merges[merge_id] = merge
        
        # Update parent migrations to point to merge
        for parent_id in parent_migrations:
            self.migrations[parent_id].children.append(merge_id)
        
        return merge
    
    def apply_migration(self, migration_id: str, strategy: DeploymentStrategy = DeploymentStrategy.IMMEDIATE) -> bool:
        """Apply migration with deployment strategy"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        
        if migration.status != MigrationStatus.PENDING:
            return False
        
        migration.status = MigrationStatus.RUNNING
        
        try:
            if strategy == DeploymentStrategy.ZERO_DOWNTIME:
                self._apply_zero_downtime_migration(migration)
            elif strategy == DeploymentStrategy.BLUE_GREEN:
                self._apply_blue_green_migration(migration)
            elif strategy == DeploymentStrategy.CANARY:
                self._apply_canary_migration(migration)
            else:
                self._apply_immediate_migration(migration)
            
            migration.status = MigrationStatus.COMPLETED
            return True
        
        except Exception as e:
            migration.status = MigrationStatus.FAILED
            print(f"Migration failed: {e}")
            return False
    
    def _apply_immediate_migration(self, migration: Migration):
        """Apply migration immediately"""
        print(f"Applying migration {migration.id}: {migration.description}")
        print(f"SQL:\n{migration.upgrade_sql}")
    
    def _apply_zero_downtime_migration(self, migration: Migration):
        """Apply zero-downtime migration"""
        if migration.migration_type == MigrationType.MIXED:
            # For mixed migrations, apply schema first, then data
            schema_lines = [line for line in migration.upgrade_sql.split('\n') if not line.strip().startswith('--')]
            data_lines = [line for line in migration.upgrade_sql.split('\n') if line.strip().startswith('-- Data')]
            
            print("Stage 1: Apply schema changes")
            for line in schema_lines:
                if line.strip():
                    print(f"  {line}")
            
            print("Stage 2: Apply data changes")
            for line in data_lines:
                if line.strip():
                    print(f"  {line}")
        else:
            self._apply_immediate_migration(migration)
    
    def _apply_blue_green_migration(self, migration: Migration):
        """Apply blue-green deployment"""
        print("Blue-Green Deployment:")
        print("  1. Deploy to green environment")
        print(f"  2. Apply migration {migration.id}")
        print("  3. Run smoke tests")
        print("  4. Switch traffic to green")
        print("  5. Keep blue for rollback")
    
    def _apply_canary_migration(self, migration: Migration):
        """Apply canary deployment"""
        print("Canary Deployment:")
        print(f"  1. Deploy migration {migration.id} to 5% of instances")
        print("  2. Monitor for issues")
        print("  3. Expand to 50% if stable")
        print("  4. Deploy to 100% if stable")
    
    def rollback_migration(self, migration_id: str) -> bool:
        """Rollback migration"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        
        if migration.status != MigrationStatus.COMPLETED:
            return False
        
        print(f"Rolling back migration {migration.id}")
        print(f"SQL:\n{migration.downgrade_sql}")
        
        migration.status = MigrationStatus.PENDING
        return True
    
    def get_migration_graph(self) -> Dict[str, Any]:
        """Get migration dependency graph"""
        graph = {}
        
        for migration_id, migration in self.migrations.items():
            graph[migration_id] = {
                "description": migration.description,
                "parents": migration.parents,
                "children": migration.children,
                "status": migration.status.value,
                "branch": migration.branch
            }
        
        return {
            "graph": graph,
            "current_heads": self.current_heads,
            "branches": {name: branch.model_dump() for name, branch in self.branches.items()}
        }
    
    def create_zero_downtime_plan(self, migration_id: str) -> ZeroDowntimePlan:
        """Create zero-downtime deployment plan"""
        migration = self.migrations.get(migration_id)
        if not migration:
            raise ValueError(f"Migration {migration_id} not found")
        
        if "add email_new" in migration.description.lower():
            stages = [
                {
                    "name": "Add new column",
                    "sql": "ALTER TABLE users ADD COLUMN email_new VARCHAR(100);",
                    "backward_compatible": True,
                    "estimated_minutes": 2
                },
                {
                    "name": "Deploy code update",
                    "description": "Deploy application that writes to both columns",
                    "backward_compatible": True,
                    "estimated_minutes": 5
                },
                {
                    "name": "Migrate data",
                    "sql": "UPDATE users SET email_new = email;",
                    "backward_compatible": True,
                    "estimated_minutes": 10
                },
                {
                    "name": "Switch reads to new column",
                    "description": "Deploy application that reads from email_new",
                    "backward_compatible": False,
                    "estimated_minutes": 5
                },
                {
                    "name": "Drop old column",
                    "sql": "ALTER TABLE users DROP COLUMN email;",
                    "backward_compatible": True,
                    "estimated_minutes": 2
                },
                {
                    "name": "Rename column",
                    "sql": "ALTER TABLE users RENAME COLUMN email_new TO email;",
                    "backward_compatible": True,
                    "estimated_minutes": 1
                }
            ]
        else:
            stages = [
                {
                    "name": "Apply migration",
                    "sql": migration.upgrade_sql,
                    "backward_compatible": False,
                    "estimated_minutes": 5
                }
            ]
        
        total_duration = sum(stage.get("estimated_minutes", 0) for stage in stages)
        
        return ZeroDowntimePlan(
            migration_id=migration_id,
            stages=stages,
            estimated_duration_minutes=total_duration,
            rollback_strategy="Use migration.downgrade_sql"
        )
    
    def _update_current_heads(self):
        """Update current migration heads"""
        self.current_heads = [
            migration_id for migration_id, migration in self.migrations.items()
            if migration.status == MigrationStatus.COMPLETED and not migration.children
        ]
    
    def detect_conflicts(self) -> List[Dict[str, Any]]:
        """Detect migration conflicts"""
        conflicts = []
        
        # Check for multiple heads (branch conflicts)
        if len(self.current_heads) > 1:
            conflicts.append({
                "type": "multiple_heads",
                "description": f"Multiple migration heads detected: {self.current_heads}",
                "resolution": "Create merge migration"
            })
        
        # Check for circular dependencies
        for migration_id, migration in self.migrations.items():
            visited = set()
            if self._has_circular_dependency(migration_id, visited):
                conflicts.append({
                    "type": "circular_dependency",
                    "description": f"Circular dependency detected for migration {migration_id}",
                    "resolution": "Remove circular dependency"
                })
        
        return conflicts
    
    def _has_circular_dependency(self, migration_id: str, visited: set) -> bool:
        """Check for circular dependencies"""
        if migration_id in visited:
            return True
        
        visited.add(migration_id)
        migration = self.migrations.get(migration_id)
        
        if migration:
            for child_id in migration.children:
                if self._has_circular_dependency(child_id, visited.copy()):
                    return True
        
        return False

# Initialize manager
alembic_manager = AdvancedAlembicManager()

# Endpoints
@app.post("/migrations", response_model=Migration)
async def create_migration(
    description: str,
    migration_type: MigrationType,
    branch: Optional[str] = None,
    parents: Optional[List[str]] = None
):
    """Create new migration with branching support"""
    return alembic_manager.create_migration(description, migration_type, branch, parents)

@app.post("/migrations/data", response_model=Migration)
async def create_data_migration(
    description: str,
    table_name: str,
    operation: str,
    sql: str,
    batch_size: Optional[int] = 1000
):
    """Create data migration"""
    data_migration = DataMigration(
        table_name=table_name,
        operation=operation,
        sql=sql,
        batch_size=batch_size
    )
    
    return alembic_manager.create_migration(
        description=description,
        migration_type=MigrationType.DATA,
        data_migrations=[data_migration]
    )

@app.post("/migrations/merge", response_model=MigrationMerge)
async def create_merge_migration(
    parent_migrations: List[str],
    description: str = "Merge migrations"
):
    """Create merge migration to resolve conflicts"""
    return alembic_manager.create_merge_migration(parent_migrations, description)

@app.post("/migrations/{migration_id}/apply")
async def apply_migration(
    migration_id: str,
    strategy: DeploymentStrategy = DeploymentStrategy.IMMEDIATE
):
    """Apply migration with deployment strategy"""
    success = alembic_manager.apply_migration(migration_id, strategy)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to apply migration")
    
    return {"message": f"Migration {migration_id} applied successfully with {strategy} strategy"}

@app.post("/migrations/{migration_id}/rollback")
async def rollback_migration(migration_id: str):
    """Rollback migration"""
    success = alembic_manager.rollback_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to rollback migration")
    
    return {"message": f"Migration {migration_id} rolled back successfully"}

@app.get("/migrations/graph")
async def get_migration_graph():
    """Get migration dependency graph"""
    return alembic_manager.get_migration_graph()

@app.get("/migrations/conflicts")
async def detect_migration_conflicts():
    """Detect migration conflicts"""
    conflicts = alembic_manager.detect_conflicts()
    
    return {
        "conflicts": conflicts,
        "conflict_count": len(conflicts),
        "has_conflicts": len(conflicts) > 0
    }

@app.get("/migrations/{migration_id}/zero-downtime-plan", response_model=ZeroDowntimePlan)
async def get_zero_downtime_plan(migration_id: str):
    """Get zero-downtime deployment plan"""
    return alembic_manager.create_zero_downtime_plan(migration_id)

# Demo endpoints
@app.post("/demo/create-branch-conflict")
async def create_branch_conflict_demo():
    """Create branch conflict scenario for demonstration"""
    # Main branch
    main_migration = alembic_manager.create_migration(
        "Create users table",
        MigrationType.SCHEMA,
        branch="main"
    )
    
    # Feature branch A
    feature_a_migration = alembic_manager.create_migration(
        "Add bio column to users",
        MigrationType.SCHEMA,
        branch="feature-a",
        parents=[main_migration.id]
    )
    
    # Feature branch B (conflicting)
    feature_b_migration = alembic_manager.create_migration(
        "Add profile column to users",
        MigrationType.SCHEMA,
        branch="feature-b",
        parents=[main_migration.id]
    )
    
    return {
        "message": "Branch conflict scenario created",
        "main_migration": main_migration.id,
        "feature_a": feature_a_migration.id,
        "feature_b": feature_b_migration.id,
        "conflict": "Two branches diverged from same parent"
    }

@app.post("/demo/create-zero-downtime-scenario")
async def create_zero_downtime_demo():
    """Create zero-downtime migration scenario"""
    migration = alembic_manager.create_migration(
        "Add email_new column for zero-downtime migration",
        MigrationType.SCHEMA
    )
    
    plan = alembic_manager.create_zero_downtime_plan(migration.id)
    
    return {
        "migration": migration.id,
        "zero_downtime_plan": plan,
        "stages_count": len(plan.stages),
        "estimated_duration": plan.estimated_duration_minutes
    }

@app.post("/demo/resolve-conflicts")
async def resolve_conflicts_demo():
    """Demonstrate conflict resolution"""
    conflicts = alembic_manager.detect_conflicts()
    
    if not conflicts:
        return {"message": "No conflicts to resolve"}
    
    # Find multiple heads conflict
    heads_conflict = next((c for c in conflicts if c["type"] == "multiple_heads"), None)
    
    if heads_conflict:
        merge = alembic_manager.create_merge_migration(
            heads_conflict["resolution"].split(": ")[1].strip("[]").split(", "),
            "Resolve branch conflicts"
        )
        
        return {
            "message": "Conflict resolved with merge migration",
            "merge_migration": merge.id,
            "resolved_conflict": heads_conflict
        }
    
    return {"message": "No resolvable conflicts found"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced Alembic Schema Management",
        "features": [
            "Branching migrations",
            "Merge migrations",
            "Data migrations",
            "Zero-downtime deployments",
            "Conflict detection and resolution",
            "Multiple deployment strategies"
        ],
        "endpoints": {
            "create_migration": "/migrations",
            "create_data_migration": "/migrations/data",
            "create_merge": "/migrations/merge",
            "apply_migration": "/migrations/{id}/apply",
            "rollback_migration": "/migrations/{id}/rollback",
            "migration_graph": "/migrations/graph",
            "detect_conflicts": "/migrations/conflicts",
            "zero_downtime_plan": "/migrations/{id}/zero-downtime-plan"
        },
        "demo_scenarios": {
            "branch_conflict": "/demo/create-branch-conflict",
            "zero_downtime": "/demo/create-zero-downtime-scenario",
            "resolve_conflicts": "/demo/resolve-conflicts"
        },
        "deployment_strategies": [strategy.value for strategy in DeploymentStrategy]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
