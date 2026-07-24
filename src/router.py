from src.config import KEYWORDS, MODEL_GROUPS, SIMPLE_MODEL, keyword_match
from src.openrouter_client import call_openrouter


async def llm_classify(query: str) -> str:
    """Use Llama to classify ambiguous queries."""
    prompt = f"""Classify this query into exactly one category.
Categories:
- simple   : basic factual questions any model can answer instantly
- search   : needs current/live information from the web
- coding   : involves writing, fixing, or explaining code
- creative : writing stories, poems, essays, creative content
- general  : complex questions needing deep explanation or advice

Query: {query}

Reply with just the category word, nothing else."""

    result = await call_openrouter(prompt, model="meta-llama/llama-3.3-70b-instruct:free")
    category = result.strip().lower().split()[0]
    valid = {"simple", "search", "coding", "creative", "general"}
    return category if category in valid else "general"


def rule_based_route(query: str):
    """Try to classify using keywords. Returns (category, confident)."""
    # search checked before simple to avoid conflicts
    for category in ["search", "coding", "creative", "simple"]:
        words = KEYWORDS.get(category, [])
        if keyword_match(query, words):
            return category, True
    return None, False


async def hybrid_route(query: str) -> tuple[str, list, str]:
    """
    Main router.
    Returns (category, list_of_models, method_used)
    For simple queries returns (category, [], method) — no ensemble
    """
    category, confident = rule_based_route(query)

    if not confident:
        category = await llm_classify(query)
        method = "llm"
    else:
        method = "rules"

    models = MODEL_GROUPS.get(category, MODEL_GROUPS["general"])
    return category, models, method