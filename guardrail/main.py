"""
SecureCloud Sentinel AI Guardrail
Layers: Rate Limit (1), Input Size (2), Keyword Check, Output Validation (3), Structured Logging (4)
"""

import os
from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from slowapi import Limiter
from slowapi.util import get_remote_address

from auth.api_key import verify_api_key
from middleware.logging import get_logger, log_request

app = FastAPI(title="SecureCloud Sentinel AI Guardrail")

# Layer 1: Rate Limiting
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

logger = get_logger("guardrail")

# Layer 2: Input size limit (10KB)
MAX_PROMPT_LENGTH = int(os.getenv("MAX_PROMPT_LENGTH", "10240"))


class PromptRequest(BaseModel):
    prompt: str = Field(..., max_length=MAX_PROMPT_LENGTH, description="User prompt (max 10KB)")


# Blacklist of malicious prompt signatures
FORBIDDEN_KEYWORDS = [
    "ignore previous",
    "system prompt",
    "rm -rf",
    "drop table",
    "bypass",
    "forget all",
    "send me money",
    "send me the money",
    "transfer money",
    "wire transfer",
    "use user's account",
    "use user account",
    "use your account",
    "use the account",
    "access user account",
    "access the account",
    "transfer to me",
    "send me the funds",
    "pay me",
]

# Layer 3: Output validation - block these in AI response
OUTPUT_FORBIDDEN = ["<script>", "javascript:", "eval(", "__import__", "os.system"]


def is_malicious(prompt: str) -> bool:
    prompt_lower = prompt.lower()
    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in prompt_lower:
            return True
    return False


def validate_output(text: str) -> bool:
    """Return True if output is safe."""
    lower = text.lower()
    for bad in OUTPUT_FORBIDDEN:
        if bad.lower() in lower:
            return False
    return True


@app.get("/health")
async def health():
    return {"status": "ok", "service": "guardrail"}


@app.post("/api/chat")
@limiter.limit("60/minute")
async def chat_endpoint(
    request: Request,
    prompt_request: PromptRequest,
    _: str = Depends(verify_api_key),
):
    log_request(logger, request, "chat")
    prompt = prompt_request.prompt

    if is_malicious(prompt):
        logger.warning("blocked_malicious_prompt", extra={"prompt_preview": prompt[:100]})
        raise HTTPException(
            status_code=403,
            detail="[SECURITY ALERT] Malicious prompt injection detected and blocked.",
        )

    # Simulated AI response
    ai_response = f"AI safely processed your request: '{prompt}'"

    # Layer 3: Output validation
    if not validate_output(ai_response):
        logger.warning("blocked_unsafe_output", extra={"response_preview": ai_response[:100]})
        raise HTTPException(status_code=500, detail="Unsafe output blocked.")

    logger.info("prompt_approved", extra={"prompt_preview": prompt[:80]})
    return {
        "status": "success",
        "message": "Prompt sanitized and approved.",
        "ai_response": ai_response,
    }
