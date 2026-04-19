# Day 087 - Nginx as Reverse Proxy

## **Objective**
Master Nginx configuration for production FastAPI deployments with load balancing, SSL termination, and performance optimization.

## **Concepts Covered**
- Reverse proxy fundamentals
- Load balancing algorithms
- SSL/TLS termination
- HTTP/2 and compression
- Rate limiting and security
- Caching strategies
- Health checks
- Configuration management

## **Implementation**

**Basic Nginx Configuration:**
```nginx
upstream fastapi_backend {
    least_conn;
    server 127.0.0.1:8000 max_fails=3 fail_timeout=30s;
    server 127.0.0.1:8001 max_fails=3 fail_timeout=30s;
    server 127.0.0.1:8002 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;
    listen [::]:80;
    server_name api.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name api.yourdomain.com;
    
    # SSL Configuration
    ssl_certificate /etc/ssl/certs/api.yourdomain.com.crt;
    ssl_certificate_key /etc/ssl/private/api.yourdomain.com.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security Headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Gzip Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
    
    # Rate Limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    
    # Main Location Block
    location / {
        limit_req zone=api burst=20 nodelay;
        
        proxy_pass http://fastapi_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
        
        # Buffering
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }
    
    # Health Check Endpoint
    location /health {
        access_log off;
        proxy_pass http://fastapi_backend/health;
    }
    
    # Static Files (if any)
    location /static/ {
        alias /var/www/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

**Advanced Load Balancing:**
```nginx
upstream fastapi_backend {
    # Weighted round-robin
    server 127.0.0.1:8000 weight=3;
    server 127.0.0.1:8001 weight=2;
    server 127.0.0.1:8002 weight=1;
    
    # Health check
    check interval=5000 rise=2 fall=3 timeout=3000;
    
    # Keepalive connections
    keepalive 32;
}

# Sticky sessions (if needed)
upstream fastapi_backend_sticky {
    ip_hash;
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}
```

**Caching Configuration:**
```nginx
# FastAPI Response Caching
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=1g inactive=60m;

server {
    location ~* ^/(users|products)/\d+$ {
        proxy_cache api_cache;
        proxy_cache_valid 200 5m;
        proxy_cache_valid 404 1m;
        proxy_cache_key "$scheme$request_method$host$request_uri";
        proxy_cache_bypass $http_authorization;
        
        proxy_pass http://fastapi_backend;
    }
}
```

## **Real-World Context**
Production web servers, high-traffic APIs, microservices gateways, content delivery networks, enterprise reverse proxies

## **Performance Benefits**
- SSL termination reduces backend load
- Connection pooling improves efficiency
- Caching reduces database queries
- Compression saves bandwidth
- Load balancing distributes traffic
