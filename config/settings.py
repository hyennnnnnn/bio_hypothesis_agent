"""
프로젝트 설정 관리
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 프로젝트 루트 디렉토리
PROJECT_ROOT = Path(__file__).parent.parent

# .env 파일 로드
load_dotenv(PROJECT_ROOT / ".env")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
ENTREZ_EMAIL = os.getenv("ENTREZ_EMAIL", "user@example.com")
ENTREZ_API_KEY = os.getenv("ENTREZ_API_KEY")

# LangSmith 설정
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true")
LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "bio-hypothesis-generator")

# 데이터 디렉토리
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DB_DIR = DATA_DIR / "chroma_db"

# 모델 설정
DEFAULT_MODEL = "gpt-4o"
DEFAULT_TEMPERATURE = 0.7

# PubMed 설정
PUBMED_MAX_RESULTS = 10
PUBMED_RATE_LIMIT_DELAY = 0.4  # 초

# RAG 설정
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
SIMILARITY_TOP_K = 5

# 디렉토리 생성
DATA_DIR.mkdir(exist_ok=True)
CHROMA_DB_DIR.mkdir(exist_ok=True)
