from src.config import JUDGE_MODEL
from src.openrouter_client import call_openrouter


async def judge_answers(query: str, answers: dict) -> tuple[str, str]:
    """
    Llama reads all answers and picks the most accurate one.
    
    answers = {"model_name": "answer text", ...}
    Returns (best_answer, winning_model)
    """

    # build the comparison prompt
    options = "\n\n".join([
        f"Answer {i+1} (from {model}):\n{answer}"
        for i, (model, answer) in enumerate(answers.items())
    ])

    prompt = f"""You are an expert judge evaluating AI answers for accuracy.

Query: {query}

{options}

Which answer is the MOST ACCURATE and COMPLETE?

Reply in this exact format:
WINNER: [Answer number]
REASON: [one sentence why]
"""

    result = await call_openrouter(prompt, model=JUDGE_MODEL)

    # parse winner number from response
    try:
        lines = result.strip().split("\n")
        winner_line = [l for l in lines if l.startswith("WINNER:")][0]
        winner_num  = int(''.join(filter(str.isdigit, winner_line))) - 1
        winner_model = list(answers.keys())[winner_num]
        best_answer  = list(answers.values())[winner_num]
        return best_answer, winner_model

    except Exception:
        # if parsing fails return first answer as fallback
        first_model  = list(answers.keys())[0]
        first_answer = list(answers.values())[0]
        return first_answer, first_model