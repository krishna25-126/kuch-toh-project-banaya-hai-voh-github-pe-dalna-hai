import httpx
import asyncio
from src.config import OPENROUTER_API_KEY

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# fallback chain — if first model fails try next
FALLBACK_CHAIN = [
    "meta-llama/llama-3.2-3b-instruct:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "openai/gpt-oss-120b:free",
    "nousresearch/hermes-3-llama-3.1-405b:free",
]

async def call_openrouter(query: str, model: str) -> str:
    """Send a query to any model via OpenRouter and return the answer."""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": query}],
    }

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(OPENROUTER_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

        except httpx.HTTPStatusError as e:
            return f"[OpenRouter error {e.response.status_code}]: {e.response.text}"
        except Exception as e:
            return f"[Unexpected error]: {str(e)}"


async def call_openrouter_with_fallback(query: str, preferred_model: str) -> tuple[str, str]:
    """
    Try preferred model first.
    If rate limited or failed — automatically try fallback chain.
    Returns (answer, model_used)
    """
    models_to_try = [preferred_model] + [m for m in FALLBACK_CHAIN if m != preferred_model]

    for model in models_to_try:
        answer = await call_openrouter(query, model)
        if not answer.startswith("[OpenRouter error"):
            return answer, model
        
        # if rate limited wait and retry once
        if "429" in answer:
            await asyncio.sleep(5)
            answer = await call_openrouter(query, model)
            if not answer.startswith("[OpenRouter error"):
                return answer, model

    return "All models failed to respond.", "none"