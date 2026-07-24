"""
Test routing + ensemble logic without API calls.
Run: python tests\test_router.py
"""
import sys
sys.path.insert(0, ".")

from src.config import KEYWORDS, MODEL_GROUPS, keyword_match

def rule_based_route(query: str):
    for category, words in KEYWORDS.items():
        if keyword_match(query, words):
            return category, True
    return None, False

test_cases = [
    ("debug this Python function",         "coding"),
    ("latest news about AI today",         "search"),
    ("write a poem about the ocean",       "creative"),
    ("what is the capital of France?",     None),
    ("fix this bug in my code",            "coding"),
    ("current price of Bitcoin",           "search"),
    ("tell me a story about dragons",      "creative"),
    ("explain how gravity works",          None),
    ("who won the championship this week", "search"),
    ("write a blog post about coffee",     "creative"),
]

print("=" * 60)
print("ROUTING + ENSEMBLE TEST")
print("=" * 60)

correct = 0
for query, expected in test_cases:
    category, confident = rule_based_route(query)
    models = MODEL_GROUPS.get(category, "→ LLM classifier") if category else "→ LLM classifier"

    status = ""
    if expected is None and not confident:
        status = "✅ correctly sent to LLM"
        correct += 1
    elif category == expected:
        status = "✅"
        correct += 1
    else:
        status = f"❌ expected {expected}"

    print(f"\nQuery    : {query}")
    print(f"Category : {category or 'none'} | Confident: {confident}")
    if isinstance(models, list):
        print(f"Compete  : {', '.join(models)}")
    else:
        print(f"Compete  : {models}")
    print(f"Result   : {status}")

print("\n" + "=" * 60)
print(f"Score: {correct}/{len(test_cases)}")
print("=" * 60)