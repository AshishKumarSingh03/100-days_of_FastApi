"""
Example 2: Transaction Management
Demonstrates proper transaction handling for data consistency.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import select, update, delete
from contextlib import asynccontextmanager

app = FastAPI(title="Transaction Management")

# Database Setup
DATABASE_URL = "sqlite+aiosqlite:///./transactions.db"
Base = declarative_base()

engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncSession:
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

# Models
class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    account_number = Column(String, unique=True, index=True, nullable=False)
    balance = Column(Float, default=0.0)
    owner_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    from_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    to_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String, nullable=False)  # transfer, deposit, withdrawal
    status = Column(String, default="pending")  # pending, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    from_account = relationship("Account", foreign_keys=[from_account_id])
    to_account = relationship("Account", foreign_keys=[to_account_id])

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    action = Column(String, nullable=False)
    details = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    account = relationship("Account")

# Schemas
class AccountCreate(BaseModel):
    account_number: str
    owner_name: str
    initial_balance: float = Field(default=0.0, ge=0)

class AccountResponse(BaseModel):
    id: int
    account_number: str
    balance: float
    owner_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class TransferRequest(BaseModel):
    from_account_number: str
    to_account_number: str
    amount: float = Field(..., gt=0)

class TransactionResponse(BaseModel):
    id: int
    from_account_id: int
    to_account_id: int
    amount: float
    transaction_type: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# Transaction Manager
class TransactionManager:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    @asynccontextmanager
    async def transaction(self):
        """Context manager for database transactions"""
        try:
            await self.db.begin()
            yield
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise e
    
    async def create_account(self, account_data: AccountCreate) -> Account:
        """Create account with transaction"""
        async with self.transaction():
            # Check if account number exists
            existing = await self.db.execute(
                select(Account).where(Account.account_number == account_data.account_number)
            )
            if existing.scalar_one_or_none():
                raise ValueError("Account number already exists")
            
            # Create account
            account = Account(
                account_number=account_data.account_number,
                owner_name=account_data.owner_name,
                balance=account_data.initial_balance
            )
            
            self.db.add(account)
            await self.db.flush()  # Get the ID without committing
            
            # Create audit log
            audit_log = AuditLog(
                account_id=account.id,
                action="ACCOUNT_CREATED",
                details=f"Account created with initial balance: {account_data.initial_balance}"
            )
            self.db.add(audit_log)
            
            # Transaction will be committed by context manager
            return account
    
    async def transfer_money(self, transfer_request: TransferRequest) -> Transaction:
        """Transfer money between accounts with proper transaction handling"""
        async with self.transaction():
            # Get accounts
            from_account_result = await self.db.execute(
                select(Account).where(Account.account_number == transfer_request.from_account_number)
            )
            from_account = from_account_result.scalar_one_or_none()
            
            to_account_result = await self.db.execute(
                select(Account).where(Account.account_number == transfer_request.to_account_number)
            )
            to_account = to_account_result.scalar_one_or_none()
            
            if not from_account:
                raise ValueError("Source account not found")
            if not to_account:
                raise ValueError("Destination account not found")
            
            if from_account.balance < transfer_request.amount:
                raise ValueError("Insufficient funds")
            
            # Create transaction record
            transaction = Transaction(
                from_account_id=from_account.id,
                to_account_id=to_account.id,
                amount=transfer_request.amount,
                transaction_type="transfer",
                status="pending"
            )
            
            self.db.add(transaction)
            await self.db.flush()
            
            # Update account balances
            from_account.balance -= transfer_request.amount
            to_account.balance += transfer_request.amount
            
            # Update transaction status
            transaction.status = "completed"
            transaction.completed_at = datetime.utcnow()
            
            # Create audit logs
            from_audit = AuditLog(
                account_id=from_account.id,
                action="MONEY_TRANSFERRED_OUT",
                details=f"Transferred {transfer_request.amount} to account {to_account.account_number}"
            )
            
            to_audit = AuditLog(
                account_id=to_account.id,
                action="MONEY_RECEIVED",
                details=f"Received {transfer_request.amount} from account {from_account.account_number}"
            )
            
            self.db.add_all([from_audit, to_audit])
            
            return transaction
    
    async def deposit_money(self, account_number: str, amount: float) -> Transaction:
        """Deposit money to account"""
        async with self.transaction():
            # Get account
            account_result = await self.db.execute(
                select(Account).where(Account.account_number == account_number)
            )
            account = account_result.scalar_one_or_none()
            
            if not account:
                raise ValueError("Account not found")
            
            # Create transaction record
            transaction = Transaction(
                from_account_id=account.id,  # Self-reference for deposit
                to_account_id=account.id,
                amount=amount,
                transaction_type="deposit",
                status="pending"
            )
            
            self.db.add(transaction)
            await self.db.flush()
            
            # Update account balance
            account.balance += amount
            
            # Update transaction status
            transaction.status = "completed"
            transaction.completed_at = datetime.utcnow()
            
            # Create audit log
            audit_log = AuditLog(
                account_id=account.id,
                action="MONEY_DEPOSITED",
                details=f"Deposited {amount} to account"
            )
            
            self.db.add(audit_log)
            
            return transaction
    
    async def withdraw_money(self, account_number: str, amount: float) -> Transaction:
        """Withdraw money from account"""
        async with self.transaction():
            # Get account
            account_result = await self.db.execute(
                select(Account).where(Account.account_number == account_number)
            )
            account = account_result.scalar_one_or_none()
            
            if not account:
                raise ValueError("Account not found")
            
            if account.balance < amount:
                raise ValueError("Insufficient funds")
            
            # Create transaction record
            transaction = Transaction(
                from_account_id=account.id,
                to_account_id=account.id,  # Self-reference for withdrawal
                amount=amount,
                transaction_type="withdrawal",
                status="pending"
            )
            
            self.db.add(transaction)
            await self.db.flush()
            
            # Update account balance
            account.balance -= amount
            
            # Update transaction status
            transaction.status = "completed"
            transaction.completed_at = datetime.utcnow()
            
            # Create audit log
            audit_log = AuditLog(
                account_id=account.id,
                action="MONEY_WITHDRAWN",
                details=f"Withdrew {amount} from account"
            )
            
            self.db.add(audit_log)
            
            return transaction
    
    async def get_account_by_number(self, account_number: str) -> Optional[Account]:
        """Get account by number"""
        result = await self.db.execute(
            select(Account).where(Account.account_number == account_number)
        )
        return result.scalar_one_or_none()
    
    async def get_account_transactions(self, account_id: int, limit: int = 10) -> List[Transaction]:
        """Get account transactions"""
        result = await self.db.execute(
            select(Transaction)
            .where(
                (Transaction.from_account_id == account_id) | 
                (Transaction.to_account_id == account_id)
            )
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_account_audit_logs(self, account_id: int, limit: int = 10) -> List[AuditLog]:
        """Get account audit logs"""
        result = await self.db.execute(
            select(AuditLog)
            .where(AuditLog.account_id == account_id)
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

# Service Layer
class BankingService:
    def __init__(self, db: AsyncSession):
        self.transaction_manager = TransactionManager(db)
    
    async def create_account(self, account_data: AccountCreate) -> Account:
        """Create new account"""
        return await self.transaction_manager.create_account(account_data)
    
    async def transfer_money(self, transfer_request: TransferRequest) -> Transaction:
        """Transfer money between accounts"""
        return await self.transaction_manager.transfer_money(transfer_request)
    
    async def deposit_money(self, account_number: str, amount: float) -> Transaction:
        """Deposit money to account"""
        return await self.transaction_manager.deposit_money(account_number, amount)
    
    async def withdraw_money(self, account_number: str, amount: float) -> Transaction:
        """Withdraw money from account"""
        return await self.transaction_manager.withdraw_money(account_number, amount)
    
    async def get_account_details(self, account_number: str) -> dict:
        """Get comprehensive account details"""
        account = await self.transaction_manager.get_account_by_number(account_number)
        if not account:
            raise ValueError("Account not found")
        
        transactions = await self.transaction_manager.get_account_transactions(account.id)
        audit_logs = await self.transaction_manager.get_account_audit_logs(account.id)
        
        return {
            "account": account,
            "recent_transactions": transactions,
            "audit_logs": audit_logs
        }

# Dependency injection
def get_banking_service(db: AsyncSession = Depends(get_db)) -> BankingService:
    return BankingService(db)

# API Endpoints
@app.post("/accounts/", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate, 
    banking_service: BankingService = Depends(get_banking_service)
):
    """Create new account"""
    try:
        account = await banking_service.create_account(account_data)
        return account
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/accounts/{account_number}", response_model=AccountResponse)
async def get_account(
    account_number: str, 
    banking_service: BankingService = Depends(get_banking_service)
):
    """Get account details"""
    account = await banking_service.transaction_manager.get_account_by_number(account_number)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return account

@app.post("/transactions/transfer", response_model=TransactionResponse)
async def transfer_money(
    transfer_request: TransferRequest,
    banking_service: BankingService = Depends(get_banking_service)
):
    """Transfer money between accounts"""
    try:
        transaction = await banking_service.transfer_money(transfer_request)
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.post("/transactions/deposit", response_model=TransactionResponse)
async def deposit_money(
    account_number: str, 
    amount: float,
    banking_service: BankingService = Depends(get_banking_service)
):
    """Deposit money to account"""
    try:
        transaction = await banking_service.deposit_money(account_number, amount)
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.post("/transactions/withdraw", response_model=TransactionResponse)
async def withdraw_money(
    account_number: str, 
    amount: float,
    banking_service: BankingService = Depends(get_banking_service)
):
    """Withdraw money from account"""
    try:
        transaction = await banking_service.withdraw_money(account_number, amount)
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/accounts/{account_number}/details")
async def get_account_details(
    account_number: str,
    banking_service: BankingService = Depends(get_banking_service)
):
    """Get comprehensive account details"""
    try:
        details = await banking_service.get_account_details(account_number)
        return {
            "account": details["account"],
            "balance": details["account"].balance,
            "recent_transactions": details["recent_transactions"],
            "audit_logs": details["audit_logs"]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

# Database initialization
@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Demo endpoint
@app.post("/demo/create-sample-accounts")
async def create_sample_accounts(banking_service: BankingService = Depends(get_banking_service)):
    """Create sample accounts for demonstration"""
    
    accounts_data = [
        AccountCreate(
            account_number="ACC001",
            owner_name="Alice Johnson",
            initial_balance=1000.0
        ),
        AccountCreate(
            account_number="ACC002",
            owner_name="Bob Smith",
            initial_balance=500.0
        ),
        AccountCreate(
            account_number="ACC003",
            owner_name="Charlie Brown",
            initial_balance=2000.0
        )
    ]
    
    created_accounts = []
    for account_data in accounts_data:
        try:
            account = await banking_service.create_account(account_data)
            created_accounts.append(account)
        except ValueError:
            pass
    
    return {
        "message": f"Created {len(created_accounts)} sample accounts",
        "accounts": [
            {
                "account_number": acc.account_number,
                "owner": acc.owner_name,
                "balance": acc.balance
            }
            for acc in created_accounts
        ]
    }

@app.post("/demo/sample-transactions")
async def create_sample_transactions(banking_service: BankingService = Depends(get_banking_service)):
    """Create sample transactions for demonstration"""
    
    try:
        # Transfer from ACC001 to ACC002
        transfer1 = await banking_service.transfer_money(
            TransferRequest(
                from_account_number="ACC001",
                to_account_number="ACC002",
                amount=100.0
            )
        )
        
        # Deposit to ACC003
        deposit = await banking_service.deposit_money("ACC003", 500.0)
        
        # Withdraw from ACC002
        withdrawal = await banking_service.withdraw_money("ACC002", 50.0)
        
        return {
            "message": "Sample transactions created",
            "transactions": [
                {"type": "transfer", "amount": transfer1.amount, "status": transfer1.status},
                {"type": "deposit", "amount": deposit.amount, "status": deposit.status},
                {"type": "withdrawal", "amount": withdrawal.amount, "status": withdrawal.status}
            ]
        }
    
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Transaction Management System",
        "features": [
            "ACID transactions",
            "Account management",
            "Money transfers",
            "Audit logging",
            "Error handling and rollback"
        ],
        "endpoints": {
            "accounts": "/accounts/",
            "transfer": "/transactions/transfer",
            "deposit": "/transactions/deposit",
            "withdraw": "/transactions/withdraw",
            "account_details": "/accounts/{account_number}/details"
        },
        "demo": {
            "create_accounts": "/demo/create-sample-accounts",
            "sample_transactions": "/demo/sample-transactions"
        },
        "transaction_features": [
            "Atomic operations",
            "Consistency guarantees",
            "Isolation between operations",
            "Durability with audit logs"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
