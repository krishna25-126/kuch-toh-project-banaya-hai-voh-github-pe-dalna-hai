# Smart Query Router & LLM Ensemble

An asynchronous Python AI agent that routes user queries to a suitable category, runs multiple model workflows when useful, and uses an LLM judge to select a final answer. The project also exposes its capabilities through the **Model Context Protocol (MCP)** for MCP-compatible clients.

**Repository:** [an-ai-framework-with-adaptive-llm-routing](https://github.com/krishna25-126/an-ai-framework-with-adaptive-llm-routing)

## Overview

Different prompts need different approaches. A simple factual question may be handled by one model, while coding, creative-writing, general reasoning, or web-search queries can benefit from a group of models. This project combines rule-based routing, LLM-based classification, parallel model calls, and answer judging in one workflow.

## Features

- **Hybrid routing:** Uses keyword/rule matching first and an LLM classifier when a query is ambiguous.
- **Query categories:** `simple`, `search`, `coding`, `creative`, and `general`.
- **Direct path for simple queries:** Avoids the full ensemble for simple requests.
- **Parallel model execution:** Calls selected model workflows concurrently with Python `asyncio`.
- **LLM answer judge:** Compares successful responses and chooses a winning answer.
- **Search workflows:** Includes search-enabled pipelines for requests needing current information.
- **MCP tools:** Exposes `smart_query` and `explain_routing`.
- **Evaluation utilities:** Includes scripts and CSV/text outputs for reviewing judge evaluations and generating reports.

## How It Works

```text
User Query
    |
    v
Hybrid Router
    |
    +--> Keyword/rule match succeeds? -- Yes --> Choose category
    |                                    No
    |                                    v
    |                             LLM classification
    v
Select model(s)
    |
    +--> Simple query --> Call configured simple model
    |
    +--> Other query --> Run selected models concurrently
                               |
                               v
                        Collect valid answers
                               |
                               v
                           LLM Judge
                               |
                               v
                      Return winning answer
```

## Query Categories

| Category | Intended use |
|---|---|
| `simple` | Basic factual questions suitable for a direct response |
| `search` | Questions needing current or live web information |
| `coding` | Writing, debugging, or explaining code |
| `creative` | Stories, poems, essays, and other creative content |
| `general` | Complex questions requiring deeper explanation or advice |

The model groups and routing keywords are configured in the project. Results depend on configured providers, model availability, and API access.

## Tech Stack

- Python and `asyncio`
- Model Context Protocol (MCP) Python SDK
- OpenRouter and Gemini client modules
- `python-dotenv` for environment configuration
- `httpx` for HTTP requests
- Tavily Python client for search features
- CSV/text files for evaluation results

See [`requirements.txt`](requirements.txt) for dependencies.

## Repository Structure

```text
.
├── src/
│   ├── router.py              # Hybrid routing and LLM classification
│   ├── ensemble.py            # Parallel model calls and answer selection
│   ├── openrouter_client.py   # OpenRouter model client
│   ├── gemini_client.py       # Gemini model client
│   ├── judge.py               # Candidate-answer judging
│   ├── search_pipeline.py     # Search-enabled workflows
│   └── config.py              # Routing and model configuration
├── tests/                     # Tests
├── outputs/                   # Generated outputs
├── agent.py                   # Interactive terminal agent
├── server.py                  # MCP server
├── requirements.txt           # Python dependencies
└── .env.example               # Example environment configuration
```

This is a guide to the main components; check the repository for the current files and implementation.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/krishna25-126/an-ai-framework-with-adaptive-llm-routing.git
cd an-ai-framework-with-adaptive-llm-routing
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure API keys

Copy `.env.example` to `.env` and fill in the credentials required by the providers/search integrations enabled in your configuration.

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Use the variable names from `.env.example`. Never commit API keys, tokens, or other secrets to GitHub.

## Run the Interactive Agent

```bash
python agent.py
```

Enter a query at the prompt. Type `exit`, `quit`, or `bye` to stop. The agent reports details such as the detected category, whether rules or LLM classification made the decision, the models used, and the selected winner.

## Run the MCP Server

```bash
python server.py
```

The server uses **stdio transport** and is intended to be launched by an MCP-compatible client. Configure the client with the correct Python executable and the full path to this repository's `server.py`. Run it from the project directory or ensure the project is on Python's import path.

### Available MCP tools

- **`smart_query`** — Accepts a `query`, routes it, runs the selected model workflow, and returns routing information with the chosen answer.
- **`explain_routing`** — Accepts a `query` and reports the predicted category, routing method, candidate models, and judging criteria without running the full answer-generation ensemble.

## Evaluation and Outputs

The repository includes evaluation/reporting utilities such as `evaluate_judges.py` and `generate_report.py`, along with CSV and text evaluation artifacts. Review each script's arguments and configuration before running it. Results depend on the models, prompts, data, and provider responses used in that run.

## Troubleshooting

- **Missing API key:** Check `.env.example` and ensure the corresponding value exists in your local `.env`.
- **Provider errors or rate limits:** Verify credentials, model availability, network access, and provider limits.
- **No model response:** Failed model calls are skipped; a fallback message is returned if all models fail.
- **Import errors:** Run commands from the repository root with the virtual environment activated and dependencies installed.
- **MCP client cannot start the server:** Verify the Python executable, working directory, and absolute path to `server.py`.

## Possible Future Improvements

- Add automated tests for routing decisions and model failures.
- Track latency, token usage, and cost per provider.
- Add structured metrics for answer quality and consistency.
- Improve observability with logs and error summaries.
- Add configurable timeouts, retries, and fallback policies.
- Document reproducible benchmark datasets and evaluation methodology.

## Contributing

Suggestions and improvements are welcome. For substantial changes, open an issue first to discuss the proposed update. Keep credentials and private evaluation data out of commits.

## Author

**Krishna Pareek**

- GitHub: [@krishna25-126](https://github.com/krishna25-126)
- LinkedIn: [Krishna Pareek](https://www.linkedin.com/in/krishna-pareek-439a03304/)

## License

No license information was confirmed from the repository page. Add a `LICENSE` file before specifying how others may use, modify, or distribute this project.
