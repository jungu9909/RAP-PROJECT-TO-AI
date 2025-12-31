# SAP RAP AI RAG 사용자 가이드

이 문서는 SAP RAP AI RAG(Retrieval-Augmented Generation) 시스템을 설정하고 사용하는 방법을 설명합니다.

## 0. 시스템 요구사항 (System Requirements)

이 프로젝트를 실행하기 위해서는 다음 도구들이 사전에 설치되어 있어야 합니다.

### Python 설치
- **버전**: Python 3.10 이상 권장
- **다운로드**: [Python 공식 홈페이지](https://www.python.org/downloads/)
- **설치 시 주의사항**: 설치 화면에서 **"Add Python to PATH"** 옵션을 반드시 체크해주세요.

### Node.js & NPM 설치 (선택 사항)
- **용도**: 일부 유틸리티나 프론트엔드 관련 도구 사용 시 필요할 수 있습니다.
- **버전**: Node.js LTS (Long Term Support) 버전 권장
- **다운로드**: [Node.js 공식 홈페이지](https://nodejs.org/)

### 설치 확인
터미널(PowerShell 또는 CMD)에서 다음 명령어로 설치 여부를 확인할 수 있습니다.

```bash
python --version
node --version
npm --version
```

## 1. 설치 및 초기 설정 (Installation & Setup)

Git 저장소에서 소스를 받은 후, 다음 단계를 따라 환경을 셋팅해주세요.

### 1-1. 저장소 클론 및 가상환경 설정

먼저 프로젝트를 로컬로 가져오고 Python 가상환경을 생성합니다.

```bash
# 저장소 클론 (예시 URL)
git clone <repository-url>
cd sap_rap_mcp

# 가상환경 생성 (Windows)
python -m venv .venv

# 가상환경 활성화 (Windows)
.venv\Scripts\activate
# (참고: VS Code나 Cursor를 사용 중이라면 자동으로 감지하여 활성화를 제안할 수 있습니다)
```

### 1-2. (선택사항) RAG 관련 파일만 받기 (Sparse Checkout)

저장소의 크기가 크고 RAG와 무관한 프로젝트(ZEACCOUNTING 등)를 받고 싶지 않다면, **Sparse Checkout** 기능을 사용하여 필요한 폴더만 내려받을 수 있습니다.

```bash
# 1. 체크아웃 없이 메타데이터만 클론
git clone --no-checkout <repository-url>
cd sap_rap_mcp

# 2. Sparse Checkout 활성화
git sparse-checkout init --cone

# 3. RAG 관련 필수 폴더 및 파일 지정
git sparse-checkout set src Guide/rag abap-cheat-sheets abap-platform-fiori-feature-showcase abap-platform-rap-workshops abap-platform-rap100 abap-platform-rap110 SAP_RAP_SKILLS.markdown requirements.txt pyproject.toml

# 4. 파일 내려받기
git checkout main
```

### 1-3. 패키지 설치

가상환경이 활성화된 상태에서 의존성 라이브러리를 설치합니다.

```bash
pip install -r requirements.txt
```

*참고: RAG 관련 라이브러리(`chromadb`, `sentence-transformers`)가 requirements.txt에 포함되어 있으므로 위 명령어로 한 번에 설치됩니다.*

## 2. 지식 베이스 구축 (Data Ingestion)

RAG 시스템이 답변을 제공하기 위해서는 먼저 데이터를 수집하고 벡터 데이터베이스에 저장해야 합니다.

다음 명령어를 실행하여 데이터 수집 스크립트를 실행하세요:

```bash
python src/rag/ingest.py
```

이 스크립트는 다음 소스들을 검사하여 인덱싱합니다:
- `SAP_RAP_SKILLS.markdown` (핵심 기술 문서)
- 공식 SAP 샘플 코드 폴더들 (`abap-cheat-sheets`, `rap-workshops` 등)

**주의**: 새로운 문서나 코드가 추가되었다면 이 스크립트를 다시 실행하여 DB를 업데이트해야 합니다.

## 3. 사용 방법 (Usage)

### MCP 서버를 통한 사용

MCP 서버를 실행하면 AI 에이전트(Claude 등)가 자동으로 `ask_sap_rap_expert` 도구를 사용하여 RAG에 접근할 수 있습니다.

1. MCP 서버 실행:
   ```bash
   python src/server.py
   ```

2. AI 에이전트에게 질문:
   - "SAP RAP에서 Validation을 구현하는 방법을 알려줘."
   - "Unmanaged BO의 구현 예시를 보여줘."

### 수동 테스트

터미널에서 직접 검색 성능을 테스트하고 싶다면 제공된 테스트 스크립트를 사용할 수 있습니다:

```bash
python tests/test_rag_manual.py
```

## 4. 문제 해결 (Troubleshooting)

- **검색 결과가 없음**: `ingest.py`를 실행했는지 확인하세요. `chroma_db` 폴더가 생성되어 있어야 합니다.
- **Import Error**: 가상 환경(`source .venv/bin/activate` 또는 `source .venv/Scripts/activate`)이 활성화되어 있는지 확인하세요.
