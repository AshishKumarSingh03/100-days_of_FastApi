# Day 071 - LLM Fundamentals & API Integration

🎯 **Objective**
Learn to integrate Large Language Models (LLMs) into FastAPI applications for AI-powered features.

📚 **Concepts Covered**
- LLM basics and capabilities
- OpenAI API integration
- Prompt engineering fundamentals
- Token management
- Cost optimization
- Rate limiting for LLM APIs
- Error handling and retries

## Implementation

**OpenAI Client Setup:**
```python
from openai import AsyncOpenAI
from pydantic import BaseModel, Field
import os

class LLMConfig(BaseModel):
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 1000
    timeout: int = 30

class LLMService:
    def __init__(self, config: LLMConfig):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.config = config
    
    async def generate_text(
        self,
        prompt: str,
        system_message: str = "You are a helpful assistant."
    ) -> str:
        response = await self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ],
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            timeout=self.config.timeout
        )
        return response.choices[0].message.content
    
    async def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> str:
        from tenacity import retry, stop_after_attempt, wait_exponential
        
        @retry(
            stop=stop_after_attempt(max_retries),
            wait=wait_exponential(multiplier=1, min=4, max=10)
        )
        async def _generate():
            return await self.generate_text(prompt)
        
        return await _generate()
```

**FastAPI Integration:**
```python
from fastapi import FastAPI, HTTPException, Depends

app = FastAPI()

def get_llm_service() -> LLMService:
    return LLMService(LLMConfig(model="gpt-3.5-turbo"))

@app.post("/api/generate")
async def generate_content(
    request: ContentRequest,
    llm: LLMService = Depends(get_llm_service)
):
    try:
        response = await llm.generate_text(
            prompt=request.prompt,
            system_message=request.system_message
        )
        return {
            "content": response,
            "model": llm.config.model,
            "tokens_used": estimate_tokens(response)
        }
    except Exception as e:
        raise HTTPException(500, f"LLM generation failed: {str(e)}")
```

🔍 **Real-World Context**
AI-powered chatbots, content generation, code assistance, customer support automation, intelligent APIs
