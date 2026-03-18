from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class AnalyzeTextRequest(BaseModel):
    text: str = Field(min_length=10)


class TextAnalysis(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    unique_offers: list[str]
    recommendations: list[str]
    summary: str

    # HW step 3 additions
    design_score: int = Field(ge=0, le=10)
    animation_potential: int = Field(ge=0, le=10)


class AnalyzeTextResponse(BaseModel):
    success: bool
    analysis: TextAnalysis | None = None
    error: str | None = None


class ImageAnalysis(BaseModel):
    description: str
    marketing_insights: list[str]
    visual_style_analysis: str
    recommendations: list[str]

    # HW step 3 additions (use same names as requested)
    design_score: int = Field(ge=0, le=10)
    animation_potential: int = Field(ge=0, le=10)


class AnalyzeImageResponse(BaseModel):
    success: bool
    analysis: ImageAnalysis | None = None
    error: str | None = None


class ParseDemoRequest(BaseModel):
    url: str | None = None


class ParsedContent(BaseModel):
    url: HttpUrl
    title: str | None = None
    h1: str | None = None
    first_paragraph: str | None = None
    analysis: TextAnalysis | None = None


class ParseDemoResponse(BaseModel):
    success: bool
    data: ParsedContent | list[ParsedContent] | None = None
    error: str | None = None


class HistoryItem(BaseModel):
    id: str
    timestamp: datetime
    request_type: Literal["text", "image", "parse"]
    request_summary: str
    response_summary: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int

