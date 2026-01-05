# SAP RAP 패턴 분석기 & RAG 지식 저장소

이 프로젝트는 SAP RAP(RESTful ABAP Programming) 패턴을 분석하고, 개발 표준을 관리하며, 로컬 지식 저장소를 바탕으로 지능형 어시스턴트 기능을 제공하는 MCP(Model Context Protocol) 서버 및 RAG(Retrieval-Augmented Generation) 시스템입니다.

## 🚀 주요 기능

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
  - `src/server.py`: MCP 서버 구현체.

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
python -c "import sys; sys.path.append('c:/neo/sap_rap/src'); from rag import ingest; ingest.main()"
```
추가 적으로, 다음과 같이 실행할 수도 있습니다:
```bash
python -m src.rag.ingest
```
이 스크립트는 `src/rag/ingest.py`에 정의된 경로에서 `.md`, `.abap`, `.cds`, `.txt`, `.pdf` 파일을 찾아 처리합니다.

## 🤖 MCP 서버 사용법

### 로컬 실행
구성이 올바른지 테스트하려면:
```bash
python test_server.py
```

stdio 전송 방식으로 서버를 시작하려면:
```bash
python -m src.server
```

### Kiro/IDE 연동
MCP 설정(예: `.kiro/settings/mcp.json`)에 아래 내용을 추가하세요:
```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "C:/neo/sap_rap",
      "env": {
        "PYTHONPATH": "C:/neo/sap_rap"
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

## 🧰 MCP 도구 목록

- `analyze_official_guide`: 공식 SAP 가이드에서 패턴 추출.
- `analyze_custom_project`: 커스텀 프로젝트와 공식 표준 비교.
- `analyze_fiori_patterns`: UI 애노테이션 패턴 추출.
- `generate_standards_guide`: 통합된 표준 리포트 생성.

## 🧪 개발 및 테스트

- **테스트 실행**: `pytest`
- **코드 품질 관리**: `black src/`, `ruff check src/`

## 📄 라이선스
MIT
