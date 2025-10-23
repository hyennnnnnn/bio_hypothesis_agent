"""
Streamlit Web UI for Bio Hypothesis Generator
"""
import streamlit as st
import os
from datetime import datetime
from agents import hypothesis_workflow
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="🧬 생물정보학 가설 생성 에이전트",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .result-box {
        background-color: #f0f8ff;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .evidence-box {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .confidence-high {
        color: #28a745;
        font-weight: bold;
    }
    .confidence-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .confidence-low {
        color: #dc3545;
        font-weight: bold;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-size: 1.1rem;
        padding: 0.5rem 1rem;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# 세션 상태 초기화
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_result' not in st.session_state:
    st.session_state.current_result = None

# 헤더
st.markdown('<div class="main-header">🧬 생물정보학 가설 생성 에이전트</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI 기반 문헌 분석으로 새로운 연구 가설을 생성합니다</div>', unsafe_allow_html=True)

# 사이드바
with st.sidebar:
    st.header("📋 설정")
    
    # API 키 확인
    openai_key = os.getenv("OPENAI_API_KEY")
    langsmith_key = os.getenv("LANGCHAIN_API_KEY")
    
    if openai_key and openai_key.startswith("sk-"):
        st.success("✅ OpenAI API 연결됨")
    else:
        st.error("❌ OpenAI API 키가 필요합니다")
        st.info("`.env` 파일에 API 키를 설정하세요")
    
    if langsmith_key:
        st.success("✅ LangSmith 추적 활성화")
    else:
        st.warning("⚠️ LangSmith 키 없음 (선택사항)")
    
    st.divider()
    
    # 실험 설정
    st.subheader("🔬 실험 설정")
    experiment_name = st.text_input(
        "실험명",
        value=f"exp_{datetime.now().strftime('%Y%m%d_%H%M')}",
        help="LangSmith에서 추적할 프로젝트명"
    )
    
    user_id = st.text_input(
        "연구자 ID",
        value="researcher_001",
        help="실험 추적용 ID"
    )
    
    st.divider()
    
    # 예시 질문 카테고리
    st.subheader("💡 예시 질문")
    
    example_categories = {
        "🔬 세포 배양 실험": [
            "위암 세포주 AGS에서 세포 증식을 억제할 수 있는 재창출 가능한 FDA 승인 약물은?",
            "HeLa 세포에서 p53 경로를 활성화할 수 있는 천연 화합물은?",
        ],
        "💊 약물 재창출": [
            "알츠하이머 치료에 재창출 가능한 기존 FDA 승인 약물은?",
            "항생제 중 항암 효과를 보일 수 있는 후보 물질은?",
        ],
        "🧬 유전자 발현": [
            "염증 반응 시 IL-6와 상호작용하여 발현이 증가하는 유전자는?",
            "저산소 환경에서 HIF-1α와 함께 발현이 증가하는 유전자는?",
        ],
        "🦠 마이크로바이옴": [
            "장내 염증을 감소시킬 수 있는 프로바이오틱스 균주는?",
            "고지방 식이에서 장내 미생물 다양성을 회복시킬 수 있는 프리바이오틱스는?",
        ],
        "⚡ 산화 스트레스": [
            "미토콘드리아 기능을 개선하고 ROS를 감소시킬 수 있는 항산화제 조합은?",
            "산화 스트레스 조건에서 Nrf2 경로를 활성화하는 조절 인자는?",
        ]
    }
    
    selected_category = st.selectbox(
        "카테고리 선택",
        options=list(example_categories.keys())
    )
    
    selected_example = st.radio(
        "예시 선택",
        options=example_categories[selected_category],
        label_visibility="collapsed"
    )
    
    if st.button("📋 예시 질문 사용하기"):
        st.session_state.example_question = selected_example
        st.rerun()

# 메인 영역
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("❓ 연구 질문 입력")
    
    # 질문 입력
    default_question = st.session_state.get('example_question', '')
    question = st.text_area(
        "질문을 입력하세요",
        value=default_question,
        height=150,
        placeholder="예: BRCA1과 상호작용하여 유방암 발생에 영향을 미치는 새로운 단백질은?",
        help="구체적이고 명확한 질문일수록 좋은 결과를 얻을 수 있습니다."
    )
    
    # 질문 작성 팁
    with st.expander("💡 좋은 질문 작성 팁"):
        st.markdown("""
        **효과적인 질문 구조:**
        ```
        [질병/세포 타입]에서 [특정 조건]일 때 
        [측정 가능한 결과]를 보이는 [대상]은?
        ```
        
        **예시:**
        - ✅ "HER2 양성 유방암에서 Trastuzumab 내성을 극복할 수 있는 병용 약물은?"
        - ❌ "암 치료에 좋은 약물은?" (너무 광범위)
        
        **고려사항:**
        - 구체적인 질병/세포주 명시
        - 측정 가능한 결과 포함
        - 실험적으로 검증 가능한 질문
        """)
    
    # 생성 버튼
    generate_button = st.button("🚀 가설 생성하기", type="primary", use_container_width=True)

with col2:
    st.subheader("📊 진행 상황")
    
    if generate_button and question:
        with st.spinner("🔍 가설 생성 중..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # 단계별 진행 표시
                status_text.text("🎯 검색 전략 수립 중...")
                progress_bar.progress(15)
                
                status_text.text("📚 PubMed 논문 검색 중...")
                progress_bar.progress(30)
                
                # 가설 생성 실행
                result = hypothesis_workflow.invoke(
                    {"question": question},
                    config={
                        "metadata": {
                            "question": question,
                            "timestamp": datetime.now().isoformat(),
                            "experiment": experiment_name,
                            "user_id": user_id
                        },
                        "tags": ["web-ui", "streamlit"],
                        "run_name": f"web_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    }
                )
                
                status_text.text("🔍 RAG 검색 중...")
                progress_bar.progress(50)
                
                status_text.text("🧬 문헌 분석 중...")
                progress_bar.progress(70)
                
                status_text.text("💡 가설 생성 중...")
                progress_bar.progress(85)
                
                status_text.text("✅ 검증 중...")
                progress_bar.progress(100)
                
                # 결과 저장
                st.session_state.current_result = result
                st.session_state.history.append({
                    'question': question,
                    'result': result,
                    'timestamp': datetime.now()
                })
                
                status_text.text("✅ 완료!")
                st.success("가설 생성이 완료되었습니다!")
                
            except Exception as e:
                st.error(f"❌ 오류 발생: {str(e)}")
                st.info("API 키가 올바르게 설정되어 있는지 확인하세요.")
    
    elif generate_button:
        st.warning("⚠️ 질문을 입력해주세요!")
    
    # 통계 표시
    if st.session_state.history:
        st.divider()
        st.metric("총 생성 횟수", len(st.session_state.history))
        
        if st.button("🗑️ 히스토리 초기화"):
            st.session_state.history = []
            st.session_state.current_result = None
            st.rerun()

# 결과 표시
if st.session_state.current_result:
    st.divider()
    st.header("📊 생성된 가설 결과")
    
    result = st.session_state.current_result
    
    # 탭으로 결과 구분
    tab1, tab2, tab3, tab4 = st.tabs(["💡 가설", "📚 근거 논문", "🧬 분석", "📋 상세"])
    
    with tab1:
        st.subheader("생성된 가설")
        
        # 신뢰도 표시
        confidence = result.get('confidence', '알 수 없음')
        confidence_class = {
            '높음': 'confidence-high',
            '중간': 'confidence-medium',
            '낮음': 'confidence-low'
        }.get(confidence, '')
        
        confidence_emoji = {
            '높음': '🟢',
            '중간': '🟡',
            '낮음': '🔴'
        }.get(confidence, '⚪')
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**신뢰도:** <span class='{confidence_class}'>{confidence_emoji} {confidence}</span>", 
                       unsafe_allow_html=True)
        with col2:
            st.metric("수집 논문", f"{len(result.get('papers', []))}개")
        
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown(result.get('hypothesis', '가설 생성 실패'))
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 검증 결과
        if result.get('validation_result'):
            with st.expander("🔍 검증 상세 결과 보기"):
                st.write(result['validation_result'])
    
    with tab2:
        st.subheader("주요 근거 논문")
        
        evidence = result.get('evidence', [])
        if evidence:
            for i, ev in enumerate(evidence, 1):
                st.markdown(f"""
                <div class="evidence-box">
                    <strong>{i}.</strong> {ev}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("근거 논문 정보가 없습니다.")
        
        # PubMed 링크
        st.divider()
        st.markdown("**🔗 PubMed 검색 링크**")
        papers = result.get('papers', [])
        if papers:
            for paper in papers[:5]:
                pmid = paper.get('pmid', '')
                title = paper.get('title', 'Unknown')
                if pmid:
                    st.markdown(f"- [{title[:80]}...](https://pubmed.ncbi.nlm.nih.gov/{pmid}/)")
    
    with tab3:
        st.subheader("문헌 분석 결과")
        
        analysis = result.get('analysis', '분석 결과 없음')
        st.markdown(analysis)
        
        # 검색 메트릭
        if result.get('retrieval_metrics'):
            st.divider()
            st.subheader("📊 검색 통계")
            metrics = result['retrieval_metrics']
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("RAG 검색 문서", f"{metrics.get('num_docs', 0)}개")
            with col2:
                st.metric("평균 관련성", f"{metrics.get('avg_relevance', 0):.2f}")
    
    with tab4:
        st.subheader("상세 정보")
        
        # 검색 쿼리
        if result.get('search_queries'):
            st.markdown("**🔍 생성된 검색 쿼리:**")
            for i, query in enumerate(result['search_queries'], 1):
                st.code(f"{i}. {query}")
        
        # 전체 결과 다운로드
        st.divider()
        
        # JSON 다운로드
        import json
        result_json = json.dumps(result, ensure_ascii=False, indent=2, default=str)
        st.download_button(
            label="📥 결과 JSON 다운로드",
            data=result_json,
            file_name=f"hypothesis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        # 텍스트 리포트 다운로드
        report = f"""
# 가설 생성 리포트

## 질문
{question}

## 생성 시각
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 신뢰도
{confidence}

## 생성된 가설
{result.get('hypothesis', '')}

## 검증 결과
{result.get('validation_result', '')}

## 문헌 분석
{result.get('analysis', '')}

## 주요 근거 논문
{chr(10).join([f"{i}. {ev}" for i, ev in enumerate(evidence, 1)])}

## 통계
- 수집 논문: {len(result.get('papers', []))}개
- RAG 검색 문서: {result.get('retrieval_metrics', {}).get('num_docs', 0)}개
"""
        
        st.download_button(
            label="📄 텍스트 리포트 다운로드",
            data=report,
            file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )

# 히스토리
if st.session_state.history:
    st.divider()
    st.header("📚 생성 히스토리")
    
    for i, item in enumerate(reversed(st.session_state.history[-5:]), 1):
        with st.expander(f"{i}. {item['question'][:80]}... ({item['timestamp'].strftime('%Y-%m-%d %H:%M')})"):
            st.write(f"**신뢰도:** {item['result'].get('confidence', 'N/A')}")
            st.write(f"**논문 수:** {len(item['result'].get('papers', []))}개")
            if st.button(f"결과 다시 보기", key=f"history_{i}"):
                st.session_state.current_result = item['result']
                st.rerun()

# 푸터
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem 0;'>
    <p>🧬 생물정보학 가설 생성 에이전트 v1.0</p>
    <p>Powered by LangChain, LangGraph & LangSmith</p>
    <p>
        <a href="https://smith.langchain.com" target="_blank">LangSmith 대시보드</a> | 
        <a href="https://pubmed.ncbi.nlm.nih.gov" target="_blank">PubMed</a>
    </p>
</div>
""", unsafe_allow_html=True)
