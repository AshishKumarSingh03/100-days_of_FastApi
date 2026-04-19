# Day 098 - Testing & Quality Assurance

🎯 **Objective**
Implement comprehensive testing framework and quality assurance processes for enterprise ERP system to ensure reliability, performance, and security standards are met.

📚 **Concepts Covered**
- Comprehensive testing framework design
- Unit testing with pytest
- Integration testing across services
- End-to-end workflow testing
- Performance and load testing
- Security vulnerability testing
- Quality assurance processes
- CI/CD integration with testing
- Test automation and reporting

🧠 **Theory**

## **Testing Architecture**

### Testing Pyramid
```
[E2E Tests] -> [Integration Tests] -> [Unit Tests]
      |               |                  |
[UI Testing]    [API Testing]    [Component Testing]
      |               |                  |
[Performance]    [Security]         [Business Logic]
```

### Testing Categories
1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Service interaction testing
3. **End-to-End Tests**: Complete workflow testing
4. **Performance Tests**: Load and stress testing
5. **Security Tests**: Vulnerability and penetration testing
6. **Compliance Tests**: Regulatory compliance verification

## **Implementation Components**

### Testing Framework Setup
```python
# tests/conftest.py
import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import get_db
from app.core.config import settings

# Test Database Configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def db():
    """Create a fresh database for each test session"""
    from app.models.base import Base
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="session")
def client(db):
    """Create a test client with database dependency override"""
    
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with AsyncClient(app=app, base_url="http://test") as test_client:
        yield test_client
    
    app.dependency_overrides.clear()

@pytest.fixture
async def auth_headers():
    """Create authentication headers for testing"""
    # Create test user and get token
    test_user_data = {
        "username": "testuser",
        "password": "testpass123"
    }
    
    async with AsyncClient(app=app) as client:
        response = await client.post("/auth/login", json=test_user_data)
        token = response.json()["access_token"]
        
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def mock_redis():
    """Mock Redis for testing"""
    from unittest.mock import Mock
    mock_redis = Mock()
    mock_redis.get.return_value = None
    mock_redis.setex.return_value = True
    mock_redis.delete.return_value = 1
    return mock_redis
```

### Unit Tests
```python
# tests/unit/test_user_service.py
import pytest
from app.services.user_service import UserService
from app.schemas.user import UserCreate
from app.models.user import User

class TestUserService:
    def test_create_user_success(self, db):
        """Test successful user creation"""
        user_service = UserService(db)
        user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            password="TestPass123",
            tenant_id="test-tenant"
        )
        
        user = user_service.create_user(user_data)
        
        assert user is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.tenant_id == "test-tenant"
        assert user.id is not None
    
    def test_create_user_duplicate_email(self, db):
        """Test user creation with duplicate email"""
        user_service = UserService(db)
        
        # Create first user
        user_data1 = UserCreate(
            username="user1",
            email="duplicate@example.com",
            password="TestPass123",
            tenant_id="test-tenant"
        )
        user_service.create_user(user_data1)
        
        # Try to create second user with same email
        user_data2 = UserCreate(
            username="user2",
            email="duplicate@example.com",
            password="TestPass123",
            tenant_id="test-tenant"
        )
        
        with pytest.raises(ValueError, match="Email already exists"):
            user_service.create_user(user_data2)
    
    def test_authenticate_user_success(self, db):
        """Test successful user authentication"""
        user_service = UserService(db)
        
        # Create user first
        user_data = UserCreate(
            username="authuser",
            email="auth@example.com",
            password="AuthPass123",
            tenant_id="test-tenant"
        )
        user_service.create_user(user_data)
        
        # Authenticate
        auth_result = user_service.authenticate_user(
            "auth@example.com",
            "AuthPass123",
            "test-tenant"
        )
        
        assert auth_result is not None
        assert "access_token" in auth_result
        assert auth_result["user"]["username"] == "authuser"
    
    def test_authenticate_user_invalid_credentials(self, db):
        """Test authentication with invalid credentials"""
        user_service = UserService(db)
        
        with pytest.raises(ValueError, match="Invalid credentials"):
            user_service.authenticate_user(
                "invalid@example.com",
                "wrongpass",
                "test-tenant"
            )
    
    def test_get_user_by_id(self, db):
        """Test retrieving user by ID"""
        user_service = UserService(db)
        
        # Create user
        user_data = UserCreate(
            username="getuser",
            email="get@example.com",
            password="GetPass123",
            tenant_id="test-tenant"
        )
        created_user = user_service.create_user(user_data)
        
        # Retrieve user
        retrieved_user = user_service.get_user_by_id(
            created_user.id,
            "test-tenant"
        )
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == "getuser"
    
    def test_update_user_profile(self, db):
        """Test updating user profile"""
        user_service = UserService(db)
        
        # Create user
        user_data = UserCreate(
            username="updateuser",
            email="update@example.com",
            password="UpdatePass123",
            tenant_id="test-tenant"
        )
        user = user_service.create_user(user_data)
        
        # Update profile
        update_data = {
            "first_name": "John",
            "last_name": "Doe",
            "phone": "+1-555-0123"
        }
        
        updated_user = user_service.update_user_profile(
            user.id,
            update_data,
            "test-tenant"
        )
        
        assert updated_user.first_name == "John"
        assert updated_user.last_name == "Doe"
        assert updated_user.phone == "+1-555-0123"
```

### Integration Tests
```python
# tests/integration/test_crm_integration.py
import pytest
from app.services.crm_service import CRMService
from app.services.user_service import UserService
from app.schemas.crm import CustomerCreate, OpportunityCreate

class TestCRMIntegration:
    def test_create_customer_with_user(self, db):
        """Test customer creation with user assignment"""
        crm_service = CRMService(db)
        user_service = UserService(db)
        
        # Create user
        user_data = UserCreate(
            username="salesuser",
            email="sales@example.com",
            password="SalesPass123",
            tenant_id="test-tenant"
        )
        user = user_service.create_user(user_data)
        
        # Create customer assigned to user
        customer_data = CustomerCreate(
            name="Test Customer",
            email="customer@example.com",
            tenant_id="test-tenant"
        )
        
        customer = crm_service.create_customer(
            customer_data,
            tenant_id="test-tenant",
            created_by=user.id
        )
        
        assert customer is not None
        assert customer.name == "Test Customer"
        assert customer.created_by == user.id
    
    def test_opportunity_with_customer(self, db):
        """Test opportunity creation linked to customer"""
        crm_service = CRMService(db)
        
        # Create customer first
        customer_data = CustomerCreate(
            name="Opportunity Customer",
            email="opp@example.com",
            tenant_id="test-tenant"
        )
        customer = crm_service.create_customer(
            customer_data,
            tenant_id="test-tenant",
            created_by="test-user-id"
        )
        
        # Create opportunity for customer
        opportunity_data = OpportunityCreate(
            name="Test Opportunity",
            value=10000.0,
            customer_id=customer.id,
            tenant_id="test-tenant"
        )
        
        opportunity = crm_service.create_opportunity(
            opportunity_data,
            tenant_id="test-tenant",
            created_by="test-user-id"
        )
        
        assert opportunity is not None
        assert opportunity.customer_id == customer.id
        assert opportunity.value == 10000.0
    
    @pytest.mark.asyncio
    async def test_sales_pipeline_calculation(self, db):
        """Test sales pipeline calculation"""
        crm_service = CRMService(db)
        
        # Create test opportunities
        opportunities_data = [
            OpportunityCreate(
                name=f"Opp {i}",
                value=i * 1000,
                stage="prospecting" if i < 3 else "qualification",
                customer_id=f"customer-{i}",
                tenant_id="test-tenant"
            )
            for i in range(5)
        ]
        
        for opp_data in opportunities_data:
            await crm_service.create_opportunity(
                opp_data,
                tenant_id="test-tenant",
                created_by="test-user-id"
            )
        
        # Get pipeline
        pipeline = await crm_service.get_sales_pipeline("test-tenant")
        
        assert "pipeline" in pipeline
        assert len(pipeline["pipeline"]) > 0
        assert "metrics" in pipeline
```

### Performance Tests
```python
# tests/performance/test_load_testing.py
import pytest
import asyncio
import aiohttp
import time
from concurrent.futures import ThreadPoolExecutor

class TestLoadTesting:
    @pytest.mark.asyncio
    async def test_api_load_testing(self):
        """Test API under load"""
        base_url = "http://localhost:8000"
        concurrent_users = 50
        requests_per_user = 20
        
        async def make_request(session, url):
            start_time = time.time()
            try:
                async with session.get(url) as response:
                    end_time = time.time()
                    return {
                        "status": response.status,
                        "response_time": end_time - start_time,
                        "success": response.status == 200
                    }
            except Exception as e:
                end_time = time.time()
                return {
                    "status": 500,
                    "response_time": end_time - start_time,
                    "success": False,
                    "error": str(e)
                }
        
        async with aiohttp.ClientSession() as session:
            # Create concurrent requests
            tasks = []
            for user in range(concurrent_users):
                for request in range(requests_per_user):
                    task = make_request(session, f"{base_url}/health")
                    tasks.append(task)
            
            # Execute all requests concurrently
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            end_time = time.time()
            
            # Analyze results
            successful_requests = [r for r in results if r["success"]]
            failed_requests = [r for r in results if not r["success"]]
            
            response_times = [r["response_time"] for r in successful_requests]
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            max_response_time = max(response_times) if response_times else 0
            min_response_time = min(response_times) if response_times else 0
            
            total_time = end_time - start_time
            requests_per_second = len(results) / total_time
            
            # Performance assertions
            assert len(successful_requests) / len(results) > 0.95  # 95% success rate
            assert avg_response_time < 1.0  # Average response time under 1 second
            assert max_response_time < 5.0  # Max response time under 5 seconds
            assert requests_per_second > 100  # At least 100 requests per second
    
    @pytest.mark.asyncio
    async def test_database_performance(self, db):
        """Test database performance under load"""
        from app.models.customer import Customer
        from app.schemas.crm import CustomerCreate
        
        # Create test data
        customers = []
        for i in range(1000):
            customer_data = CustomerCreate(
                name=f"Customer {i}",
                email=f"customer{i}@example.com",
                tenant_id="test-tenant"
            )
            customers.append(customer_data)
        
        # Measure bulk insert performance
        start_time = time.time()
        
        with ThreadPoolExecutor() as executor:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                executor,
                self._bulk_insert_customers,
                db,
                customers
            )
        
        end_time = time.time()
        insert_time = end_time - start_time
        
        # Performance assertions
        assert insert_time < 5.0  # Should complete within 5 seconds
        assert len(customers) / insert_time > 200  # At least 200 inserts per second
    
    def _bulk_insert_customers(self, db, customers):
        """Helper method for bulk customer insertion"""
        from app.models.customer import Customer
        
        db.bulk_insert_mappings([
            {
                "id": str(uuid.uuid4()),
                "name": customer.name,
                "email": customer.email,
                "tenant_id": customer.tenant_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            for customer in customers
        ])
        db.commit()
```

### Security Tests
```python
# tests/security/test_security_vulnerabilities.py
import pytest
from httpx import AsyncClient
import json

class TestSecurityVulnerabilities:
    def test_sql_injection_protection(self, client: AsyncClient):
        """Test SQL injection protection"""
        malicious_inputs = [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "1' UNION SELECT * FROM users --"
        ]
        
        for malicious_input in malicious_inputs:
            response = client.get(
                f"/api/users?email={malicious_input}"
            )
            
            # Should not return 500 (SQL error)
            # Should return appropriate error message
            assert response.status_code not in [500, 502]
    
    def test_xss_protection(self, client: AsyncClient):
        """Test XSS protection"""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
            "'\"><script>alert('xss')</script>"
        ]
        
        for payload in xss_payloads:
            # Test in user profile update
            response = client.post(
                "/api/users/profile",
                json={
                    "first_name": payload,
                    "last_name": "Test"
                }
            )
            
            # Should sanitize input or reject
            if response.status_code == 200:
                response_data = response.json()
                # Payload should not be returned as-is
                assert payload not in str(response_data)
    
    def test_authentication_bypass_protection(self, client: AsyncClient):
        """Test authentication bypass protection"""
        bypass_attempts = [
            {"username": "admin", "password": "password"},
            {"username": "admin'--", "password": "anything"},
            {"username": "admin", "password": "' OR '1'='1"},
            {"username": "", "password": ""},
        ]
        
        for attempt in bypass_attempts:
            response = client.post("/auth/login", json=attempt)
            
            # Should not authenticate successfully
            if response.status_code == 200:
                assert "access_token" not in response.json()
    
    def test_rate_limiting(self, client: AsyncClient):
        """Test rate limiting protection"""
        # Make multiple rapid requests
        responses = []
        for i in range(100):
            response = client.post("/auth/login", json={
                "username": "testuser",
                "password": "wrongpass"
            })
            responses.append(response)
        
        # Should be rate limited after certain attempts
        rate_limited_responses = [r for r in responses if r.status_code == 429]
        assert len(rate_limited_responses) > 0
    
    def test_csrf_protection(self, client: AsyncClient):
        """Test CSRF protection"""
        # Test state-changing operations without CSRF token
        response = client.post("/api/users/delete", json={
            "user_id": "test-user-id"
        })
        
        # Should reject request without CSRF token
        assert response.status_code in [403, 400]
```

## **Quality Assurance Processes**

### Code Quality Gates
```yaml
# .github/workflows/quality-gates.yml
name: Quality Gates

on:
  pull_request:
    branches: [ main, develop ]

jobs:
  quality-checks:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov pytest-asyncio black flake8 mypy bandit
    
    - name: Run unit tests
      run: |
        pytest tests/unit/ --cov=app --cov-report=xml --cov-report=html
    
    - name: Run integration tests
      run: |
        pytest tests/integration/ --cov=app --cov-append --cov-report=xml
    
    - name: Security scan
      run: |
        bandit -r app/ -f json -o security-report.json
    
    - name: Type checking
      run: |
        mypy app/ --junit-xml type-report.xml
    
    - name: Code formatting check
      run: |
        black --check app/
        isort --check-only app/
    
    - name: Linting
      run: |
        flake8 app/ --format=junit-xml --output-file=lint-report.xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
    
    - name: Quality gate checks
      run: |
        # Check coverage threshold
        COVERAGE=$(python -c "import xml.etree.ElementTree as ET; tree=ET.parse('coverage.xml'); print(float(tree.getroot().attrib.get('line-rate', '0'))")
        if (( $(echo "$COVERAGE < 0.8" | bc -l) )); then
          echo "Coverage below 80%"
          exit 1
        fi
        
        # Check security issues
        SECURITY_ISSUES=$(python -c "import json; data=json.load(open('security-report.json')); print(len(data.get('results', [])))")
        if (( $SECURITY_ISSUES > 0 )); then
          echo "Security issues found"
          exit 1
        fi
```

## **Real-World Context**
Enterprise testing requires comprehensive coverage across all testing types, automated quality gates, and continuous integration to ensure production readiness.

## **Learning Outcomes**
- Comprehensive testing framework design
- Unit, integration, and E2E testing
- Performance and load testing
- Security vulnerability testing
- Quality assurance automation
- CI/CD integration with quality gates
