# Multi-Agent Research System

A source-grounded research assistant built with **LangGraph**, **LangChain**, **Ollama**, **Tavily**, **FastAPI**, and **Streamlit**. A deterministic graph coordinates five specialized roles: planner, researcher, analyst, source verifier, and writer.

> Designed for local development on CPU-only machines. Ollama inference can be slower without a dedicated GPU. Live web search requires a Tavily API key.

## Architecture

```mermaid
flowchart TD
    A[Research question] --> B[Planner]
    B --> C[Web researcher]
    C --> D[Analyst]
    D --> E[Source verifier]
    E --> F[Report writer]
    F --> G[Cited research report]
```

| Agent | Responsibility |
|---|---|
| Planner | Breaks the question into focused research angles. |
| Researcher | Searches the web and collects source titles, URLs, and excerpts. |
| Analyst | Synthesizes themes, evidence, disagreements, and gaps. |
| Source verifier | Reviews whether claims are traceable to retrieved excerpts; it does not guarantee truth. |
| Writer | Produces a structured Markdown report with numbered source citations. |

The graph uses explicit sequential transitions instead of an uncontrolled agent loop. This makes the workflow predictable and testable.

## Quick start

### 1. Requirements
- Python 3.10+
- [Ollama](https://ollama.com/) installed and running
- A [Tavily API key](https://tavily.com/) for live web search

### 2. Install

```bash
git clone https://github.com/Sajidison/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure

Copy `.env.example` to `.env` and add your Tavily key. On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Never commit real credentials. The repository ignores `.env`.

### 4. Pull the local model

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running at `http://localhost:11434`.

### 5. Start the API

```bash
uvicorn api.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for interactive API documentation.

### 6. Start the Streamlit interface

In a second terminal:

```bash
streamlit run frontend/streamlit_app.py
```

## API

- `GET /health` — reports basic service/configuration status; it does not perform dependency checks.
- `POST /research` — runs the research workflow.

Example request:

```json
{
  "question": "How are small businesses using AI agents in customer support?",
  "max_results": 6
}
```

The response includes the report, source metadata, plan, analysis, source review, and any search errors.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server |
| `OLLAMA_MODEL` | `llama3.2:3b` | Local chat model |
| `LLM_TEMPERATURE` | `0.2` | Generation temperature |
| `TAVILY_API_KEY` | empty | Web search credential |
| `MAX_SEARCH_RESULTS` | `6` | Default result count |

## Project structure

```text
api/main.py
frontend/streamlit_app.py
research_system/
  config.py
  graph.py
  llm.py
  nodes.py
  schemas.py
  search.py
  state.py
tests/
  test_graph.py
  test_search.py
.env.example
requirements.txt
```

## Reliability and limitations

- Citations point to retrieved search results; they do not prove every statement on a source page.
- The source verifier checks traceability against snippets and does not independently browse every page.
- Search coverage and excerpts depend on Tavily and indexed web content.
- The model may still produce mistakes. Open original sources and review important claims.
- Authentication, rate limiting, persistent job storage, and deployment hardening are not included; add them before exposing the API publicly.
- Automated tests mock external services. They do not demonstrate that live Ollama/Tavily calls have been tested.

## Tests

```bash
pytest -q
```

## License

MIT
