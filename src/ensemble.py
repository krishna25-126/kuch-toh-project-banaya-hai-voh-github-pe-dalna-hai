import asyncio
from src.search_pipeline import search_with_llama, search_with_gemini
from src.openrouter_client import call_openrouter
from src.gemini_client import call_gemini
from src.judge import judge_answers


async def call_model(query: str, model: str) -> tuple[str, str]:
    """Call the right handler based on model name. Returns (model, answer)."""

    if model == "search_pipeline_llama":
        answer = await search_with_llama(query)

    elif model == "search_pipeline_gemini":
        answer = await search_with_gemini(query)

    elif model.startswith("google/gemini"):
        answer = await call_gemini(query)

    else:
        answer = await call_openrouter(query, model)

    return model, answer


async def run_ensemble(query: str, models: list) -> tuple[str, str, dict]:
    """
    Send query to all models in parallel.
    Judge picks the best answer.
    Returns (best_answer, winning_model, all_answers)
    """

    # call all models at the same time
    tasks = [call_model(query, model) for model in models]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # collect successful answers
    answers = {}
    for result in results:
        if isinstance(result, Exception):
            continue
        model, answer = result
        if not answer.startswith("["):  # skip error responses
            answers[model] = answer

    if not answers:
        return "All models failed to respond.", "none", {}

    # if only one answer came back skip judging
    if len(answers) == 1:
        model = list(answers.keys())[0]
        return answers[model], model, answers

    # judge picks the best
    best_answer, winning_model = await judge_answers(query, answers)
    return best_answer, winning_model, answers