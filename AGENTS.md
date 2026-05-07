# AGENTS.md

## Cursor Cloud specific instructions

### Overview

Single-service Python (FastAPI) web app — the **Test Strategy Agent**. Converts uploaded use-case documents into structured test strategies and test cases. Fully functional without external API keys via a deterministic offline fallback.

### Running the app

```bash
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The UI is served at `/` (static files in `static/`). API docs at `/docs`.

### Running tests

```bash
source .venv/bin/activate
pytest -q
```

Tests run fully offline — no network or API keys required. The test suite uses `monkeypatch` to unset API keys and exercises only the fallback path.

### Lint

No dedicated linter is configured in the repo. Use `python3 -m py_compile app/*.py tests/*.py` for basic syntax checking.

### Key caveats

- The `python3.12-venv` system package must be installed for `python3 -m venv` to work on the Cloud VM (Ubuntu). The update script handles this.
- No database, Docker, or external services are required.
- When `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` env vars are set, the agent will use the respective LLM provider. Without them, the offline fallback is used. Tests always exercise the fallback.
- The dev server uses `--reload` (watchfiles); changes to `app/` or `static/` are picked up automatically.
