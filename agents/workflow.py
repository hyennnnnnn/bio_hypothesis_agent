"""
LangGraph 워크플로우 정의
"""
from langgraph.graph import StateGraph, START, END
from langsmith import traceable

from .state import HypothesisState
from .nodes import (
    planner,
    literature_search,
    retrieve_context,
    analyze_literature,
    generate_hypothesis,
    validate_hypothesis
)


@traceable(
    name="Build_Hypothesis_Workflow",
    tags=["workflow", "construction"],
    metadata={"workflow_version": "1.0"}
)
def create_workflow():
    """가설 생성 워크플로우 생성"""
    
    # StateGraph 생성
    workflow = StateGraph(HypothesisState)
    
    # 노드 추가
    workflow.add_node("planner", planner)
    workflow.add_node("search", literature_search)
    workflow.add_node("retrieve", retrieve_context)
    workflow.add_node("analyze", analyze_literature)
    workflow.add_node("generate", generate_hypothesis)
    workflow.add_node("validate", validate_hypothesis)
    
    # 엣지 연결 (순차적 실행)
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "search")
    workflow.add_edge("search", "retrieve")
    workflow.add_edge("retrieve", "analyze")
    workflow.add_edge("analyze", "generate")
    workflow.add_edge("generate", "validate")
    workflow.add_edge("validate", END)
    
    # 컴파일
    return workflow.compile()


# 워크플로우 인스턴스 생성
hypothesis_workflow = create_workflow()
