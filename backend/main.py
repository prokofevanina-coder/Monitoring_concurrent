from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import settings
from backend.models.schemas import (
    AnalyzeImageResponse,
    AnalyzeTextRequest,
    AnalyzeTextResponse,
    HistoryResponse,
    ParseDemoRequest,
    ParseDemoResponse,
    ParsedContent,
)
from backend.services.history_service import HistoryService
from backend.services.openai_service import OpenAIService
from backend.services.parser_service import ParserService
from backend.utils.env import load_env


load_env()

app = FastAPI(title="Competitor Monitor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# When packaged by PyInstaller, static files live in sys._MEIPASS.
base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
root = Path.cwd()
history_service = HistoryService(history_path=root / "history.json")
openai_service = OpenAIService()
parser_service = ParserService(mode="selenium")


frontend_dir = base_dir / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")


@app.get("/")
def index():
    index_path = frontend_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"ok": True, "message": "Frontend is not created yet"}


# === Text analysis ===
@app.post("/analyze_text", response_model=AnalyzeTextResponse)
@app.post("/analyzetext", response_model=AnalyzeTextResponse)  # alias for homework wording
async def analyze_text(req: AnalyzeTextRequest):
    try:
        analysis = openai_service.analyze_text(req.text)
        history_service.add(
            request_type="text",
            request_summary=req.text[:200],
            response_summary=analysis.summary,
        )
        return AnalyzeTextResponse(success=True, analysis=analysis, error=None)
    except Exception as e:
        return AnalyzeTextResponse(success=False, analysis=None, error=str(e))


# === Image analysis ===
@app.post("/analyze_image", response_model=AnalyzeImageResponse)
@app.post("/analyzeimage", response_model=AnalyzeImageResponse)  # alias for homework wording
async def analyze_image(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    try:
        image_bytes = await file.read()
        analysis = openai_service.analyze_image(image_bytes, file.filename or "image")
        history_service.add(
            request_type="image",
            request_summary=file.filename or "image",
            response_summary=analysis.description[:200],
        )
        return AnalyzeImageResponse(success=True, analysis=analysis, error=None)
    except Exception as e:
        return AnalyzeImageResponse(success=False, analysis=None, error=str(e))


# === Parse demo ===
@app.post("/parse_demo", response_model=ParseDemoResponse)
@app.post("/parsedemo", response_model=ParseDemoResponse)  # alias for homework wording
async def parse_demo(req: ParseDemoRequest):
    try:
        if not req.url or str(req.url).lower() == "auto":
            # HW step 4: автоматический сбор по URL из backend/config.py
            items: list[ParsedContent] = []
            for _, url in settings.competitors.items():
                parsed = parser_service.fetch(url)
                text_parts = [parsed.get("title"), parsed.get("h1"), parsed.get("first_paragraph")]
                text = "\n".join([p for p in text_parts if p])
                analysis = openai_service.analyze_text(
                    text if len(text) >= 10 else (text + "\n(контента мало)")
                )
                data = ParsedContent(
                    url=parsed["url"],
                    title=parsed.get("title"),
                    h1=parsed.get("h1"),
                    first_paragraph=parsed.get("first_paragraph"),
                    analysis=analysis,
                )
                items.append(data)
                history_service.add(
                    request_type="parse",
                    request_summary=url,
                    response_summary=analysis.summary,
                )
            return ParseDemoResponse(success=True, data=items, error=None)

        # single url mode (для UI)
        parsed = parser_service.fetch(req.url)
        text_parts = [parsed.get("title"), parsed.get("h1"), parsed.get("first_paragraph")]
        text = "\n".join([p for p in text_parts if p])
        analysis = openai_service.analyze_text(
            text if len(text) >= 10 else (text + "\n(контента мало)")
        )
        data = ParsedContent(
            url=parsed["url"],
            title=parsed.get("title"),
            h1=parsed.get("h1"),
            first_paragraph=parsed.get("first_paragraph"),
            analysis=analysis,
        )
        history_service.add(
            request_type="parse",
            request_summary=req.url,
            response_summary=analysis.summary,
        )
        return ParseDemoResponse(success=True, data=data, error=None)
    except Exception as e:
        # Если что-то пошло не так в multi-mode, вернём тот же формат error
        return ParseDemoResponse(success=False, data=None, error=str(e))


# === History ===
@app.get("/history", response_model=HistoryResponse)
async def history():
    items = history_service.list_items()
    return HistoryResponse(items=items, total=len(items))


@app.delete("/history")
async def clear_history():
    history_service.clear()
    return {"success": True, "message": "История очищена"}


@app.get("/health")
async def health():
    return {"ok": True}


@app.get("/debug/env")
async def debug_env():
    # Безопасно: не возвращаем значения ключей, только флаги и базовые настройки
    from os import getenv

    load_env()
    return {
        "has_proxy_api_key": bool((getenv("PROXY_API_KEY") or "").strip()),
        "has_openai_api_key": bool((getenv("OPENAI_API_KEY") or "").strip()),
        "openai_base_url": getenv("OPENAI_BASE_URL") or settings.openai_base_url,
        "openai_model": getenv("OPENAI_MODEL") or settings.openai_model,
        "openai_vision_model": getenv("OPENAI_VISION_MODEL") or settings.openai_vision_model,
    }

