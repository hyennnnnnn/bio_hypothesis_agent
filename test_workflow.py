"""
간단한 테스트 스크립트
"""
from agents import hypothesis_workflow


def test_workflow():
    """워크플로우 기본 테스트"""
    
    test_question = "TP53 유전자의 돌연변이가 암 발생에 미치는 영향은?"
    
    print("🧪 테스트 시작...")
    print(f"질문: {test_question}\n")
    
    try:
        result = hypothesis_workflow.invoke({
            "question": test_question
        })
        
        print("✅ 테스트 성공!")
        print(f"\n논문 수: {len(result.get('papers', []))}")
        print(f"신뢰도: {result.get('confidence', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"❌ 테스트 실패: {str(e)}")
        return False


if __name__ == "__main__":
    test_workflow()
