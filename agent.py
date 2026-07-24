import asyncio
from src.router import hybrid_route
from src.ensemble import run_ensemble
from src.openrouter_client import call_openrouter_with_fallback
from src.config import SIMPLE_MODEL

async def smart_query(query: str) -> str:
    """Main tool — routes query and returns best answer."""

    # step 1 — route
    category, models, method = await hybrid_route(query)

    print(f"\n[Agent] Category  : {category}")
    print(f"[Agent] Decided by: {method}")

    # step 2 — simple queries answered directly
    if category == "simple":
        print(f"[Agent] Model     : {SIMPLE_MODEL} (direct)")
        answer, model = await call_openrouter_with_fallback(query, SIMPLE_MODEL)
        print(f"[Agent] Used      : {model}")
        return answer

    # step 3 — all others run ensemble
    print(f"[Agent] Competing : {', '.join(models)}")
    best_answer, winner, all_answers = await run_ensemble(query, models)
    print(f"[Agent] Winner    : {winner}")
    return best_answer


async def agent_loop():
    """Main agent loop — keeps running until you type exit."""

    print("=" * 55)
    print("  SMART QUERY AGENT")
    print("  Powered by: Router + Ensemble + Llama Judge")
    print("  Type 'exit' to quit")
    print("=" * 55)

    while True:
        print()
        task = input("You: ").strip()

        if not task:
            continue

        if task.lower() in ["exit", "quit", "bye"]:
            print("Agent: Goodbye!")
            break

        print("\n[Agent] Processing your query...")

        try:
            answer = await smart_query(task)
            print(f"\nAgent: {answer}")

        except Exception as e:
            print(f"\n[Agent] Error: {str(e)}")

        print("\n" + "-" * 55)


if __name__ == "__main__":
    asyncio.run(agent_loop())