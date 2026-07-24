code = '''import asyncio
import json
import os
from src.plane_client import (
    get_issues, post_comment,
    update_status, create_subtask, get_comments
)
from src.ollama_client import call_ollama, analyze_complexity

STATES = {
    "backlog"     : "0e11f672-a785-47dc-8fa4-008e88fa21fe",
    "todo"        : "33a8760a-a263-47cb-9599-41546d17fcfa",
    "in_progress" : "eae5b2ac-b700-4123-8d57-826d595155e5",
    "done"        : "12c1639e-5772-4fbe-8c52-9725cee8e58a",
    "cancelled"   : "f3e4838f-af97-4ec1-95da-a713568267dd",
}

OUTPUT_DIR = os.getenv("OPENCLAW_OUTPUT_DIR", os.path.join(os.getcwd(), "outputs"))
processed = set()


def detect_file_extension(title, description):
    text = (title + " " + description).lower()
    if any(w in text for w in ["python", ".py", "flask", "django", "fastapi"]):
        return ".py"
    elif any(w in text for w in ["javascript", ".js", "node", "react", "express"]):
        return ".js"
    elif any(w in text for w in ["typescript", ".ts"]):
        return ".ts"
    elif any(w in text for w in ["html", "webpage", "landing", "frontend", "ui", "dark mode", "login", "dashboard"]):
        return ".html"
    elif any(w in text for w in ["sql", "database", "schema", "query", "migration"]):
        return ".sql"
    elif any(w in text for w in ["css", "style", "stylesheet"]):
        return ".css"
    elif any(w in text for w in ["json", "config", "configuration"]):
        return ".json"
    elif any(w in text for w in ["bash", "shell", "command"]):
        return ".sh"
    else:
        return ".md"


def clean_code_output(result):
    lines = result.strip().split("\\n")
    cleaned = []
    inside_block = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```") and not inside_block:
            inside_block = True
            continue
        elif stripped == "```" and inside_block:
            inside_block = False
            cleaned.append("")
            continue
        elif inside_block:
            cleaned.append(line)
    result_clean = "\\n".join(cleaned).strip()
    if not result_clean:
        result_clean = "\\n".join(
            line for line in lines
            if not line.strip().startswith("```")
        ).strip()
    return result_clean


def build_code_prompt(title, description, complexity, ext):
    lang_map = {
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".html": "HTML with embedded CSS and JavaScript in one single file",
        ".sql": "SQL",
        ".css": "CSS",
        ".json": "JSON",
        ".sh": "Bash",
    }
    lang = lang_map.get(ext, "code")
    lines = [
        "You are a senior software engineer working on a web application.",
        "Write the " + lang + " implementation for this feature.",
        "",
        "Feature: " + title,
        "Details: " + (description if description else "Standard implementation"),
        "Complexity: " + complexity,
        "",
        "RULES:",
        "- Output ONE single file only",
        "- For HTML: put everything in one file with style and script tags inside",
        "- Write ONLY the code, no markdown, no backticks, no explanations outside code",
        "- Add comments inside the code to explain key parts",
        "- Make it complete and functional",
        "",
        lang + " code:",
    ]
    return "\\n".join(lines)


def build_doc_prompt(title, description, complexity):
    lines = [
        "You are a senior software engineer and technical writer.",
        "",
        "Task: " + title,
        "Details: " + (description if description else "No additional details"),
        "Complexity: " + complexity,
        "",
        "Write a complete, detailed, actionable output.",
        "Be specific. Include all steps, decisions, and recommendations.",
        "",
        "Output:",
    ]
    return "\\n".join(lines)


async def wait_for_reply(issue_id, keywords, timeout_seconds=300):
    elapsed = 0
    interval = 15
    while elapsed < timeout_seconds:
        await asyncio.sleep(interval)
        elapsed += interval
        comments = await get_comments(issue_id)
        for comment in reversed(comments):
            text = comment.get("comment_html", "").lower()
            for keyword in keywords:
                if keyword in text:
                    return keyword
    return None


async def propose_subtasks(title, description, complexity):
    lines = [
        "You are a project manager breaking down a software task.",
        "",
        "Task: " + title,
        "Description: " + (description if description else "No description"),
        "Complexity: " + complexity,
        "",
        "Break this into 3 to 5 clear subtasks.",
        "Return ONLY a valid JSON array. No other text.",
        "",
        "Example:",
        "[",
        "  {\\"title\\": \\"Setup database\\", \\"description\\": \\"Create schema\\"},",
        "  {\\"title\\": \\"Build API\\", \\"description\\": \\"Create REST endpoints\\"}",
        "]",
        "",
        "JSON array:",
    ]
    prompt = "\\n".join(lines)
    result = await call_ollama(prompt, complexity="low")
    try:
        start = result.find("[")
        end = result.rfind("]") + 1
        if start == -1 or end == 0:
            raise ValueError("No JSON found")
        parsed = json.loads(result[start:end])
        if not isinstance(parsed, list):
            raise ValueError("Not a list")
        clean = []
        for item in parsed:
            if isinstance(item, dict) and "title" in item and "description" in item:
                clean.append({"title": str(item["title"]), "description": str(item["description"])})
            elif isinstance(item, str):
                clean.append({"title": item, "description": "Complete this subtask"})
        if not clean:
            raise ValueError("Empty list")
        return clean
    except Exception as e:
        print("[OpenClaw] Subtask parse error: " + str(e) + " using fallback")
        return [
            {"title": "Plan: " + title, "description": "Research and create implementation plan"},
            {"title": "Implement: " + title, "description": "Write the main implementation"},
            {"title": "Test: " + title, "description": "Test and verify the implementation"},
        ]


async def execute_single_task(issue_id, title, description, complexity):
    ext = detect_file_extension(title, description)
    is_code = ext != ".md"
    if is_code:
        prompt = build_code_prompt(title, description, complexity, ext)
    else:
        prompt = build_doc_prompt(title, description, complexity)
    result = await call_ollama(prompt, complexity=complexity)
    if is_code:
        result = clean_code_output(result)
    refusal_signals = ["i can\'t", "i cannot", "i\'m unable", "i am unable", "not able to"]
    if any(s in result.lower()[:150] for s in refusal_signals):
        print("[OpenClaw] Refused, retrying...")
        retry = "Write working code for: " + title + ". Output only the code."
        result = await call_ollama(retry, complexity=complexity)
        if is_code:
            result = clean_code_output(result)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
    filename = OUTPUT_DIR + "/" + safe_title[:50] + "_" + issue_id[:8] + ext
    with open(filename, "w", encoding="utf-8") as f:
        if not is_code:
            f.write("# " + title + "\\n\\n**Generated by OpenClaw**\\n\\n---\\n\\n")
        f.write(result)
    print("[OpenClaw] Saved to OneDrive: " + filename)
    return result, filename


async def process_issue(issue):
    issue_id = issue["id"]
    title = issue["name"]
    description = issue.get("description", "") or ""
    if issue.get("parent"):
        print("[OpenClaw] Skipping subtask: " + title)
        return
    print("\\n[OpenClaw] Processing: " + title)
    print("[OpenClaw] Analyzing complexity...")
    complexity = await analyze_complexity(title, description)
    print("[OpenClaw] Complexity: " + complexity)
    model_used = "llama3.2:latest" if complexity == "low" else "qwen3:8b" if complexity == "medium" else "llama3.1:8b"
    await update_status(issue_id, STATES["in_progress"])
    comment1 = "OpenClaw here. I picked up this task.\\n\\nComplexity: " + complexity.upper() + " | Model: " + model_used + "\\n\\nDoes this task need subtasks?\\nReply yes or no."
    await post_comment(issue_id, comment1)
    print("[OpenClaw] Waiting for yes/no...")
    reply = await wait_for_reply(issue_id, ["yes", "no"], timeout_seconds=300)
    if reply is None:
        print("[OpenClaw] No reply, proceeding without subtasks")
        await post_comment(issue_id, "No reply received. Executing main task directly.")
        reply = "no"
    if reply == "yes":
        print("[OpenClaw] Proposing subtasks...")
        subtasks = await propose_subtasks(title, description, complexity)
        subtask_list = "\\n".join(["- " + s["title"] + ": " + s["description"] for s in subtasks])
        comment2 = "Proposed subtasks:\\n\\n" + subtask_list + "\\n\\nReply approve to create them.\\nReply skip to execute main task directly."
        await post_comment(issue_id, comment2)
        print("[OpenClaw] Waiting for approve/skip...")
        approval = await wait_for_reply(issue_id, ["approve", "skip"], timeout_seconds=300)
        if approval == "approve":
            print("[OpenClaw] Creating subtasks...")
            for subtask in subtasks:
                created = await create_subtask(issue_id, subtask["title"], subtask["description"])
                subtask_id = created.get("id", issue_id)
                await post_comment(issue_id, "Working on: " + subtask["title"] + "...")
                print("[OpenClaw] Executing subtask: " + subtask["title"])
                result, filename = await execute_single_task(subtask_id, subtask["title"], subtask["description"], complexity)
                summary = result[:400] + "..." if len(result) > 400 else result
                await post_comment(issue_id, "Done: " + subtask["title"] + "\\n\\nOutput: " + filename + "\\n\\n" + summary)
            await post_comment(issue_id, "All " + str(len(subtasks)) + " subtasks completed. Check OneDrive OpenClaw_Outputs folder.")
            await update_status(issue_id, STATES["done"])
            print("[OpenClaw] All subtasks done: " + title)
            return
        else:
            await post_comment(issue_id, "Subtasks skipped. Executing main task directly.")
    print("[OpenClaw] Executing main task...")
    result, filename = await execute_single_task(issue_id, title, description, complexity)
    summary = result[:500] + "..." if len(result) > 500 else result
    await post_comment(issue_id, "Task completed.\\n\\nOutput saved to OneDrive: " + filename + "\\n\\nResult:\\n" + summary)
    await update_status(issue_id, STATES["done"])
    print("[OpenClaw] Done: " + title)
    print("[OpenClaw] Output: " + filename)


async def run_agent(poll_interval=30):
    print("=" * 55)
    print("  OPENCLAW AGENT STARTED")
    print("  Polling every " + str(poll_interval) + " seconds")
    print("  Watching for Todo tasks...")
    print("  Output: " + OUTPUT_DIR)
    print("=" * 55)
    while True:
        try:
            issues = await get_issues()
            for issue in issues:
                issue_id = issue["id"]
                state_id = issue.get("state")
                is_parent = not issue.get("parent")
                if state_id == STATES["todo"] and is_parent and issue_id not in processed:
                    processed.add(issue_id)
                    asyncio.create_task(process_issue(issue))
        except Exception as e:
            print("[OpenClaw] Error: " + str(e))
        await asyncio.sleep(poll_interval)


if __name__ == "__main__":
    asyncio.run(run_agent())
'''

with open("src/openclaw_agent.py", "w", encoding="utf-8") as f:
    f.write(code)

print("File written successfully")