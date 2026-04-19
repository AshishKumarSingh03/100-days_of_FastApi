# Day 027 - Tasks

## Task 1: Setup OAuth Providers

Register applications:

1. GitHub: Settings → Developer settings → OAuth Apps
2. Google: console.cloud.google.com → APIs & Services → Credentials
3. Get Client ID and Secret for each

---

## Task 2: Install Authlib

Setup OAuth client:

```bash
pip install authlib httpx
```

Configure providers in your app.

---

## Task 3: Implement Social Login

Add login endpoints:

1. Create `/auth/{provider}/login`
2. Create `/auth/{provider}/callback`
3. Handle user creation/linking
4. Issue JWT tokens

---

## Task 4: Account Linking

Handle existing users:

```python
async def get_or_create_user(oauth_info):
    email = oauth_info['email']
    
    # Check if user exists
    user = await get_user_by_email(email)
    if user:
        # Link OAuth account if not already linked
        await link_oauth_account(user.id, provider, oauth_info['sub'])
        return user
    
    # Create new user
    return await create_user_from_oauth(oauth_info)
```

---

## Task 5: Test Social Login

Verify flow:

1. Click "Login with GitHub"
2. Authorize application
3. Redirected back with token
4. Can access protected endpoints

---

## 🧪 Assignment

Build **Multi-Provider OAuth System**:

**Requirements:**
- Support GitHub and Google login
- Account linking (same email = same account)
- Profile page showing linked accounts
- Option to unlink accounts
- Fallback to email/password

---

## 🚀 Advanced Challenge

1. **Organization Sync**: Sync GitHub org membership
2. **Email Verification**: Verify OAuth emails
3. **Custom Scopes**: Request specific permissions
4. **Enterprise SSO**: SAML/OIDC integration

**Next Day:** API Security Best Practices
