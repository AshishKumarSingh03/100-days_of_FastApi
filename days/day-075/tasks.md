# Day 075 - Tasks

## Task 1: Bias Detection

Test for biases:
1. Create test datasets
2. Analyze outputs across demographics
3. Identify biased patterns
4. Implement mitigation

---

## Task 2: Content Moderation

Filter harmful content:
1. Toxicity detection API
2. Hate speech detection
3. Harassment identification
4. Auto-reject or flag

---

## Task 3: Privacy Protection

Handle PII safely:
1. Detect personal information
2. Anonymize/redact PII
3. Prevent data leakage
4. Secure storage

---

## Task 4: Transparency

Make AI behavior clear:
1. Disclose AI usage
2. Explain limitations
3. Provide confidence scores
4. Enable user feedback

---

## Task 5: Safety Guardrails

Prevent harmful outputs:
1. Block dangerous requests
2. Filter inappropriate content
3. Add human review queue
4. Incident response plan

---

## 🧪 Assignment

Build **Ethical AI Gateway**:

**Requirements:**
- Input validation:
  - PII detection and redaction
  - Toxicity screening
  - Prompt injection prevention
  - Jailbreak attempt detection
- Output filtering:
  - Fact-checking integration
  - Bias detection
  - Quality scoring
  - Appropriateness review
- Audit trail:
  - Log all inputs/outputs
  - Track moderation decisions
  - User appeal system
  - Regular audits
- User controls:
  - Opt-out of data collection
  - Data deletion requests
  - Transparency reports
  - Clear terms of service
- Compliance features:
  - Age verification
  - Parental controls
  - Regional restrictions
  - Regulatory reporting

**Example middleware:**
```python
@app.middleware("http")
async def ethical_ai_middleware(request: Request, call_next):
    # Skip for non-AI endpoints
    if not request.url.path.startswith("/api/ai/"):
        return await call_next(request)
    
    # Analyze input
    body = await request.body()
    moderator = ContentModerator()
    privacy = PrivacyProtector()
    
    # Check for PII
    if privacy.should_block_request(body.decode()):
        return JSONResponse(
            status_code=400,
            content={"error": "Request contains sensitive information"}
        )
    
    # Check toxicity
    try:
        await moderator.moderate_user_input(body.decode())
    except ContentPolicyViolation as e:
        return JSONResponse(
            status_code=403,
            content={"error": str(e)}
        )
    
    # Process request
    response = await call_next(request)
    
    # Analyze output
    output_body = await response.body()
    output_analysis = await moderator.analyze_content(output_body.decode())
    
    # Add transparency headers
    response.headers["X-AI-Generated"] = "true"
    response.headers["X-Content-Safety-Score"] = str(
        output_analysis["scores"].get("overall", 0)
    )
    
    # Log for audit
    await audit_logger.log_ai_interaction(
        endpoint=request.url.path,
        input_hash=hashlib.sha256(body).hexdigest(),
        output_hash=hashlib.sha256(output_body).hexdigest(),
        safety_score=output_analysis["scores"]
    )
    
    return response
```

---

## 🚀 Advanced Challenge

1. **Adversarial Testing**: Red team your own system
2. **Explainable AI**: Show reasoning behind decisions
3. **Fairness Metrics**: Continuous bias monitoring
4. **Stakeholder Input**: Community feedback mechanisms

**Next Day:** Production AI Systems
