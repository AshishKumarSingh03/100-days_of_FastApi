# Day 059 - Factory Pattern & Dependency Injection

🎯 **Objective**
Master advanced dependency injection patterns and factory pattern for flexible, testable architectures.

📚 **Concepts Covered**
- Factory pattern variants
- Abstract factories
- Dependency injection containers
- Service locators
- Factory methods vs constructors
- Strategy pattern integration

## Implementation

**Simple Factory:**
```python
class NotificationFactory:
    @staticmethod
    def create_notification(type: str) -> NotificationService:
        if type == "email":
            return EmailNotificationService()
        elif type == "sms":
            return SMSNotificationService()
        elif type == "push":
            return PushNotificationService()
        else:
            raise ValueError(f"Unknown notification type: {type}")

# Usage
notification_service = NotificationFactory.create_notification("email")
await notification_service.send(message)
```

**Abstract Factory:**
```python
class DatabaseFactory(ABC):
    @abstractmethod
    def create_repository(self, model: type) -> BaseRepository:
        pass
    
    @abstractmethod
    def create_session(self) -> AsyncSession:
        pass

class PostgresFactory(DatabaseFactory):
    def create_repository(self, model: type) -> BaseRepository:
        return PostgreSQLRepository(model, self.create_session())
    
    def create_session(self) -> AsyncSession:
        return AsyncSession(postgres_engine)

class MongoFactory(DatabaseFactory):
    def create_repository(self, model: type) -> BaseRepository:
        return MongoRepository(model, self.create_session())
    
    def create_session(self) -> AsyncSession:
        return AsyncSession(mongo_engine)

# Client code
db_factory = PostgresFactory()
user_repo = db_factory.create_repository(User)
```

**DI Container:**
```python
from dependency_injector import containers, providers

class Container(containers.DeclarativeContainer):
    config = providers.Configuration()
    
    # Database
    db_engine = providers.Singleton(
        create_async_engine,
        config.database.url
    )
    
    # Repositories
    user_repository = providers.Factory(
        UserRepository,
        session=providers.Resource(
            get_db_session,
            engine=db_engine
        )
    )
    
    # Services
    user_service = providers.Factory(
        UserService,
        user_repo=user_repository,
        email_service=providers.Provider().email_service,
        cache=providers.Provider().cache
    )

# Usage
container = Container()
container.config.database.url.from_envvar("DATABASE_URL")

user_service = container.user_service()
```

🔍 **Real-World Context**
Plugin architectures, multi-tenant systems, strategy selection, testability improvements
