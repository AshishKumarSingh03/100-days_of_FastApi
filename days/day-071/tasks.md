# Day 071 - Tasks

## Task 1: OpenAI API Setup

Configure LLM access:
1. Install openai package
2. Set API key from environment
3. Create async client
4. Test basic completion

---

## Task 2: Text Generation Endpoint

Build generation API:
1. POST endpoint with prompt
2. Call LLM asynchronously
3. Return generated text
4. Handle errors gracefully

---

## Task 3: Prompt Engineering

Craft effective prompts:
1. System message for context
2. User message with task
3. Few-shot examples
4. Test different formats

---

## Task 4: Token Management

Track token usage:
1. Count input tokens
2. Count output tokens
3. Log usage per request
4. Implement usage limits

---

## Task 5: Retry Logic

Handle API failures:
1. Exponential backoff
2. Max 3 retries
3. Different strategies per error
4. Timeout handling

---

## 🧪 Assignment

Build **AI Content Generator**:

**Requirements:**
- Multiple content types:
  - Blog post generator
  - Email composer
  - Social media posts
  - Product descriptions
- Customizable parameters:
  - Tone (professional, casual, friendly)
  - Length (short, medium, long)
  - Style (creative, factual, persuasive)
- Template system:
  - Pre-built prompt templates
  - Custom template creation
  - Variable substitution
- Usage tracking:
  - Tokens per request
  - Daily/monthly limits
  - Cost estimation
- Quality controls:
  - Content filtering
  - Profanity detection
  - Fact-checking flag

**Example endpoint:**
```python
@app.post("/generate/blog-post")
async def generate_blog_post(
    topic: str,
    tone: str = "professional",
    length: str = "medium",
    llm: LLMService = Depends(get_llm_service)
):
    prompt = f"""Write a {length} {tone} blog post about: {topic}
    
    Include:
    - Engaging introduction
    - 3-5 main points
    - Practical examples
    - Strong conclusion"""
    
    content = await llm.generate_text(prompt)
    
    return {
        "content": content,
        "tokens": estimate_tokens(content),
        "estimated_cost": calculate_cost(tokens)
    }
```

---

## 🚀 Advanced Challenge

1. **Fine-tuning**: Custom model fine-tuning
2. **Streaming**: Stream responses in real-time
3. **Multi-modal**: Image + text processing
4. **Cost Optimization**: Model selection based on task complexity

**Next Day:** Prompt Engineering & RAG Basics
