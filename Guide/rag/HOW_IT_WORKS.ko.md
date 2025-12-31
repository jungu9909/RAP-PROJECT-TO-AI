# SAP RAP AI RAG 작동 원리 (How It Works)

이 문서는 SAP RAP 프로젝트를 위해 구축된 RAG(Retrieval-Augmented Generation) 시스템의 아키텍처와 작동 방식을 기술적으로 설명합니다.

## 시스템 아키텍처

RAG 시스템은 크게 **데이터 수집(Ingestion)**과 **검색 및 답변(Retrieval & Answering)** 두 단계로 구성됩니다.

```mermaid
graph LR
    Documents[문서/코드] --> |Chunking| Chunks[데이터 조각]
    Chunks --> |Embedding| Vectors[벡터 데이터]
    Vectors --> ChromaDB[(Vector DB)]
    
    UserQuery[사용자 질문] --> |Embedding| QueryVector[질문 벡터]
    QueryVector --> |Similarity Search| ChromaDB
    ChromaDB --> |Top-N results| Context[검색된 문맥]
    Context --> |Input| LLM[AI 모델]
    LLM --> Answer[최종 답변]
```

## 주요 컴포넌트

### 1. 벡터 데이터베이스 (Vector Database)
- **기술**: [ChromaDB](https://www.trychroma.com/)
- **역할**: 텍스트 데이터의 임베딩(숫자 벡터)을 저장하고, 유사도 검색을 수행합니다.
- **위치**: 프로젝트 루트의 `chroma_db` 폴더에 로컬 파일 형태로 저장됩니다.

### 2. 임베딩 모델 (Embedding Model)
- **모델**: `sentence-transformers/all-MiniLM-L6-v2`
- **특징**: 빠르고 가벼우며 코딩 및 기술 문서 검색에 준수한 성능을 보입니다. 로컬 CPU에서도 원활하게 작동합니다.
- **역할**: 텍스트(문서, 코드, 질문)를 384차원의 벡터로 변환합니다.

### 3. 데이터 처리 (Ingestion Strategy)
- **파일 소스**:
  - `SAP_RAP_SKILLS.markdown`: 마크다운 헤더(`#`)를 기준으로 의미 단위로 분할합니다.
  - 소스 코드 (`.abap`, `.cds`): 고정 크기(예: 1000자)로 분할하되, 문맥 유지를 위해 200자의 중복(Overlap)을 둡니다.
- **메타데이터**: 각 청크에는 파일 경로, 원본 파일명, 헤더 정보 등이 함께 저장되어 출처를 추적할 수 있습니다.

### 4. 검색 로직 (Query Logic)
1. 사용자의 자연어 질문을 입력받습니다.
2. 질문을 임베딩 모델을 통해 벡터로 변환합니다.
3. ChromaDB에서 질문 벡터와 코사인 유사도가 가장 높은 상위 5개(`n_results=5`)의 청크를 검색합니다.
4. 검색된 청크들을 포맷팅하여 AI에게 문맥(Context)으로 제공합니다.

## 파일 구조

- `src/rag/ingest.py`: 데이터 수집 및 DB 저장 스크립트
- `src/rag/query.py`: 검색 로직 구현체
- `src/rag/__init__.py`: 모듈 초기화
- `Guide/rag/`: 본 가이드 문서가 위치한 폴더
