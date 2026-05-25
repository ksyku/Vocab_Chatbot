"""
llm.py — LLM 추상 클래스 및 구현체

OOP 핵심 개념:
- 추상 클래스(ABC): BaseLLM은 인터페이스만 정의
- 상속: HuggingFaceModel, MockModel이 BaseLLM을 상속
- 다형성: TutorSession은 어떤 구현체든 동일하게 사용
"""

from __future__ import annotations
from abc import ABC, abstractmethod
import httpx


class BaseLLM(ABC):
    """
    모든 LLM 구현체가 따라야 하는 추상 인터페이스.

    이 클래스를 상속하면 반드시 `complete()`와 `model_name`을 구현해야 한다.
    덕분에 TutorSession은 어떤 LLM을 쓰든 동일한 방식으로 호출할 수 있다.
    """

    @property
    @abstractmethod
    def model_name(self) -> str:
        """사용 중인 모델 식별자를 반환한다."""

    @abstractmethod
    async def complete(self, messages: list[dict]) -> str:
        """
        대화 메시지 목록을 받아 다음 응답 텍스트를 반환한다.

        Args:
            messages: [{"role": "user"|"assistant"|"system", "content": str}, ...]

        Returns:
            LLM의 응답 문자열
        """


class HuggingFaceModel(BaseLLM):
    """
    Hugging Face Inference API를 사용하는 LLM 구현체.

    실제 외부 API 통신을 담당하며, 오류 처리도 이 클래스 내부에서 수행.
    """

    # :fastest 정책 — HF 라우터가 가용한 프로바이더를 자동 선택한다.
    _API_URL = "https://router.huggingface.co/v1/chat/completions"

    AVAILABLE_MODELS = [
        "Qwen/Qwen2.5-7B-Instruct",
        "meta-llama/Llama-3.1-8B-Instruct",
        "mistralai/Mistral-7B-Instruct-v0.2",
        "microsoft/Phi-3.5-mini-instruct",
    ]

    def __init__(self, token: str, model: str = "mistralai/Mistral-7B-Instruct-v0.2"):
        if model not in self.AVAILABLE_MODELS:
            raise ValueError(f"지원하지 않는 모델: {model}")
        self._token = token
        self._model = model

    @property
    def model_name(self) -> str:
        return self._model

    async def complete(self, messages: list[dict]) -> str:
        payload = {
            "model": f"{self._model}:fastest",
            "messages": messages,
            "max_tokens": 512,
            "stream": False,
        }
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            res = await client.post(self._API_URL, headers=headers, json=payload)

        if res.status_code == 401:
            raise PermissionError("HF_TOKEN이 유효하지 않습니다.")
        if res.status_code == 400:
            try:
                detail = res.json()
            except Exception:
                detail = res.text
            raise RuntimeError(f"모델 API 요청 오류 (400): {detail}")
        if res.status_code == 429:
            raise RuntimeError("API 사용량 한도를 초과했습니다. 잠시 후 다시 시도하세요.")
        if res.status_code == 503:
            raise RuntimeError("모델 로딩 중입니다. 잠시 후 다시 시도하세요.")
        res.raise_for_status()

        return res.json()["choices"][0]["message"]["content"]


class MockModel(BaseLLM):
    """
    테스트·오프라인 환경용 더미 LLM 구현체.

    API 키 없이도 시스템 전체가 동작하는지 검증할 때 사용.
    BaseLLM을 상속하므로 TutorSession에 그대로 주입 가능 (다형성).
    """

    @property
    def model_name(self) -> str:
        return "mock/test-model"

    async def complete(self, messages: list[dict]) -> str:
        last = messages[-1]["content"] if messages else ""
        return (
            f"[MockModel] 입력 수신: '{last[:30]}...'\n"
            "실제 API 연결 없이 동작하는 테스트 응답입니다."
        )


class LLMFactory:
    """
    설정값을 받아 적절한 LLM 구현체를 생성하는 팩토리 클래스.

    OOP 팩토리 패턴: 객체 생성 로직을 한 곳에 집중.
    """

    @staticmethod
    def create(token: str | None, model: str) -> BaseLLM:
        """
        토큰이 있으면 HuggingFaceModel, 없으면 MockModel을 반환한다.
        호출자는 반환된 객체가 어떤 구현체인지 알 필요가 없다.
        """
        if token:
            return HuggingFaceModel(token=token, model=model)
        return MockModel()
