# 📖 단어장 학습앱

나만의 단어장을 만들고, Hugging Face의 무료 LLM API로 예문 대화를 하며 영어 단어를 학습하는 앱입니다.

## 기술 스택

| 영역 | 기술 |
|------|------|
| Frontend | React + Vite + TypeScript |
| Backend | FastAPI (Python) |
| LLM | Hugging Face Inference API (무료) |
| 데이터 저장 | JSON 파일 |
| 아키텍처 | OOP (Repository / Factory / Composition 패턴) |

## 주요 기능

- 단어장 생성 / 삭제
- 단어 추가 / 삭제
- 단어장 기반 AI 대화 학습 (단어를 예문에 녹여 자연스럽게 대화)

## 프로젝트 구조

```
vocab-app-oop/
├── .vscode/
│   └── tasks.json              # VS Code 실행 태스크
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── books.py        # 단어장/단어 API 라우터
│   │   │   ├── chat.py         # AI 대화 API 라우터
│   │   │   └── deps.py         # 의존성 주입
│   │   ├── models.py           # 도메인 모델 (Word, VocabBook)
│   │   ├── repository.py       # 데이터 영속성 (VocabRepository)
│   │   ├── llm.py              # LLM 추상 클래스 및 구현체
│   │   ├── tutor.py            # TutorSession (조합 패턴)
│   │   └── schemas.py          # Pydantic 요청/응답 스키마
│   ├── data/
│   │   └── vocab.json          # 단어 데이터 (자동 생성)
│   ├── main.py                 # FastAPI 진입점
│   ├── requirements.txt
│   └── .env.example            # 환경변수 템플릿
├── frontend/
│   ├── src/
│   │   ├── components/         # React 컴포넌트
│   │   ├── hooks/              # 커스텀 훅
│   │   ├── api.ts              # API 클라이언트
│   │   └── App.tsx
│   └── package.json
└── README.md
```

---

## 시작하기

### 1. 저장소 클론

```bash
git clone https://github.com/your-username/vocab-app-oop.git
cd vocab-app-oop
```

### 2. Hugging Face API 토큰 발급

AI 대화 기능을 사용하려면 Hugging Face 무료 API 토큰이 필요합니다.

1. [huggingface.co](https://huggingface.co) 에서 회원가입 (무료)
2. 우측 상단 프로필 클릭 → **Settings** → **Access Tokens**
3. **New Token** 버튼 클릭
4. 이름 입력, Role은 `Read` 선택 후 생성
5. 생성된 토큰 복사 (`hf_` 로 시작하는 문자열)

### 3. 환경변수 설정

```bash
cd backend
cp .env.example .env
```

`.env` 파일을 열어 토큰을 입력합니다:

```env
HF_TOKEN=hf_여기에_발급받은_토큰_붙여넣기
```

> ⚠️ `.env` 파일은 `.gitignore`에 포함되어 있어 GitHub에 올라가지 않습니다. 토큰을 절대 코드에 직접 입력하지 마세요.

### 4. 패키지 설치

**VS Code 사용 시 (권장):**

`Ctrl+Shift+P` → `Tasks: Run Task` →
- `📦 최초 설치 - pip install` 실행
- `📦 최초 설치 - npm install` 실행

**터미널 직접 사용 시:**

```bash
# 백엔드
cd backend
pip install -r requirements.txt

# 프론트엔드
cd ../frontend
npm install
```

### 5. 실행

**VS Code 사용 시 (권장):**

`Ctrl+Shift+P` → `Tasks: Run Task` → `🚀 전체 실행 (Backend + Frontend)`

터미널 2개가 자동으로 열리면서 백엔드와 프론트엔드가 동시에 실행됩니다.

**터미널 직접 사용 시:**

터미널 2개를 열어 각각 실행합니다.

```bash
# 터미널 1 — 백엔드
cd backend
uvicorn main:app --reload
```

```bash
# 터미널 2 — 프론트엔드
cd frontend
npm run dev
```

### 6. 브라우저에서 열기

```
http://localhost:5173
```

---

## 사용 방법

1. 왼쪽 사이드바에서 단어장을 선택하거나 `＋ 새 단어장`으로 생성
2. **단어 목록** 탭에서 영어 단어와 뜻을 추가
3. **AI 대화 학습** 탭에서 상단에 초록 점(✓ API 토큰 확인됨)을 확인
4. `학습 시작하기` 버튼을 눌러 AI와 대화 시작
5. AI가 단어를 **굵게** 표시하며 예문으로 대화를 이끌어줍니다

## 사용 가능한 모델

모두 Hugging Face 무료 플랜으로 사용 가능합니다.

| 모델 | 특징 |
|------|------|
| `mistralai/Mistral-7B-Instruct-v0.3` | 기본 추천, 균형 잡힌 성능 |
| `Qwen/Qwen2.5-7B-Instruct` | 한국어 품질 우수 |
| `HuggingFaceH4/zephyr-7b-beta` | 명령어 따르기 능숙 |
| `google/gemma-2-2b-it` | Google 모델, 가볍고 빠른 응답 |

## API 문서

백엔드 실행 후 아래 주소에서 API 명세를 확인할 수 있습니다:

```
http://localhost:8000/docs
```
