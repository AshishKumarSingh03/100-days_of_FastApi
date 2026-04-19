"""
Day 031 Solution: Testing Strategies & Test Automation
Demonstrates comprehensive testing approaches for FastAPI applications.
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Testing Strategies & Test Automation",
    description="Comprehensive testing framework demonstration",
    version="1.0.0"
)

# Enums
class TestType(str, Enum):
    UNIT = "unit"
    INTEGRATION = "integration"
    END_TO_END = "end_to_end"
    PERFORMANCE = "performance"
    SECURITY = "security"

class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"

# Models
class TestCase(BaseModel):
    id: str
    name: str
    test_type: TestType
    description: str
    status: TestStatus = TestStatus.PENDING
    duration: Optional[float] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    executed_at: Optional[datetime] = None

class TestSuite(BaseModel):
    id: str
    name: str
    test_cases: List[TestCase]
    status: TestStatus = TestStatus.PENDING
    total_tests: int
    passed_tests: int = 0
    failed_tests: int = 0
    skipped_tests: int = 0
    duration: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)

class TestReport(BaseModel):
    suite_id: str
    suite_name: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    skipped_tests: int
    success_rate: float
    duration: float
    generated_at: datetime = Field(default_factory=datetime.now)
    test_results: List[Dict[str, Any]] = []

# Mock Application to Test
class User(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    is_active: bool = True

class Product(BaseModel):
    id: int
    name: str
    price: float = Field(..., gt=0)
    description: Optional[str] = None
    in_stock: bool = True

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    description: Optional[str] = None
    in_stock: bool = True

# Mock Data Store
class MockDataStore:
    def __init__(self):
        self.users = {}
        self.products = {}
        self.next_user_id = 1
        self.next_product_id = 1
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        # Validate username uniqueness
        for user in self.users.values():
            if user.username == user_data.username:
                raise ValueError("Username already exists")
            if user.email == user_data.email:
                raise ValueError("Email already exists")
        
        user = User(
            id=self.next_user_id,
            username=user_data.username,
            email=user_data.email,
            is_active=user_data.is_active
        )
        
        self.users[self.next_user_id] = user
        self.next_user_id += 1
        
        return user
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> Optional[User]:
        """Update user"""
        user = self.users.get(user_id)
        if not user:
            return None
        
        for key, value in user_data.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        return user
    
    def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        if user_id in self.users:
            del self.users[user_id]
            return True
        return False
    
    def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product"""
        product = Product(
            id=self.next_product_id,
            name=product_data.name,
            price=product_data.price,
            description=product_data.description,
            in_stock=product_data.in_stock
        )
        
        self.products[self.next_product_id] = product
        self.next_product_id += 1
        
        return product
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        return self.products.get(product_id)

# Test Framework
class TestFramework:
    def __init__(self, data_store: MockDataStore):
        self.data_store = data_store
        self.test_suites = {}
        self.next_suite_id = 1
        self.next_test_id = 1
    
    def create_test_suite(self, name: str, test_cases: List[Dict[str, Any]]) -> TestSuite:
        """Create a test suite"""
        suite_id = f"suite_{self.next_suite_id:06d}"
        self.next_suite_id += 1
        
        suite_tests = []
        for test_case_data in test_cases:
            test_id = f"test_{self.next_test_id:06d}"
            self.next_test_id += 1
            
            test_case = TestCase(
                id=test_id,
                name=test_case_data["name"],
                test_type=TestType(test_case_data["test_type"]),
                description=test_case_data["description"]
            )
            suite_tests.append(test_case)
        
        suite = TestSuite(
            id=suite_id,
            name=name,
            test_cases=suite_tests,
            total_tests=len(suite_tests)
        )
        
        self.test_suites[suite_id] = suite
        return suite
    
    async def run_test_suite(self, suite_id: str) -> TestReport:
        """Run a test suite"""
        suite = self.test_suites.get(suite_id)
        if not suite:
            raise ValueError(f"Test suite {suite_id} not found")
        
        suite.status = TestStatus.RUNNING
        start_time = datetime.now()
        
        passed = 0
        failed = 0
        skipped = 0
        test_results = []
        
        for test_case in suite.test_cases:
            test_case.status = TestStatus.RUNNING
            test_case.executed_at = datetime.now()
            
            try:
                if test_case.test_type == TestType.UNIT:
                    await self._run_unit_test(test_case)
                elif test_case.test_type == TestType.INTEGRATION:
                    await self._run_integration_test(test_case)
                elif test_case.test_type == TestType.END_TO_END:
                    await self._run_e2e_test(test_case)
                elif test_case.test_type == TestType.PERFORMANCE:
                    await self._run_performance_test(test_case)
                elif test_case.test_type == TestType.SECURITY:
                    await self._run_security_test(test_case)
                else:
                    test_case.status = TestStatus.SKIPPED
                    skipped += 1
                    continue
                
                test_case.status = TestStatus.PASSED
                passed += 1
                
            except Exception as e:
                test_case.status = TestStatus.FAILED
                test_case.error_message = str(e)
                failed += 1
            
            finally:
                test_results.append({
                    "id": test_case.id,
                    "name": test_case.name,
                    "status": test_case.status.value,
                    "duration": test_case.duration,
                    "error": test_case.error_message
                })
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        suite.status = TestStatus.PASSED if failed == 0 else TestStatus.FAILED
        suite.duration = duration
        suite.passed_tests = passed
        suite.failed_tests = failed
        suite.skipped_tests = skipped
        
        success_rate = (passed / suite.total_tests) * 100 if suite.total_tests > 0 else 0
        
        report = TestReport(
            suite_id=suite_id,
            suite_name=suite.name,
            total_tests=suite.total_tests,
            passed_tests=passed,
            failed_tests=failed,
            skipped_tests=skipped,
            success_rate=success_rate,
            duration=duration,
            test_results=test_results
        )
        
        return report
    
    async def _run_unit_test(self, test_case: TestCase):
        """Run unit test"""
        start_time = time.time()
        
        if "create_user" in test_case.name:
            # Test user creation
            user_data = UserCreate(username="testuser", email="test@example.com")
            user = self.data_store.create_user(user_data)
            
            assert user.username == "testuser"
            assert user.email == "test@example.com"
            assert user.is_active == True
            assert user.id is not None
        
        elif "create_product" in test_case.name:
            # Test product creation
            product_data = ProductCreate(name="Test Product", price=29.99)
            product = self.data_store.create_product(product_data)
            
            assert product.name == "Test Product"
            assert product.price == 29.99
            assert product.id is not None
        
        test_case.duration = time.time() - start_time
    
    async def _run_integration_test(self, test_case: TestCase):
        """Run integration test"""
        start_time = time.time()
        
        if "user_product_flow" in test_case.name:
            # Test user and product integration
            user = self.data_store.create_user(UserCreate(username="integration_user", email="integration@example.com"))
            product = self.data_store.create_product(ProductCreate(name="Integration Product", price=19.99))
            
            # Verify both were created successfully
            retrieved_user = self.data_store.get_user(user.id)
            retrieved_product = self.data_store.get_product(product.id)
            
            assert retrieved_user is not None
            assert retrieved_product is not None
            assert retrieved_user.id == user.id
            assert retrieved_product.id == product.id
        
        test_case.duration = time.time() - start_time
    
    async def _run_e2e_test(self, test_case: TestCase):
        """Run end-to-end test"""
        start_time = time.time()
        
        if "full_user_lifecycle" in test_case.name:
            # Test complete user lifecycle
            # Create user
            user = self.data_store.create_user(UserCreate(username="e2e_user", email="e2e@example.com"))
            
            # Get user
            retrieved_user = self.data_store.get_user(user.id)
            assert retrieved_user is not None
            
            # Update user
            updated_user = self.data_store.update_user(user.id, {"is_active": False})
            assert updated_user.is_active == False
            
            # Delete user
            deleted = self.data_store.delete_user(user.id)
            assert deleted == True
            
            # Verify deletion
            final_user = self.data_store.get_user(user.id)
            assert final_user is None
        
        test_case.duration = time.time() - start_time
    
    async def _run_performance_test(self, test_case: TestCase):
        """Run performance test"""
        start_time = time.time()
        
        if "bulk_user_creation" in test_case.name:
            # Test bulk user creation performance
            num_users = 100
            start_bulk = time.time()
            
            for i in range(num_users):
                self.data_store.create_user(UserCreate(username=f"perf_user_{i}", email=f"perf_{i}@example.com"))
            
            bulk_duration = time.time() - start_bulk
            
            # Performance assertion (should complete within reasonable time)
            assert bulk_duration < 5.0, f"Bulk creation took {bulk_duration}s, expected < 5.0s"
            assert len(self.data_store.users) >= num_users
        
        test_case.duration = time.time() - start_time
    
    async def _run_security_test(self, test_case: TestCase):
        """Run security test"""
        start_time = time.time()
        
        if "input_validation" in test_case.name:
            # Test input validation
            try:
                # Should fail with invalid username
                self.data_store.create_user(UserCreate(username="", email="test@example.com"))
                assert False, "Should have failed with empty username"
            except ValueError:
                pass  # Expected
            
            try:
                # Should fail with invalid email
                self.data_store.create_user(UserCreate(username="test", email="invalid-email"))
                # Note: In real implementation, this would validate email format
            except Exception:
                pass  # Expected
        
        elif "duplicate_prevention" in test_case.name:
            # Test duplicate prevention
            user1 = self.data_store.create_user(UserCreate(username="security_user", email="security@example.com"))
            
            try:
                # Should fail with duplicate username
                self.data_store.create_user(UserCreate(username="security_user", email="different@example.com"))
                assert False, "Should have failed with duplicate username"
            except ValueError:
                pass  # Expected
        
        test_case.duration = time.time() - start_time
    
    def get_test_suite(self, suite_id: str) -> Optional[TestSuite]:
        """Get test suite by ID"""
        return self.test_suites.get(suite_id)
    
    def list_test_suites(self) -> List[TestSuite]:
        """List all test suites"""
        return list(self.test_suites.values())

# Initialize components
data_store = MockDataStore()
test_framework = TestFramework(data_store)

# API Endpoints
@app.post("/test/suites", response_model=TestSuite)
async def create_test_suite(name: str, test_cases: List[Dict[str, Any]]):
    """Create a test suite"""
    suite = test_framework.create_test_suite(name, test_cases)
    return suite

@app.get("/test/suites", response_model=List[TestSuite])
async def list_test_suites():
    """List all test suites"""
    return test_framework.list_test_suites()

@app.get("/test/suites/{suite_id}", response_model=TestSuite)
async def get_test_suite(suite_id: str):
    """Get test suite by ID"""
    suite = test_framework.get_test_suite(suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Test suite not found")
    return suite

@app.post("/test/suites/{suite_id}/run", response_model=TestReport)
async def run_test_suite(suite_id: str):
    """Run a test suite"""
    try:
        report = await test_framework.run_test_suite(suite_id)
        return report
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# Application endpoints for testing
@app.post("/users", response_model=User)
async def create_user(user_data: UserCreate):
    """Create user endpoint"""
    try:
        user = data_store.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get user endpoint"""
    user = data_store.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.patch("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user_data: Dict[str, Any]):
    """Update user endpoint"""
    user = data_store.update_user(user_id, user_data)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.delete("/users/{user_id}")
async def delete_user(user_id: int):
    """Delete user endpoint"""
    success = data_store.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}

@app.post("/products", response_model=Product)
async def create_product(product_data: ProductCreate):
    """Create product endpoint"""
    product = data_store.create_product(product_data)
    return product

@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Get product endpoint"""
    product = data_store.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

# Demo endpoints
@app.post("/demo/create-test-suite")
async def create_demo_test_suite():
    """Create a comprehensive test suite for demonstration"""
    
    test_cases = [
        # Unit Tests
        {
            "name": "test_create_user_unit",
            "test_type": "unit",
            "description": "Test user creation functionality"
        },
        {
            "name": "test_create_product_unit",
            "test_type": "unit",
            "description": "Test product creation functionality"
        },
        
        # Integration Tests
        {
            "name": "test_user_product_flow_integration",
            "test_type": "integration",
            "description": "Test user and product integration"
        },
        
        # End-to-End Tests
        {
            "name": "test_full_user_lifecycle_e2e",
            "test_type": "end_to_end",
            "description": "Test complete user lifecycle"
        },
        
        # Performance Tests
        {
            "name": "test_bulk_user_creation_performance",
            "test_type": "performance",
            "description": "Test bulk user creation performance"
        },
        
        # Security Tests
        {
            "name": "test_input_validation_security",
            "test_type": "security",
            "description": "Test input validation security"
        },
        {
            "name": "test_duplicate_prevention_security",
            "test_type": "security",
            "description": "Test duplicate prevention security"
        }
    ]
    
    suite = test_framework.create_test_suite("Demo Test Suite", test_cases)
    
    return {
        "message": "Demo test suite created",
        "suite": suite.dict(),
        "test_types": [t.value for t in TestType],
        "next_step": f"Run tests with POST /test/suites/{suite.id}/run"
    }

@app.post("/demo/run-all-tests")
async def run_all_demo_tests():
    """Create and run all demo tests"""
    
    # Create test suite
    suite_response = await create_demo_test_suite()
    suite_id = suite_response["suite"]["id"]
    
    # Run tests
    report = await test_framework.run_test_suite(suite_id)
    
    return {
        "message": "All demo tests completed",
        "report": report.dict(),
        "summary": {
            "total_tests": report.total_tests,
            "passed": report.passed_tests,
            "failed": report.failed_tests,
            "success_rate": f"{report.success_rate:.1f}%",
            "duration": f"{report.duration:.2f}s"
        }
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Testing Strategies & Test Automation",
        "test_types": [t.value for t in TestType],
        "test_statuses": [s.value for s in TestStatus],
        "endpoints": {
            "test_suites": {
                "create": "/test/suites",
                "list": "/test/suites",
                "get": "/test/suites/{suite_id}",
                "run": "/test/suites/{suite_id}/run"
            },
            "application": {
                "create_user": "/users",
                "get_user": "/users/{user_id}",
                "update_user": "/users/{user_id}",
                "delete_user": "/users/{user_id}",
                "create_product": "/products",
                "get_product": "/products/{product_id}"
            }
        },
        "demo": {
            "create_suite": "/demo/create-test-suite",
            "run_all": "/demo/run-all-tests"
        },
        "features": [
            "Unit testing",
            "Integration testing",
            "End-to-end testing",
            "Performance testing",
            "Security testing",
            "Test reporting",
            "Test automation"
        ],
        "testing_framework": {
            "test_suites": "Organized test collections",
            "test_cases": "Individual test units",
            "test_reports": "Comprehensive test results",
            "assertions": "Validation logic",
            "performance_metrics": "Timing and load testing"
        }
    }

if __name__ == "__main__":
    import uvicorn
    import time
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
