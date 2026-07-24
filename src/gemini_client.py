import httpx
from src.config import GOOGLE_AI_API_KEY

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

async def call_gemini(query: str) -> str:
    """Send a query to Gemini 1.5 Flash via Google AI Studio."""
    params  = {"key": GOOGLE_AI_API_KEY}
    payload = {
        "contents": [{"parts": [{"text": query}]}]
    }

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(GEMINI_URL, params=params, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]

        except httpx.HTTPStatusError as e:
            return f"[Gemini error {e.response.status_code}]: {e.response.text}"
        except Exception as e:
            return f"[Unexpected error]: {str(e)}"