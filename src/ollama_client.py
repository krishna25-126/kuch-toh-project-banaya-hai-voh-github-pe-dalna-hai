import httpx
import asyncio
import subprocess

OLLAMA_URL = "http://localhost:11434"

MODEL_MAP = {
    "low"    : "llama3.2:latest",
    "medium" : "llama3.1:8b",
    "high"   : "gemma3:12b",
}
async def ensure_ollama_running():
    """Check if Ollama is running — start it if not."""
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            await client.get(OLLAMA_URL)
            return True
    except Exception:
        print("[Ollama] Not running — starting...")
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        await asyncio.sleep(5)
        return True


async def _call_once(prompt, model, timeout=180):
    """Single Ollama API call."""
    async with httpx.AsyncClient(timeout=timeout) as client:
        r = await client.post(
            OLLAMA_URL + "/api/chat",
            json={
                "model"   : model,
                "messages": [{"role": "user", "content": prompt}],
                "stream"  : False,
                "options" : {
                    "num_predict" : 2048,
                    "temperature" : 0.7,
                }
            }
        )
        r.raise_for_status()
        return r.json()["message"]["content"]


async def call_ollama(prompt, complexity="medium"):
    """Call Ollama with auto-restart and retry on failure."""
    await ensure_ollama_running()
    model = MODEL_MAP.get(complexity, "qwen3:8b")

    try:
        return await _call_once(prompt, model)
    except Exception as e:
        print("[Ollama] Failed (" + str(e)[:50] + ") — retrying with small model...")
        await asyncio.sleep(3)
        try:
            return await _call_once(prompt, "llama3.2:latest", timeout=120)
        except Exception as e2:
            return "[Ollama error]: " + str(e2)


async def analyze_complexity(title, description):
    """Estimate task complexity — returns low/medium/high."""
    prompt = (
        "Classify this task complexity as one word: low, medium, or high\n\n"
        "Task: " + title + "\n"
        "Description: " + (description if description else "No description") + "\n\n"
        "low=simple quick task, medium=multiple steps, high=complex major feature\n\n"
        "One word answer:"
    )
    result = await call_ollama(prompt, complexity="low")
    word = result.strip().lower().split()[0] if result.strip() else "medium"
    return word if word in ["low", "medium", "high"] else "medium"