"""
Example 3: Zero-Downtime Migrations
Demonstrates production-safe migration strategies.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum

app = FastAPI(title="Zero-Downtime Migrations")

# Enums
class MigrationStage(str, Enum):
    PREPARE = "prepare"
    SCHEMA_CHANGE = "schema_change"
    CODE_DEPLOY = "code_deploy"
    DATA_MIGRATION = "data_migration"
    CLEANUP = "cleanup"
    COMPLETE = "complete"

class CompatibilityLevel(str, Enum):
    BACKWARD_COMPATIBLE = "backward_compatible"
    FORWARD_COMPATIBLE = "forward_compatible"
    BREAKING = "breaking"

# Models
class ZeroDowntimePlan(BaseModel):
    migration_id: str
    description: str
    stages: List[Dict[str, Any]]
    estimated_duration_minutes: int
    rollback_strategy: str
    compatibility_level: CompatibilityLevel

class MigrationStage(BaseModel):
    name: str
    description: str
    sql: Optional[str] = None
    code_changes: Optional[str] = None
    backward_compatible: bool
    forward_compatible: bool
    estimated_minutes: int
    dependencies: List[str] = []
    rollback_sql: Optional[str] = None

class DeploymentStatus(BaseModel):
    migration_id: str
    current_stage: str
    completed_stages: List[str]
    status: str
    started_at: datetime
    estimated_completion: Optional[datetime] = None

# Mock zero-downtime migration system
class ZeroDowntimeMigrationSystem:
    def __init__(self):
        self.plans: Dict[str, ZeroDowntimePlan] = {}
        self.deployments: Dict[str, DeploymentStatus] = {}
        self.next_plan_id = 1
    
    def create_zero_downtime_plan(self, description: str, change_type: str) -> ZeroDowntimePlan:
        """Create zero-downtime migration plan"""
        plan_id = f"zero_{self.next_plan_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_plan_id += 1
        
        if change_type == "add_column":
            stages = self._create_add_column_stages()
        elif change_type == "rename_column":
            stages = self._create_rename_column_stages()
        elif change_type == "change_column_type":
            stages = self._create_change_column_type_stages()
        elif change_type == "add_not_null":
            stages = self._create_add_not_null_stages()
        elif change_type == "remove_column":
            stages = self._create_remove_column_stages()
        else:
            stages = self._create_generic_stages()
        
        total_duration = sum(stage.get("estimated_minutes", 0) for stage in stages)
        
        plan = ZeroDowntimePlan(
            migration_id=plan_id,
            description=description,
            stages=stages,
            estimated_duration_minutes=total_duration,
            rollback_strategy="Execute rollback SQL in reverse order",
            compatibility_level=CompatibilityLevel.BACKWARD_COMPATIBLE
        )
        
        self.plans[plan_id] = plan
        return plan
    
    def _create_add_column_stages(self) -> List[Dict[str, Any]]:
        """Create stages for adding new column"""
        return [
            {
                "name": "add_new_column",
                "description": "Add new column with default NULL",
                "sql": "ALTER TABLE users ADD COLUMN email_new VARCHAR(100);",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users DROP COLUMN email_new;"
            },
            {
                "name": "deploy_code_v1",
                "description": "Deploy code that writes to both old and new columns",
                "code_changes": "Update application to write to email and email_new",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "migrate_data",
                "description": "Migrate existing data to new column",
                "sql": "UPDATE users SET email_new = email WHERE email_new IS NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 10,
                "rollback_sql": "UPDATE users SET email_new = NULL WHERE email_new = email;"
            },
            {
                "name": "deploy_code_v2",
                "description": "Deploy code that reads from new column",
                "code_changes": "Update application to read from email_new",
                "backward_compatible": False,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "switch_writes",
                "description": "Deploy code that writes only to new column",
                "code_changes": "Update application to write only to email_new",
                "backward_compatible": True,
                "forward_compatible": False,
                "estimated_minutes": 5
            },
            {
                "name": "cleanup_old_column",
                "description": "Remove old column after verification",
                "sql": "ALTER TABLE users DROP COLUMN email;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users ADD COLUMN email VARCHAR(100);"
            },
            {
                "name": "rename_column",
                "description": "Rename new column to original name",
                "sql": "ALTER TABLE users RENAME COLUMN email_new TO email;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 1,
                "rollback_sql": "ALTER TABLE users RENAME COLUMN email TO email_new;"
            }
        ]
    
    def _create_rename_column_stages(self) -> List[Dict[str, Any]]:
        """Create stages for renaming column"""
        return [
            {
                "name": "add_new_column",
                "description": "Add new column with target name",
                "sql": "ALTER TABLE users ADD COLUMN username_new VARCHAR(50);",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users DROP COLUMN username_new;"
            },
            {
                "name": "deploy_code_dual",
                "description": "Deploy code that handles both column names",
                "code_changes": "Update application to handle username and username_new",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "migrate_data",
                "description": "Copy data from old to new column",
                "sql": "UPDATE users SET username_new = username WHERE username_new IS NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 8,
                "rollback_sql": "UPDATE users SET username_new = NULL;"
            },
            {
                "name": "switch_to_new",
                "description": "Deploy code that uses only new column",
                "code_changes": "Update application to use username_new only",
                "backward_compatible": False,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "cleanup_old",
                "description": "Remove old column",
                "sql": "ALTER TABLE users DROP COLUMN username;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users ADD COLUMN username VARCHAR(50);"
            },
            {
                "name": "rename_final",
                "description": "Rename new column to final name",
                "sql": "ALTER TABLE users RENAME COLUMN username_new TO username;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 1,
                "rollback_sql": "ALTER TABLE users RENAME COLUMN username TO username_new;"
            }
        ]
    
    def _create_change_column_type_stages(self) -> List[Dict[str, Any]]:
        """Create stages for changing column type"""
        return [
            {
                "name": "add_new_column",
                "description": "Add new column with target type",
                "sql": "ALTER TABLE users ADD COLUMN age_new INTEGER;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users DROP COLUMN age_new;"
            },
            {
                "name": "deploy_code_dual",
                "description": "Deploy code that handles both columns",
                "code_changes": "Update application to handle age and age_new",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "migrate_data",
                "description": "Convert and migrate data to new column",
                "sql": "UPDATE users SET age_new = CAST(age AS INTEGER) WHERE age_new IS NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 15,
                "rollback_sql": "UPDATE users SET age_new = NULL;"
            },
            {
                "name": "validate_data",
                "description": "Validate data migration",
                "sql": "SELECT COUNT(*) FROM users WHERE age_new IS NULL OR age_new < 0;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "switch_to_new",
                "description": "Deploy code that uses only new column",
                "code_changes": "Update application to use age_new only",
                "backward_compatible": False,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "cleanup_old",
                "description": "Remove old column",
                "sql": "ALTER TABLE users DROP COLUMN age;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users ADD COLUMN age VARCHAR(10);"
            },
            {
                "name": "rename_final",
                "description": "Rename new column to final name",
                "sql": "ALTER TABLE users RENAME COLUMN age_new TO age;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 1,
                "rollback_sql": "ALTER TABLE users RENAME COLUMN age TO age_new;"
            }
        ]
    
    def _create_add_not_null_stages(self) -> List[Dict[str, Any]]:
        """Create stages for adding NOT NULL constraint"""
        return [
            {
                "name": "add_default_value",
                "description": "Add column with default value",
                "sql": "ALTER TABLE users ADD COLUMN status VARCHAR(20) DEFAULT 'active';",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users DROP COLUMN status;"
            },
            {
                "name": "populate_data",
                "description": "Populate existing records with proper values",
                "sql": "UPDATE users SET status = 'active' WHERE status IS NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 10,
                "rollback_sql": "UPDATE users SET status = NULL;"
            },
            {
                "name": "validate_data",
                "description": "Ensure no NULL values exist",
                "sql": "SELECT COUNT(*) FROM users WHERE status IS NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 3
            },
            {
                "name": "add_not_null",
                "description": "Add NOT NULL constraint",
                "sql": "ALTER TABLE users ALTER COLUMN status SET NOT NULL;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users ALTER COLUMN status DROP NOT NULL;"
            },
            {
                "name": "remove_default",
                "description": "Remove default value if needed",
                "sql": "ALTER TABLE users ALTER COLUMN status DROP DEFAULT;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 1,
                "rollback_sql": "ALTER TABLE users ALTER COLUMN status SET DEFAULT 'active';"
            }
        ]
    
    def _create_remove_column_stages(self) -> List[Dict[str, Any]]:
        """Create stages for removing column"""
        return [
            {
                "name": "deploy_code_ignore",
                "description": "Deploy code that ignores the column",
                "code_changes": "Update application to ignore old_column",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "backup_data",
                "description": "Backup column data if needed",
                "sql": "CREATE TABLE old_column_backup AS SELECT id, old_column FROM users;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5,
                "rollback_sql": "DROP TABLE old_column_backup;"
            },
            {
                "name": "drop_column",
                "description": "Drop the column",
                "sql": "ALTER TABLE users DROP COLUMN old_column;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2,
                "rollback_sql": "ALTER TABLE users ADD COLUMN old_column VARCHAR(100);"
            },
            {
                "name": "cleanup_backup",
                "description": "Clean up backup after verification",
                "sql": "DROP TABLE old_column_backup;",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 1,
                "rollback_sql": "CREATE TABLE old_column_backup AS SELECT id, old_column FROM users;"
            }
        ]
    
    def _create_generic_stages(self) -> List[Dict[str, Any]]:
        """Create generic migration stages"""
        return [
            {
                "name": "prepare",
                "description": "Prepare for migration",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "execute",
                "description": "Execute migration",
                "backward_compatible": False,
                "forward_compatible": True,
                "estimated_minutes": 10
            },
            {
                "name": "verify",
                "description": "Verify migration results",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 5
            },
            {
                "name": "cleanup",
                "description": "Clean up temporary resources",
                "backward_compatible": True,
                "forward_compatible": True,
                "estimated_minutes": 2
            }
        ]
    
    def execute_zero_downtime_migration(self, plan_id: str) -> DeploymentStatus:
        """Execute zero-downtime migration"""
        if plan_id not in self.plans:
            raise ValueError(f"Plan {plan_id} not found")
        
        plan = self.plans[plan_id]
        
        deployment = DeploymentStatus(
            migration_id=plan_id,
            current_stage="starting",
            completed_stages=[],
            status="running",
            started_at=datetime.now(),
            estimated_completion=datetime.now() + timedelta(minutes=plan.estimated_duration_minutes)
        )
        
        self.deployments[plan_id] = deployment
        
        # Simulate execution
        for stage in plan.stages:
            print(f"Executing stage: {stage['name']}")
            print(f"Description: {stage['description']}")
            
            if stage.get("sql"):
                print(f"SQL: {stage['sql']}")
            
            if stage.get("code_changes"):
                print(f"Code changes: {stage['code_changes']}")
            
            print(f"Backward compatible: {stage['backward_compatible']}")
            print(f"Forward compatible: {stage['forward_compatible']}")
            print("---")
            
            deployment.completed_stages.append(stage["name"])
            deployment.current_stage = stage["name"]
        
        deployment.current_stage = "completed"
        deployment.status = "completed"
        
        return deployment
    
    def rollback_zero_downtime_migration(self, plan_id: str) -> bool:
        """Rollback zero-downtime migration"""
        if plan_id not in self.plans:
            return False
        
        plan = self.plans[plan_id]
        deployment = self.deployments.get(plan_id)
        
        if not deployment or deployment.status != "completed":
            return False
        
        print(f"Rolling back migration {plan_id}")
        
        # Execute rollback in reverse order
        for stage in reversed(plan.stages):
            if stage.get("rollback_sql"):
                print(f"Rollback stage: {stage['name']}")
                print(f"Rollback SQL: {stage['rollback_sql']}")
                print("---")
        
        deployment.status = "rolled_back"
        return True
    
    def get_deployment_status(self, plan_id: str) -> Optional[DeploymentStatus]:
        """Get deployment status"""
        return self.deployments.get(plan_id)

# Initialize system
zero_downtime_system = ZeroDowntimeMigrationSystem()

# Endpoints
@app.post("/migrations/zero-downtime", response_model=ZeroDowntimePlan)
async def create_zero_downtime_plan(description: str, change_type: str):
    """Create zero-downtime migration plan"""
    return zero_downtime_system.create_zero_downtime_plan(description, change_type)

@app.post("/migrations/zero-downtime/{plan_id}/execute")
async def execute_zero_downtime_migration(plan_id: str):
    """Execute zero-downtime migration"""
    try:
        deployment = zero_downtime_system.execute_zero_downtime_migration(plan_id)
        return deployment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/migrations/zero-downtime/{plan_id}/rollback")
async def rollback_zero_downtime_migration(plan_id: str):
    """Rollback zero-downtime migration"""
    success = zero_downtime_system.rollback_zero_downtime_migration(plan_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to rollback migration")
    
    return {"message": f"Migration {plan_id} rolled back successfully"}

@app.get("/migrations/zero-downtime/{plan_id}/status")
async def get_deployment_status(plan_id: str):
    """Get deployment status"""
    status = zero_downtime_system.get_deployment_status(plan_id)
    if not status:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return status

@app.get("/migrations/zero-downtime")
async def list_zero_downtime_plans():
    """List all zero-downtime plans"""
    return {"plans": list(zero_downtime_system.plans.values())}

# Demo endpoints
@app.post("/demo/create-email-migration")
async def create_email_migration():
    """Create email column migration plan"""
    return zero_downtime_system.create_zero_downtime_plan(
        "Add email column with zero downtime",
        "add_column"
    )

@app.post("/demo/create-username-migration")
async def create_username_migration():
    """Create username rename migration plan"""
    return zero_downtime_system.create_zero_downtime_plan(
        "Rename username column with zero downtime",
        "rename_column"
    )

@app.post("/demo/create-age-migration")
async def create_age_migration():
    """Create age type change migration plan"""
    return zero_downtime_system.create_zero_downtime_plan(
        "Change age column type with zero downtime",
        "change_column_type"
    )

@app.post("/demo/execute-email-migration")
async def execute_email_migration_demo():
    """Execute email migration demo"""
    plan = await create_email_migration()
    deployment = zero_downtime_system.execute_zero_downtime_migration(plan.migration_id)
    
    return {
        "plan_id": plan.migration_id,
        "deployment_status": deployment.status,
        "stages_completed": len(deployment.completed_stages),
        "total_stages": len(plan.stages)
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Zero-Downtime Migrations",
        "change_types": {
            "add_column": "Add new column safely",
            "rename_column": "Rename column safely",
            "change_column_type": "Change column type safely",
            "add_not_null": "Add NOT NULL constraint safely",
            "remove_column": "Remove column safely"
        },
        "demo_plans": {
            "email_column": "/demo/create-email-migration",
            "username_rename": "/demo/create-username-migration",
            "age_type_change": "/demo/create-age-migration"
        },
        "endpoints": {
            "create_plan": "/migrations/zero-downtime",
            "execute": "/migrations/zero-downtime/{plan_id}/execute",
            "rollback": "/migrations/zero-downtime/{plan_id}/rollback",
            "status": "/migrations/zero-downtime/{plan_id}/status",
            "list": "/migrations/zero-downtime"
        },
        "principles": [
            "Always maintain backward compatibility",
            "Use temporary columns for complex changes",
            "Deploy code changes in stages",
            "Verify data at each stage",
            "Have rollback plan for each stage"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
