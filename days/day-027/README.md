# Day 027 - OAuth2 Integration

🎯 **Objective**
Implement OAuth2 authentication with social login providers (Google, GitHub).

📚 **Concepts Covered**
- OAuth2 authorization code flow
- Social login integration
- Authlib library usage
- User account linking
- Security considerations
- Callback handling

🧠 **Theory**

## OAuth2 Flow

```
User clicks "Login with Google"
  ↓
Redirect to Google OAuth
  ↓
User authorizes app
  ↓
Google redirects back with code
  ↓
Exchange code for access token
  ↓
Fetch user info from Google
  ↓
Create/login user in your system
  ↓
Issue JWT token
```

## Implementation with Authlib

```python
from authlib.integrations.starlette_client import OAuth

oauth = OAuth()

oauth.register(
    name='github',
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    access_token_url='https://github.com/login/oauth/access_token',
    authorize_url='https://github.com/login/oauth/authorize',
    api_base_url='https://api.github.com/',
    userinfo_endpoint='https://api.github.com/user',
)

@app.get("/auth/github/login")
async def github_login(request):
    redirect_uri = request.url_for('github_callback')
    return await oauth.github.authorize_redirect(request, redirect_uri)

@app.get("/auth/github/callback")
async def github_callback(request):
    token = await oauth.github.authorize_access_token(request)
    user_info = await oauth.github.parse_id_token(request, token)
    
    # Find or create user
    user = await get_or_create_user(user_info)
    
    # Issue JWT
    access_token = create_access_token({"user_id": user.id})
    return {"access_token": access_token}
```

🔍 **Real-World Context**

Social login providers:
- **Google**: Most common, Gmail users
- **GitHub**: Developer-focused apps
- **Facebook**: Consumer apps
- **LinkedIn**: Professional/B2B apps
- **Microsoft Azure AD**: Enterprise SSO
