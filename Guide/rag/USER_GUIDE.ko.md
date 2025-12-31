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
   python -m src.server
   ```

2. AI 에이전트에게 질문:
   - "SAP RAP에서 Validation을 구현하는 방법을 알려줘."
   - "Unmanaged BO의 구현 예시를 보여줘."


### 수동 테스트

터미널에서 직접 검색 성능을 테스트하고 싶다면 제공된 테스트 스크립트를 사용할 수 있습니다:

```bash
python tests/test_rag_manual.py
```

## 4. 다양한 AI 에이전트 설정 가이드 (Agent Configuration)

새로운 에이전트나 IDE(Cursor, Windsurf 등)를 도입할 때 RAG를 원활하게 사용하기 위한 체크리스트입니다.

### 4-1. 규칙 기반 에이전트 (Cursor, Windsurf)
이들은 프로젝트 루트의 설정 파일을 통해 RAG의 존재를 인식합니다.
- **확인 사항**: 프로젝트 루트에 `.cursorrules` 또는 `.windsurfrules` 파일이 있는지 확인하세요.
- **설정 내용**: 해당 파일 내에 **"AI/RAG 활용 가이드"** 섹션이 포함되어 있어야 합니다. 이 섹션은 에이전트에게 `ask_sap_rap_expert` 도구의 사용 시점과 방법을 알려줍니다.

### 4-2. MCP 지원 에이전트 (Claude Desktop, Kiro, Antigravity)
이들은 MCP(Model Context Protocol)를 통해 서버와 통신합니다.
- **확인 사항**: MCP 서버가 실행 중이어야 합니다 (`python -m src.server`).
- **연동**: 에이전트 설정에서 이 프로젝트의 MCP 서버를 등록했는지 확인하세요. 연결되면 `ask_sap_rap_expert` 도구가 자동으로 목록에 나타납니다.

### 4-3. 기타 에이전트 (Copilot, Gemini, Codex 등)
MCP나 전용 룰 파일을 지원하지 않는 일반적인 LLM을 사용할 때는 명시적인 지시가 필요합니다.
- **프롬프트 전략**: 질문 서두에 *"이 문제는 SAP RAP 표준/샘플 지식이 필요해. RAG 검색 결과나 공식 가이드를 참고해서 답변해줘"* 라고 명시하세요.
- **수동 컨텍스트 제공**: 필요시 `tests/test_rag_manual.py`를 실행하여 나온 검색 결과를 복사해서 프롬프트에 제공할 수도 있습니다.

## 5. 문제 해결 (Troubleshooting)

- **검색 결과가 없음**: `ingest.py`를 실행했는지 확인하세요. `chroma_db` 폴더가 생성되어 있어야 합니다.
- **Import Error**: 가상 환경(`source .venv/bin/activate` 또는 `source .venv/Scripts/activate`)이 활성화되어 있는지 확인하세요.
