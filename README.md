# Multi-Agent Research System

A source-grounded research assistant built with **LangGraph**, **LangChain**, **Ollama**, **Tavily**, **FastAPI**, and **Streamlit**. A deterministic graph coordinates specialized research roles: planner, researcher, analyst, fact-checker, and writer.

> This is a portfolio starter. Search requires a Tavily API key; local generation uses Ollama. The project is designed to run without a dedicated GPU, although CPU inference will be slower.

## Architecture

```mermaid
flowchart TD
    A[Research question] --> B[Planner]
    B --> C[Researcher]
    C --> D[Analyst]
    D --> E[Fact checker]
    E --> F[Report writer]
    F --> G[Report + source list]
```

| Role | Responsibility |
|---|---|
| Planner | Converts the question into focused search queries |
| Researcher | Retrieves web results and assigns stable source IDs |
| Analyst | Synthesizes evidence, themes, and disagreements |
| Fact checker | Audits important claims against retrieved sources |
| Writer | Produces a structured report with inline source references |

The workflow is deliberately explicit rather than allowing agents to loop indefinitely. This makes execution predictable, inspectable, and easier to test.

## Quick start

### 1. Requirements
- Python 3.11+
- [Ollama](https://ollama.com/) installed and running
- A Tavily API key for web search

### 2. Install

```bash
git clone https://github.com/Sajidison/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
```

On Windows PowerShell use `Copy-Item .env.example .env`. Add your Tavily key to `.env`. Never commit real credentials.

### 4. Start Ollama

```bash
ollama pull llama3.2:3b
ollama serve
```

### 5. Run the API

```bash
uvicorn api.main:app --reload
``

Open http://127.0.0.1:8000/docs.

### 6. Run the Streamlit UI

In another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

## API

- `GET /health` — service and configuration status
- `POST /research` — run a research workflow

Example:

```json
{
  "question": "How are small businesses using retrieval-augmented generation?",
  "max_results": 5
}
```

The response contains the report, source metadata, and intermediate analysis.

## Configuration

See [.env.example](.env.example). Defaults are intended for a modest CPU-only laptop:
- Model: `llama3.2:3b`
- Ollama URL: `http://localhost:11434`
- Search results: configurable per request (1–10)

## Project structure

```text
app/
  config.py
  graph.py
  prompts.py
  schemas.py
  services/
    llm.py
    search.py
api/
  main.py
frontend/
  streamlit_app.py
tests/
  test_graph.py
.env.example
requirements.txt
```

## Reliability notes

- Source IDs such as `[S1]` are attached to retrieved results and included in the report.
- A citation means the source was retrieved, not that every statement on its page has been independently proven.
- The fact-checker flags unsupported or conflicting claims; it cannot guarantee truth.
- Search snippets and page content may be incomplete. Verify important findings at the original source.
- The graph handles empty search results and returns a clear error rather than inventing sources.

## Evaluation ideas

For a next iteration, build a benchmark set of research questions and evaluate citation coverage, factual consistency, source diversity, latency, and token/cost usage. Add human review before treating generated reports as authoritative.

## License

MIT
