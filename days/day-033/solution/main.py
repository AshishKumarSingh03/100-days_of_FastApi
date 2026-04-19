"""
Day 033 Solution: CI/CD Pipeline Integration
Demonstrates continuous integration and deployment pipeline setup.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="CI/CD Pipeline Integration",
    description="Continuous integration and deployment pipeline demonstration",
    version="1.0.0"
)

# Enums
class PipelineStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"

class StageType(str, Enum):
    BUILD = "build"
    TEST = "test"
    SECURITY = "security"
    DEPLOY = "deploy"
    CLEANUP = "cleanup"

class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

# Models
class PipelineStage(BaseModel):
    id: str
    name: str
    stage_type: StageType
    status: PipelineStatus = PipelineStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None
    logs: List[str] = []
    artifacts: List[str] = []

class Pipeline(BaseModel):
    id: str
    name: str
    branch: str
    commit_hash: str
    environment: Environment
    status: PipelineStatus = PipelineStatus.PENDING
    stages: List[PipelineStage] = []
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None
    trigger_reason: str = "manual"

class Deployment(BaseModel):
    id: str
    pipeline_id: str
    environment: Environment
    status: PipelineStatus = PipelineStatus.PENDING
    version: str
    deployed_at: Optional[datetime] = None
    rollback_available: bool = False

# CI/CD Pipeline Manager
class PipelineManager:
    def __init__(self):
        self.pipelines = {}
        self.deployments = {}
        self.next_pipeline_id = 1
        self.next_deployment_id = 1
        self.next_stage_id = 1
    
    def create_pipeline(self, name: str, branch: str, commit_hash: str, 
                       environment: Environment, trigger_reason: str = "manual") -> Pipeline:
        """Create a new CI/CD pipeline"""
        pipeline_id = f"pipeline_{self.next_pipeline_id:06d}"
        self.next_pipeline_id += 1
        
        # Create default stages
        stages = []
        stage_configs = [
            {"name": "Build Application", "type": StageType.BUILD},
            {"name": "Run Tests", "type": StageType.TEST},
            {"name": "Security Scan", "type": StageType.SECURITY},
            {"name": "Deploy to Environment", "type": StageType.DEPLOY},
            {"name": "Cleanup", "type": StageType.CLEANUP}
        ]
        
        for config in stage_configs:
            stage_id = f"stage_{self.next_stage_id:06d}"
            self.next_stage_id += 1
            
            stage = PipelineStage(
                id=stage_id,
                name=config["name"],
                stage_type=config["type"]
            )
            stages.append(stage)
        
        pipeline = Pipeline(
            id=pipeline_id,
            name=name,
            branch=branch,
            commit_hash=commit_hash,
            environment=environment,
            stages=stages,
            trigger_reason=trigger_reason
        )
        
        self.pipelines[pipeline_id] = pipeline
        return pipeline
    
    async def run_pipeline(self, pipeline_id: str) -> bool:
        """Execute a pipeline"""
        pipeline = self.pipelines.get(pipeline_id)
        if not pipeline:
            return False
        
        pipeline.status = PipelineStatus.RUNNING
        pipeline.started_at = datetime.now()
        
        try:
            for stage in pipeline.stages:
                await self._run_stage(stage)
                
                if stage.status == PipelineStatus.FAILED:
                    pipeline.status = PipelineStatus.FAILED
                    break
            
            if pipeline.status != PipelineStatus.FAILED:
                pipeline.status = PipelineStatus.SUCCESS
            
        except Exception as e:
            pipeline.status = PipelineStatus.FAILED
            for stage in pipeline.stages:
                if stage.status == PipelineStatus.RUNNING:
                    stage.status = PipelineStatus.FAILED
                    stage.logs.append(f"Pipeline error: {str(e)}")
        
        finally:
            pipeline.completed_at = datetime.now()
            if pipeline.started_at:
                pipeline.duration = (pipeline.completed_at - pipeline.started_at).total_seconds()
        
        return True
    
    async def _run_stage(self, stage: PipelineStage):
        """Execute a single pipeline stage"""
        stage.status = PipelineStatus.RUNNING
        stage.started_at = datetime.now()
        
        try:
            if stage.stage_type == StageType.BUILD:
                await self._build_stage(stage)
            elif stage.stage_type == StageType.TEST:
                await self._test_stage(stage)
            elif stage.stage_type == StageType.SECURITY:
                await self._security_stage(stage)
            elif stage.stage_type == StageType.DEPLOY:
                await self._deploy_stage(stage)
            elif stage.stage_type == StageType.CLEANUP:
                await self._cleanup_stage(stage)
            
            stage.status = PipelineStatus.SUCCESS
            
        except Exception as e:
            stage.status = PipelineStatus.FAILED
            stage.logs.append(f"Stage failed: {str(e)}")
        
        finally:
            stage.completed_at = datetime.now()
            if stage.started_at:
                stage.duration = (stage.completed_at - stage.started_at).total_seconds()
    
    async def _build_stage(self, stage: PipelineStage):
        """Build stage simulation"""
        stage.logs.append("Starting build process...")
        stage.logs.append("Installing dependencies...")
        await asyncio.sleep(2)
        stage.logs.append("Building application...")
        await asyncio.sleep(3)
        stage.logs.append("Build artifacts created")
        stage.artifacts = ["app.tar.gz", "requirements.lock"]
        stage.logs.append("Build completed successfully")
    
    async def _test_stage(self, stage: PipelineStage):
        """Test stage simulation"""
        stage.logs.append("Running unit tests...")
        await asyncio.sleep(2)
        stage.logs.append("Unit tests passed: 145/145")
        stage.logs.append("Running integration tests...")
        await asyncio.sleep(3)
        stage.logs.append("Integration tests passed: 67/67")
        stage.logs.append("Running API tests...")
        await asyncio.sleep(2)
        stage.logs.append("API tests passed: 23/23")
        stage.artifacts = ["test_results.xml", "coverage_report.html"]
        stage.logs.append("All tests completed successfully")
    
    async def _security_stage(self, stage: PipelineStage):
        """Security scan simulation"""
        stage.logs.append("Starting security scan...")
        await asyncio.sleep(2)
        stage.logs.append("Scanning dependencies for vulnerabilities...")
        await asyncio.sleep(1)
        stage.logs.append("No critical vulnerabilities found")
        stage.logs.append("Running static code analysis...")
        await asyncio.sleep(2)
        stage.logs.append("Security scan completed")
        stage.artifacts = ["security_report.json"]
    
    async def _deploy_stage(self, stage: PipelineStage):
        """Deploy stage simulation"""
        stage.logs.append("Starting deployment...")
        stage.logs.append("Preparing deployment package...")
        await asyncio.sleep(1)
        stage.logs.append("Deploying to target environment...")
        await asyncio.sleep(3)
        stage.logs.append("Running health checks...")
        await asyncio.sleep(1)
        stage.logs.append("Application is healthy")
        stage.logs.append("Deployment completed successfully")
        stage.artifacts = ["deployment_log.txt"]
    
    async def _cleanup_stage(self, stage: PipelineStage):
        """Cleanup stage simulation"""
        stage.logs.append("Starting cleanup process...")
        await asyncio.sleep(1)
        stage.logs.append("Cleaning temporary files...")
        await asyncio.sleep(1)
        stage.logs.append("Archiving logs and artifacts...")
        await asyncio.sleep(1)
        stage.logs.append("Cleanup completed")
    
    def get_pipeline(self, pipeline_id: str) -> Optional[Pipeline]:
        """Get pipeline by ID"""
        return self.pipelines.get(pipeline_id)
    
    def list_pipelines(self) -> List[Pipeline]:
        """List all pipelines"""
        return list(self.pipelines.values())
    
    def create_deployment(self, pipeline_id: str, environment: Environment, version: str) -> Deployment:
        """Create deployment record"""
        deployment_id = f"deployment_{self.next_deployment_id:06d}"
        self.next_deployment_id += 1
        
        deployment = Deployment(
            id=deployment_id,
            pipeline_id=pipeline_id,
            environment=environment,
            version=version
        )
        
        self.deployments[deployment_id] = deployment
        return deployment
    
    def get_deployment(self, deployment_id: str) -> Optional[Deployment]:
        """Get deployment by ID"""
        return self.deployments.get(deployment_id)

# Initialize pipeline manager
pipeline_manager = PipelineManager()

# API Endpoints
@app.post("/pipelines", response_model=Pipeline)
async def create_pipeline(
    name: str,
    branch: str,
    commit_hash: str,
    environment: Environment,
    trigger_reason: str = "manual"
):
    """Create a new pipeline"""
    pipeline = pipeline_manager.create_pipeline(name, branch, commit_hash, environment, trigger_reason)
    return pipeline

@app.get("/pipelines", response_model=List[Pipeline])
async def list_pipelines():
    """List all pipelines"""
    return pipeline_manager.list_pipelines()

@app.get("/pipelines/{pipeline_id}", response_model=Pipeline)
async def get_pipeline(pipeline_id: str):
    """Get pipeline by ID"""
    pipeline = pipeline_manager.get_pipeline(pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline

@app.post("/pipelines/{pipeline_id}/run")
async def run_pipeline(pipeline_id: str):
    """Execute a pipeline"""
    success = await pipeline_manager.run_pipeline(pipeline_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    pipeline = pipeline_manager.get_pipeline(pipeline_id)
    return {
        "message": f"Pipeline {pipeline_id} execution started",
        "status": pipeline.status.value
    }

@app.post("/deployments", response_model=Deployment)
async def create_deployment(pipeline_id: str, environment: Environment, version: str):
    """Create deployment record"""
    # Verify pipeline exists
    pipeline = pipeline_manager.get_pipeline(pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    deployment = pipeline_manager.create_deployment(pipeline_id, environment, version)
    return deployment

@app.get("/deployments/{deployment_id}", response_model=Deployment)
async def get_deployment(deployment_id: str):
    """Get deployment by ID"""
    deployment = pipeline_manager.get_deployment(deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return deployment

# Demo endpoints
@app.post("/demo/create-sample-pipeline")
async def create_sample_pipeline():
    """Create a sample CI/CD pipeline"""
    
    pipeline = pipeline_manager.create_pipeline(
        name="FastAPI Application Pipeline",
        branch="main",
        commit_hash="abc123def456",
        environment=Environment.STAGING,
        trigger_reason="push to main"
    )
    
    return {
        "message": "Sample pipeline created",
        "pipeline": pipeline.dict(),
        "next_step": f"Run pipeline with POST /pipelines/{pipeline.id}/run"
    }

@app.post("/demo/run-complete-pipeline")
async def run_complete_pipeline():
    """Create and run a complete pipeline demonstration"""
    
    # Create pipeline
    pipeline = pipeline_manager.create_pipeline(
        name="Demo Pipeline",
        branch="feature/demo",
        commit_hash="demo123",
        environment=Environment.DEVELOPMENT,
        trigger_reason="manual demo"
    )
    
    # Run pipeline
    await pipeline_manager.run_pipeline(pipeline.id)
    
    # Create deployment record
    deployment = pipeline_manager.create_deployment(
        pipeline.id,
        Environment.DEVELOPMENT,
        "v1.0.0-demo"
    )
    
    return {
        "message": "Complete pipeline demo executed",
        "pipeline": pipeline.dict(),
        "deployment": deployment.dict(),
        "summary": {
            "pipeline_id": pipeline.id,
            "status": pipeline.status.value,
            "duration": pipeline.duration,
            "stages_completed": len([s for s in pipeline.stages if s.status == PipelineStatus.SUCCESS]),
            "stages_failed": len([s for s in pipeline.stages if s.status == PipelineStatus.FAILED])
        }
    }

@app.post("/demo/multi-environment-pipeline")
async def multi_environment_pipeline():
    """Demonstrate multi-environment pipeline deployment"""
    
    environments = [Environment.DEVELOPMENT, Environment.STAGING, Environment.PRODUCTION]
    results = []
    
    for env in environments:
        pipeline = pipeline_manager.create_pipeline(
            name=f"{env.value.title()} Deployment",
            branch="main",
            commit_hash="multi123",
            environment=env,
            trigger_reason=f"Deploy to {env.value}"
        )
        
        await pipeline_manager.run_pipeline(pipeline.id)
        
        deployment = pipeline_manager.create_deployment(
            pipeline.id,
            env,
            f"v1.0.0-{env.value}"
        )
        
        results.append({
            "environment": env.value,
            "pipeline_id": pipeline.id,
            "pipeline_status": pipeline.status.value,
            "deployment_id": deployment.id,
            "duration": pipeline.duration
        })
    
    return {
        "message": "Multi-environment pipeline demo completed",
        "results": results,
        "environments": [env.value for env in environments]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "CI/CD Pipeline Integration",
        "pipeline_statuses": [s.value for s in PipelineStatus],
        "stage_types": [t.value for t in StageType],
        "environments": [e.value for e in Environment],
        "endpoints": {
            "pipelines": {
                "create": "/pipelines",
                "list": "/pipelines",
                "get": "/pipelines/{pipeline_id}",
                "run": "/pipelines/{pipeline_id}/run"
            },
            "deployments": {
                "create": "/deployments",
                "get": "/deployments/{deployment_id}"
            }
        },
        "demo": {
            "sample_pipeline": "/demo/create-sample-pipeline",
            "complete_pipeline": "/demo/run-complete-pipeline",
            "multi_environment": "/demo/multi-environment-pipeline"
        },
        "features": [
            "Pipeline creation and management",
            "Multi-stage execution",
            "Environment-specific deployments",
            "Pipeline status tracking",
            "Artifact management",
            "Log collection",
            "Error handling"
        ],
        "pipeline_stages": [
            "Build - Compile and package application",
            "Test - Run unit, integration, and API tests",
            "Security - Vulnerability scanning and analysis",
            "Deploy - Deploy to target environment",
            "Cleanup - Clean temporary files and artifacts"
        ],
        "ci_cd_concepts": {
            "continuous_integration": "Automated testing and building",
            "continuous_deployment": "Automated deployment to environments",
            "pipeline": "Sequence of automated steps",
            "artifact": "Output files from pipeline stages",
            "environment": "Target deployment environment"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
