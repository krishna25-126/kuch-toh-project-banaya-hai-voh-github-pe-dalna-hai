import os
import re
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GOOGLE_AI_API_KEY  = os.getenv("GOOGLE_AI_API_KEY")
TAVILY_API_KEY     = os.getenv("TAVILY_API_KEY")

# Judge model
JUDGE_MODEL = "nousresearch/hermes-3-llama-3.1-405b:free"

# Single fast model for simple questions — no ensemble needed
SIMPLE_MODEL = "meta-llama/llama-3.2-3b-instruct:free"

# Model groups per category — these compete against each other
MODEL_GROUPS = {
    "simple": [],  # handled separately, no competition
    "search": [
        "search_pipeline_llama",
        "search_pipeline_gemini",
    ],
    "coding": [
        "qwen/qwen3-next-80b-a3b-instruct:free",
        "openai/gpt-oss-120b:free",
        "meta-llama/llama-3.3-70b-instruct:free",
    ],
    "creative": [
        "meta-llama/llama-3.3-70b-instruct:free",
        "openai/gpt-oss-120b:free",
    ],
    "general": [
        "openai/gpt-oss-120b:free",
        "meta-llama/llama-3.3-70b-instruct:free",
        "nousresearch/hermes-3-llama-3.1-405b:free",
    ],
}

# Keywords for rule-based routing
KEYWORDS = {
    "simple": [
        "what is", "who is", "who was", "when was", "when did",
        "where is", "how many", "what does", "define", "meaning of",
        "what are", "how old", "what year", "which country", "capital of",
    ],
    "search": [
        "latest", "news", "today", "current", "who won",
        "what happened", "recent", "right now",
        "this week", "price of", "weather",
    ],
    "coding": [
        "code", "function", "bug", "debug", "error",
        "program", "script", "algorithm", "class",
        r"\bapi\b", "database", "sql", "python",
        "javascript", "fix this", "refactor",
    ],
    "creative": [
        "write", "story", "poem", "creative", "imagine",
        "essay", "blog", "caption", "slogan", "invent",
    ],
}

def keyword_match(query: str, words: list) -> bool:
    q = query.lower()
    for word in words:
        pattern = word if word.startswith(r"\b") else rf"\b{re.escape(word)}\b"
        if re.search(pattern, q):
            return True
    return False