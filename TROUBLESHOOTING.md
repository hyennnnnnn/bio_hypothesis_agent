# ⚠️ 설치 문제 해결 가이드

## NumPy 설치 오류 (Python 3.13)

업로드하신 로그를 보면 **NumPy 2.0.2가 Python 3.13과 컴파일 오류**가 발생했습니다.

### 해결 방법 1: NumPy 버전 다운그레이드 (권장)

이미 `requirements.txt`를 수정했습니다:

```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent

# 수정된 requirements.txt로 재설치
pip install -r requirements.txt
```

새 버전에서는 `numpy>=1.24.0,<2.0.0`을 사용합니다 (Python 3.13 호환).

### 해결 방법 2: Python 3.11 또는 3.12 사용 (가장 안정적)

```bash
# Python 3.11 가상환경 생성
python3.11 -m venv venv311
source venv311/bin/activate

# 또는 conda 사용
conda create -n bio_agent python=3.11
conda activate bio_agent

# 패키지 설치
pip install -r requirements.txt
```

### 해결 방법 3: NumPy 미리 컴파일된 버전 설치

```bash
# NumPy만 먼저 설치 (최신 호환 버전)
pip install "numpy<2.0.0"

# 나머지 패키지 설치
pip install -r requirements.txt
```

## 현재 Python 버전 확인

```bash
python --version
```

**권장 Python 버전**: 3.10, 3.11, 또는 3.12

## 설치 순서

### 1단계: 가상환경 (선택사항이지만 권장)

```bash
cd /Users/hyen/Desktop/bio_hypothesis_agent

# Python 3.11 사용
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux
```

### 2단계: 패키지 설치

```bash
# 최신 pip 업데이트
pip install --upgrade pip

# 의존성 설치
pip install -r requirements.txt
```

### 3단계: 설치 확인

```bash
python -c "import langchain; import langgraph; import numpy; print('✅ 모든 패키지 설치 성공!')"
```

## 특정 패키지 문제 해결

### ChromaDB 설치 오류

```bash
pip install --upgrade chromadb
```

### Biopython 컴파일 오류

```bash
# Xcode Command Line Tools 설치 (macOS)
xcode-select --install

# 재설치
pip install biopython
```

### LangChain 버전 충돌

```bash
pip uninstall langchain langchain-core langchain-community -y
pip install -r requirements.txt
```

## 최소 요구사항으로 설치

문제가 계속되면 최소 패키지만 설치:

```bash
pip install langchain-openai langgraph langsmith biopython python-dotenv
```

그 후 필요한 패키지를 하나씩 추가.

## 전체 재설치

```bash
# 가상환경 삭제
deactivate
rm -rf venv

# 새로 생성
python3.11 -m venv venv
source venv/bin/activate

# pip 업그레이드
pip install --upgrade pip setuptools wheel

# 재설치
pip install -r requirements.txt
```

## 설치 성공 확인

```bash
# 간단한 테스트
python test_workflow.py
```

## 여전히 문제가 있다면

1. Python 버전을 3.11로 변경 (가장 안정적)
2. 이슈 남기기: 오류 로그와 함께 문의

---

**빠른 해결**: Python 3.11 또는 3.12 사용을 강력히 권장합니다! 🚀
