# Day 059 - Tasks

## Task 1: Simple Factory

Create object factory:
1. Factory method based on type
2. Return different implementations
3. Validate input type
4. Test each variant

---

## Task 2: Abstract Factory

Create factory interface:
1. Abstract base class
2. Multiple concrete factories
3. Family of related objects
4. Swap factories easily

---

## Task 3: DI Container Setup

Use dependency-injector:
1. Install: `pip install dependency-injector`
2. Define container
3. Register providers
4. Resolve dependencies

---

## Task 4: Factory + Repository Pattern

Combine patterns:
1. Factory creates repositories
2. Different repos per tenant
3. Abstract repository interface
4. Runtime selection

---

## Task 5: Testing with Factories

Mock object creation:
1. Factory returns mocks in tests
2. Inject test doubles
3. Verify factory calls
4. Test factory logic

---

## 🧪 Assignment

Build **Pluggable Storage System**:

**Requirements:**
- Abstract storage interface:
  ```python
  class StorageInterface(ABC):
      async def save(self, key: str, data: bytes):
          pass
      
      async def load(self, key: str) -> bytes:
          pass
      
      async def delete(self, key: str):
          pass
  ```
- Concrete implementations:
  - LocalFileStorage (save to disk)
  - S3Storage (AWS S3)
  - GCSStorage (Google Cloud Storage)
  - MemoryStorage (for testing)
- Storage factory:
  ```python
  class StorageFactory:
      @staticmethod
      def create(storage_type: str, config: dict) -> StorageInterface:
          # Return appropriate implementation
          pass
  ```
- DI container wiring
- Runtime configuration via environment
- Full test suite with mocks

---

## 🚀 Advanced Challenge

1. **Decorator Pattern**: Add caching/compression to storage
2. **Chain of Responsibility**: Multiple storage backends
3. **Observer Pattern**: Notify on storage events
4. **Builder Pattern**: Complex object construction

**Next Day:** Strategy & Observer Patterns
