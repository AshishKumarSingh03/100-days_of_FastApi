# Day 064 - Multi-Tenant Architecture

🎯 **Objective**
Design multi-tenant systems for SaaS applications with proper data isolation and customization.

📚 **Concepts Covered**
- Tenant identification
- Database strategies (shared, isolated, hybrid)
- Row-level security
- Tenant context management
- Customization vs configuration
- Resource allocation

## Implementation

**Tenant Middleware:**
```python
class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract tenant from subdomain or header
        tenant_id = request.headers.get("X-Tenant-ID")
        
        if not tenant_id:
            # Try from subdomain
            host = request.url.hostname
            tenant_id = host.split('.')[0] if host else None
        
        if not tenant_id:
            raise HTTPException(400, "Tenant ID required")
        
        # Verify tenant exists
        tenant = await get_tenant(tenant_id)
        if not tenant:
            raise HTTPException(404, "Tenant not found")
        
        # Set tenant context
        request.state.tenant = tenant
        request.state.tenant_id = tenant.id
        
        # Set tenant-specific DB schema
        await set_tenant_schema(tenant.id)
        
        response = await call_next(request)
        
        # Cleanup
        await clear_tenant_schema()
        
        return response

app.add_middleware(TenantMiddleware)
```

**Row-Level Security:**
```python
async def get_current_tenant_id() -> int:
    # From request context
    return request.state.tenant_id

class TenantAwareRepository(BaseRepository):
    async def get_all(self, limit: int = 100) -> List[T]:
        query = select(self.model).where(
            self.model.tenant_id == await get_current_tenant_id()
        ).limit(limit)
        
        result = await self.session.execute(query)
        return result.scalars().all()
    
    async def create(self, data: dict) -> T:
        # Automatically set tenant_id
        data['tenant_id'] = await get_current_tenant_id()
        obj = self.model(**data)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj
```

🔍 **Real-World Context**
SaaS platforms, B2B applications, white-label solutions, enterprise software, cloud services
