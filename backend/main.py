"""
main.py — FastAPI 애플리케이션 진입점

역할: 앱 인스턴스 생성 + 라우터 등록만 담당.
비즈니스 로직은 모두 app/ 패키지 안의 클래스들이 처리.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.routers.books import router as books_router
from app.routers.chat import router as chat_router

load_dotenv()

app = FastAPI(
    title="Vocab Learning App API",
    description="OOP 기반 단어장 학습 앱 백엔드",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books_router)
app.include_router(chat_router)
