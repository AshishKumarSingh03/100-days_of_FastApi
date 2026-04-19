"""
Day 005 Solution - Banking Transaction API

Features:
- Proper HTTP status codes
- Custom error responses
- Exception handlers
- Business logic validation
- Detailed error messages
"""

from fastapi import FastAPI, HTTPException, status, Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Annotated
import uuid


# ============== Custom Exceptions ==============

class BankingError(Exception):
    """Base banking error"""
    def __init__(self, code: str, message: str, details: dict | None = None):
        self.code = code
        self.message = message
        self.details = details or {}


class InsufficientFundsError(BankingError):
    def __init__(self, current: float, required: float):
        super().__init__(
            code="INSUFFICIENT_FUNDS",
            message=f"Account has ${current:.2f} but transaction requires ${required:.2f}",
            details={"current_balance": current, "required_amount": required}
        )


class SameAccountError(BankingError):
    def __init__(self):
        super().__init__(
            code="SAME_ACCOUNT",
            message="Cannot transfer to the same account",
            details={}
        )


class OverdraftLimitExceeded(BankingError):
    def __init__(self, overdraft: float):
        super().__init__(
            code="OVERDRAFT_LIMIT_EXCEEDED",
            message=f"Overdraft of ${overdraft:.2f} exceeds $100 limit without approval",
            details={"overdraft_amount": overdraft}
        )


# ============== Error Response Models ==============

class ErrorResponse(BaseModel):
    error: str
    fields: list[dict] | None = None


class BankingErrorResponse(BaseModel):
    error: dict


# ============== Domain Models ==============

class AccountCreate(BaseModel):
    owner_name: str = Field(..., min_length=2)
    initial_balance: float = Field(default=0, ge=0)
    
    @field_validator('initial_balance')
    @classmethod
    def validate_initial_balance(cls, v: float) -> float:
        if v < 0:
            raise ValueError('Initial balance cannot be negative')
        return v


class AccountResponse(BaseModel):
    id: int
    owner_name: str
    balance: float
    created_at: datetime


class TransactionCreate(BaseModel):
    from_account: int
    to_account: int
    amount: float = Field(..., gt=0)
    description: str | None = None


class TransactionResponse(BaseModel):
    id: str
    from_account: int
    to_account: int
    amount: float
    description: str | None
    timestamp: datetime
    status: str


# ============== Application Setup ==============

app = FastAPI(
    title="Banking Transaction API",
    description="Comprehensive error handling example",
    version="0.1.0"
)

# Mock databases
accounts_db: list[dict] = []
transactions_db: list[dict] = []
next_account_id: int = 1

# Rate limiting tracking
request_counts: dict[int, list[datetime]] = {}


# ============== Exception Handlers ==============

@app.exception_handler(BankingError)
async def banking_error_handler(request: Request, exc: BankingError):
    """Handle custom banking errors"""
    return {
        "error": {
            "code": exc.code,
            "message": exc.message,
            **exc.details
        }
    }


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Customize validation errors"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "error": error["msg"]
        })
    
    return {
        "error": "Validation failed",
        "fields": errors
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global handler for unhandled exceptions"""
    # In production: log the exception here
    error_id = str(uuid.uuid4())
    
    # Log internally (not shown to client)
    print(f"[ERROR {error_id}] {type(exc).__name__}: {exc}")
    
    return {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred",
            "error_id": error_id
        }
    }


# ============== Helper Functions ==============

def check_rate_limit(account_id: int):
    """Simple rate limiting - max 5 requests per minute"""
    now = datetime.now()
    
    if account_id not in request_counts:
        request_counts[account_id] = []
    
    # Remove old requests (> 1 minute ago)
    request_counts[account_id] = [
        ts for ts in request_counts[account_id]
        if (now - ts).total_seconds() < 60
    ]
    
    # Check limit
    if len(request_counts[account_id]) >= 5:
        raise HTTPException(
            status_code=429,
            detail={
                "code": "RATE_LIMIT_EXCEEDED",
                "message": "Too many requests. Please wait.",
                "retry_after": 60
            }
        )
    
    # Record this request
    request_counts[account_id].append(now)


def get_account(account_id: int) -> dict:
    """Get account or raise 404"""
    for account in accounts_db:
        if account["id"] == account_id:
            return account
    
    raise HTTPException(
        status_code=404,
        detail={
            "code": "ACCOUNT_NOT_FOUND",
            "message": f"Account {account_id} not found"
        }
    )


# ============== Endpoints ==============

@app.post("/accounts/", response_model=AccountResponse, status_code=201)
async def create_account(account: AccountCreate):
    """Create a new bank account"""
    global next_account_id
    
    account_data = account.model_dump()
    account_data["id"] = next_account_id
    account_data["created_at"] = datetime.now()
    
    accounts_db.append(account_data)
    next_account_id += 1
    
    return account_data


@app.get("/accounts/{account_id}", response_model=AccountResponse)
async def get_account_endpoint(account_id: int):
    """Get account by ID"""
    check_rate_limit(account_id)
    return get_account(account_id)


@app.post("/transactions/", response_model=TransactionResponse, status_code=201)
async def create_transaction(transaction: TransactionCreate):
    """
    Create a transaction (transfer between accounts)
    
    Validates:
    - Both accounts exist
    - Not transferring to same account
    - Sufficient funds
    - Overdraft limits
    """
    # Check same account
    if transaction.from_account == transaction.to_account:
        raise SameAccountError()
    
    # Get accounts
    from_acc = get_account(transaction.from_account)
    to_acc = get_account(transaction.to_account)
    
    # Check sufficient funds
    if from_acc["balance"] < transaction.amount:
        current = from_acc["balance"]
        required = transaction.amount
        raise InsufficientFundsError(current, required)
    
    # Calculate potential overdraft
    new_balance = from_acc["balance"] - transaction.amount
    if new_balance < -100:
        overdraft = abs(new_balance)
        raise OverdraftLimitExceeded(overdraft)
    
    # Simulate random transient failure (for retry demo)
    import random
    if random.random() < 0.1:  # 10% chance
        raise HTTPException(
            status_code=503,
            detail={
                "code": "SERVICE_UNAVAILABLE",
                "message": "Service temporarily unavailable",
                "retry_after": 5
            },
            headers={"Retry-After": "5"}
        )
    
    # Execute transaction
    from_acc["balance"] -= transaction.amount
    to_acc["balance"] += transaction.amount
    
    # Record transaction
    tx_data = transaction.model_dump()
    tx_data["id"] = str(uuid.uuid4())
    tx_data["timestamp"] = datetime.now()
    tx_data["status"] = "completed"
    transactions_db.append(tx_data)
    
    return tx_data


@app.get("/accounts/{account_id}/transactions")
async def get_account_transactions(account_id: int):
    """Get all transactions for an account"""
    # Verify account exists
    get_account(account_id)
    
    # Filter transactions
    account_txs = [
        tx for tx in transactions_db
        if tx["from_account"] == account_id or tx["to_account"] == account_id
    ]
    
    return {"transactions": account_txs, "count": len(account_txs)}


# ============== Sample Data ==============

def seed_sample_data():
    """Seed sample accounts"""
    global accounts_db, next_account_id
    
    sample_accounts = [
        {"id": 1, "owner_name": "Alice Johnson", "balance": 1000.00, "created_at": datetime.now()},
        {"id": 2, "owner_name": "Bob Smith", "balance": 500.00, "created_at": datetime.now()},
        {"id": 3, "owner_name": "Charlie Brown", "balance": 2000.00, "created_at": datetime.now()}
    ]
    
    accounts_db.extend(sample_accounts)
    next_account_id = 4


if __name__ == "__main__":
    import uvicorn
    
    seed_sample_data()
    
    print("🏦 Starting Banking Transaction API...")
    print("📖 Docs: http://localhost:8000/docs")
    print("\nTest scenarios:")
    print("- Transfer more than balance → INSUFFICIENT_FUNDS")
    print("- Transfer to same account → SAME_ACCOUNT")
    print("- Large overdraft → OVERDRAFT_LIMIT_EXCEEDED")
    print("- Non-existent account → ACCOUNT_NOT_FOUND")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
