# Day 075 - AI Ethics & Safety

🎯 **Objective**
Implement ethical AI practices and safety measures in AI-powered applications.

📚 **Concepts Covered**
- Bias detection and mitigation
- Content moderation
- Privacy protection
- Transparency requirements
- Accountability mechanisms
- Harmful content prevention
- Responsible AI guidelines

🧠 **Theory**

## Implementation

**Content Moderation:**
```python
from perspectiveapi import PerspectiveAPIService

class ContentModerator:
    def __init__(self, api_key: str):
        self.perspective = PerspectiveAPIService(api_key)
        self.thresholds = {
            "toxicity": 0.8,
            "severe_toxicity": 0.7,
            "identity_attack": 0.75,
            "sexual_explicit": 0.8
        }
    
    async def analyze_content(self, text: str) -> dict:
        scores = await self.perspective.analyze(text)
        
        flags = {}
        for attribute, score in scores.items():
            flags[attribute] = score > self.thresholds.get(attribute, 0.8)
        
        return {
            "scores": scores,
            "flags": flags,
            "safe": not any(flags.values())
        }
    
    async def moderate_user_input(self, text: str) -> bool:
        analysis = await self.analyze_content(text)
        
        if not analysis["safe"]:
            flagged_attrs = [k for k, v in analysis["flags"].items() if v]
            raise ContentPolicyViolation(
                f"Content violates policy: {', '.join(flagged_attrs)}"
            )
        
        return True
```

**Privacy Protection:**
```python
import re
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

class PrivacyProtector:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
    
    def detect_pii(self, text: str) -> list:
        """Detect personally identifiable information"""
        results = self.analyzer.analyze(
            text=text,
            language="en",
            entities=[
                "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER",
                "CREDIT_CARD", "US_SSN", "LOCATION"
            ]
        )
        return results
    
    def anonymize_text(self, text: str) -> str:
        """Remove/replace PII from text"""
        analyzer_results = self.detect_pii(text)
        
        anonymized = self.anonymizer.anonymize(
            text=text,
            analyzer_results=analyzer_results,
            operators={
                "PERSON": {"type": "replace", "new_value": "[REDACTED]"},
                "EMAIL_ADDRESS": {"type": "replace", "new_value": "[EMAIL]"},
                "PHONE_NUMBER": {"type": "replace", "new_value": "[PHONE]"}
            }
        )
        
        return anonymized.text
    
    def should_block_request(self, text: str) -> bool:
        """Block requests with sensitive data"""
        pii = self.detect_pii(text)
        # Block if contains credit card or SSN
        sensitive_types = {"CREDIT_CARD", "US_SSN"}
        return any(r.entity_type in sensitive_types for r in pii)
```

🔍 **Real-World Context**
Responsible AI deployment, compliance with regulations (GDPR, CCPA), brand safety, user protection, ethical guidelines
