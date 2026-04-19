# Day 049 - Tasks

## Task 1: Basic Async HTTP

Make async GET request:
1. Install httpx: `pip install httpx`
2. Create AsyncClient context manager
3. Fetch JSON from API
4. Handle errors properly

---

## Task 2: Concurrent API Calls

Fetch from multiple APIs concurrently:
1. List of 10 URLs
2. Create tasks for each
3. Gather all results
4. Measure time vs sequential

---

## Task 3: Connection Pooling

Reuse client instance:
1. Create client with custom limits
2. Make 100 requests to same host
3. Monitor connection reuse
4. Compare performance with new client per request

---

## Task 4: Streaming Download

Download large file:
1. Stream response in chunks
2. Write to file asynchronously
3. Show progress (bytes downloaded)
4. Handle interruptions

---

## Task 5: POST with Authentication

Send authenticated requests:
1. Add Bearer token
2. POST JSON payload
3. Handle 401/403 responses
4. Refresh token on expiry

---

## 🧪 Assignment

Build **API Aggregator Service**:

**Requirements:**
- Fetch data from 5+ external APIs concurrently
- Use single httpx.AsyncClient with pooling
- Implement timeouts (10s per request)
- Retry failed requests (max 3 attempts)
- Aggregate and transform responses
- Return unified JSON structure

**Example use case:**
```python
# Fetch weather data from multiple sources
async def get_weather_forecast(city):
    apis = [
        "https://api.weather1.com/",
        "https://api.weather2.com/",
        "https://api.weather3.com/"
    ]
    
    async with httpx.AsyncClient() as client:
        tasks = [client.get(api + city) for api in apis]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
    
    return aggregate_forecasts(responses)
```

---

## 🚀 Advanced Challenge

1. **Circuit Breaker**: Stop calling failing APIs temporarily
2. **Response Caching**: Cache responses with TTL
3. **Request Deduplication**: Merge identical concurrent requests
4. **Load Balancing**: Round-robin across API endpoints

**Next Day:** Retry Logic & Resilient APIs
