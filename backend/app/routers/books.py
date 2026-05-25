"""
routers/books.py — 단어장 & 단어 API 라우터

라우터는 HTTP 처리만 담당하고,
비즈니스 로직은 VocabBook / VocabRepository에 위임.
"""

from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from ..repository import VocabRepository
from ..models import VocabBook, Word
from ..schemas import BookCreateSchema, WordSchema
from .deps import get_repo

router = APIRouter(prefix="/books", tags=["books"])


# ── 단어장 ──────────────────────────────────────────────────

@router.get("")
def list_books(repo: VocabRepository = Depends(get_repo)) -> list[dict]:
    return [b.to_dict() for b in repo.find_all()]


@router.post("", status_code=201)
def create_book(
    body: BookCreateSchema,
    repo: VocabRepository = Depends(get_repo),
) -> dict:
    new_book = VocabBook(book_id=0, name=body.name)   # ID는 repo.save()가 부여
    saved = repo.save(new_book)
    return saved.to_dict()


@router.delete("/{book_id}", status_code=204, response_model=None)
def delete_book(
    book_id: int,
    repo: VocabRepository = Depends(get_repo),
) -> None:
    if not repo.delete(book_id):
        raise HTTPException(404, "단어장을 찾을 수 없습니다.")


# ── 단어 ────────────────────────────────────────────────────

@router.post("/{book_id}/words", status_code=201)
def add_word(
    book_id: int,
    body: WordSchema,
    repo: VocabRepository = Depends(get_repo),
) -> dict:
    book = repo.find_by_id(book_id)
    if not book:
        raise HTTPException(404, "단어장을 찾을 수 없습니다.")

    try:
        word = Word(en=body.en, ko=body.ko)
    except ValueError as e:
        raise HTTPException(400, str(e))

    book.add_word(word)
    repo.save(book)
    return word.to_dict()


@router.delete("/{book_id}/words/{word_index}", status_code=204, response_model=None)
def delete_word(
    book_id: int,
    word_index: int,
    repo: VocabRepository = Depends(get_repo),
) -> None:
    book = repo.find_by_id(book_id)
    if not book:
        raise HTTPException(404, "단어장을 찾을 수 없습니다.")

    try:
        book.remove_word(word_index)
    except IndexError:
        raise HTTPException(404, "해당 단어를 찾을 수 없습니다.")

    repo.save(book)
