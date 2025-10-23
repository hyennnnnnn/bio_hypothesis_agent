"""
RAG (Retrieval-Augmented Generation) 시스템
"""
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List, Dict
from config import CHROMA_DB_DIR, CHUNK_SIZE, CHUNK_OVERLAP, SIMILARITY_TOP_K


class LiteratureRAG:
    """문헌 기반 RAG 시스템"""
    
    def __init__(self, persist_directory: str = None):
        """
        Args:
            persist_directory: ChromaDB 저장 경로
        """
        self.embeddings = OpenAIEmbeddings()
        self.persist_directory = persist_directory or str(CHROMA_DB_DIR)
        self.vectorstore = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        
    def add_papers(self, papers: List[Dict]):
        """논문들을 벡터 DB에 추가
        
        Args:
            papers: 논문 정보 리스트
        """
        if not papers:
            return
        
        documents = []
        
        for paper in papers:
            # 오류 체크
            if 'error' in paper:
                continue
                
            # 논문을 Document 객체로 변환
            content = f"Title: {paper.get('title', 'Unknown')}\n\n"
            content += f"Abstract: {paper.get('abstract', 'No abstract available')}\n\n"
            content += f"Journal: {paper.get('journal', 'Unknown')}\n"
            content += f"Year: {paper.get('year', 'Unknown')}\n"
            
            if paper.get('authors'):
                content += f"Authors: {', '.join(paper['authors'][:3])}\n"
            
            doc = Document(
                page_content=content,
                metadata={
                    'pmid': paper.get('pmid', ''),
                    'title': paper.get('title', 'Unknown'),
                    'year': paper.get('year', 'Unknown'),
                    'journal': paper.get('journal', 'Unknown')
                }
            )
            documents.append(doc)
        
        if not documents:
            print("추가할 유효한 논문이 없습니다.")
            return
        
        # 텍스트 분할
        splits = self.text_splitter.split_documents(documents)
        
        print(f"📚 {len(documents)}개 논문을 {len(splits)}개 청크로 분할")
        
        # 벡터 스토어 생성 또는 업데이트
        if self.vectorstore is None:
            self.vectorstore = Chroma.from_documents(
                documents=splits,
                embedding=self.embeddings,
                persist_directory=self.persist_directory
            )
            print(f"✅ 새로운 벡터 스토어 생성: {self.persist_directory}")
        else:
            self.vectorstore.add_documents(splits)
            print(f"✅ 기존 벡터 스토어에 추가")
    
    def search(self, query: str, k: int = None) -> List[Document]:
        """질문과 관련된 논문 검색
        
        Args:
            query: 검색 쿼리
            k: 반환할 문서 수
            
        Returns:
            관련 문서 리스트
        """
        if self.vectorstore is None:
            print("⚠️ 벡터 스토어가 비어있습니다.")
            return []
        
        k = k or SIMILARITY_TOP_K
        
        try:
            results = self.vectorstore.similarity_search(query, k=k)
            print(f"🔍 {len(results)}개의 관련 문서 검색됨")
            return results
        except Exception as e:
            print(f"검색 오류: {str(e)}")
            return []
    
    def clear(self):
        """벡터 스토어 초기화"""
        self.vectorstore = None
        print("🗑️ 벡터 스토어 초기화 완료")
