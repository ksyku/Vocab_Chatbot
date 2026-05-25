"""
tutor.py — TutorSession 클래스

OOP 핵심 개념:
- 조합(Composition): BaseLLM과 VocabBook을 내부에 포함
- 단일 책임: 학습 세션(시스템 프롬프트 생성 + 응답 요청)만 담당
- 의존성 역전: 구체적 LLM 구현이 아닌 추상 BaseLLM에 의존
"""

from __future__ import annotations
from .models import VocabBook
from .llm import BaseLLM


class TutorSession:
    """
    단어장과 LLM을 조합해 AI 튜터 세션을 관리하는 클래스.

    어떤 LLM 구현체(HuggingFaceModel, MockModel 등)가 주입되더라도
    동일하게 동작한다 — 의존성 역전 원칙(DIP).
    """

    _SYSTEM_TEMPLATE = (
        "You are a friendly English teacher having a conversation with a Korean student. "
        "The student is learning these words: {word_list}.\n\n"
        "Rules:\n"
        "- Converse naturally in English, weaving in 2-3 vocabulary words per reply. "
        "Wrap each vocabulary word in **double asterisks**.\n"
        "- When a grammar correction or explanation is genuinely helpful, "
        "give it briefly in Korean (한국어) so the student understands clearly, "
        "then continue the conversation in English.\n"
        "- NEVER use Chinese (中文/汉字). Only English and Korean are allowed.\n"
        "- Keep replies concise, warm, and encouraging.\n"
        "- End each reply with a question to keep the conversation going."
    )

    def __init__(self, book: VocabBook, llm: BaseLLM):
        self._book = book
        self._llm = llm

    # ── 내부 헬퍼 ───────────────────────────────────────────

    def _build_system_prompt(self) -> str:
        """단어장 내용을 바탕으로 시스템 프롬프트를 생성한다."""
        word_list = ", ".join(str(w) for w in self._book)
        return self._SYSTEM_TEMPLATE.format(word_list=word_list)

    def _inject_system(self, messages: list[dict]) -> list[dict]:
        """대화 기록 앞에 시스템 프롬프트를 주입한다."""
        system = {"role": "system", "content": self._build_system_prompt()}
        return [system, *messages]

    # ── 공개 인터페이스 ─────────────────────────────────────

    async def respond(self, messages: list[dict]) -> str:
        """
        사용자 대화 기록을 받아 AI 응답을 반환한다.

        Args:
            messages: 지금까지의 대화 [{"role": ..., "content": ...}, ...]

        Returns:
            AI 튜터의 응답 문자열
        """
        full_messages = self._inject_system(messages)
        return await self._llm.complete(full_messages)

    @property
    def book_name(self) -> str:
        return self._book.name

    @property
    def model_name(self) -> str:
        return self._llm.model_name
