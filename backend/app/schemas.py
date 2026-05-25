"""
schemas.py — API 요청/응답 스키마 (Pydantic)

도메인 모델(VocabBook, Word)과 HTTP 레이어를 분리.
"""

from __future__ import annotations
from pydantic import BaseModel, field_validator


class WordSchema(BaseModel):
    en: str
    ko: str

    @field_validator("en", "ko")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("비어 있을 수 없습니다.")
        return v.strip()


class BookCreateSchema(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("단어장 이름은 비어 있을 수 없습니다.")
        return v.strip()


class ChatRequestSchema(BaseModel):
    book_id: int
    messages: list[dict]
    model: str = "Qwen/Qwen2.5-7B-Instruct"


class ChatResponseSchema(BaseModel):
    reply: str
    model: str
