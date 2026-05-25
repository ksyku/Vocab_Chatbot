"""
routers/chat.py — AI 대화 학습 라우터

TutorSession + LLMFactory를 조합해 요청을 처리.
라우터는 객체 조립만 하고 실제 로직은 각 클래스에 위임.
"""

from __future__ import annotations
import os
import httpx
from fastapi import APIRouter, Depends, HTTPException
from ..repository import VocabRepository
from ..llm import LLMFactory, HuggingFaceModel
from ..tutor import TutorSession
from ..schemas import ChatRequestSchema, ChatResponseSchema
from .deps import get_repo

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponseSchema)
async def chat(
    body: ChatRequestSchema,
    repo: VocabRepository = Depends(get_repo),
) -> ChatResponseSchema:
    # 1. 단어장 조회
    book = repo.find_by_id(body.book_id)
    if not book:
        raise HTTPException(404, "단어장을 찾을 수 없습니다.")

    # 2. 요청된 모델 유효성 검사
    if body.model not in HuggingFaceModel.AVAILABLE_MODELS:
        raise HTTPException(400, f"지원하지 않는 모델: {body.model}")

    # 3. LLM 생성 (팩토리 패턴 — 토큰 유무에 따라 구현체 자동 선택)
    token = os.getenv("HF_TOKEN")
    if not token:
        raise HTTPException(
            500,
            "HF_TOKEN이 설정되지 않았습니다. backend/.env 파일에 HF_TOKEN=your_token 을 추가하세요.",
        )

    llm = LLMFactory.create(token=token, model=body.model)

    # 4. TutorSession 조합 (조합 패턴 — book + llm)
    session = TutorSession(book=book, llm=llm)

    # 5. 응답 생성
    try:
        reply = await session.respond(body.messages)
    except PermissionError as e:
        raise HTTPException(401, str(e))
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except httpx.TimeoutException:
        raise HTTPException(504, "응답 시간이 초과되었습니다. 다시 시도해주세요.")
    except Exception as e:
        raise HTTPException(500, f"오류: {e}")

    return ChatResponseSchema(reply=reply, model=session.model_name)


@router.get("/models")
def list_models() -> dict:
    return {"models": HuggingFaceModel.AVAILABLE_MODELS}


@router.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "hf_token_set": bool(os.getenv("HF_TOKEN")),
    }
