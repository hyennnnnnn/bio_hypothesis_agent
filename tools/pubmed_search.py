"""
PubMed 검색 도구
"""
from Bio import Entrez
from langchain.tools import tool
from typing import List, Dict
import time
from config import ENTREZ_EMAIL, ENTREZ_API_KEY, PUBMED_RATE_LIMIT_DELAY

# NCBI 이메일 설정
Entrez.email = ENTREZ_EMAIL
if ENTREZ_API_KEY:
    Entrez.api_key = ENTREZ_API_KEY


@tool
def search_pubmed(query: str, max_results: int = 10) -> List[Dict]:
    """PubMed에서 논문을 검색합니다.
    
    Args:
        query: 검색 쿼리
        max_results: 최대 검색 결과 수
        
    Returns:
        논문 정보 리스트
    """
    try:
        # 검색 수행
        handle = Entrez.esearch(
            db="pubmed",
            term=query,
            retmax=max_results,
            sort="relevance"
        )
        record = Entrez.read(handle)
        handle.close()
        
        id_list = record["IdList"]
        
        if not id_list:
            return []
        
        # Rate limit 준수
        time.sleep(PUBMED_RATE_LIMIT_DELAY)
        
        # 논문 상세 정보 가져오기
        handle = Entrez.efetch(
            db="pubmed",
            id=id_list,
            rettype="abstract",
            retmode="xml"
        )
        
        records = Entrez.read(handle)
        handle.close()
        
        papers = []
        for paper in records['PubmedArticle']:
            article = paper['MedlineCitation']['Article']
            
            # 초록 추출
            abstract = ""
            if 'Abstract' in article:
                abstract_parts = article['Abstract'].get('AbstractText', [])
                if isinstance(abstract_parts, list):
                    abstract = " ".join([str(part) for part in abstract_parts])
                else:
                    abstract = str(abstract_parts)
            
            # 저자 추출
            authors = []
            if 'AuthorList' in article:
                for author in article['AuthorList'][:5]:
                    last_name = author.get('LastName', '')
                    fore_name = author.get('ForeName', '')
                    if last_name:
                        authors.append(f"{last_name} {fore_name}".strip())
            
            # 연도 추출
            year = "Unknown"
            if 'Journal' in article:
                pub_date = article['Journal'].get('JournalIssue', {}).get('PubDate', {})
                year = pub_date.get('Year', 'Unknown')
            
            papers.append({
                'title': article.get('ArticleTitle', 'No title'),
                'abstract': abstract,
                'pmid': str(paper['MedlineCitation']['PMID']),
                'journal': article.get('Journal', {}).get('Title', 'Unknown'),
                'year': year,
                'authors': authors
            })
        
        return papers
        
    except Exception as e:
        print(f"PubMed 검색 오류: {str(e)}")
        return [{"error": str(e)}]


@tool
def fetch_paper_details(pmid: str) -> Dict:
    """PMID로 논문의 상세 정보를 가져옵니다.
    
    Args:
        pmid: PubMed ID
        
    Returns:
        논문 상세 정보
    """
    try:
        handle = Entrez.efetch(
            db="pubmed",
            id=pmid,
            rettype="abstract",
            retmode="xml"
        )
        record = Entrez.read(handle)
        handle.close()
        
        paper = record['PubmedArticle'][0]
        article = paper['MedlineCitation']['Article']
        
        # 초록 추출
        abstract = ""
        if 'Abstract' in article:
            abstract_parts = article['Abstract'].get('AbstractText', [])
            if isinstance(abstract_parts, list):
                abstract = " ".join([str(part) for part in abstract_parts])
            else:
                abstract = str(abstract_parts)
        
        # 키워드 추출
        keywords = []
        if 'KeywordList' in article:
            keyword_list = article.get('KeywordList', [[]])[0]
            keywords = [str(kw) for kw in keyword_list]
        
        return {
            'title': article.get('ArticleTitle', ''),
            'abstract': abstract,
            'authors': [f"{author.get('LastName', '')} {author.get('ForeName', '')}" 
                       for author in article.get('AuthorList', [])],
            'keywords': keywords,
            'pmid': pmid
        }
    except Exception as e:
        print(f"논문 상세 정보 가져오기 오류: {str(e)}")
        return {"error": str(e)}
