"""
Testing & Quality Assurance - Day 098
Comprehensive testing framework and quality assurance system
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import time
import logging
import json
import asyncio
import uuid
from datetime import datetime, timedelta
from enum import Enum
import pytest
import subprocess
import os
from contextlib import asynccontextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enums
class TestType(str, Enum):
    UNIT = "unit"
    INTEGRATION = "integration"
    E2E = "e2e"
    PERFORMANCE = "performance"
    SECURITY = "security"
    UI = "ui"

class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"

class QualityGate(str, Enum):
    COVERAGE = "coverage"
    SECURITY = "security"
    PERFORMANCE = "performance"
    CODE_QUALITY = "code_quality"

# Pydantic Models
class TestSuiteBase(BaseModel):
    name: str
    test_type: TestType
    description: Optional[str] = None
    tests_count: int = 0
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    execution_time: Optional[float] = None

class TestSuiteCreate(TestSuiteBase):
    tenant_id: str

class TestSuite(TestSuiteBase):
    id: str
    tenant_id: str
    status: TestStatus = TestStatus.PENDING
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class TestResultBase(BaseModel):
    test_name: str
    test_suite_id: str
    status: TestStatus
    execution_time: float
    error_message: Optional[str] = None
    assertion_count: int = 0
    passed_assertions: int = 0
    failed_assertions: int = 0

class TestResultCreate(TestResultBase):
    tenant_id: str

class TestResult(TestResultBase):
    id: str
    tenant_id: str
    created_at: datetime

class QualityGateBase(BaseModel):
    gate_type: QualityGate
    name: str
    threshold_value: float
    current_value: float
    status: str
    description: str

class QualityGateCreate(QualityGateBase):
    tenant_id: str

class QualityGate(QualityGateBase):
    id: str
    tenant_id: str
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

class TestReportBase(BaseModel):
    report_type: str
    period_start: datetime
    period_end: datetime
    total_suites: int
    passed_suites: int
    failed_suites: int
    total_tests: int
    passed_tests: int
    failed_tests: int
    coverage_percentage: Optional[float] = None
    quality_score: float

class TestReportCreate(TestReportBase):
    tenant_id: str

class TestReport(TestReportBase):
    id: str
    tenant_id: str
    generated_at: datetime
    generated_by: Optional[str] = None

# In-memory data stores
test_suites_db: Dict[str, Dict] = {}
test_results_db: Dict[str, Dict] = {}
quality_gates_db: Dict[str, Dict] = {}
test_reports_db: Dict[str, Dict] = {}

# Testing Service
class TestingService:
    def __init__(self):
        self.test_results = {}
        self.quality_metrics = {}
    
    async def run_test_suite(
        self,
        suite_name: str,
        test_type: TestType,
        tenant_id: str
    ) -> Dict[str, Any]:
        """Run a test suite"""
        
        suite_id = str(uuid.uuid4())
        
        # Create test suite record
        suite = {
            "id": suite_id,
            "tenant_id": tenant_id,
            "name": suite_name,
            "test_type": test_type,
            "status": TestStatus.RUNNING,
            "created_at": datetime.now(),
            "started_at": datetime.now()
        }
        
        test_suites_db[suite_id] = suite
        
        try:
            # Run tests based on type
            if test_type == TestType.UNIT:
                result = await self._run_unit_tests(suite_name, tenant_id)
            elif test_type == TestType.INTEGRATION:
                result = await self._run_integration_tests(suite_name, tenant_id)
            elif test_type == TestType.E2E:
                result = await self._run_e2e_tests(suite_name, tenant_id)
            elif test_type == TestType.PERFORMANCE:
                result = await self._run_performance_tests(suite_name, tenant_id)
            elif test_type == TestType.SECURITY:
                result = await self._run_security_tests(suite_name, tenant_id)
            else:
                raise ValueError(f"Unsupported test type: {test_type}")
            
            # Update suite with results
            suite.update({
                "status": TestStatus.PASSED if result["success"] else TestStatus.FAILED,
                "completed_at": datetime.now(),
                "tests_count": result["total_tests"],
                "passed_count": result["passed_tests"],
                "failed_count": result["failed_tests"],
                "skipped_count": result.get("skipped_tests", 0),
                "execution_time": result["execution_time"]
            })
            
            # Store test results
            for test_result in result["test_results"]:
                test_id = str(uuid.uuid4())
                test_record = {
                    "id": test_id,
                    "tenant_id": tenant_id,
                    "test_name": test_result["name"],
                    "test_suite_id": suite_id,
                    "status": test_result["status"],
                    "execution_time": test_result["execution_time"],
                    "error_message": test_result.get("error_message"),
                    "assertion_count": test_result.get("assertion_count", 0),
                    "passed_assertions": test_result.get("passed_assertions", 0),
                    "failed_assertions": test_result.get("failed_assertions", 0),
                    "created_at": datetime.now()
                }
                test_results_db[test_id] = test_record
            
            return {
                "suite_id": suite_id,
                "success": result["success"],
                "total_tests": result["total_tests"],
                "passed_tests": result["passed_tests"],
                "failed_tests": result["failed_tests"],
                "execution_time": result["execution_time"]
            }
        
        except Exception as e:
            # Update suite with error
            suite.update({
                "status": TestStatus.FAILED,
                "completed_at": datetime.now(),
                "execution_time": (datetime.now() - suite["started_at"]).total_seconds()
            })
            
            logger.error(f"Test suite {suite_name} failed: {e}")
            
            return {
                "suite_id": suite_id,
                "success": False,
                "error": str(e),
                "execution_time": (datetime.now() - suite["started_at"]).total_seconds()
            }
    
    async def _run_unit_tests(self, suite_name: str, tenant_id: str) -> Dict[str, Any]:
        """Run unit tests"""
        
        try:
            # Run pytest for unit tests
            cmd = [
                "python", "-m", "pytest",
                f"tests/unit/test_{suite_name.lower()}.py",
                "--tb=short",
                "--junit-xml=test-results.xml",
                "--cov=app",
                "--cov-report=xml",
                "--cov-report=html"
            ]
            
            start_time = time.time()
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            execution_time = time.time() - start_time
            
            # Parse results
            success = result.returncode == 0
            
            # Extract test counts from pytest output
            total_tests = 0
            passed_tests = 0
            failed_tests = 0
            
            if success:
                # Parse junit XML for detailed results
                try:
                    import xml.etree.ElementTree as ET
                    tree = ET.parse("test-results.xml")
                    root = tree.getroot()
                    
                    for testcase in root.findall(".//testcase"):
                        total_tests += 1
                        failure = testcase.find("failure")
                        if failure is None:
                            passed_tests += 1
                        else:
                            failed_tests += 1
                except:
                    # Fallback to simple parsing
                    output_lines = result.stdout.split('\n')
                    for line in output_lines:
                        if " passed " in line:
                            passed_tests += 1
                            total_tests += 1
                        elif " failed " in line:
                            failed_tests += 1
                            total_tests += 1
            
            test_results = []
            if failed_tests > 0:
                test_results.append({
                    "name": f"{suite_name} unit tests",
                    "status": TestStatus.FAILED,
                    "execution_time": execution_time,
                    "error_message": f"{failed_tests} unit tests failed"
                })
            
            return {
                "success": success,
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "execution_time": execution_time,
                "test_results": test_results
            }
        
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "execution_time": 300,
                "test_results": [{
                    "name": f"{suite_name} unit tests",
                    "status": TestStatus.FAILED,
                    "execution_time": 300,
                    "error_message": "Test execution timed out"
                }]
            }
        except Exception as e:
            return {
                "success": False,
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "execution_time": 0,
                "test_results": [{
                    "name": f"{suite_name} unit tests",
                    "status": TestStatus.FAILED,
                    "execution_time": 0,
                    "error_message": str(e)
                }]
            }
    
    async def _run_integration_tests(self, suite_name: str, tenant_id: str) -> Dict[str, Any]:
        """Run integration tests"""
        
        try:
            # Run pytest for integration tests
            cmd = [
                "python", "-m", "pytest",
                f"tests/integration/test_{suite_name.lower()}_integration.py",
                "--tb=short",
                "--junit-xml=integration-results.xml"
            ]
            
            start_time = time.time()
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout
            )
            
            execution_time = time.time() - start_time
            success = result.returncode == 0
            
            # Parse integration test results
            total_tests = 0
            passed_tests = 0
            failed_tests = 0
            
            if success:
                # Parse test results
                output_lines = result.stdout.split('\n')
                for line in output_lines:
                    if " passed " in line:
                        passed_tests += 1
                        total_tests += 1
                    elif " failed " in line:
                        failed_tests += 1
                        total_tests += 1
            
            return {
                "success": success,
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "execution_time": execution_time,
                "test_results": []
            }
        
        except Exception as e:
            return {
                "success": False,
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
                "execution_time": 0,
                "test_results": [{
                    "name": f"{suite_name} integration tests",
                    "status": TestStatus.FAILED,
                    "execution_time": 0,
                    "error_message": str(e)
                }]
            }
    
    async def _run_e2e_tests(self, suite_name: str, tenant_id: str) -> Dict[str, Any]:
        """Run end-to-end tests"""
        
        # Simulate E2E test execution
        await asyncio.sleep(2)  # Simulate test execution time
        
        # Mock E2E test results
        test_scenarios = [
            "user_registration_flow",
            "customer_creation_flow",
            "order_processing_flow",
            "payment_processing_flow",
            "report_generation_flow"
        ]
        
        total_tests = len(test_scenarios)
        passed_tests = total_tests - 1  # Simulate one failure
        failed_tests = 1
        
        test_results = []
        if failed_tests > 0:
            test_results.append({
                "name": "order_processing_flow",
                "status": TestStatus.FAILED,
                "execution_time": 1.5,
                "error_message": "Order validation failed"
            })
        
        return {
            "success": failed_tests == 0,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "execution_time": 2.0,
            "test_results": test_results
        }
    
    async def _run_performance_tests(self, suite_name: str, tenant_id: str) -> Dict[str, Any]:
        """Run performance tests"""
        
        # Simulate performance test execution
        await asyncio.sleep(3)  # Simulate test execution time
        
        # Mock performance test results
        performance_metrics = {
            "response_time_avg": 150,  # ms
            "response_time_p95": 300,  # ms
            "throughput": 1000,  # requests/second
            "error_rate": 0.01,  # 1%
            "cpu_usage": 45,  # percentage
            "memory_usage": 60  # percentage
        }
        
        # Performance thresholds
        thresholds = {
            "response_time_avg": 200,  # ms
            "response_time_p95": 500,  # ms
            "throughput": 500,  # requests/second
            "error_rate": 0.05,  # 5%
            "cpu_usage": 80,  # percentage
            "memory_usage": 85  # percentage
        }
        
        # Check if performance meets thresholds
        performance_issues = []
        for metric, value in performance_metrics.items():
            if metric in thresholds:
                if metric.startswith("response_time") and value > thresholds[metric]:
                    performance_issues.append(f"{metric} exceeds threshold")
                elif metric == "throughput" and value < thresholds[metric]:
                    performance_issues.append(f"{metric} below threshold")
                elif metric in ["error_rate", "cpu_usage", "memory_usage"] and value > thresholds[metric]:
                    performance_issues.append(f"{metric} exceeds threshold")
        
        total_tests = len(performance_metrics)
        passed_tests = total_tests - len(performance_issues)
        failed_tests = len(performance_issues)
        
        test_results = []
        for issue in performance_issues:
            test_results.append({
                "name": f"performance_{issue}",
                "status": TestStatus.FAILED,
                "execution_time": 0.1,
                "error_message": issue
            })
        
        return {
            "success": len(performance_issues) == 0,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "execution_time": 3.0,
            "test_results": test_results,
            "performance_metrics": performance_metrics
        }
    
    async def _run_security_tests(self, suite_name: str, tenant_id: str) -> Dict[str, Any]:
        """Run security tests"""
        
        # Simulate security test execution
        await asyncio.sleep(4)  # Simulate test execution time
        
        # Mock security test results
        security_tests = [
            {"name": "sql_injection_test", "status": TestStatus.PASSED},
            {"name": "xss_protection_test", "status": TestStatus.PASSED},
            {"name": "authentication_bypass_test", "status": TestStatus.PASSED},
            {"name": "authorization_test", "status": TestStatus.FAILED},
            {"name": "input_validation_test", "status": TestStatus.PASSED},
            {"name": "rate_limiting_test", "status": TestStatus.PASSED}
        ]
        
        total_tests = len(security_tests)
        passed_tests = len([t for t in security_tests if t["status"] == TestStatus.PASSED])
        failed_tests = len([t for t in security_tests if t["status"] == TestStatus.FAILED])
        
        test_results = []
        for test in security_tests:
            if test["status"] == TestStatus.FAILED:
                test_results.append({
                    "name": test["name"],
                    "status": TestStatus.FAILED,
                    "execution_time": 0.5,
                    "error_message": f"Security test {test['name']} failed"
                })
        
        return {
            "success": failed_tests == 0,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "execution_time": 4.0,
            "test_results": test_results
        }
    
    async def check_quality_gates(self, tenant_id: str) -> Dict[str, Any]:
        """Check all quality gates"""
        
        # Get active quality gates
        gates = [
            gate for gate in quality_gates_db.values()
            if gate["tenant_id"] == tenant_id and gate["is_active"]
        ]
        
        gate_results = {}
        overall_passed = True
        
        for gate in gates:
            gate_result = await self._evaluate_quality_gate(gate)
            gate_results[gate["gate_type"]] = gate_result
            
            if not gate_result["passed"]:
                overall_passed = False
        
        return {
            "overall_passed": overall_passed,
            "gate_results": gate_results,
            "evaluated_at": datetime.now()
        }
    
    async def _evaluate_quality_gate(self, gate: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate individual quality gate"""
        
        gate_type = gate["gate_type"]
        threshold = gate["threshold_value"]
        
        if gate_type == QualityGate.COVERAGE:
            # Get coverage from test results
            coverage = await self._calculate_code_coverage()
            passed = coverage >= threshold
            return {
                "gate_name": gate["name"],
                "gate_type": gate_type,
                "threshold": threshold,
                "current_value": coverage,
                "passed": passed,
                "status": "passed" if passed else "failed"
            }
        
        elif gate_type == QualityGate.SECURITY:
            # Get security scan results
            security_score = await self._get_security_score()
            passed = security_score >= threshold
            return {
                "gate_name": gate["name"],
                "gate_type": gate_type,
                "threshold": threshold,
                "current_value": security_score,
                "passed": passed,
                "status": "passed" if passed else "failed"
            }
        
        elif gate_type == QualityGate.PERFORMANCE:
            # Get performance metrics
            performance_score = await self._get_performance_score()
            passed = performance_score >= threshold
            return {
                "gate_name": gate["name"],
                "gate_type": gate_type,
                "threshold": threshold,
                "current_value": performance_score,
                "passed": passed,
                "status": "passed" if passed else "failed"
            }
        
        elif gate_type == QualityGate.CODE_QUALITY:
            # Get code quality metrics
            quality_score = await self._get_code_quality_score()
            passed = quality_score >= threshold
            return {
                "gate_name": gate["name"],
                "gate_type": gate_type,
                "threshold": threshold,
                "current_value": quality_score,
                "passed": passed,
                "status": "passed" if passed else "failed"
            }
        
        else:
            return {
                "gate_name": gate["name"],
                "gate_type": gate_type,
                "threshold": threshold,
                "current_value": 0,
                "passed": False,
                "status": "unknown"
            }
    
    async def _calculate_code_coverage(self) -> float:
        """Calculate code coverage percentage"""
        
        # Mock coverage calculation
        # In real implementation, parse coverage XML files
        return 85.5  # 85.5% coverage
    
    async def _get_security_score(self) -> float:
        """Get security scan score"""
        
        # Mock security score
        # In real implementation, get from security scan results
        return 92.0  # 92% security score
    
    async def _get_performance_score(self) -> float:
        """Get performance score"""
        
        # Mock performance score
        # In real implementation, calculate from performance test results
        return 88.0  # 88% performance score
    
    async def _get_code_quality_score(self) -> float:
        """Get code quality score"""
        
        # Mock code quality score
        # In real implementation, get from linting and static analysis
        return 90.0  # 90% code quality score
    
    async def generate_test_report(
        self,
        tenant_id: str,
        report_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        
        # Get all test suites for tenant
        tenant_suites = [
            suite for suite in test_suites_db.values()
            if suite["tenant_id"] == tenant_id
        ]
        
        # Get all test results for tenant
        tenant_results = [
            result for result in test_results_db.values()
            if result["tenant_id"] == tenant_id
        ]
        
        # Calculate summary statistics
        total_suites = len(tenant_suites)
        passed_suites = len([s for s in tenant_suites if s["status"] == TestStatus.PASSED])
        failed_suites = len([s for s in tenant_suites if s["status"] == TestStatus.FAILED])
        
        total_tests = sum(suite["tests_count"] for suite in tenant_suites)
        passed_tests = sum(suite["passed_count"] for suite in tenant_suites)
        failed_tests = sum(suite["failed_count"] for suite in tenant_suites)
        
        # Calculate quality score
        quality_score = 0
        if total_tests > 0:
            pass_rate = (passed_tests / total_tests) * 100
            quality_score = min(100, pass_rate)
        
        # Get coverage
        coverage = await self._calculate_code_coverage()
        
        # Create report
        report_id = str(uuid.uuid4())
        report = {
            "id": report_id,
            "tenant_id": tenant_id,
            "report_type": report_type,
            "period_start": datetime.now() - timedelta(days=1),
            "period_end": datetime.now(),
            "total_suites": total_suites,
            "passed_suites": passed_suites,
            "failed_suites": failed_suites,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "coverage_percentage": coverage,
            "quality_score": quality_score,
            "generated_at": datetime.now()
        }
        
        test_reports_db[report_id] = report
        
        return report

# Initialize testing service
testing_service = TestingService()

# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Testing & Quality Assurance Service")
    await initialize_sample_data()
    yield
    logger.info("Shutting down Testing & Quality Assurance Service")

app = FastAPI(
    title="Testing & Quality Assurance Service",
    description="Comprehensive testing framework and quality assurance system",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize sample data
async def initialize_sample_data():
    """Initialize sample testing data"""
    tenant_id = str(uuid.uuid4())
    
    # Sample quality gates
    gates = [
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "gate_type": QualityGate.COVERAGE,
            "name": "Code Coverage Gate",
            "threshold_value": 80.0,
            "current_value": 85.5,
            "status": "passed",
            "description": "Minimum 80% code coverage required",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "gate_type": QualityGate.SECURITY,
            "name": "Security Scan Gate",
            "threshold_value": 90.0,
            "current_value": 92.0,
            "status": "passed",
            "description": "Minimum 90% security score required",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "gate_type": QualityGate.PERFORMANCE,
            "name": "Performance Gate",
            "threshold_value": 85.0,
            "current_value": 88.0,
            "status": "passed",
            "description": "Minimum 85% performance score required",
            "is_active": True,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
    ]
    
    for gate in gates:
        quality_gates_db[gate["id"]] = gate

# API Endpoints

@app.get("/")
async def root():
    """Testing service overview"""
    return {
        "service": "Testing & Quality Assurance Service",
        "version": "1.0.0",
        "capabilities": [
            "Unit testing",
            "Integration testing",
            "End-to-end testing",
            "Performance testing",
            "Security testing",
            "Quality gates",
            "Test reporting"
        ],
        "timestamp": datetime.now()
    }

@app.get("/health")
async def health_check():
    """Testing service health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "test_suites": len(test_suites_db),
        "test_results": len(test_results_db),
        "quality_gates": len(quality_gates_db),
        "test_reports": len(test_reports_db)
    }

@app.post("/testing/suites", response_model=TestSuite)
async def create_test_suite(suite_data: TestSuiteCreate):
    """Create new test suite"""
    suite_id = str(uuid.uuid4())
    suite = {
        "id": suite_id,
        "tenant_id": suite_data.tenant_id,
        "name": suite_data.name,
        "test_type": suite_data.test_type,
        "description": suite_data.description,
        "tests_count": suite_data.tests_count,
        "status": TestStatus.PENDING,
        "created_at": datetime.now()
    }
    
    test_suites_db[suite_id] = suite
    logger.info(f"Test suite created: {suite_data.name}")
    
    return TestSuite(**suite)

@app.post("/testing/suites/{suite_id}/run")
async def run_test_suite(
    suite_id: str,
    tenant_id: str = Query(...)
):
    """Run a test suite"""
    
    if suite_id not in test_suites_db:
        raise HTTPException(status_code=404, detail="Test suite not found")
    
    suite = test_suites_db[suite_id]
    
    result = await testing_service.run_test_suite(
        suite["name"],
        suite["test_type"],
        tenant_id
    )
    
    return result

@app.get("/testing/suites")
async def list_test_suites(
    tenant_id: str = Query(...),
    test_type: Optional[TestType] = None
):
    """List test suites"""
    suites = [
        TestSuite(**suite)
        for suite in test_suites_db.values()
        if suite["tenant_id"] == tenant_id
    ]
    
    if test_type:
        suites = [s for s in suites if s.test_type == test_type]
    
    return {"test_suites": suites}

@app.get("/testing/results")
async def list_test_results(
    tenant_id: str = Query(...),
    suite_id: Optional[str] = None,
    status: Optional[TestStatus] = None
):
    """List test results"""
    results = [
        TestResult(**result)
        for result in test_results_db.values()
        if result["tenant_id"] == tenant_id
    ]
    
    if suite_id:
        results = [r for r in results if r.test_suite_id == suite_id]
    
    if status:
        results = [r for r in results if r.status == status]
    
    return {"test_results": results}

@app.post("/testing/quality-gates", response_model=QualityGate)
async def create_quality_gate(gate_data: QualityGateCreate):
    """Create quality gate"""
    gate_id = str(uuid.uuid4())
    gate = {
        "id": gate_id,
        "tenant_id": gate_data.tenant_id,
        "gate_type": gate_data.gate_type,
        "name": gate_data.name,
        "threshold_value": gate_data.threshold_value,
        "current_value": 0.0,
        "status": "pending",
        "description": gate_data.description,
        "is_active": True,
        "created_at": datetime.now(),
        "updated_at": datetime.now()
    }
    
    quality_gates_db[gate_id] = gate
    logger.info(f"Quality gate created: {gate_data.name}")
    
    return QualityGate(**gate)

@app.get("/testing/quality-gates")
async def list_quality_gates(tenant_id: str = Query(...)):
    """List quality gates"""
    gates = [
        QualityGate(**gate)
        for gate in quality_gates_db.values()
        if gate["tenant_id"] == tenant_id
    ]
    
    return {"quality_gates": gates}

@app.post("/testing/quality-gates/check")
async def check_quality_gates(tenant_id: str = Query(...)):
    """Check all quality gates"""
    result = await testing_service.check_quality_gates(tenant_id)
    return result

@app.post("/testing/reports", response_model=TestReport)
async def generate_test_report(report_data: TestReportCreate):
    """Generate test report"""
    report = await testing_service.generate_test_report(
        report_data.tenant_id,
        report_data.report_type
    )
    
    return TestReport(**report)

@app.get("/testing/reports")
async def list_test_reports(
    tenant_id: str = Query(...),
    report_type: Optional[str] = None
):
    """List test reports"""
    reports = [
        TestReport(**report)
        for report in test_reports_db.values()
        if report["tenant_id"] == tenant_id
    ]
    
    if report_type:
        reports = [r for r in reports if r.report_type == report_type]
    
    return {"test_reports": reports}

@app.get("/testing/analytics")
async def get_testing_analytics(tenant_id: str = Query(...)):
    """Get testing analytics"""
    
    # Get test suites for tenant
    tenant_suites = [
        suite for suite in test_suites_db.values()
        if suite["tenant_id"] == tenant_id
    ]
    
    # Calculate analytics
    suite_stats = {}
    for suite in tenant_suites:
        suite_type = suite["test_type"]
        if suite_type not in suite_stats:
            suite_stats[suite_type] = {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "avg_execution_time": 0
            }
        
        suite_stats[suite_type]["total"] += 1
        if suite["status"] == TestStatus.PASSED:
            suite_stats[suite_type]["passed"] += 1
        elif suite["status"] == TestStatus.FAILED:
            suite_stats[suite_type]["failed"] += 1
        
        if suite["execution_time"]:
            suite_stats[suite_type]["avg_execution_time"] += suite["execution_time"]
    
    # Calculate averages
    for suite_type in suite_stats:
        if suite_stats[suite_type]["total"] > 0:
            suite_stats[suite_type]["avg_execution_time"] /= suite_stats[suite_type]["total"]
    
    # Quality gate status
    quality_gates = [
        gate for gate in quality_gates_db.values()
        if gate["tenant_id"] == tenant_id and gate["is_active"]
    ]
    
    gate_status = {}
    for gate in quality_gates:
        gate_type = gate["gate_type"]
        if gate_type not in gate_status:
            gate_status[gate_type] = {"passed": 0, "failed": 0}
        
        if gate["status"] == "passed":
            gate_status[gate_type]["passed"] += 1
        else:
            gate_status[gate_type]["failed"] += 1
    
    return {
        "tenant_id": tenant_id,
        "suite_statistics": suite_stats,
        "quality_gate_status": gate_status,
        "overall_health": "healthy" if all(g["passed"] > g["failed"] for g in gate_status.values()) else "needs_attention",
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
