"""
문헌 기반 가설 생성 에이전트 - 메인 실행 파일
"""
import os
from datetime import datetime
from langsmith import traceable
from dotenv import load_dotenv

from agents import hypothesis_workflow
from config import LANGCHAIN_PROJECT

# 환경변수 로드
load_dotenv()


@traceable(
    name="Run_Hypothesis_Generation",
    run_type="chain",
    tags=["main-execution", "production"],
    metadata={"app_version": "1.0.0"}
)
def run_hypothesis_generator(
    question: str,
    experiment_name: str = None,
    user_id: str = None
):
    """
    가설 생성 시스템 실행
    
    Args:
        question: 사용자 질문
        experiment_name: 실험명 (LangSmith 프로젝트명에 사용)
        user_id: 사용자 ID (추적용)
        
    Returns:
        가설 생성 결과
    """
    
    # 실험명으로 LangSmith 프로젝트 설정
    if experiment_name:
        project_name = f"{LANGCHAIN_PROJECT}-{experiment_name}"
        os.environ["LANGCHAIN_PROJECT"] = project_name
        print(f"📊 LangSmith 프로젝트: {project_name}")
    
    # 시작 메시지
    print("\n" + "="*70)
    print(" 🧬 생물정보학 문헌 기반 가설 생성 에이전트 ".center(70))
    print("="*70)
    print(f"\n📝 질문: {question}")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"👤 사용자: {user_id or 'Anonymous'}")
    print("\n" + "="*70)
    
    # 메타데이터 구성
    metadata = {
        "question": question,
        "timestamp": datetime.now().isoformat(),
        "experiment": experiment_name or "default",
        "user_id": user_id or "anonymous",
        "question_length": len(question)
    }
    
    # 워크플로우 실행
    try:
        result = hypothesis_workflow.invoke(
            {"question": question},
            config={
                "metadata": metadata,
                "tags": ["production", "bioinformatics"],
                "run_name": f"hypothesis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            }
        )
        
        # 결과 출력
        print_results(result)
        
        return result
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {str(e)}")
        raise


def print_results(result: dict):
    """결과를 포맷팅하여 출력"""
    
    print("\n" + "="*70)
    print(" 📊 최종 결과 ".center(70))
    print("="*70)
    
    # 검색 통계
    print(f"\n📚 수집된 논문 수: {len(result.get('papers', []))}개")
    
    if result.get('retrieval_metrics'):
        metrics = result['retrieval_metrics']
        print(f"🔍 RAG 검색 문서: {metrics.get('num_docs', 0)}개")
    
    # 분석 결과 (일부만 출력)
    print(f"\n{'='*70}")
    print("🧬 문헌 분석 결과")
    print(f"{'='*70}")
    analysis = result.get('analysis', '분석 결과 없음')
    print(analysis[:500] + ("..." if len(analysis) > 500 else ""))
    
    # 생성된 가설
    print(f"\n{'='*70}")
    print("💡 생성된 가설")
    print(f"{'='*70}")
    print(result.get('hypothesis', '가설 생성 실패'))
    
    # 검증 결과
    print(f"\n{'='*70}")
    print("✅ 검증 결과")
    print(f"{'='*70}")
    print(result.get('validation_result', '검증 결과 없음'))
    
    # 근거 논문
    print(f"\n{'='*70}")
    print("📚 주요 근거 논문")
    print(f"{'='*70}")
    evidence = result.get('evidence', [])
    for ev in evidence[:5]:
        print(f"  • {ev}")
    
    # 신뢰도
    confidence = result.get('confidence', '알 수 없음')
    confidence_emoji = {
        '높음': '🟢',
        '중간': '🟡',
        '낮음': '🔴'
    }.get(confidence, '⚪')
    
    print(f"\n{'='*70}")
    print(f"{confidence_emoji} 신뢰도: {confidence}")
    print(f"{'='*70}\n")


def main():
    """메인 함수"""
    
    # 예시 질문들
    example_questions = [
        "BRCA1 유전자와 상호작용하여 유방암 발생에 영향을 미칠 수 있는 새로운 단백질은 무엇일까?",
        "알츠하이머 치료에 재창출 가능한 기존 약물은?",
        "장내 미생물이 면역 체계에 미치는 영향의 분자적 메커니즘은?",
        "CRISPR 기술을 사용한 유전자 편집의 새로운 응용 분야는?",
        "암 면역치료의 효과를 높일 수 있는 바이오마커는?"
    ]
    
    print("🧬 생물정보학 가설 생성 에이전트")
    print("\n예시 질문:")
    for i, q in enumerate(example_questions, 1):
        print(f"{i}. {q}")
    
    print("\n직접 질문을 입력하거나 예시 번호를 선택하세요 (1-5):")
    user_input = input(">>> ").strip()
    
    # 질문 선택
    if user_input.isdigit() and 1 <= int(user_input) <= 5:
        question = example_questions[int(user_input) - 1]
    elif user_input:
        question = user_input
    else:
        print("기본 질문을 사용합니다.")
        question = example_questions[0]
    
    # 실행
    result = run_hypothesis_generator(
        question=question,
        experiment_name="interactive",
        user_id="user_001"
    )
    
    return result


if __name__ == "__main__":
    main()
