# 🚀 빠른 시작 가이드 (업데이트)

## ⚠️ 중요: Python 버전

**권장 Python 버전**: 3.10, 3.11, 또는 3.12

Python 3.13은 NumPy와 호환 문제가 있을 수 있습니다. 문제 발생 시 `TROUBLESHOOTING.md` 참고하세요.

```bash
# Python 버전 확인
python3 --version
```

## 빠른 설치 (자동 스크립트)

```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent

# 실행 권한 부여
chmod +x install.sh

# 설치 스크립트 실행
./install.sh
```

설치 스크립트가 자동으로:
- 가상환경 생성
- pip 업그레이드
- 모든 패키지 설치
- 설치 확인

## 수동 설치

### 1단계: 가상환경 생성 (권장)

```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent

# Python 3.11 사용 (가장 안정적)
python3.11 -m venv venv
source venv/bin/activate

# 또는 conda 사용
conda create -n bio_agent python=3.11
conda activate bio_agent
```

### 2단계: 패키지 설치

```bash
# pip 업그레이드
pip install --upgrade pip

# 의존성 설치
pip install -r requirements.txt
```

**NumPy 오류 발생 시**:
```bash
# NumPy 먼저 설치
pip install "numpy<2.0.0"

# 나머지 설치
pip install -r requirements.txt
```

### 3단계: API 키 설정

#### 3-1. API 키 발급

1. **OpenAI API 키** (필수)
   - https://platform.openai.com/api-keys
   - "Create new secret key" 클릭
   - 키 복사 (sk-로 시작)

2. **LangSmith API 키** (필수 - 무료)
   - https://smith.langchain.com
   - Settings > API Keys
   - "Create API Key" 클릭
   - 키 복사 (lsv2_로 시작)

3. **이메일** (필수)
   - NCBI PubMed API용

#### 3-2. 환경변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# 편집기로 .env 파일 열기
nano .env
# 또는
open -e .env
```

`.env` 파일 내용:

```bash
OPENAI_API_KEY=sk-여기에_실제_키_입력
LANGCHAIN_API_KEY=lsv2_pt_여기에_실제_키_입력
ENTREZ_EMAIL=your_email@example.com
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=bio-hypothesis-generator
```

## 4단계: 설치 확인

```bash
# 간단한 테스트
python -c "import langchain; import langgraph; print('✅ 설치 성공!')"
```

## 5단계: 실행

```bash
# 메인 프로그램 실행
python main.py
```

화면에 나오는 예시 질문 중 하나를 선택하거나 직접 질문 입력!

## 6단계: LangSmith에서 확인

1. https://smith.langchain.com 접속
2. Projects > `bio-hypothesis-generator` 선택
3. 실행 기록 및 트레이스 확인!

---

## 📝 예시 실행

```bash
# 프로그램 실행
python main.py

# 출력 예시:
🧬 생물정보학 가설 생성 에이전트

예시 질문:
1. BRCA1 유전자와 상호작용하여 유방암 발생에 영향을 미칠 수 있는 새로운 단백질은?
2. 알츠하이머 치료에 재창출 가능한 기존 약물은?
3. 장내 미생물이 면역 체계에 미치는 영향의 분자적 메커니즘은?
4. CRISPR 기술을 사용한 유전자 편집의 새로운 응용 분야는?
5. 암 면역치료의 효과를 높일 수 있는 바이오마커는?

직접 질문을 입력하거나 예시 번호를 선택하세요 (1-5):
>>> 1
```

---

## ⚠️ 문제 해결

설치 중 오류 발생 시:

1. **NumPy 오류**: `TROUBLESHOOTING.md` 참고
2. **Python 버전**: 3.11 또는 3.12 사용 권장
3. **전체 재설치**: 
   ```bash
   rm -rf venv
   ./install.sh
   ```

## 🎯 빠른 테스트

```bash
# 간단한 워크플로우 테스트
python test_workflow.py
```

## 💡 팁

1. **첫 실행은 느립니다** (논문 검색 + 임베딩 생성)
2. **비용 절약**: 짧은 질문으로 테스트
3. **더 나은 결과**: 구체적이고 명확한 질문 작성
4. **LangSmith**: 실행 기록 추적으로 디버깅 용이

## 🔄 가상환경 사용

### 활성화
```bash
source venv/bin/activate
```

### 비활성화
```bash
deactivate
```

### 다음 실행 시
```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent
source venv/bin/activate
python main.py
```

---

## 🎉 설치 완료!

질문이나 문제가 있으면:
- `TROUBLESHOOTING.md` 확인
- `README.md` 전체 문서 참고

**Happy Hypothesis Generating! 🧬**
