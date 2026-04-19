"""
Day 055 Solution: Advanced API Testing Framework
Demonstrates comprehensive API testing framework with automated test generation and execution.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Testing Framework",
    description="Comprehensive API testing framework with automated test generation and execution demonstration",
    version="1.0.0"
)

# Enums
class TestType(str, Enum):
    UNIT = "unit"
    INTEGRATION = "integration"
    END_TO_END = "end_to_end"
    PERFORMANCE = "performance"
    SECURITY = "security"
    CONTRACT = "contract"

class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"

class AssertionType(str, Enum):
    STATUS_CODE = "status_code"
    RESPONSE_TIME = "response_time"
    RESPONSE_BODY = "response_body"
    RESPONSE_HEADERS = "response_headers"
    JSON_SCHEMA = "json_schema"
    REGEX_MATCH = "regex_match"

# Models
class TestAssertion(BaseModel):
    type: AssertionType
    expected: Any
    operator: str = "equals"  # equals, not_equals, contains, greater_than, less_than
    path: Optional[str] = None  # JSONPath for response body assertions
    description: str

class TestCase(BaseModel):
    id: str
    name: str
    description: str
    test_type: TestType
    endpoint: str
    method: str
    headers: Dict[str, str] = {}
    request_body: Optional[Dict[str, Any]] = None
    query_params: Dict[str, Any] = {}
    path_params: Dict[str, str] = {}
    assertions: List[TestAssertion] = []
    setup_script: Optional[str] = None
    teardown_script: Optional[str] = None
    timeout_ms: int = 30000
    tags: List[str] = []

class TestExecution(BaseModel):
    id: str
    test_case_id: str
    status: TestStatus = TestStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_ms: Optional[float] = None
    request: Dict[str, Any]
    response: Optional[Dict[str, Any]] = None
    assertion_results: List[Dict[str, Any]] = []
    error_message: Optional[str] = None
    logs: List[str] = []

class TestSuite(BaseModel):
    id: str
    name: str
    description: str
    test_cases: List[str] = []
    setup_script: Optional[str] = None
    teardown_script: Optional[str] = None
    parallel_execution: bool = False
    created_at: datetime = Field(default_factory=datetime.now)

class TestReport(BaseModel):
    id: str
    suite_id: str
    test_run_id: str
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    total_tests: int
    passed_tests: int
    failed_tests: int
    skipped_tests: int
    error_tests: int
    total_duration_ms: float
    test_results: List[TestExecution] = []
    summary: Dict[str, Any] = {}

# Test Framework
class TestFramework:
    def __init__(self):
        self.test_cases = {}
        self.test_suites = {}
        self.test_executions = {}
        self.test_reports = {}
        self.next_case_id = 1
        self.next_suite_id = 1
        self.next_execution_id = 1
        self.next_report_id = 1
    
    def create_test_case(self, name: str, description: str, test_type: TestType,
                        endpoint: str, method: str, headers: Dict[str, str] = None,
                        request_body: Dict[str, Any] = None, query_params: Dict[str, Any] = None,
                        path_params: Dict[str, str] = None, assertions: List[TestAssertion] = None,
                        setup_script: str = None, teardown_script: str = None,
                        timeout_ms: int = 30000, tags: List[str] = None) -> str:
        """Create a test case"""
        case_id = f"case_{self.next_case_id:06d}"
        self.next_case_id += 1
        
        test_case = TestCase(
            id=case_id,
            name=name,
            description=description,
            test_type=test_type,
            endpoint=endpoint,
            method=method.upper(),
            headers=headers or {},
            request_body=request_body,
            query_params=query_params or {},
            path_params=path_params or {},
            assertions=assertions or [],
            setup_script=setup_script,
            teardown_script=teardown_script,
            timeout_ms=timeout_ms,
            tags=tags or []
        )
        
        self.test_cases[case_id] = test_case
        return case_id
    
    def create_test_suite(self, name: str, description: str, test_case_ids: List[str],
                         setup_script: str = None, teardown_script: str = None,
                         parallel_execution: bool = False) -> str:
        """Create a test suite"""
        suite_id = f"suite_{self.next_suite_id:06d}"
        self.next_suite_id += 1
        
        test_suite = TestSuite(
            id=suite_id,
            name=name,
            description=description,
            test_cases=test_case_ids,
            setup_script=setup_script,
            teardown_script=teardown_script,
            parallel_execution=parallel_execution
        )
        
        self.test_suites[suite_id] = test_suite
        return suite_id
    
    async def execute_test_case(self, test_case_id: str) -> TestExecution:
        """Execute a single test case"""
        if test_case_id not in self.test_cases:
            raise ValueError(f"Test case {test_case_id} not found")
        
        test_case = self.test_cases[test_case_id]
        
        execution_id = f"exec_{self.next_execution_id:06d}"
        self.next_execution_id += 1
        
        execution = TestExecution(
            id=execution_id,
            test_case_id=test_case_id,
            status=TestStatus.RUNNING,
            started_at=datetime.now(),
            request={
                "method": test_case.method,
                "endpoint": test_case.endpoint,
                "headers": test_case.headers,
                "query_params": test_case.query_params,
                "path_params": test_case.path_params,
                "body": test_case.request_body
            },
            logs=[]
        )
        
        self.test_executions[execution_id] = execution
        
        try:
            # Execute setup script if present
            if test_case.setup_script:
                await self._execute_script(test_case.setup_script, execution)
            
            # Simulate HTTP request
            await self._simulate_http_request(execution)
            
            # Execute assertions
            await self._execute_assertions(test_case, execution)
            
            # Determine final status
            failed_assertions = [a for a in execution.assertion_results if not a["passed"]]
            
            if failed_assertions:
                execution.status = TestStatus.FAILED
                execution.error_message = f"Failed assertions: {len(failed_assertions)}"
            else:
                execution.status = TestStatus.PASSED
            
            # Execute teardown script if present
            if test_case.teardown_script:
                await self._execute_script(test_case.teardown_script, execution)
            
        except Exception as e:
            execution.status = TestStatus.ERROR
            execution.error_message = str(e)
            execution.logs.append(f"Error: {str(e)}")
        
        finally:
            execution.completed_at = datetime.now()
            if execution.started_at:
                execution.duration_ms = (execution.completed_at - execution.started_at).total_seconds() * 1000
        
        return execution
    
    async def _execute_script(self, script: str, execution: TestExecution):
        """Execute setup/teardown script"""
        # Simulate script execution
        execution.logs.append(f"Executing script: {script[:50]}...")
        await asyncio.sleep(0.01)  # Simulate script execution time
        execution.logs.append("Script execution completed")
    
    async def _simulate_http_request(self, execution: TestExecution):
        """Simulate HTTP request"""
        test_case = self.test_cases[execution.test_case_id]
        
        # Simulate network delay
        await asyncio.sleep(0.1)
        
        # Generate mock response based on endpoint and method
        response = self._generate_mock_response(test_case)
        
        execution.response = response
        execution.logs.append(f"HTTP {test_case.method} {test_case.endpoint} - {response.get('status_code', 200)}")
    
    def _generate_mock_response(self, test_case: TestCase) -> Dict[str, Any]:
        """Generate mock response for test case"""
        endpoint = test_case.endpoint.lower()
        method = test_case.method.upper()
        
        # Default response
        response = {
            "status_code": 200,
            "headers": {"content-type": "application/json"},
            "body": {},
            "response_time_ms": 150
        }
        
        # Generate response based on endpoint
        if "users" in endpoint:
            if method == "GET":
                if "{user_id}" in endpoint:
                    response["body"] = {
                        "id": 1,
                        "username": "testuser",
                        "email": "test@example.com"
                    }
                else:
                    response["body"] = {
                        "users": [
                            {"id": 1, "username": "user1", "email": "user1@example.com"},
                            {"id": 2, "username": "user2", "email": "user2@example.com"}
                        ],
                        "total": 2
                    }
            elif method == "POST":
                response["status_code"] = 201
                response["body"] = {
                    "id": 3,
                    "username": test_case.request_body.get("username", "newuser"),
                    "email": test_case.request_body.get("email", "new@example.com"),
                    "created_at": datetime.now().isoformat()
                }
        
        elif "products" in endpoint:
            if method == "GET":
                response["body"] = {
                    "products": [
                        {"id": 1, "name": "Product 1", "price": 99.99},
                        {"id": 2, "name": "Product 2", "price": 149.99}
                    ]
                }
        
        # Add error cases
        if "invalid" in endpoint or method == "DELETE":
            response["status_code"] = 404
            response["body"] = {"error": "Not found"}
        
        return response
    
    async def _execute_assertions(self, test_case: TestCase, execution: TestExecution):
        """Execute test assertions"""
        response = execution.response
        
        for assertion in test_case.assertions:
            result = await self._evaluate_assertion(assertion, response)
            execution.assertion_results.append(result)
            
            if not result["passed"]:
                execution.logs.append(f"Assertion failed: {assertion.description}")
            else:
                execution.logs.append(f"Assertion passed: {assertion.description}")
    
    async def _evaluate_assertion(self, assertion: TestAssertion, response: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a single assertion"""
        result = {
            "type": assertion.type,
            "description": assertion.description,
            "passed": False,
            "expected": assertion.expected,
            "actual": None,
            "error": None
        }
        
        try:
            if assertion.type == AssertionType.STATUS_CODE:
                actual = response.get("status_code")
                result["actual"] = actual
                result["passed"] = self._compare_values(actual, assertion.expected, assertion.operator)
            
            elif assertion.type == AssertionType.RESPONSE_TIME:
                actual = response.get("response_time_ms", 0)
                result["actual"] = actual
                result["passed"] = self._compare_values(actual, assertion.expected, assertion.operator)
            
            elif assertion.type == AssertionType.RESPONSE_BODY:
                actual = response.get("body", {})
                result["actual"] = actual
                
                if assertion.path:
                    # Navigate JSON path
                    actual = self._navigate_json_path(actual, assertion.path)
                    result["actual"] = actual
                
                result["passed"] = self._compare_values(actual, assertion.expected, assertion.operator)
            
            elif assertion.type == AssertionType.RESPONSE_HEADERS:
                actual = response.get("headers", {})
                result["actual"] = actual
                if isinstance(assertion.expected, dict):
                    result["passed"] = all(actual.get(k) == v for k, v in assertion.expected.items())
                else:
                    result["passed"] = assertion.expected in actual.values()
            
            elif assertion.type == AssertionType.JSON_SCHEMA:
                # Simplified schema validation
                actual = response.get("body", {})
                result["actual"] = "schema_validation"
                result["passed"] = self._validate_json_schema(actual, assertion.expected)
            
            elif assertion.type == AssertionType.REGEX_MATCH:
                actual = str(response.get("body", {}))
                result["actual"] = actual
                import re
                result["passed"] = bool(re.search(assertion.expected, actual))
        
        except Exception as e:
            result["error"] = str(e)
            result["passed"] = False
        
        return result
    
    def _compare_values(self, actual: Any, expected: Any, operator: str) -> bool:
        """Compare values based on operator"""
        if operator == "equals":
            return actual == expected
        elif operator == "not_equals":
            return actual != expected
        elif operator == "contains":
            return expected in str(actual)
        elif operator == "greater_than":
            return actual > expected
        elif operator == "less_than":
            return actual < expected
        else:
            return actual == expected
    
    def _navigate_json_path(self, data: Dict[str, Any], path: str) -> Any:
        """Navigate JSON path in response body"""
        keys = path.split(".")
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and key.isdigit():
                index = int(key)
                if 0 <= index < len(current):
                    current = current[index]
                else:
                    return None
            else:
                return None
        
        return current
    
    def _validate_json_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> bool:
        """Simplified JSON schema validation"""
        # In real implementation, use jsonschema library
        required_fields = schema.get("required", [])
        
        for field in required_fields:
            if field not in data:
                return False
        
        return True
    
    async def execute_test_suite(self, suite_id: str) -> TestReport:
        """Execute an entire test suite"""
        if suite_id not in self.test_suites:
            raise ValueError(f"Test suite {suite_id} not found")
        
        suite = self.test_suites[suite_id]
        
        report_id = f"report_{self.next_report_id:06d}"
        self.next_report_id += 1
        
        report = TestReport(
            id=report_id,
            suite_id=suite_id,
            test_run_id=f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            total_tests=len(suite.test_cases),
            passed_tests=0,
            failed_tests=0,
            skipped_tests=0,
            error_tests=0,
            total_duration_ms=0
        )
        
        start_time = datetime.now()
        
        # Execute setup script
        if suite.setup_script:
            # Simulate suite setup
            await asyncio.sleep(0.01)
        
        # Execute test cases
        if suite.parallel_execution:
            # Parallel execution
            tasks = []
            for test_case_id in suite.test_cases:
                if test_case_id in self.test_cases:
                    tasks.append(self.execute_test_case(test_case_id))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Exception):
                    # Handle exception
                    error_execution = TestExecution(
                        id=f"error_{len(report.test_results)}",
                        test_case_id="unknown",
                        status=TestStatus.ERROR,
                        error_message=str(result)
                    )
                    report.test_results.append(error_execution)
                    report.error_tests += 1
                else:
                    report.test_results.append(result)
                    self._update_report_counts(report, result)
        else:
            # Sequential execution
            for test_case_id in suite.test_cases:
                if test_case_id in self.test_cases:
                    try:
                        execution = await self.execute_test_case(test_case_id)
                        report.test_results.append(execution)
                        self._update_report_counts(report, execution)
                    except Exception as e:
                        error_execution = TestExecution(
                            id=f"error_{len(report.test_results)}",
                            test_case_id=test_case_id,
                            status=TestStatus.ERROR,
                            error_message=str(e)
                        )
                        report.test_results.append(error_execution)
                        report.error_tests += 1
        
        # Execute teardown script
        if suite.teardown_script:
            # Simulate suite teardown
            await asyncio.sleep(0.01)
        
        # Finalize report
        end_time = datetime.now()
        report.completed_at = end_time
        report.total_duration_ms = (end_time - start_time).total_seconds() * 1000
        
        # Generate summary
        report.summary = self._generate_report_summary(report)
        
        self.test_reports[report_id] = report
        return report
    
    def _update_report_counts(self, report: TestReport, execution: TestExecution):
        """Update report counts based on execution status"""
        if execution.status == TestStatus.PASSED:
            report.passed_tests += 1
        elif execution.status == TestStatus.FAILED:
            report.failed_tests += 1
        elif execution.status == TestStatus.SKIPPED:
            report.skipped_tests += 1
        elif execution.status == TestStatus.ERROR:
            report.error_tests += 1
    
    def _generate_report_summary(self, report: TestReport) -> Dict[str, Any]:
        """Generate report summary"""
        success_rate = (report.passed_tests / report.total_tests * 100) if report.total_tests > 0 else 0
        
        return {
            "success_rate_percent": success_rate,
            "average_duration_ms": report.total_duration_ms / report.total_tests if report.total_tests > 0 else 0,
            "slowest_test_ms": max([e.duration_ms or 0 for e in report.test_results]) if report.test_results else 0,
            "fastest_test_ms": min([e.duration_ms or 0 for e in report.test_results]) if report.test_results else 0,
            "status": "PASSED" if report.failed_tests == 0 and report.error_tests == 0 else "FAILED"
        }
    
    def get_test_case(self, case_id: str) -> Optional[TestCase]:
        """Get test case by ID"""
        return self.test_cases.get(case_id)
    
    def get_test_suite(self, suite_id: str) -> Optional[TestSuite]:
        """Get test suite by ID"""
        return self.test_suites.get(suite_id)
    
    def get_test_report(self, report_id: str) -> Optional[TestReport]:
        """Get test report by ID"""
        return self.test_reports.get(report_id)

# Initialize test framework
test_framework = TestFramework()

# Create sample test cases
test_framework.create_test_case(
    "Get Users List",
    "Test getting list of users",
    TestType.INTEGRATION,
    "/users",
    "GET",
    assertions=[
        TestAssertion(
            type=AssertionType.STATUS_CODE,
            expected=200,
            description="Status code should be 200"
        ),
        TestAssertion(
            type=AssertionType.RESPONSE_BODY,
            expected="users",
            operator="contains",
            path="",
            description="Response should contain users array"
        ),
        TestAssertion(
            type=AssertionType.RESPONSE_TIME,
            expected=1000,
            operator="less_than",
            description="Response time should be less than 1000ms"
        )
    ],
    tags=["users", "smoke"]
)

test_framework.create_test_case(
    "Create User",
    "Test creating a new user",
    TestType.INTEGRATION,
    "/users",
    "POST",
    request_body={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    },
    assertions=[
        TestAssertion(
            type=AssertionType.STATUS_CODE,
            expected=201,
            description="Status code should be 201"
        ),
        TestAssertion(
            type=AssertionType.RESPONSE_BODY,
            expected="testuser",
            operator="contains",
            path="username",
            description="Response should contain created username"
        )
    ],
    tags=["users", "crud"]
)

# API Endpoints
@app.post("/test-cases")
async def create_test_case(name: str, description: str, test_type: TestType,
                        endpoint: str, method: str, headers: Dict[str, str] = None,
                        request_body: Dict[str, Any] = None, query_params: Dict[str, Any] = None,
                        path_params: Dict[str, str] = None, assertions: List[Dict[str, Any]] = None,
                        timeout_ms: int = 30000, tags: List[str] = None):
    """Create a test case"""
    # Convert assertion dicts to TestAssertion objects
    assertion_objects = []
    if assertions:
        for assertion_data in assertions:
            assertion_objects.append(TestAssertion(**assertion_data))
    
    case_id = test_framework.create_test_case(
        name, description, test_type, endpoint, method, headers,
        request_body, query_params, path_params, assertion_objects,
        timeout_ms=timeout_ms, tags=tags
    )
    
    return {"test_case_id": case_id, "message": "Test case created successfully"}

@app.get("/test-cases")
async def list_test_cases(test_type: Optional[TestType] = None, tags: Optional[List[str]] = None):
    """List test cases with optional filtering"""
    cases = list(test_framework.test_cases.values())
    
    if test_type:
        cases = [c for c in cases if c.test_type == test_type]
    
    if tags:
        cases = [c for c in cases if any(tag in c.tags for tag in tags)]
    
    return {"test_cases": [case.dict() for case in cases]}

@app.post("/test-suites")
async def create_test_suite(name: str, description: str, test_case_ids: List[str],
                         parallel_execution: bool = False):
    """Create a test suite"""
    suite_id = test_framework.create_test_suite(
        name, description, test_case_ids, parallel_execution=parallel_execution
    )
    return {"test_suite_id": suite_id, "message": "Test suite created successfully"}

@app.get("/test-suites")
async def list_test_suites():
    """List all test suites"""
    suites = list(test_framework.test_suites.values())
    return {"test_suites": [suite.dict() for suite in suites]}

@app.post("/test-cases/{case_id}/execute")
async def execute_test_case(case_id: str):
    """Execute a single test case"""
    execution = await test_framework.execute_test_case(case_id)
    return execution.dict()

@app.post("/test-suites/{suite_id}/execute")
async def execute_test_suite(suite_id: str):
    """Execute a test suite"""
    report = await test_framework.execute_test_suite(suite_id)
    return report.dict()

@app.get("/test-reports/{report_id}")
async def get_test_report(report_id: str):
    """Get test report by ID"""
    report = test_framework.get_test_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Test report not found")
    
    return report.dict()

# Demo endpoints
@app.post("/demo/create-comprehensive-tests")
async def create_comprehensive_tests():
    """Create comprehensive test cases for demonstration"""
    
    test_case_ids = []
    
    # User management tests
    user_tests = [
        {
            "name": "Get User by ID",
            "description": "Test getting a specific user",
            "test_type": TestType.INTEGRATION,
            "endpoint": "/users/{user_id}",
            "method": "GET",
            "path_params": {"user_id": "1"},
            "assertions": [
                {"type": "status_code", "expected": 200, "description": "Status code should be 200"},
                {"type": "response_body", "expected": "username", "operator": "contains", "path": "", "description": "Should contain username"}
            ]
        },
        {
            "name": "Update User",
            "description": "Test updating user information",
            "test_type": TestType.INTEGRATION,
            "endpoint": "/users/{user_id}",
            "method": "PUT",
            "path_params": {"user_id": "1"},
            "request_body": {"username": "updateduser"},
            "assertions": [
                {"type": "status_code", "expected": 200, "description": "Status code should be 200"}
            ]
        }
    ]
    
    for test_data in user_tests:
        case_id = await create_test_case(**test_data)
        test_case_ids.append(case_id)
    
    # Performance tests
    perf_tests = [
        {
            "name": "Users List Performance",
            "description": "Test users list endpoint performance",
            "test_type": TestType.PERFORMANCE,
            "endpoint": "/users",
            "method": "GET",
            "assertions": [
                {"type": "response_time", "expected": 500, "operator": "less_than", "description": "Response time < 500ms"},
                {"type": "status_code", "expected": 200, "description": "Status code should be 200"}
            ]
        }
    ]
    
    for test_data in perf_tests:
        case_id = await create_test_case(**test_data)
        test_case_ids.append(case_id)
    
    return {
        "message": f"Created {len(test_case_ids)} comprehensive test cases",
        "test_case_ids": test_case_ids,
        "test_types": {
            "integration": len([t for t in test_case_ids if test_framework.get_test_case(t).test_type == TestType.INTEGRATION]),
            "performance": len([t for t in test_case_ids if test_framework.get_test_case(t).test_type == TestType.PERFORMANCE])
        }
    }

@app.post("/demo/run-smoke-tests")
async def run_smoke_tests():
    """Run smoke tests to verify basic functionality"""
    
    # Create smoke test suite
    smoke_case_ids = []
    
    # Get existing test cases tagged as smoke
    for case in test_framework.test_cases.values():
        if "smoke" in case.tags:
            smoke_case_ids.append(case.id)
    
    if not smoke_case_ids:
        # Create basic smoke tests if none exist
        smoke_case_ids.append(await create_test_case(
            "API Health Check",
            "Verify API is responding",
            TestType.SMOKE,
            "/health",
            "GET",
            assertions=[
                {"type": "status_code", "expected": 200, "description": "Health check should return 200"}
            ]
        ))
    
    # Create and execute smoke test suite
    suite_id = await create_test_suite(
        "Smoke Tests",
        "Basic functionality verification tests",
        smoke_case_ids,
        parallel_execution=True
    )
    
    # Execute the suite
    report = await test_framework.execute_test_suite(suite_id)
    
    return {
        "message": "Smoke tests completed",
        "suite_id": suite_id,
        "report": report.dict(),
        "summary": {
            "total_tests": report.total_tests,
            "passed": report.passed_tests,
            "failed": report.failed_tests,
            "success_rate": report.summary.get("success_rate_percent", 0),
            "status": report.summary.get("status", "UNKNOWN")
        }
    }

@app.post("/demo/generate-test-report")
async def generate_test_report():
    """Generate comprehensive test report"""
    
    # Get all test cases
    all_cases = list(test_framework.test_cases.keys())
    
    if not all_cases:
        # Create sample tests first
        await create_comprehensive_tests()
        all_cases = list(test_framework.test_cases.keys())
    
    # Create comprehensive test suite
    suite_id = await create_test_suite(
        "Comprehensive Test Suite",
        "Full test suite covering all functionality",
        all_cases,
        parallel_execution=False
    )
    
    # Execute the suite
    report = await test_framework.execute_test_suite(suite_id)
    
    return {
        "message": "Comprehensive test report generated",
        "suite_id": suite_id,
        "report": report.dict(),
        "detailed_summary": {
            "execution_time_seconds": report.total_duration_ms / 1000,
            "tests_per_second": report.total_tests / (report.total_duration_ms / 1000) if report.total_duration_ms > 0 else 0,
            "test_distribution": {
                "passed": report.passed_tests,
                "failed": report.failed_tests,
                "skipped": report.skipped_tests,
                "errors": report.error_tests
            },
            "performance_metrics": {
                "average_duration_ms": report.summary.get("average_duration_ms", 0),
                "slowest_test_ms": report.summary.get("slowest_test_ms", 0),
                "fastest_test_ms": report.summary.get("fastest_test_ms", 0)
            }
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Testing Framework",
        "test_types": [t.value for t in TestType],
        "test_statuses": [s.value for s in TestStatus],
        "assertion_types": [a.value for a in AssertionType],
        "endpoints": {
            "test_cases": {
                "create": "POST /test-cases",
                "list": "GET /test-cases",
                "execute": "POST /test-cases/{case_id}/execute"
            },
            "test_suites": {
                "create": "POST /test-suites",
                "list": "GET /test-suites",
                "execute": "POST /test-suites/{suite_id}/execute"
            },
            "reports": {
                "get": "GET /test-reports/{report_id}"
            }
        },
        "demo": {
            "create_tests": "/demo/create-comprehensive-tests",
            "run_smoke": "/demo/run-smoke-tests",
            "generate_report": "/demo/generate-test-report"
        },
        "features": [
            "Multiple test types (Unit, Integration, E2E, Performance, Security)",
            "Comprehensive assertions",
            "Test suite management",
            "Parallel and sequential execution",
            "Setup and teardown scripts",
            "Detailed test reports",
            "Performance metrics",
            "Error handling and logging"
        ],
        "testing_concepts": {
            "assertions": "Validate response properties",
            "test_suites": "Group related tests",
            "parallel_execution": "Run tests concurrently",
            "mock_responses": "Simulate API responses"
        },
        "assertion_types": {
            "status_code": "Validate HTTP status codes",
            "response_time": "Check response performance",
            "response_body": "Validate response content",
            "json_schema": "Validate response structure",
            "regex_match": "Pattern matching in responses"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
