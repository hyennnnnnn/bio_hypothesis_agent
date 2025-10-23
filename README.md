# 🧬 생물정보학 문헌 기반 가설 생성 에이전트

LangGraph와 LangSmith를 활용한 자동화된 과학 가설 생성 시스템

## 📋 프로젝트 개요

이 프로젝트는 PubMed 논문 데이터베이스를 검색하고 RAG(Retrieval-Augmented Generation)를 통해 최신 연구 문헌을 분석하여 새로운 과학적 가설을 자동으로 생성하는 AI 에이전트입니다.

### 주요 기능

- 🔍 **지능형 문헌 검색**: 사용자 질문을 분석하여 최적화된 PubMed 검색 쿼리 자동 생성
- 📚 **RAG 기반 컨텍스트 검색**: 벡터 데이터베이스를 활용한 관련 논문 빠른 검색
- 🧬 **문헌 분석**: LLM을 사용한 논문 패턴 분석 및 연구 공백 발견
- 💡 **가설 생성**: 과학적 근거에 기반한 검증 가능한 가설 자동 생성
- ✅ **가설 검증**: 신뢰도 평가 및 근거 논문 제시
- 📊 **LangSmith 통합**: 전체 워크플로우 추적, 디버깅, 평가

## 🏗️ 시스템 아키텍처

```
사용자 질문
    ↓
[Planner] 검색 전략 수립
    ↓
[Literature Search] PubMed 검색
    ↓
[RAG Retrieval] 관련 문헌 검색
    ↓
[Analysis] 문헌 분석
    ↓
[Hypothesis Generation] 가설 생성
    ↓
[Validation] 검증 및 평가
```

## 📦 설치 방법

### 1. 저장소 클론 및 가상환경 설정

```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent

# 가상환경 생성 (선택사항)
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 또는
venv\\Scripts\\activate  # Windows
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하고 API 키를 입력하세요:

```bash
cp .env.example .env
```

`.env` 파일 내용:

```bash
# OpenAI API Key
OPENAI_API_KEY=sk-...

# LangSmith Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_pt_...
LANGCHAIN_PROJECT=bio-hypothesis-generator

# Tavily Search (선택사항)
TAVILY_API_KEY=tvly-...

# NCBI Entrez
ENTREZ_EMAIL=your_email@example.com
```

#### API 키 발급 방법

- **OpenAI**: https://platform.openai.com/api-keys
- **LangSmith**: https://smith.langchain.com/settings
- **Tavily**: https://tavily.com (선택사항)
- **NCBI**: https://www.ncbi.nlm.nih.gov/account/settings/ (선택사항, rate limit 향상)

## 🚀 사용 방법

### 기본 실행

```bash
python main.py
```

인터랙티브 모드에서 질문을 선택하거나 직접 입력할 수 있습니다.

### 프로그래밍 방식 사용

```python
from main import run_hypothesis_generator

# 가설 생성 실행
result = run_hypothesis_generator(
    question="BRCA1과 상호작용하는 새로운 단백질은?",
    experiment_name="brca1_interaction",
    user_id="researcher_001"
)

# 결과 접근
print(result['hypothesis'])
print(result['confidence'])
print(result['evidence'])
```

## 📁 프로젝트 구조

```
bio_hypothesis_agent/
├── agents/              # LangGraph 에이전트
│   ├── __init__.py
│   ├── state.py        # 상태 정의
│   ├── nodes.py        # 노드 함수들
│   └── workflow.py     # 워크플로우 정의
├── tools/              # 외부 도구 통합
│   ├── __init__.py
│   └── pubmed_search.py  # PubMed API
├── utils/              # 유틸리티
│   ├── __init__.py
│   └── rag_system.py   # RAG 시스템
├── config/             # 설정
│   ├── __init__.py
│   └── settings.py
├── data/               # 데이터 저장소
│   └── chroma_db/      # 벡터 DB
├── main.py             # 메인 실행 파일
├── requirements.txt    # 의존성
├── .env.example        # 환경변수 예시
└── README.md
```

## 🔧 주요 컴포넌트

### 1. LangGraph 워크플로우

순차적 노드 실행을 통한 체계적 가설 생성:

- **Planner**: 검색 쿼리 생성
- **Literature Search**: PubMed 논문 검색
- **RAG Retrieval**: 벡터 DB 검색
- **Analysis**: 문헌 분석
- **Hypothesis Generation**: 가설 생성
- **Validation**: 검증 및 평가

### 2. RAG 시스템

- ChromaDB를 사용한 벡터 저장
- OpenAI Embeddings
- 유사도 기반 검색

### 3. LangSmith 통합

- 전체 워크플로우 추적
- 각 노드별 메타데이터 기록
- 성능 모니터링
- 평가 및 피드백

## 📊 예시 질문

1. "BRCA1 유전자와 상호작용하여 유방암 발생에 영향을 미칠 수 있는 새로운 단백질은?"
2. "알츠하이머 치료에 재창출 가능한 기존 약물은?"
3. "장내 미생물이 면역 체계에 미치는 영향의 분자적 메커니즘은?"
4. "CRISPR 기술을 사용한 유전자 편집의 새로운 응용 분야는?"
5. "암 면역치료의 효과를 높일 수 있는 바이오마커는?"

## 🎯 출력 예시

```
📊 최종 결과
======================================================================

📚 수집된 논문 수: 15개
🔍 RAG 검색 문서: 5개

======================================================================
🧬 문헌 분석 결과
======================================================================
주요 발견사항:
1. BRCA1은 DNA 복구 경로에서 핵심 역할...
2. BARD1과의 상호작용이 중요...
...

======================================================================
💡 생성된 가설
======================================================================
**가설**: BRCA1과 RAD51C의 상호작용이 유방암 감수성에 영향을 미친다.

**과학적 근거**: 
- 최근 연구에서 RAD51C가...
...

======================================================================
✅ 검증 결과
======================================================================
과학적 타당성: 높음
참신성: 중간
...

======================================================================
📚 주요 근거 논문
======================================================================
  • [1] PMID: 12345678 | BRCA1 and DNA repair... | Nature (2023)
  • [2] PMID: 87654321 | RAD51C interactions... | Cell (2024)
...

======================================================================
🟢 신뢰도: 높음
======================================================================
```

## 🔍 LangSmith에서 추적하기

1. https://smith.langchain.com 접속
2. 프로젝트 선택: `bio-hypothesis-generator`
3. 실행 기록 확인:
   - 각 노드별 입력/출력
   - 실행 시간
   - LLM 토큰 사용량
   - 에러 로그

## 🛠️ 커스터마이징

### 모델 변경

`config/settings.py`에서:

```python
DEFAULT_MODEL = "gpt-4-turbo"  # 또는 다른 모델
DEFAULT_TEMPERATURE = 0.5
```

### 검색 설정 조정

```python
PUBMED_MAX_RESULTS = 20  # 논문 수
SIMILARITY_TOP_K = 10     # RAG 검색 결과 수
```

### 새로운 도구 추가

`tools/` 디렉토리에 새로운 검색 도구 추가 (예: bioRxiv, Semantic Scholar)

## ⚠️ 주의사항

1. **API 제한**: PubMed는 초당 3회 요청 제한 (API 키 없이)
2. **비용**: OpenAI API 사용량에 따라 과금
3. **이메일 필수**: NCBI Entrez 사용 시 이메일 필수
4. **학술 목적**: 연구 및 교육 목적으로만 사용

## 🤝 기여

이슈 및 Pull Request 환영합니다!

## 📄 라이선스

MIT License

## 📧 문의

질문이나 제안사항이 있으시면 이슈를 생성해주세요.

---

**Built with ❤️ using LangChain, LangGraph, and LangSmith**
# bio_hypothesis_agent
