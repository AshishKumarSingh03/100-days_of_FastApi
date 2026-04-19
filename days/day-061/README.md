# Day 061 - Decorator & Adapter Patterns

🎯 **Objective**
Master structural patterns for enhancing functionality and interface compatibility.

📚 **Concepts Covered**
- Decorator pattern for adding responsibilities
- Adapter pattern for interface compatibility
- Composition over inheritance
- Wrapper patterns
- Interface conversion
- Legacy system integration

## Implementation

**Decorator Pattern:**
```python
class DataSource(ABC):
    @abstractmethod
    def write_data(self, data: str):
        pass
    
    @abstractmethod
    def read_data(self) -> str:
        pass

class FileDataSource(DataSource):
    def __init__(self, filename: str):
        self.filename = filename
    
    def write_data(self, data: str):
        with open(self.filename, 'w') as f:
            f.write(data)
    
    def read_data(self) -> str:
        with open(self.filename, 'r') as f:
            return f.read()

class EncryptionDecorator(DataSource):
    def __init__(self, source: DataSource):
        self._source = source
    
    def write_data(self, data: str):
        encrypted = self._encrypt(data)
        self._source.write_data(encrypted)
    
    def read_data(self) -> str:
        data = self._source.read_data()
        return self._decrypt(data)
    
    def _encrypt(self, data: str) -> str:
        # Encryption logic
        return data[::-1]  # Simple reversal for demo
    
    def _decrypt(self, data: str) -> str:
        return data[::-1]

class CompressionDecorator(DataSource):
    def __init__(self, source: DataSource):
        self._source = source
    
    def write_data(self, data: str):
        compressed = self._compress(data)
        self._source.write_data(compressed)
    
    def read_data(self) -> str:
        compressed = self._source.read_data()
        return self._decompress(compressed)

# Usage
source = FileDataSource("data.txt")
source = EncryptionDecorator(source)
source = CompressionDecorator(source)

source.write_data("Sensitive data")
data = source.read_data()
```

**Adapter Pattern:**
```python
# Legacy payment processor
class LegacyPaymentProcessor:
    def make_payment(self, amount: float, card: str) -> bool:
        # Old API
        return True

# New payment interface
class PaymentGateway(ABC):
    async def process_payment(self, amount: Decimal, card_details: dict) -> PaymentResult:
        pass

class LegacyPaymentAdapter(PaymentGateway):
    def __init__(self, legacy_processor: LegacyPaymentProcessor):
        self.legacy_processor = legacy_processor
    
    async def process_payment(self, amount: Decimal, card_details: dict) -> PaymentResult:
        # Adapt new interface to old
        success = self.legacy_processor.make_payment(
            float(amount),
            card_details['number']
        )
        
        return PaymentResult(
            success=success,
            transaction_id=str(uuid.uuid4()),
            timestamp=datetime.now()
        )

# Usage
legacy = LegacyPaymentProcessor()
adapter = LegacyPaymentAdapter(legacy)
result = await adapter.process_payment(
    Decimal("99.99"),
    {"number": "4111111111111111"}
)
```

🔍 **Real-World Context**
Middleware stacks, API wrappers, legacy integration, cross-cutting concerns (logging, caching, auth)
