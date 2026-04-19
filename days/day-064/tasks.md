# Day 064 - Tasks

## Task 1: Tenant Identification

Identify tenants in requests:
1. From subdomain (tenant.app.com)
2. From header (X-Tenant-ID)
3. From JWT token claim
4. Validate tenant exists

---

## Task 2: Tenant Middleware

Implement tenant isolation:
1. Middleware extracts tenant
2. Sets request context
3. Validates tenant
4. Cleans up after request

---

## Task 3: Data Isolation

Isolate tenant data:
1. Add tenant_id to all models
2. Filter queries by tenant
3. Prevent cross-tenant access
4. Test isolation thoroughly

---

## Task 4: Tenant-Specific Config

Per-tenant customization:
1. Store tenant settings
2. Apply per-request
3. Feature flags per tenant
4. Theme/branding config

---

## Task 5: Tenant Management

Admin functions:
1. Create/update/delete tenants
2. List all tenants
3. Tenant usage analytics
4. Billing integration

---

## 🧪 Assignment

Build **Multi-Tenant SaaS Platform**:

**Requirements:**
- Tenant onboarding:
  - Self-service signup
  - Subdomain provisioning
  - Initial setup wizard
  - Welcome email sequence
- Three isolation levels:
  - **Shared**: All tenants in same DB (tenant_id column)
  - **Isolated**: Separate schema per tenant
  - **Dedicated**: Separate database per tenant
- Tenant context propagation:
  - Middleware sets context
  - Available in all layers
  - Automatic filtering
  - Audit logging with tenant
- Feature management:
  - Per-tenant feature flags
  - Tier-based limits (Free, Pro, Enterprise)
  - Usage quotas
  - Custom branding
- Cross-tenant operations (admin only):
  - Global search
  - Analytics across tenants
  - Support user access

**Example model:**
```python
class TenantBase:
    """Mixin for tenant-aware models"""
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False, index=True)
    tenant = relationship("Tenant")

class Project(TenantBase, Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id'))
```

---

## 🚀 Advanced Challenge

1. **Data Migration**: Move tenants between isolation levels
2. **Sharding**: Auto-distribute tenants across DBs
3. **Global Search**: Elasticsearch across tenants
4. **Compliance**: GDPR, HIPAA per-tenant requirements

**Next Day:** Event-Driven Architecture Deep Dive
