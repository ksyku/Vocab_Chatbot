"""
models.py — 도메인 모델 (Word, VocabBook)

OOP 핵심 개념:
- 캡슐화: 내부 데이터를 메서드로만 조작
- 단일 책임 원칙: 각 클래스가 자신의 역할만 담당
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterator


@dataclass
class Word:
    """영어 단어 하나를 표현하는 값 객체."""

    en: str
    ko: str

    def __post_init__(self):
        self.en = self.en.strip()
        self.ko = self.ko.strip()
        if not self.en or not self.ko:
            raise ValueError("단어와 뜻은 비어 있을 수 없습니다.")

    def to_dict(self) -> dict:
        return {"en": self.en, "ko": self.ko}

    def __str__(self) -> str:
        return f"{self.en} ({self.ko})"

    @classmethod
    def from_dict(cls, data: dict) -> Word:
        return cls(en=data["en"], ko=data["ko"])


class VocabBook:
    """
    단어장 하나를 표현하는 클래스.

    단어 추가/삭제/조회를 캡슐화하여
    외부에서 내부 리스트를 직접 건드리지 않도록 보호.
    """

    def __init__(self, book_id: int, name: str, words: list[Word] | None = None):
        self._id = book_id
        self._name = name
        self._words: list[Word] = words or []

    # ── 읽기 전용 프로퍼티 ──────────────────────────────────

    @property
    def id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def word_count(self) -> int:
        return len(self._words)

    # ── 단어 조작 ───────────────────────────────────────────

    def add_word(self, word: Word) -> None:
        """단어를 단어장에 추가한다."""
        self._words.append(word)

    def remove_word(self, index: int) -> Word:
        """인덱스로 단어를 제거하고 반환한다."""
        if index < 0 or index >= len(self._words):
            raise IndexError(f"유효하지 않은 인덱스: {index}")
        return self._words.pop(index)

    def get_word(self, index: int) -> Word:
        if index < 0 or index >= len(self._words):
            raise IndexError(f"유효하지 않은 인덱스: {index}")
        return self._words[index]

    def all_words(self) -> list[Word]:
        """단어 목록의 복사본을 반환한다 (직접 수정 방지)."""
        return list(self._words)

    def __iter__(self) -> Iterator[Word]:
        return iter(self._words)

    def __len__(self) -> int:
        return len(self._words)

    # ── 직렬화 ──────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "name": self._name,
            "words": [w.to_dict() for w in self._words],
        }

    @classmethod
    def from_dict(cls, data: dict) -> VocabBook:
        words = [Word.from_dict(w) for w in data.get("words", [])]
        return cls(book_id=data["id"], name=data["name"], words=words)

    def __repr__(self) -> str:
        return f"VocabBook(id={self._id}, name={self._name!r}, words={len(self._words)})"
