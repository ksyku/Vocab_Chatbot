"""
routers/deps.py — FastAPI 의존성 주입 헬퍼

VocabRepository 인스턴스를 한 곳에서 관리.
"""

from __future__ import annotations
import os
from ..repository import VocabRepository

_DATA_PATH = os.path.join(
    os.path.dirname(__file__), "../../data/vocab.json"
)

# 싱글턴처럼 동작하는 전역 repository
_repo = VocabRepository(data_path=os.path.abspath(_DATA_PATH))


def get_repo() -> VocabRepository:
    return _repo
