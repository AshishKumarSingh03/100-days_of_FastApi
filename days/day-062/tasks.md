# Day 062 - Tasks

## Task 1: URL Versioning

Implement path versioning:
1. Create /api/v1/ endpoints
2. Create /api/v2/ endpoints
3. Different response formats
4. Test both versions work

---

## Task 2: Header Versioning

Use custom headers:
1. Accept header with version
2. Custom X-API-Version header
3. Version negotiation
4. Default to latest

---

## Task 3: Deprecation System

Mark old endpoints deprecated:
1. Add deprecation decorator
2. Return warning headers
3. Log deprecated usage
4. Set sunset date

---

## Task 4: Version Router

Smart version routing:
1. Single endpoint definition
2. Multiple version implementations
3. Route based on version
4. Shared common logic

---

## Task 5: Migration Helper

Help clients migrate:
1. Detect old version usage
2. Return migration guide
3. Offer auto-upgrade option
4. Track migration progress

---

## 🧪 Assignment

Build **Versioned User API**:

**Requirements:**
- Three API versions (v1, v2, v3):
  - v1: Basic user fields
  - v2: Added profile data, nested structure
  - v3: GraphQL-like flexible queries
- Multiple versioning strategies:
  - URL path (primary)
  - Header (alternative)
  - Accept header content negotiation
- Deprecation system:
  - Deprecation decorator
  - Warning headers on responses
  - Usage analytics dashboard
  - Sunset enforcement after date
- Backward compatibility layer:
  - Transform v2 requests to v3 internally
  - Transform v3 responses to v2 format
  - Maintain changelog
- Documentation per version:
  - OpenAPI specs per version
  - Migration guides
  - Breaking change highlights

**Example versioning:**
```python
@versioned_api(versions=["v1", "v2", "v3"])
class UserAPI:
    @v1_endpoint
    async def get_user_v1(self, user_id: int):
        return {"id": user_id, "name": "John"}
    
    @v2_endpoint
    async def get_user_v2(self, user_id: int):
        return {
            "data": {
                "id": user_id,
                "attributes": {
                    "name": "John Doe",
                    "profile": {...}
                }
            }
        }
    
    @v3_endpoint
    async def get_user_v3(self, user_id: int, fields: str = None):
        user = await get_user(user_id)
        if fields:
            return filter_fields(user, fields.split(","))
        return user
```

---

## 🚀 Advanced Challenge

1. **GraphQL Hybrid**: REST + GraphQL querying
2. **Automatic Transformation**: AI-powered schema mapping
3. **Contract Testing**: Ensure version compatibility
4. **Canary Releases**: Gradual rollout of new versions

**Next Day:** Singleton & Builder Patterns
