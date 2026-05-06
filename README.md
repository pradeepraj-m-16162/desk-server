# Test Strategy Agent

An AI agent that turns a **use case / requirements document** into a complete
**test strategy** and a structured set of **test cases** — ready for review,
export to Markdown / CSV, or import into a test management tool.

Upload a `.pdf`, `.docx`, `.txt`, or `.md` file (or paste text directly) and
the agent will:

1. Extract the document's content.
2. Draft a QA-architect-style test strategy (scope, levels, types,
   environments, entry/exit criteria, risks, assumptions, tools, deliverables).
3. Generate well-formed test cases with stable IDs, priorities, types,
   preconditions, ordered steps with expected results, post-conditions, and
   traceability back to each requirement.
4. Let you download the result as Markdown or CSV.

It works **with or without an LLM API key**:

- If `OPENAI_API_KEY` is set, the agent uses OpenAI (default model
  `gpt-4o-mini`).
- Otherwise, if `ANTHROPIC_API_KEY` is set, it uses Claude (default model
  `claude-3-5-sonnet-latest`).
- Otherwise it falls back to a deterministic, offline generator that mines
  the document for features and produces a sensible strategy and a set of
  ~3 test cases per detected feature plus cross-cutting security,
  performance, accessibility, and regression cases.

## Quick start

```bash
git clone <this-repo>
cd desk-server
cp .env.example .env   # optional — add a key for higher-quality output
./run.sh               # http://localhost:8000
```

Or, manually:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open <http://localhost:8000>, drop a use case document onto the upload area,
and click **Generate**.

## API

The web UI is just a thin client over a small JSON API:

| Method | Path                    | Description                              |
| ------ | ----------------------- | ---------------------------------------- |
| GET    | `/api/health`           | Liveness + active LLM provider           |
| POST   | `/api/generate`         | Multipart `file=` or form `text=`        |
| POST   | `/api/export/markdown`  | JSON body of generate response → `.md`   |
| POST   | `/api/export/csv`       | JSON body of generate response → `.csv`  |

Example:

```bash
curl -F "file=@use-case.md" http://localhost:8000/api/generate | jq
```

## Project layout

```
app/
  main.py        FastAPI routes (upload, generate, export)
  agent.py       OpenAI / Anthropic / offline-fallback generator
  parsers.py     PDF / DOCX / TXT / MD text extraction
  exporters.py   Markdown + CSV exporters
  models.py      Pydantic schemas for the strategy and test cases
  prompts.py     LLM system + user prompts
static/          Single-page UI (HTML/CSS/vanilla JS)
tests/           Pytest suite (agent + parsers + API)
```

## Tests

```bash
pytest -q
```

Tests run fully offline — no network or API keys required.

## Configuration

All settings come from environment variables (see `.env.example`):

| Variable             | Purpose                                |
| -------------------- | -------------------------------------- |
| `OPENAI_API_KEY`     | Use OpenAI as the agent backend        |
| `OPENAI_MODEL`       | Override default model (`gpt-4o-mini`) |
| `ANTHROPIC_API_KEY`  | Use Anthropic Claude as the backend    |
| `ANTHROPIC_MODEL`    | Override default Claude model          |
| `HOST` / `PORT`      | Server bind address (default `0.0.0.0:8000`) |

If neither key is set, the deterministic offline fallback is used.
