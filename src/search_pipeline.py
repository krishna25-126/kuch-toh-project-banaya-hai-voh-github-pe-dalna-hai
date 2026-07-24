import httpx
from src.config import TAVILY_API_KEY
from src.openrouter_client import call_openrouter_with_fallback
from src.gemini_client import call_gemini

TAVILY_URL = "https://api.tavily.com/search"

async def tavily_search(query: str) -> str:
    """Get web search results from Tavily."""
    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.post(
                TAVILY_URL,
                json={
                    "api_key": TAVILY_API_KEY,
                    "query": query,
                    "max_results": 5,
                    "search_depth": "basic",
                }
            )
            response.raise_for_status()
            results = response.json().get("results", [])

            if not results:
                return "No search results found."

            return "\n\n".join([
                f"Source: {r['url']}\n{r['content']}"
                for r in results
            ])

        except Exception as e:
            return f"[Search error]: {str(e)}"


async def search_with_llama(query: str) -> str:
    """Tavily search + best available free model summarizer."""
    snippets = await tavily_search(query)

    if snippets.startswith("[Search error]"):
        return snippets

    prompt = f"""Answer this query using these web search results.

Query: {query}

Search Results:
{snippets}

Give a clear, accurate, concise answer based only on the search results above.
"""
    answer, model = await call_openrouter_with_fallback(
        prompt,
        preferred_model="meta-llama/llama-3.3-70b-instruct:free"
    )
    return answer


async def search_with_gemini(query: str) -> str:
    """Tavily search + Gemini summarizer."""
    snippets = await tavily_search(query)

    if snippets.startswith("[Search error]"):
        return snippets

    prompt = f"""Answer this query using these web search results.

Query: {query}

Search Results:
{snippets}

Give a clear, accurate, concise answer based only on the search results above.
"""
    return await call_gemini(prompt)