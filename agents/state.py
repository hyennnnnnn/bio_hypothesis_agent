"""
LangGraph State 정의
"""
from typing import List, Dict
from typing_extensions import TypedDict


class HypothesisState(TypedDict):
    """가설 생성 워크플로우의 상태"""
    
    # 입력
    question: str  # 사용자 질문
    
    # 검색 단계
    search_queries: List[str]  # 생성된 검색 쿼리들
    papers: List[Dict]  # 검색된 논문들
    
    # RAG 단계
    retrieved_context: str  # RAG로 검색된 컨텍스트
    retrieval_metrics: Dict  # 검색 메트릭
    
    # 분석 단계
    analysis: str  # 문헌 분석 결과
    
    # 가설 생성 단계
    hypothesis: str  # 생성된 가설
    
    # 검증 단계
    evidence: List[str]  # 근거 논문 목록
    confidence: str  # 신뢰도 (높음/중간/낮음)
    validation_result: str  # 검증 결과
