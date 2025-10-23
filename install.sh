#!/bin/bash

# 생물정보학 가설 생성 에이전트 설치 스크립트
# macOS/Linux용

echo "🧬 생물정보학 가설 생성 에이전트 설치 시작"
echo ""

# 현재 Python 버전 확인
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "📍 현재 Python 버전: $PYTHON_VERSION"

# Python 3.13인 경우 경고
if [[ $PYTHON_VERSION == 3.13* ]]; then
    echo ""
    echo "⚠️  경고: Python 3.13은 NumPy와 호환 문제가 있을 수 있습니다."
    echo "    Python 3.11 또는 3.12 사용을 권장합니다."
    echo ""
    read -p "계속하시겠습니까? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "설치를 취소했습니다."
        exit 1
    fi
fi

# 가상환경 생성
echo ""
echo "📦 가상환경 생성 중..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ 가상환경 생성 실패"
    exit 1
fi

# 가상환경 활성화
echo "✅ 가상환경 생성 완료"
echo ""
echo "🔄 가상환경 활성화 중..."
source venv/bin/activate

# pip 업그레이드
echo ""
echo "📥 pip 업그레이드 중..."
pip install --upgrade pip setuptools wheel --quiet

# 의존성 설치
echo ""
echo "📚 패키지 설치 중... (몇 분 소요될 수 있습니다)"
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 패키지 설치 실패"
    echo "TROUBLESHOOTING.md 파일을 참고하세요."
    exit 1
fi

# 설치 확인
echo ""
echo "🔍 설치 확인 중..."
python -c "import langchain; import langgraph; import numpy; print('✅ 모든 패키지 설치 성공!')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 설치 완료!"
    echo ""
    echo "다음 단계:"
    echo "1. .env 파일 설정: cp .env.example .env"
    echo "2. .env 파일을 열어 API 키 입력"
    echo "3. 실행: python main.py"
    echo ""
    echo "가상환경 활성화 명령:"
    echo "  source venv/bin/activate"
else
    echo ""
    echo "⚠️  일부 패키지가 제대로 설치되지 않았을 수 있습니다."
    echo "TROUBLESHOOTING.md를 참고하세요."
fi
