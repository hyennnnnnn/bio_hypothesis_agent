"""
LangGraph 노드 함수들
"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langsmith import traceable
from typing import Dict
import time

from .state import HypothesisState
from tools import search_pubmed
from utils import LiteratureRAG
from config import DEFAULT_MODEL, DEFAULT_TEMPERATURE

# LLM 및 RAG 시스템 초기화
llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=DEFAULT_TEMPERATURE)
rag_system = LiteratureRAG()


@traceable(
    name="Query_Planner",
    tags=["planning", "search-strategy"],
    metadata={"stage": "planning"}
)
def planner(state: HypothesisState) -> Dict:
    """검색 전략을 수립하는 노드"""
    question = state["question"]
    
    print("\n" + "="*60)
    print("🎯 [PLANNER] 검색 전략 수립 중...")
    print("="*60)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """당신은 생물정보학 연구 전문가입니다. 
사용자의 질문을 분석하여 PubMed 검색에 최적화된 검색 쿼리를 생성하세요.

고려사항:
- 핵심 유전자/단백질 이름
- 관련 질병/표현형
- 분자 메커니즘
- 생물학적 경로

2-4개의 구체적이고 다양한 검색 쿼리를 생성하세요.
각 쿼리는 한 줄에 하나씩 작성하세요."""),
        ("human", "질문: {question}\n\n검색 쿼리를 생성하세요:")
    ])
    
    chain = prompt | llm
    response = chain.invoke(
        {"question": question},
        config={
            "metadata": {
                "question_length": len(question),
                "domain": "bioinformatics"
            },
            "tags": ["query-generation"]
        }
    )
    
    # 검색 쿼리 파싱
    queries = [q.strip() for q in response.content.split('\n') if q.strip() and not q.startswith('#')]
    
    print(f"\n생성된 검색 쿼리:")
    for i, q in enumerate(queries, 1):
        print(f"  {i}. {q}")
    
    return {"search_queries": queries}


@traceable(
    name="Literature_Search",
    tags=["pubmed", "search"],
    metadata={"data_source": "pubmed"}
)
def literature_search(state: HypothesisState) -> Dict:
    """PubMed에서 논문을 검색하는 노드"""
    queries = state["search_queries"]
    all_papers = []
    
    print("\n" + "="*60)
    print("📚 [SEARCH] PubMed 논문 검색 중...")
    print("="*60)
    
    for i, query in enumerate(queries[:3], 1):  # 최대 3개 쿼리
        print(f"\n[{i}/{min(3, len(queries))}] 검색 쿼리: {query}")
        
        try:
            papers = search_pubmed.invoke({"query": query, "max_results": 5})
            
            if papers and 'error' not in papers[0]:
                print(f"  ✅ {len(papers)}개 논문 발견")
                all_papers.extend(papers)
            else:
                print(f"  ⚠️ 검색 실패")
                
        except Exception as e:
            print(f"  ❌ 오류: {str(e)}")
        
        time.sleep(0.5)  # API 제한 고려
    
    # 중복 제거 (PMID 기준)
    unique_papers = {}
    for p in all_papers:
        if 'pmid' in p and 'error' not in p:
            unique_papers[p['pmid']] = p
    
    papers = list(unique_papers.values())
    
    print(f"\n총 {len(papers)}개의 고유 논문 수집됨")
    
    # RAG 시스템에 추가
    if papers:
        rag_system.add_papers(papers)
    
    return {"papers": papers}


@traceable(
    name="RAG_Context_Retrieval",
    tags=["rag", "retrieval"],
    metadata={"retrieval_method": "similarity_search"}
)
def retrieve_context(state: HypothesisState) -> Dict:
    """RAG를 사용하여 관련 컨텍스트 검색"""
    question = state["question"]
    
    print("\n" + "="*60)
    print("🔍 [RAG] 관련 컨텍스트 검색 중...")
    print("="*60)
    
    # 벡터 DB에서 관련 논문 검색
    relevant_docs = rag_system.search(question, k=5)
    
    if not relevant_docs:
        return {
            "retrieved_context": "관련 컨텍스트를 찾을 수 없습니다.",
            "retrieval_metrics": {"num_docs": 0, "avg_relevance": 0.0}
        }
    
    # 컨텍스트 구성
    context_parts = []
    for i, doc in enumerate(relevant_docs, 1):
        context_parts.append(
            f"[문서 {i}]\n"
            f"제목: {doc.metadata.get('title', 'Unknown')}\n"
            f"{doc.page_content}\n"
        )
    
    context = "\n---\n".join(context_parts)
    
    # 메트릭
    metrics = {
        "num_docs": len(relevant_docs),
        "avg_relevance": 0.85  # 실제로는 유사도 점수를 사용
    }
    
    print(f"검색된 문서 수: {metrics['num_docs']}")
    
    return {
        "retrieved_context": context,
        "retrieval_metrics": metrics
    }


@traceable(
    name="Literature_Analysis",
    tags=["analysis", "llm"],
    metadata={"analysis_type": "pattern_recognition"}
)
def analyze_literature(state: HypothesisState) -> Dict:
    """문헌을 분석하여 패턴과 관계를 찾는 노드"""
    question = state["question"]
    context = state["retrieved_context"]
    
    print("\n" + "="*60)
    print("🧬 [ANALYSIS] 문헌 분석 중...")
    print("="*60)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """당신은 생물정보학 연구 분석가입니다.

제공된 논문들을 분석하여 다음을 정리하세요:

1. **주요 발견사항**: 핵심 연구 결과들
2. **분자적 메커니즘**: 유전자/단백질 간 상호작용
3. **연구 공백**: 아직 탐구되지 않은 영역
4. **일관성/모순**: 일치하거나 상반되는 결과들

분석은 구조화되고 명확하게 작성하세요."""),
        ("human", """질문: {question}

관련 논문 내용:
{context}

문헌 분석 결과:""")
    ])
    
    chain = prompt | llm
    response = chain.invoke(
        {"question": question, "context": context[:4000]},  # 토큰 제한
        config={
            "metadata": {
                "context_length": len(context),
                "num_papers": len(state.get("papers", []))
            },
            "tags": ["deep-analysis"]
        }
    )
    
    print("✅ 분석 완료")
    
    return {"analysis": response.content}


@traceable(
    name="Hypothesis_Generation",
    tags=["generation", "hypothesis"],
    metadata={"creativity_level": "high"}
)
def generate_hypothesis(state: HypothesisState) -> Dict:
    """분석을 바탕으로 새로운 가설 생성"""
    question = state["question"]
    analysis = state["analysis"]
    
    print("\n" + "="*60)
    print("💡 [HYPOTHESIS] 가설 생성 중...")
    print("="*60)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """당신은 창의적인 생물정보학 연구자입니다.

문헌 분석을 바탕으로 새로운 과학적 가설을 제시하세요:

1. **가설 진술**: 명확하고 검증 가능한 가설
2. **과학적 근거**: 문헌 기반 뒷받침 증거
3. **검증 방법**: 제안된 실험적 접근
4. **예상 영향**: 연구의 중요성과 파급력

가설은 참신하면서도 현실적이어야 합니다."""),
        ("human", """원래 질문: {question}

문헌 분석 결과:
{analysis}

새로운 가설을 생성하세요:""")
    ])
    
    chain = prompt | llm
    response = chain.invoke(
        {"question": question, "analysis": analysis},
        config={
            "metadata": {"hypothesis_number": 1},
            "tags": ["creative-generation"]
        }
    )
    
    print("✅ 가설 생성 완료")
    
    return {"hypothesis": response.content}


@traceable(
    name="Hypothesis_Validation",
    tags=["validation", "evaluation"],
    metadata={"validation_criteria": "scientific_validity"}
)
def validate_hypothesis(state: HypothesisState) -> Dict:
    """가설의 타당성을 검증하고 신뢰도 평가"""
    hypothesis = state["hypothesis"]
    papers = state["papers"]
    
    print("\n" + "="*60)
    print("✅ [VALIDATION] 가설 검증 중...")
    print("="*60)
    
    # 근거 논문 목록 생성
    evidence = []
    for i, p in enumerate(papers[:5], 1):
        evidence.append(
            f"[{i}] PMID: {p['pmid']} | "
            f"{p['title'][:80]}... | "
            f"{p.get('journal', 'Unknown')} ({p.get('year', 'Unknown')})"
        )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """당신은 과학적 가설 평가 전문가입니다.

제시된 가설을 다음 기준으로 평가하세요:

1. **과학적 타당성**: 논리적 일관성과 현재 지식과의 부합
2. **참신성**: 기존 연구와의 차별성
3. **검증 가능성**: 실험적으로 테스트 가능한가
4. **잠재적 영향력**: 연구 분야에 미칠 영향

최종적으로 신뢰도를 **"높음"**, **"중간"**, 또는 **"낮음"**으로 판정하세요."""),
        ("human", """가설:
{hypothesis}

근거 논문 수: {paper_count}개

평가 결과:""")
    ])
    
    chain = prompt | llm
    response = chain.invoke(
        {"hypothesis": hypothesis, "paper_count": len(papers)},
        config={
            "metadata": {
                "evidence_count": len(evidence),
                "total_papers": len(papers)
            },
            "tags": ["quality-check"]
        }
    )
    
    # 신뢰도 추출
    validation_text = response.content.lower()
    if "높음" in validation_text or "high" in validation_text:
        confidence = "높음"
    elif "낮음" in validation_text or "low" in validation_text:
        confidence = "낮음"
    else:
        confidence = "중간"
    
    print(f"신뢰도: {confidence}")
    print("✅ 검증 완료")
    
    return {
        "evidence": evidence,
        "confidence": confidence,
        "validation_result": response.content
    }
