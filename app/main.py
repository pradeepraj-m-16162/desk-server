"""FastAPI entry point for the test-strategy agent."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # python-dotenv is optional at runtime
    pass

from .agent import generate
from .exporters import to_csv, to_markdown
from .models import GenerationResult
from .parsers import SUPPORTED_EXTENSIONS, UnsupportedDocumentError, extract_text


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="Test Strategy & Test Case Agent",
    description=(
        "Upload a use case document and receive a structured test strategy "
        "and a set of well-formed test cases."
    ),
    version="0.1.0",
)


@app.get("/api/health")
def health() -> dict:
    provider = "fallback"
    if os.getenv("OPENAI_API_KEY"):
        provider = "openai"
    elif os.getenv("ANTHROPIC_API_KEY"):
        provider = "anthropic"
    return {
        "status": "ok",
        "provider": provider,
        "supported_extensions": sorted(SUPPORTED_EXTENSIONS),
    }


@app.post("/api/generate", response_model=GenerationResult)
async def api_generate(
    file: UploadFile | None = File(default=None),
    text: str | None = Form(default=None),
) -> GenerationResult:
    if not file and not (text and text.strip()):
        raise HTTPException(400, "Provide either a file upload or pasted text.")

    if file is not None:
        data = await file.read()
        if not data:
            raise HTTPException(400, "Uploaded file is empty.")
        try:
            extracted, _ = extract_text(file.filename or "document", data)
        except UnsupportedDocumentError as e:
            raise HTTPException(400, str(e))
        document_name = file.filename or "uploaded-document"
        document_text = extracted
    else:
        document_name = "pasted-text"
        document_text = text or ""

    if not document_text.strip():
        raise HTTPException(
            400,
            "Could not extract any text from the document. "
            "If it is a scanned PDF, please upload a text-based version.",
        )

    try:
        return generate(document_name=document_name, document_text=document_text)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/export/markdown", response_class=PlainTextResponse)
async def export_markdown(result: GenerationResult) -> PlainTextResponse:
    return PlainTextResponse(
        to_markdown(result),
        media_type="text/markdown; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="test-plan-{_safe(result.document_name)}.md"'
            )
        },
    )


@app.post("/api/export/csv")
async def export_csv(result: GenerationResult) -> Response:
    return Response(
        content=to_csv(result.test_cases),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="test-cases-{_safe(result.document_name)}.csv"'
            )
        },
    )


def _safe(name: str) -> str:
    base = "".join(c if c.isalnum() or c in "-_." else "-" for c in name).strip("-")
    return base or "document"


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")
