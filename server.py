import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

from src.router import hybrid_route
from src.ensemble import run_ensemble

app = Server("smart-query-router")


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="smart_query",
            description=(
                "Sends your query to multiple free AI models in parallel, "
                "then Llama judges all answers and returns the most accurate one."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The question or task you want answered"
                    }
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="explain_routing",
            description="Shows which models would compete for a query and why, without calling them.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to analyze"
                    }
                },
                "required": ["query"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:

    query = arguments.get("query", "").strip()
    if not query:
        return [types.TextContent(type="text", text="Error: query cannot be empty.")]

    # ── Tool 1: smart_query ─────────────────────────────────────────────
    if name == "smart_query":

        # step 1 — route
        category, models, method = await hybrid_route(query)

        # step 2 — simple queries skip ensemble
        if category == "simple":
            from src.openrouter_client import call_openrouter
            from src.config import SIMPLE_MODEL
            best_answer = await call_openrouter(query, SIMPLE_MODEL)
            winning_model = SIMPLE_MODEL
            all_answers = {SIMPLE_MODEL: best_answer}

        # step 3 — all other categories run ensemble
        else:
            best_answer, winning_model, all_answers = await run_ensemble(query, models)

        # step 4 — build response
        competed = "\n".join([f"  - {m}" for m in all_answers.keys()])
        response = (
            f"**Routing**\n"
            f"- Category   : {category}\n"
            f"- Decided by : {method}\n"
            f"- Competed   :\n{competed}\n"
            f"- Winner     : {winning_model}\n\n"
            f"---\n\n"
            f"{best_answer}"
        )
        return [types.TextContent(type="text", text=response)]

    # ── Tool 2: explain_routing ─────────────────────────────────────────
    elif name == "explain_routing":

        category, models, method = await hybrid_route(query)
        model_list = "\n".join([f"  - {m}" for m in models])
        explanation = (
            f"**Routing Analysis**\n\n"
            f"Query      : {query}\n"
            f"Category   : {category}\n"
            f"Decided by : {method}\n"
            f"Models that would compete:\n{model_list}\n\n"
            f"Judge      : meta-llama/llama-3.1-8b-instruct:free\n"
            f"Criteria   : most accurate and complete answer wins"
        )
        return [types.TextContent(type="text", text=explanation)]

    return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())