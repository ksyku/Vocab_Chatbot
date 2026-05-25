"""
repository.py — 데이터 영속성 계층 (VocabRepository)

OOP 핵심 개념:
- 캡슐화: JSON 파일 I/O 로직을 완전히 숨김
- 단일 책임: 저장/조회 책임만 담당
- Repository 패턴: 도메인 객체와 저장소를 분리
"""

from __future__ import annotations
import json
import os
from .models import VocabBook, Word


class VocabRepository:
    """
    단어장 데이터를 JSON 파일에 저장하고 불러오는 클래스.

    도메인 모델(VocabBook, Word)과 파일 시스템 사이의
    변환을 전담하여 다른 클래스들이 저장 방식을 몰라도 되게 함.
    """

    _DEFAULT_BOOKS = [
        {
            "id": 1,
            "name": "TOEIC 빈출 단어",
            "words": [
                {"en": "allocate",    "ko": "할당하다, 배분하다"},
                {"en": "scrutinize",  "ko": "면밀히 조사하다"},
                {"en": "collaborate", "ko": "협력하다, 공동 작업하다"},
                {"en": "implement",   "ko": "실행하다, 시행하다"},
                {"en": "acquire",     "ko": "획득하다, 습득하다"},
            ],
        },
        {
            "id": 2,
            "name": "일상 표현",
            "words": [
                {"en": "spontaneous", "ko": "즉흥적인, 자연스러운"},
                {"en": "resilient",   "ko": "회복력 있는, 탄력적인"},
                {"en": "overwhelm",   "ko": "압도하다, 벅차게 하다"},
            ],
        },
    ]

    def __init__(self, data_path: str):
        self._path = data_path
        self._ensure_file()

    # ── 내부 헬퍼 ───────────────────────────────────────────

    def _ensure_file(self) -> None:
        """데이터 파일이 없으면 기본 데이터로 초기화한다."""
        if not os.path.exists(self._path):
            os.makedirs(os.path.dirname(self._path), exist_ok=True)
            self._write_raw({"books": self._DEFAULT_BOOKS})

    def _read_raw(self) -> dict:
        with open(self._path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write_raw(self, data: dict) -> None:
        os.makedirs(os.path.dirname(self._path), exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _next_id(self, books: list[VocabBook]) -> int:
        return max((b.id for b in books), default=0) + 1

    # ── 공개 인터페이스 ─────────────────────────────────────

    def find_all(self) -> list[VocabBook]:
        """저장된 모든 단어장을 반환한다."""
        raw = self._read_raw()
        return [VocabBook.from_dict(b) for b in raw["books"]]

    def find_by_id(self, book_id: int) -> VocabBook | None:
        """ID로 단어장을 찾아 반환한다. 없으면 None."""
        for book in self.find_all():
            if book.id == book_id:
                return book
        return None

    def save(self, book: VocabBook) -> VocabBook:
        """
        단어장을 저장한다.
        - id가 없으면 새로 생성(CREATE)
        - id가 있으면 기존 항목 교체(UPDATE)
        """
        books = self.find_all()

        # UPDATE
        for i, b in enumerate(books):
            if b.id == book.id:
                books[i] = book
                self._write_raw({"books": [b.to_dict() for b in books]})
                return book

        # CREATE — 새 ID 부여
        new_book = VocabBook(
            book_id=self._next_id(books),
            name=book.name,
            words=book.all_words(),
        )
        books.append(new_book)
        self._write_raw({"books": [b.to_dict() for b in books]})
        return new_book

    def delete(self, book_id: int) -> bool:
        """단어장을 삭제한다. 성공 여부를 반환한다."""
        books = self.find_all()
        filtered = [b for b in books if b.id != book_id]
        if len(filtered) == len(books):
            return False  # 없는 ID
        self._write_raw({"books": [b.to_dict() for b in filtered]})
        return True
