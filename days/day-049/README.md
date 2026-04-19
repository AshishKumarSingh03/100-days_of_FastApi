# Day 049 - Async HTTP Calls with httpx

🎯 **Objective**
Master asynchronous HTTP client operations using httpx for high-performance API integrations.

📚 **Concepts Covered**
- httpx.AsyncClient
- Connection pooling
- Concurrent requests
- Request/response streaming
- Timeouts and retries
- Authentication helpers

## Implementation

**Basic Async Client:**
```python
import httpx
import asyncio

async def fetch_url(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

async def main():
    data = await fetch_url("https://api.example.com/data")
    print(data)

asyncio.run(main())
```

**Concurrent Requests with Session:**
```python
async def fetch_all(urls):
    async with httpx.AsyncClient() as client:
        tasks = [client.get(url) for url in urls]
        responses = await asyncio.gather(*tasks)
        return [r.json() for r in responses]

urls = ["url1", "url2", "url3"]
results = asyncio.run(fetch_all(urls))
```

**Streaming Response:**
```python
async def download_large_file(url, filename):
    async with httpx.AsyncClient() as client:
        async with client.stream("GET", url) as response:
            async with aiofiles.open(filename, "wb") as f:
                async for chunk in response.aiter_bytes():
                    await f.write(chunk)
```

**Connection Pooling:**
```python
# Reuse client for better performance
client = httpx.AsyncClient(
    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
    timeout=httpx.Timeout(10.0)
)

# Use for multiple requests
for _ in range(100):
    response = await client.get("https://api.example.com/data")

# Close when done
await client.aclose()
```

🔍 **Real-World Context**
Microservices communication, third-party API integration, web scraping, data aggregation
