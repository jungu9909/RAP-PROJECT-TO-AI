# SAP RAP 패턴 분석기 & RAG - 빠른 시작 가이드

이 가이드는 SAP RAP 패턴 분석기 MCP 서버와 RAG(검색 증강 생성) 지식 저장소를 설정하고 사용하는 방법을 설명합니다.

## 📋 사전 준비물

- **Python 3.10 이상**
- **pip** 패키지 관리자
- **Git**
- **GitHub 토큰** (리포지토리 분석을 위해 권장)

## ⚙️ 설치 및 설정

1. **클론 및 의존성 설치**:
   ```bash
   git clone <repository-url>
   cd sap-rap-pattern-analyzer
   pip install -r requirements.txt
   ```

2. **환경 설정**:
   ```bash
   cp .env.example .env
   # .env 파일을 열어 GITHUB_TOKEN 및 주요 설정을 입력하세요.
   ```

3. **설정 검증**:
   ```bash
   python test_server.py
   ```

## 🧠 지식 저장소 관리 (RAG)

이 시스템은 로컬 문서와 코드를 학습하여 AI가 정확한 답변을 제공할 수 있도록 로컬 벡터 데이터베이스를 포함하고 있습니다.

### 📁 디렉토리 구조
최적의 결과를 위해 리소스를 다음 폴더에 정리하세요:
- **`learning_resources/`**: 공식 SAP 샘플(RAP100, RAP110 등)을 여기에 저장합니다.
- **`projects/`**: 현재 개발 중인 커스텀 RAP 프로젝트를 여기에 위치시킵니다.
- **`references/`**: 표준 문서, 치트 시트, 내부 지침 등을 보관합니다.

### 🔄 인덱스 업데이트
폴더 내의 파일이 추가되거나 변경된 경우, AI의 지식을 업데이트하기 위해 아래 명령어를 실행하세요:
```bash
python -m src.rag.ingest
```

## 🤖 MCP 서버 사용법

### 서버 실행
stdio 방식으로 서버를 시작합니다:
```bash
python -m src.server
```

### IDE (Kiro) 연동
`mcp.json` 설정에 아래 내용을 추가하여 연동하세요:
```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp",
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      }
    }
  }
}
```

## 🛠️ 주요 도구

- **`analyze_official_guide`**: SAP 베스트 프랙티스에서 패턴을 학습합니다.
- **`analyze_custom_project`**: 사용자의 프로젝트가 표준 패턴을 따르는지 스캔합니다.
- **`generate_standards_guide`**: 통합된 개발 표준 문서를 생성합니다.

## 🚀 다음 단계

1. **`learning_resources/` 채우기**: 공식 SAP 리포지토리를 이 폴더로 클론하세요.
2. **`projects/` 정리**: 활발히 개발 중인 RAP 프로젝트를 이 폴더로 이동하거나 연결하세요.
3. **인제스션 실행**: `python -m src.rag.ingest`를 실행하여 로컬 지식 저장소를 구축하세요.
4. **AI 활용**: 특정 RAP 구현 방법이나 베스트 프랙티스에 대해 AI에게 질문해 보세요!

---
**도움이 필요하신가요?** `docs/` 폴더를 확인하거나 `python test_server.py`를 실행하세요.
