"""
Example 1: Branching Migrations
Demonstrates migration branching and conflict resolution.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

app = FastAPI(title="Branching Migrations")

# Enums
class MigrationStatus(str, Enum):
    PENDING = "pending"
    APPLIED = "applied"
    FAILED = "failed"

# Models
class Migration(BaseModel):
    id: str
    description: str
    branch: str
    parents: List[str]
    status: MigrationStatus
    created_at: datetime

class Branch(BaseModel):
    name: str
    head_migration: str
    migrations: List[str]

class MergeMigration(BaseModel):
    id: str
    description: str
    parent_branches: List[str]
    created_at: datetime

# Mock branching system
class BranchingMigrationSystem:
    def __init__(self):
        self.migrations: Dict[str, Migration] = {}
        self.branches: Dict[str, Branch] = {}
        self.merges: Dict[str, MergeMigration] = {}
        self.next_id = 1
    
    def create_migration(self, description: str, branch: str, parents: Optional[List[str]] = None) -> Migration:
        """Create migration on specific branch"""
        migration_id = f"{self.next_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.next_id += 1
        
        migration = Migration(
            id=migration_id,
            description=description,
            branch=branch,
            parents=parents or [],
            status=MigrationStatus.PENDING,
            created_at=datetime.now()
        )
        
        self.migrations[migration_id] = migration
        
        # Update branch
        if branch not in self.branches:
            self.branches[branch] = Branch(
                name=branch,
                head_migration=migration_id,
                migrations=[migration_id]
            )
        else:
            self.branches[branch].head_migration = migration_id
            self.branches[branch].migrations.append(migration_id)
        
        return migration
    
    def create_merge_migration(self, parent_branches: List[str], description: str) -> MergeMigration:
        """Create merge migration to resolve conflicts"""
        # Get head migrations from parent branches
        parent_migrations = []
        for branch_name in parent_branches:
            if branch_name in self.branches:
                parent_migrations.append(self.branches[branch_name].head_migration)
        
        if len(parent_migrations) < 2:
            raise ValueError("Need at least 2 parent branches for merge")
        
        merge_id = f"merge_{len(self.merges) + 1:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        merge = MergeMigration(
            id=merge_id,
            description=description,
            parent_branches=parent_branches,
            created_at=datetime.now()
        )
        
        self.merges[merge_id] = merge
        
        # Create merged branch
        self.create_migration(description, "merged", parent_migrations)
        
        return merge
    
    def apply_migration(self, migration_id: str) -> bool:
        """Apply migration"""
        if migration_id not in self.migrations:
            return False
        
        migration = self.migrations[migration_id]
        migration.status = MigrationStatus.APPLIED
        
        print(f"Applied migration {migration_id}: {migration.description}")
        return True
    
    def get_migration_graph(self) -> Dict[str, Any]:
        """Get migration dependency graph"""
        graph = {}
        
        for migration_id, migration in self.migrations.items():
            graph[migration_id] = {
                "description": migration.description,
                "branch": migration.branch,
                "parents": migration.parents,
                "status": migration.status.value
            }
        
        return {
            "graph": graph,
            "branches": {name: branch.model_dump() for name, branch in self.branches.items()},
            "merges": {mid: merge.model_dump() for mid, merge in self.merges.items()}
        }
    
    def detect_conflicts(self) -> List[Dict[str, Any]]:
        """Detect branch conflicts"""
        conflicts = []
        
        # Check for multiple heads
        heads = [
            branch.head_migration for branch in self.branches.values()
            if self.migrations[branch.head_migration].status == MigrationStatus.APPLIED
        ]
        
        if len(heads) > 1:
            conflicts.append({
                "type": "multiple_heads",
                "heads": heads,
                "resolution": "Create merge migration"
            })
        
        return conflicts

# Initialize system
branching_system = BranchingMigrationSystem()

# Endpoints
@app.post("/migrations", response_model=Migration)
async def create_migration(description: str, branch: str, parents: Optional[List[str]] = None):
    """Create migration on branch"""
    return branching_system.create_migration(description, branch, parents)

@app.post("/migrations/merge", response_model=MergeMigration)
async def create_merge_migration(parent_branches: List[str], description: str = "Merge branches"):
    """Create merge migration"""
    return branching_system.create_merge_migration(parent_branches, description)

@app.post("/migrations/{migration_id}/apply")
async def apply_migration(migration_id: str):
    """Apply migration"""
    success = branching_system.apply_migration(migration_id)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to apply migration")
    
    return {"message": f"Migration {migration_id} applied"}

@app.get("/migrations/graph")
async def get_migration_graph():
    """Get migration dependency graph"""
    return branching_system.get_migration_graph()

@app.get("/migrations/conflicts")
async def detect_conflicts():
    """Detect migration conflicts"""
    conflicts = branching_system.detect_conflicts()
    
    return {
        "conflicts": conflicts,
        "has_conflicts": len(conflicts) > 0
    }

@app.get("/branches")
async def list_branches():
    """List all branches"""
    return {"branches": list(branching_system.branches.values())}

# Demo endpoints
@app.post("/demo/create-branch-scenario")
async def create_branch_scenario():
    """Create branch scenario for demonstration"""
    # Main branch
    main_migration = branching_system.create_migration("Create users table", "main")
    branching_system.apply_migration(main_migration.id)
    
    # Feature branch A
    feature_a_1 = branching_system.create_migration("Add bio column", "feature-a", [main_migration.id])
    feature_a_2 = branching_system.create_migration("Add avatar column", "feature-a", [feature_a_1.id])
    
    # Feature branch B
    feature_b_1 = branching_system.create_migration("Add profile column", "feature-b", [main_migration.id])
    feature_b_2 = branching_system.create_migration("Add settings column", "feature-b", [feature_b_1.id])
    
    # Apply some migrations
    branching_system.apply_migration(feature_a_1.id)
    branching_system.apply_migration(feature_b_1.id)
    
    return {
        "message": "Branch scenario created",
        "main": main_migration.id,
        "feature_a": [feature_a_1.id, feature_a_2.id],
        "feature_b": [feature_b_1.id, feature_b_2.id],
        "conflict": "Two branches with different heads"
    }

@app.post("/demo/resolve-conflicts")
async def resolve_conflicts_demo():
    """Resolve branch conflicts"""
    conflicts = branching_system.detect_conflicts()
    
    if not conflicts:
        return {"message": "No conflicts to resolve"}
    
    # Create merge migration
    merge = branching_system.create_merge_migration(
        ["feature-a", "feature-b"],
        "Merge feature branches"
    )
    
    return {
        "message": "Conflicts resolved",
        "merge_migration": merge.id,
        "merged_branch": "merged"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Branching Migrations",
        "workflow": [
            "1. Create migrations on different branches",
            "2. Apply migrations",
            "3. Detect conflicts",
            "4. Create merge migration to resolve"
        ],
        "demo": {
            "create_scenario": "/demo/create-branch-scenario",
            "resolve_conflicts": "/demo/resolve-conflicts"
        },
        "endpoints": {
            "create_migration": "/migrations",
            "create_merge": "/migrations/merge",
            "apply_migration": "/migrations/{id}/apply",
            "migration_graph": "/migrations/graph",
            "detect_conflicts": "/migrations/conflicts",
            "list_branches": "/branches"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
