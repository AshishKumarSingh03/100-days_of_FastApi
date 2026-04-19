# Day 074 - Building AI-Powered APIs

🎯 **Objective**
Design and build production-ready AI-powered APIs with proper error handling, rate limiting, and monitoring.

📚 **Concepts Covered**
- AI API design patterns
- Streaming responses
- Progress tracking
- Cost management
- Quality assurance
- A/B testing for models
- Fallback strategies

## Implementation

**Streaming Response:**
```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import asyncio
import json

@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    async def generate():
        # Stream tokens as they're generated
        async for token in llm.stream_generate(request.message):
            data = json.dumps({
                "token": token,
                "type": "content"
            })
            yield f"data: {data}\n\n"
            await asyncio.sleep(0.01)  # Simulate streaming
        
        # Send completion signal
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
```

**Cost Tracking:**
```python
class CostTracker:
    MODEL_COSTS = {
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        "gpt-4": {"input": 0.03, "output": 0.06}
    }
    
    def __init__(self, redis_client):
        self.redis = redis_client
    
    async def track_usage(
        self,
        user_id: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ):
        cost = (
            input_tokens * self.MODEL_COSTS[model]["input"] / 1000 +
            output_tokens * self.MODEL_COSTS[model]["output"] / 1000
        )
        
        # Increment daily cost
        today = datetime.now().strftime("%Y-%m-%d")
        key = f"cost:{user_id}:{today}"
        await self.redis.incrbyfloat(key, cost)
        
        # Check budget limit
        budget = await self.get_user_budget(user_id)
        current_cost = float(await self.redis.get(key))
        
        if current_cost > budget:
            raise BudgetExceededError(f"Daily budget exceeded: ${current_cost:.2f}")
    
    async def get_user_budget(self, user_id: str) -> float:
        tier = await self.get_user_tier(user_id)
        budgets = {
            "free": 1.0,
            "pro": 10.0,
            "enterprise": 100.0
        }
        return budgets.get(tier, 1.0)
```

🔍 **Real-World Context**
AI SaaS platforms, chatbot services, content generation APIs, code assistance tools, automated customer support
