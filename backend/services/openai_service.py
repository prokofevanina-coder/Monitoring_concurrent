from __future__ import annotations

import base64
import json
import os
from typing import Any

from openai import OpenAI

from backend.config import settings
from backend.models.schemas import ImageAnalysis, TextAnalysis
from backend.utils.env import load_env


def _client() -> OpenAI:
    # Ensure .env is loaded also in uvicorn reload workers
    load_env()

    # proxy has priority if provided (OpenAI-compatible gateways)
    api_key = (os.getenv("PROXY_API_KEY") or "").strip() or (os.getenv("OPENAI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY or PROXY_API_KEY is not set")
    base_url = (os.getenv("OPENAI_BASE_URL") or "").strip() or settings.openai_base_url
    return OpenAI(api_key=api_key, base_url=base_url)


class OpenAIService:
    def analyze_text(self, text: str) -> TextAnalysis:
        system = (
            "Ты — AI-аналитик конкурентного рынка в сфере дизайна/анимации. "
            "Верни ТОЛЬКО валидный JSON без markdown. "
            "Поля design_score и animation_potential — целые числа 0..10."
        )
        schema_hint = {
            "strengths": ["..."],
            "weaknesses": ["..."],
            "unique_offers": ["..."],
            "recommendations": ["..."],
            "summary": "...",
            "design_score": 0,
            "animation_potential": 0,
        }
        user = (
            "Проанализируй текст конкурента и заполни JSON по шаблону.\n"
            f"ШАБЛОН:\n{json.dumps(schema_hint, ensure_ascii=False)}\n\n"
            f"ТЕКСТ:\n{text}"
        )

        resp = _client().chat.completions.create(
            model=settings.openai_model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        content = resp.choices[0].message.content or "{}"
        data: Any = json.loads(content)
        return TextAnalysis.model_validate(data)

    def analyze_image(self, image_bytes: bytes, filename: str) -> ImageAnalysis:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        system = (
            "Ты — AI-аналитик визуала конкурентов (дизайн/анимация). "
            "Оцени визуальный стиль и потенциал анимации. "
            "Верни ТОЛЬКО валидный JSON без markdown. "
            "design_score и animation_potential — целые числа 0..10."
        )
        schema_hint = {
            "description": "...",
            "marketing_insights": ["..."],
            "visual_style_analysis": "...",
            "recommendations": ["..."],
            "design_score": 0,
            "animation_potential": 0,
        }

        resp = _client().chat.completions.create(
            model=settings.openai_vision_model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Проанализируй изображение конкурента и верни JSON по шаблону.\n"
                                f"Файл: {filename}\n"
                                f"ШАБЛОН:\n{json.dumps(schema_hint, ensure_ascii=False)}"
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{b64}"},
                        },
                    ],
                },
            ],
        )
        content = resp.choices[0].message.content or "{}"
        data: Any = json.loads(content)
        return ImageAnalysis.model_validate(data)

