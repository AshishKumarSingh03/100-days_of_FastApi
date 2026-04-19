"""
Example 3: Migration Workflows and Best Practices
Demonstrates production-ready migration patterns and workflows.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum

app = FastAPI(title="Migration Workflows")

# Enums
class MigrationType(str, Enum):
    SCHEMA = "schema"
    DATA = "data"
    INDEX = "index"
    CONSTRAINT = "constraint"

class DeploymentStage(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

class MigrationStrategy(str, Enum):
    IMMEDIATE = "immediate"
    BLUE_GREEN = "blue_green"
    CANARY = "canary"
    ROLLING = "rolling"

# Models
class MigrationPlan(BaseModel):
    id: str
    name: str
    description: str
    migration_type: MigrationType
    strategy: MigrationStrategy
    estimated_downtime_seconds: int
    rollback_plan: str
    dependencies: List[str] = []
    test_queries: List[str] = []

class MigrationExecution(BaseModel):
    migration_id: str
    stage: DeploymentStage
    started_at: datetime
    completed_at: Optional[datetime] = None
    status: str
    logs: List[str] = []
    rollback_available: bool = True

class DatabaseBackup(BaseModel):
    id: str
    created_at: datetime
    stage: DeploymentStage
    size_mb: float
    location: str
    is_restorable: bool = True

# Mock migration management system
class MigrationWorkflowManager:
    def __init__(self):
        self.migration_plans: Dict[str, MigrationPlan] = {}
        self.executions: List[MigrationExecution] = []
        self.backups: Dict[str, DatabaseBackup] = {}
        self.next_plan_id = 1
        self.next_backup_id = 1
    
    def create_migration_plan(self, plan_data: Dict[str, Any]) -> MigrationPlan:
        """Create comprehensive migration plan"""
        plan_id = f"plan_{self.next_plan_id:03d}"
        self.next_plan_id += 1
        
        plan = MigrationPlan(
            id=plan_id,
            name=plan_data["name"],
            description=plan_data["description"],
            migration_type=MigrationType(plan_data["migration_type"]),
            strategy=MigrationStrategy(plan_data["strategy"]),
            estimated_downtime_seconds=plan_data["estimated_downtime_seconds"],
            rollback_plan=plan_data["rollback_plan"],
            dependencies=plan_data.get("dependencies", []),
            test_queries=plan_data.get("test_queries", [])
        )
        
        self.migration_plans[plan_id] = plan
        return plan
    
    def create_backup(self, stage: DeploymentStage) -> DatabaseBackup:
        """Create database backup before migration"""
        backup_id = f"backup_{self.next_backup_id:03d}"
        self.next_backup_id += 1
        
        backup = DatabaseBackup(
            id=backup_id,
            created_at=datetime.now(),
            stage=stage,
            size_mb=1024.5,  # Mock size
            location=f"s3://backups/{backup_id}.sql",
            is_restorable=True
        )
        
        self.backups[backup_id] = backup
        return backup
    
    def execute_migration(self, migration_id: str, stage: DeploymentStage) -> MigrationExecution:
        """Execute migration with proper workflow"""
        plan = self.migration_plans.get(migration_id)
        if not plan:
            raise ValueError(f"Migration plan {migration_id} not found")
        
        execution = MigrationExecution(
            migration_id=migration_id,
            stage=stage,
            started_at=datetime.now(),
            status="running",
            logs=[]
        )
        
        # Simulate migration execution
        execution.logs.append(f"Starting migration {plan.name} on {stage}")
        execution.logs.append("Creating database backup...")
        
        # Create backup
        backup = self.create_backup(stage)
        execution.logs.append(f"Backup created: {backup.id}")
        
        # Check dependencies
        for dep_id in plan.dependencies:
            if dep_id not in self.migration_plans:
                execution.status = "failed"
                execution.logs.append(f"Dependency {dep_id} not found")
                return execution
            execution.logs.append(f"Dependency {dep_id} satisfied")
        
        # Execute based on strategy
        if plan.strategy == MigrationStrategy.IMMEDIATE:
            execution.logs.append("Executing immediate migration...")
            execution.logs.extend(self._execute_immediate_migration(plan))
        elif plan.strategy == MigrationStrategy.BLUE_GREEN:
            execution.logs.append("Executing blue-green deployment...")
            execution.logs.extend(self._execute_blue_green_migration(plan))
        elif plan.strategy == MigrationStrategy.CANARY:
            execution.logs.append("Executing canary deployment...")
            execution.logs.extend(self._execute_canary_migration(plan))
        elif plan.strategy == MigrationStrategy.ROLLING:
            execution.logs.append("Executing rolling deployment...")
            execution.logs.extend(self._execute_rolling_migration(plan))
        
        # Run test queries
        execution.logs.append("Running test queries...")
        for query in plan.test_queries:
            execution.logs.append(f"Executing test: {query}")
        
        execution.completed_at = datetime.now()
        execution.status = "completed"
        execution.logs.append("Migration completed successfully")
        
        self.executions.append(execution)
        return execution
    
    def _execute_immediate_migration(self, plan: MigrationPlan) -> List[str]:
        """Execute immediate migration strategy"""
        logs = []
        logs.append("Applying schema changes immediately...")
        logs.append("Database locked for migration...")
        logs.append(f"Migration completed in {plan.estimated_downtime_seconds} seconds")
        logs.append("Database lock released")
        return logs
    
    def _execute_blue_green_migration(self, plan: MigrationPlan) -> List[str]:
        """Execute blue-green deployment strategy"""
        logs = []
        logs.append("Creating green environment...")
        logs.append("Applying migration to green environment...")
        logs.append("Running smoke tests on green...")
        logs.append("Switching traffic to green environment...")
        logs.append("Blue environment kept for rollback")
        return logs
    
    def _execute_canary_migration(self, plan: MigrationPlan) -> List[str]:
        """Execute canary deployment strategy"""
        logs = []
        logs.append("Deploying migration to 5% of instances...")
        logs.append("Monitoring canary deployment...")
        logs.append("No issues detected, expanding to 50%...")
        logs.append("Monitoring expanded deployment...")
        logs.append("No issues detected, deploying to 100%...")
        return logs
    
    def _execute_rolling_migration(self, plan: MigrationPlan) -> List[str]:
        """Execute rolling deployment strategy"""
        logs = []
        logs.append("Starting rolling update...")
        logs.append("Updating instance 1/10...")
        logs.append("Updating instance 2/10...")
        logs.append("...")
        logs.append("Updating instance 10/10...")
        logs.append("Rolling update completed")
        return logs
    
    def rollback_migration(self, execution_id: str) -> bool:
        """Rollback migration execution"""
        execution = next((e for e in self.executions if e.started_at.isoformat() == execution_id), None)
        if not execution:
            return False
        
        if execution.status != "completed":
            return False
        
        execution.logs.append("Starting rollback...")
        execution.logs.append("Restoring from backup...")
        execution.logs.append("Rollback completed")
        execution.status = "rolled_back"
        
        return True
    
    def get_migration_history(self) -> Dict[str, Any]:
        """Get migration execution history"""
        completed = [e for e in self.executions if e.status == "completed"]
        failed = [e for e in self.executions if e.status == "failed"]
        rolled_back = [e for e in self.executions if e.status == "rolled_back"]
        
        return {
            "total_executions": len(self.executions),
            "completed": len(completed),
            "failed": len(failed),
            "rolled_back": len(rolled_back),
            "recent_executions": sorted(self.executions, key=lambda x: x.started_at, reverse=True)[:5]
        }

# Initialize manager
workflow_manager = MigrationWorkflowManager()

# Endpoints
@app.post("/migration-plans", response_model=MigrationPlan)
async def create_migration_plan(plan_data: Dict[str, Any]):
    """Create comprehensive migration plan"""
    return workflow_manager.create_migration_plan(plan_data)

@app.get("/migration-plans")
async def list_migration_plans():
    """List all migration plans"""
    return {"plans": list(workflow_manager.migration_plans.values())}

@app.post("/migrations/{migration_id}/execute")
async def execute_migration(migration_id: str, stage: DeploymentStage = DeploymentStage.STAGING):
    """Execute migration with workflow"""
    try:
        execution = workflow_manager.execute_migration(migration_id, stage)
        return execution
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/migrations/{execution_id}/rollback")
async def rollback_migration(execution_id: str):
    """Rollback migration execution"""
    success = workflow_manager.rollback_migration(execution_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Rollback failed")
    
    return {"message": "Migration rolled back successfully"}

@app.get("/migrations/history")
async def get_migration_history():
    """Get migration execution history"""
    return workflow_manager.get_migration_history()

@app.get("/backups")
async def list_backups():
    """List database backups"""
    return {"backups": list(workflow_manager.backups.values())}

# Demo endpoints
@app.post("/demo/create-users-migration")
async def create_users_migration():
    """Create users table migration plan"""
    plan_data = {
        "name": "Create users table",
        "description": "Create initial users table with authentication fields",
        "migration_type": MigrationType.SCHEMA.value,
        "strategy": MigrationStrategy.BLUE_GREEN.value,
        "estimated_downtime_seconds": 30,
        "rollback_plan": "DROP TABLE users;",
        "test_queries": [
            "SELECT COUNT(*) FROM users;",
            "DESCRIBE users;"
        ]
    }
    
    return workflow_manager.create_migration_plan(plan_data)

@app.post("/demo/add-email-index-migration")
async def create_email_index_migration():
    """Create email index migration plan"""
    plan_data = {
        "name": "Add email index to users",
        "description": "Add unique index on email column for performance",
        "migration_type": MigrationType.INDEX.value,
        "strategy": MigrationStrategy.IMMEDIATE.value,
        "estimated_downtime_seconds": 5,
        "rollback_plan": "DROP INDEX idx_users_email;",
        "dependencies": ["plan_001"],  # Depends on users table creation
        "test_queries": [
            "EXPLAIN SELECT * FROM users WHERE email = 'test@example.com';"
        ]
    }
    
    return workflow_manager.create_migration_plan(plan_data)

@app.post("/demo/migrate-user-data")
async def create_data_migration():
    """Create data migration plan"""
    plan_data = {
        "name": "Migrate user data from legacy system",
        "description": "Migrate user data from legacy authentication system",
        "migration_type": MigrationType.DATA.value,
        "strategy": MigrationStrategy.ROLLING.value,
        "estimated_downtime_seconds": 0,
        "rollback_plan": "DELETE FROM users WHERE legacy_id IS NOT NULL;",
        "test_queries": [
            "SELECT COUNT(*) FROM users WHERE legacy_id IS NOT NULL;",
            "SELECT COUNT(DISTINCT legacy_id) FROM users;"
        ]
    }
    
    return workflow_manager.create_migration_plan(plan_data)

@app.post("/demo/execute-workflow")
async def demo_execute_workflow():
    """Execute complete migration workflow"""
    # Create plans
    users_plan = await create_users_migration()
    index_plan = await create_email_index_migration()
    
    # Execute in stages
    staging_execution = workflow_manager.execute_migration(users_plan.id, DeploymentStage.STAGING)
    
    return {
        "message": "Demo workflow executed",
        "plans_created": [users_plan.id, index_plan.id],
        "staging_execution": {
            "migration_id": staging_execution.migration_id,
            "status": staging_execution.status,
            "logs_count": len(staging_execution.logs)
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Migration Workflows and Best Practices",
        "features": [
            "Comprehensive migration planning",
            "Multiple deployment strategies",
            "Backup and rollback procedures",
            "Dependency management",
            "Test query validation"
        ],
        "strategies": {
            "immediate": "Direct migration with downtime",
            "blue_green": "Zero downtime with environment switch",
            "canary": "Gradual rollout with monitoring",
            "rolling": "Instance-by-instance update"
        },
        "demo_flow": [
            "POST /demo/create-users-migration",
            "POST /demo/add-email-index-migration",
            "POST /demo/execute-workflow"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
