# SAP RAP 패턴 분석기 & RAG 지식 저장소

이 프로젝트는 SAP RAP(RESTful ABAP Programming) 패턴을 분석하고, 개발 표준을 관리하며, 로컬 지식 저장소를 바탕으로 지능형 어시스턴트 기능을 제공하는 MCP(Model Context Protocol) 서버 및 RAG(Retrieval-Augmented Generation) 시스템입니다.

## 🚀 주요 기능

- **하이브리드 서버 아키텍처**: stdio(MCP 프로토콜) 및 HTTP(REST API) 방식 동시 지원
  - **stdio 모드**: VS Code, Kiro 등 MCP 지원 IDE와 직접 통합 (낮은 지연시간)
  - **HTTP 모드**: ADT(Eclipse), Postman, curl 등 외부 도구에서 REST API로 접근
- **MCP 서버**: 공식 SAP RAP 가이드, 커스텀 프로젝트, Fiori UI 패턴 분석 도구 제공.
- **RAG 시스템**: SAP 문서, Cheat Sheet, 프로젝트별 지식을 포함하는 로컬 벡터 데이터베이스(ChromaDB)를 통해 정확도 높은 AI 답변 제공.
- **프로젝트 인덱싱**: ABAP 소스, CDS View, Markdown 문서 자동 크롤링 및 인덱싱.
- **개발 표준화**: 추출된 패턴을 기반으로 종합적인 개발 표준 가이드 생성.

## 📁 디렉토리 구조

효율적인 리소스 관리와 분석을 위해 다음과 같이 정리되어 있습니다:

- **`learning_resources/`**: 공식 SAP 샘플 및 가이드 (예: RAP100, RAP110, Fiori Elements).
- **`projects/`**: 커스텀 개발 프로젝트 폴더 (예: GS RAP, web_kiro, ZEACCOUNTING, zsport).
- **`references/`**: 내부 표준 문서, Cheat Sheet 및 각종 참조 자료.
- **`src/`**: MCP 서버 및 RAG 시스템 소스 코드.
  - `src/rag/`: RAG 시스템의 데이터 인제스션(Ingestion) 및 검색 로직.
  - `src/server.py`: MCP 프로토콜 서버 (stdio 방식).
  - `src/http_server.py`: REST API 서버 (HTTP 방식).
  - `src/__main__.py`: 통합 진입점 (모드 선택).

## 🛠️ 설치 및 설정

1. **리포지토리 클론**
2. **의존성 설치**:
   ```bash
   pip install -r requirements.txt
   ```
3. **환경 변수 설정**:
   ```bash
   cp .env.example .env
   # .env 파일을 열어 필요한 설정을 입력하세요.
   ```

## 🧠 RAG (Retrieval-Augmented Generation)

RAG 시스템은 **ChromaDB**를 벡터 저장소로, **Sentence-Transformers**(`all-MiniLM-L6-v2`)를 임베딩 모델로 사용합니다.

### 지식 저장소 업데이트
주의! 재인덱싱하면 기존 파일을들을 모두 다시 등록합니다. 폴더 및 파일들을 인덱싱된 했다면 삭제하고 추가된것만 수행합니다.

지정된 디렉토리의 파일을 인덱싱하려면 다음 명령을 실행하세요:
```bash
python -c "import sys; sys.path.append('D:/workspace/saprap/sap_rap_mcp/src'); from rag import ingest; ingest.main()"
```
추가 적으로, 다음과 같이 실행할 수도 있습니다:
```bash
python -m src.rag.ingest
```
이 스크립트는 `src/rag/ingest.py`에 정의된 경로에서 `.md`, `.abap`, `.cds`, `.txt`, `.pdf` 파일을 찾아 처리합니다.

## 🤖 서버 사용법

이 프로젝트는 **하이브리드 아키텍처**를 지원하여 두 가지 모드로 실행할 수 있습니다:

### 1️⃣ stdio 모드 (MCP 프로토콜) - IDE 통합용

**사용 시나리오**: VS Code, Kiro 등 MCP 지원 IDE와 직접 통합

**특징**:
- ✅ 낮은 지연시간 (~1-5ms)
- ✅ 최소 오버헤드
- ✅ 로컬 프로세스 간 통신
- ❌ 외부 접속 불가

**실행 방법**:
```bash
# 기본 실행
python -m src
python -m src.server

# 테스트
python test_server.py
```

**IDE 연동 설정** (예: Kiro/VS Code):
```json
{
  "mcpServers": {
    "gsrmcp": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp",
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      },
      "autoApprove": [
        "analyze_official_guide",
        "analyze_custom_project",
        "analyze_fiori_patterns",
        "generate_standards_guide"
      ]
    }
  }
}
```

### 2️⃣ HTTP 모드 (REST API) - ADT/외부 도구용

**사용 시나리오**: ADT(Eclipse), Postman, curl, 외부 애플리케이션

**특징**:
- ✅ 외부 접속 가능
- ✅ 표준 HTTP 프로토콜
- ✅ Swagger UI 제공 (`/docs`)
- ✅ 다중 클라이언트 지원
- ⚠️ 약간의 HTTP 오버헤드 (~20-50ms, 전체의 <5%)

**실행 방법**:
```bash
# 기본 실행 (포트 8000)
python -m src --http
python -m src.http_server

# 커스텀 포트
python -m src --http --port 8080

# 개발 모드 (자동 리로드)
python -m src --http --reload

# 특정 호스트 바인딩
python -m src --http --host 127.0.0.1 --port 8000
```

**API 문서 확인**:
서버 실행 후 브라우저에서 접속:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

**사용 예시** (curl):
```bash
# 헬스 체크
curl http://localhost:8000/health

# 전체 RAP 프로그램 생성
curl -X POST http://localhost:8000/api/generate/full-program \
  -H "Content-Type: application/json" \
  -d '{
    "requirements": "고객 주문 관리 시스템",
    "naming_prefix": "Z_",
    "scenario": "managed"
  }'

# 지식 베이스 질의
curl -X POST http://localhost:8000/api/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "How to implement side effects in RAP?",
    "n_results": 5
  }'
```

### 🔄 동시 실행 (선택사항)

두 모드를 동시에 실행할 수도 있습니다:
```bash
# 터미널 1: stdio 모드
python -m src

# 터미널 2: HTTP 모드
python -m src --http
```

### 로컬 실행 테스트

구성이 올바른지 테스트하려면:
```bash
python test_server.py
```

## 🧰 제공 도구 목록

### 패턴 분석 도구
- `analyze_official_guide`: 공식 SAP 가이드에서 패턴 추출.
- `analyze_custom_project`: 커스텀 프로젝트와 공식 표준 비교.
- `analyze_fiori_patterns`: UI 애노테이션 패턴 추출.
- `generate_standards_guide`: 통합된 표준 리포트 생성.

### 코드 생성 도구
- `generate_table_design`: 테이블 DDL 생성
- `generate_cds_views`: Interface/Consumption View 생성
- `generate_behavior_definition`: Behavior Definition 생성
- `generate_behavior_implementation`: Behavior Implementation 생성
- `generate_service_definition`: Service Definition 생성
- `generate_service_binding`: Service Binding 생성
- `generate_full_rap_program`: 전체 RAP 프로그램 생성 (통합)

### 검증 및 지식 도구
- `validate_generated_code`: 생성된 코드 검증 및 품질 점수 제공
- `ask_sap_rap_expert`: RAG 기반 SAP RAP 질의응답

**HTTP 모드**: 모든 도구가 REST API 엔드포인트로 제공됩니다.
- 엔드포인트 목록: `http://localhost:8000/docs` 참조

## 🧪 개발 및 테스트

- **테스트 실행**: `pytest`
- **코드 품질 관리**: `black src/`, `ruff check src/`

## 📄 라이선스
MIT
