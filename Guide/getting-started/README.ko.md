# SAP RAP Pattern Analyzer 시작하기

이 가이드는 SAP RAP Pattern Analyzer MCP 서버를 처음 사용하는 개발자를 위한 단계별 설치 및 실행 가이드입니다.

## 📋 목차

1. [사전 요구사항](#사전-요구사항)
2. [개발 환경 준비](#개발-환경-준비)
3. [프로젝트 설치](#프로젝트-설치)
4. [지식 베이스 구축](#지식-베이스-구축)
5. [서버 실행 및 테스트](#서버-실행-및-테스트)
6. [IDE 연동](#ide-연동)
7. [문제 해결](#문제-해결)

---

## 사전 요구사항

### 대상 사용자

이 가이드는 다음과 같은 경험이 있는 개발자를 대상으로 합니다:
- ✅ AI 에이전트 사용 경험 (ChatGPT, Claude 등)
- ✅ MCP(Model Context Protocol) 개념 이해
- ✅ RAG(Retrieval-Augmented Generation) 기본 개념 이해
- ✅ 기본적인 명령줄(CLI) 사용 능력

### 시스템 요구사항

| 항목 | 최소 사양 | 권장 사양 |
|------|----------|----------|
| OS | Windows 10+ | Windows 11 |
| RAM | 8GB | 16GB+ |
| 디스크 | 5GB 여유 공간 | 10GB+ SSD |
| CPU | 2코어 | 4코어+ |

---

## 개발 환경 준비

### 1단계: Python 설치

#### 1.1 Python 다운로드 및 설치

**Python 3.8 이상 필요 (권장: 3.11 또는 3.12)**

1. **Python 공식 사이트 접속**
   - https://www.python.org/downloads/

2. **Windows 설치 파일 다운로드**
   - "Download Python 3.12.x" 버튼 클릭

3. **설치 실행**
   ```
   ⚠️ 중요: "Add Python to PATH" 체크박스 반드시 선택!
   ```
   - `Install Now` 클릭
   - 설치 완료 대기 (~5분)

#### 1.2 설치 확인

PowerShell 또는 CMD를 열고:

```powershell
# Python 버전 확인
python --version
# 출력 예시: Python 3.12.1

# pip 버전 확인
pip --version
# 출력 예시: pip 23.3.1 from ...
```

**문제 해결**:
- "python을 찾을 수 없습니다" 오류 발생 시:
  1. 시스템 재시작
  2. 환경 변수 수동 추가: `시스템 속성 → 환경 변수 → Path` 편집

---

### 2단계: Git 설치

#### 2.1 Git 다운로드 및 설치

1. **Git 공식 사이트 접속**
   - https://git-scm.com/download/win

2. **64-bit Git for Windows Setup 다운로드**
   - 기본 설정으로 설치 (Next 연속 클릭)

#### 2.2 설치 확인

```powershell
git --version
# 출력 예시: git version 2.43.0.windows.1
```

---

### 3단계: Visual Studio Code 설치

#### 3.1 VS Code 다운로드 및 설치

1. **VS Code 공식 사이트**
   - https://code.visualstudio.com/

2. **User Installer 다운로드** (권장)
   - 설치 시 모든 체크박스 선택 권장

#### 3.2 필수 확장 설치

VS Code 실행 후:

1. **Python Extension**
   - 좌측 Extensions 아이콘 클릭 (Ctrl+Shift+X)
   - "Python" 검색 → Microsoft 제공 확장 설치

2. **MCP Extension (선택사항)**
   - "Model Context Protocol" 검색
   - 또는 Kiro/Continue 등 MCP 지원 확장 설치

---

## 프로젝트 설치

### 4단계: 프로젝트 Clone

#### 4.1 작업 디렉토리 생성

```powershell
# 원하는 위치로 이동 (예: C:\neo)
mkdir C:\neo
cd C:\neo
```

#### 4.2 Git Clone

```powershell
# 프로젝트 클론 (실제 저장소 URL로 변경 필요)
git clone https://github.com/your-username/sap_rap.git

# 프로젝트 디렉토리로 이동
cd sap_rap
```

**또는 기존 프로젝트 폴더가 있는 경우**:
```powershell
cd C:\neo\sap_rap
```

#### 4.3 프로젝트 구조 확인

```powershell
dir
```

다음 폴더들이 보여야 합니다:
```
📁 sap_rap/
├── 📁 src/                  # MCP 서버 소스
├── 📁 learning_resources/   # 공식 SAP 가이드
├── 📁 projects/             # 커스텀 프로젝트 예제
├── 📁 references/           # Cheat Sheet & 표준 문서
├── 📁 chroma_db/            # 벡터 DB (자동 생성됨)
├── 📁 scripts/              # 유틸리티 스크립트
├── 📄 requirements.txt      # Python 의존성
└── 📄 README.ko.md
```

---

### 5단계: 의존성 설치

#### 5.1 가상 환경 생성 (권장)

```powershell
# Python 가상 환경 생성
python -m venv venv

# 가상 환경 활성화
.\venv\Scripts\Activate.ps1

# PowerShell 실행 정책 오류 발생 시:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

가상 환경이 활성화되면 프롬프트 앞에 `(venv)`가 표시됩니다.

#### 5.2 의존성 설치

```powershell
# pip 업그레이드
python -m pip install --upgrade pip

# 프로젝트 의존성 설치
pip install -r requirements.txt
```

설치 시간: **5-10분** (네트워크 속도에 따라 다름)

주요 설치 패키지:
- `fastapi`, `uvicorn` - HTTP 서버
- `mcp` - MCP 프로토콜
- `chromadb` - 벡터 데이터베이스
- `sentence-transformers` - 임베딩 모델
- `pypdf` - PDF 처리

#### 5.3 설치 확인

```powershell
# 주요 패키지 확인
python -c "import fastapi, chromadb, sentence_transformers; print('✅ All packages installed')"
```

성공 시: `✅ All packages installed`

---

## 지식 베이스 구축

### 6단계: Learning Resources 준비

#### 6.1 공식 SAP 리소스 다운로드

프로젝트는 다음 공식 SAP 학습 자료를 사용합니다:

1. **abap-cheat-sheets**
   ```powershell
   cd learning_resources
   git clone https://github.com/SAP-samples/abap-cheat-sheets.git
   ```

2. **abap-platform-rap-workshops**
   ```powershell
   git clone https://github.com/SAP-samples/abap-platform-rap-workshops.git
   ```

3. **abap-platform-fiori-feature-showcase**
   ```powershell
   git clone https://github.com/SAP-samples/abap-platform-fiori-feature-showcase.git
   ```

4. **fiori-elements-opensap**
   ```powershell
   git clone https://github.com/SAP-samples/fiori-elements-opensap.git
   ```

5. **프로젝트 루트로 복귀**
   ```powershell
   cd ..
   ```

#### 6.2 리소스 확인

```powershell
dir learning_resources
```

최소한 다음 폴더들이 있어야 합니다:
- `abap-cheat-sheets/`
- `abap-platform-rap-workshops/`
- `abap-platform-fiori-feature-showcase/`
- `fiori-elements-opensap/`

---

### 7단계: RAG 지식 베이스 인덱싱

#### 7.1 첫 인덱싱 실행

```powershell
# 프로젝트 루트에서
python -m src.rag.ingest
```

**예상 소요 시간**: 10-30분 (문서 양에 따라)

**진행 상황 표시**:
```
Processing file 1/1234: learning_resources/abap-cheat-sheets/README.md
Processing file 2/1234: learning_resources/abap-platform-rap-workshops/...
...
✅ Indexed 1234 documents
✅ Knowledge base ready
```

#### 7.2 인덱싱 확인

```powershell
# ChromaDB 확인
python -c "import chromadb; client = chromadb.PersistentClient(path='chroma_db'); col = client.get_collection('sap_rap_knowledge'); print(f'✅ {col.count()} documents indexed')"
```

출력 예시: `✅ 1234 documents indexed`

#### 7.3 인덱싱 대상 파일 유형

다음 파일들이 자동으로 인덱싱됩니다:
- `.md` - Markdown 문서
- `.abap` - ABAP 소스 코드
- `.cds` - CDS View 정의
- `.txt` - 텍스트 파일
- `.pdf` - PDF 문서

---

## 서버 실행 및 테스트

### 8단계: stdio 모드 테스트 (MCP 프로토콜)

#### 8.1 서버 실행

```powershell
# stdio 모드 실행
python -m src
```

또는

```powershell
python -m src.server
```

**정상 실행 시 출력**:
```
{"event": "server_initializing", "log_level": "INFO", "timestamp": "2026-01-06T..."}
{"event": "tools_registered", "tool_count": 12, "timestamp": "2026-01-06T..."}
{"event": "server_ready", "transport": "stdio", "timestamp": "2026-01-06T..."}
```

**Ctrl+C로 종료**

---

### 9단계: HTTP 모드 테스트 (REST API)

#### 9.1 HTTP 서버 실행

**방법 1: 명령줄**
```powershell
python -m src --http
```

**방법 2: 배치 스크립트 (Windows)**
```powershell
.\scripts\start_http_server.bat
```

**방법 3: PowerShell 스크립트**
```powershell
.\scripts\start_http_server.ps1
```

**정상 실행 시 출력**:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

#### 9.2 헬스 체크

**새 PowerShell 창 열기** (서버 실행 상태 유지)

```powershell
# 헬스 체크
curl http://localhost:8000/health
```

**예상 응답**:
```json
{
  "status": "healthy",
  "service": "SAP RAP Pattern Analyzer API",
  "version": "1.0.0"
}
```

#### 9.3 API 문서 확인

브라우저에서 다음 주소 접속:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

**Swagger UI에서 확인할 수 있는 것**:
- 모든 API 엔드포인트 목록
- 요청/응답 스키마
- 직접 테스트 가능

#### 9.4 간단한 API 테스트

**지식 베이스 질의 테스트**:

```powershell
# JSON 파일 생성
@"
{
  "query_text": "RAP에서 validation 구현 방법",
  "n_results": 3
}
"@ | Out-File -Encoding utf8 query.json

# API 호출
curl -X POST http://localhost:8000/api/knowledge/query `
  -H "Content-Type: application/json" `
  -d "@query.json"
```

**예상 응답**:
```json
{
  "status": "success",
  "context": "--- Source: learning_resources/abap-cheat-sheets/... ---\nValidation implementation in RAP..."
}
```

---

## IDE 연동

### 10단계: VS Code MCP 연동

#### 10.1 설정 파일 생성

**VS Code MCP 설정** (예: Continue, Kiro 확장 사용 시)

1. **설정 파일 위치 확인**
   - Continue: `.continue/config.json`
   - Kiro: `.kiro/settings/mcp.json`

2. **설정 추가**

`.kiro/settings/mcp.json` 또는 `.continue/mcp.json`:

```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "D:/workspace/saprap/sap_rap_mcp",
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      },
      "autoApprove": [
        "ask_sap_rap_expert",
        "generate_table_design",
        "generate_cds_views",
        "generate_full_rap_program",
        "validate_generated_code"
      ]
    }
  }
}
```

**⚠️ 주의**: `cwd` 경로를 실제 프로젝트 경로로 변경하세요!

#### 10.2 연동 테스트

1. **VS Code 재시작**

2. **MCP 확장에서 서버 확인**
   - Continue/Kiro 설정에서 `sap-rap-analyzer` 서버 표시 확인

3. **도구 사용 테스트**
   ```
   @sap-rap-analyzer RAP에서 Early Numbering 구현 방법을 알려주세요
   ```

4. **코드 생성 테스트**
   ```
   @sap-rap-analyzer 고객 주문 관리 시스템을 위한 전체 RAP 프로그램을 생성해주세요
   ```

---

### 11단계: ADT 연동 (선택사항)

ADT(Eclipse)에서 HTTP 모드로 사용하는 방법은 다음 문서 참조:

📄 [ADT 연동 가이드](../adt-integration/README.ko.md)

**간단 요약**:
1. HTTP 서버 실행: `python -m src --http`
2. ADT External Tool 설정
3. Python 스크립트로 코드 생성

---

## 문제 해결

### 일반적인 문제

#### ❌ "python을 찾을 수 없습니다"

**원인**: Python이 PATH에 없음

**해결**:
```powershell
# Python 경로 찾기
where python

# 없다면 Python 재설치 (Add to PATH 체크)
```

---

#### ❌ "No module named 'fastapi'"

**원인**: 의존성 미설치 또는 가상 환경 미활성화

**해결**:
```powershell
# 가상 환경 활성화 확인 (프롬프트에 (venv) 표시)
.\venv\Scripts\Activate.ps1

# 의존성 재설치
pip install -r requirements.txt
```

---

#### ❌ "chromadb collection not found"

**원인**: 지식 베이스 미인덱싱

**해결**:
```powershell
# 인덱싱 실행
python -m src.rag.ingest

# ChromaDB 디렉토리 확인
dir chroma_db
```

---

#### ❌ "Port 8000 is already in use"

**원인**: 포트 충돌

**해결**:
```powershell
# 다른 포트 사용
python -m src --http --port 8080

# 또는 기존 프로세스 종료
netstat -ano | findstr :8000
taskkill /F /PID <PID>
```

---

#### ❌ "Connection refused" (HTTP 모드)

**원인**: 서버가 실행 중이 아님

**해결**:
```powershell
# 서버 실행 확인
curl http://localhost:8000/health

# 서버 실행
python -m src --http
```

---

#### ❌ 한글 깨짐

**원인**: 인코딩 문제

**해결**:
```powershell
# PowerShell 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$PSDefaultParameterValues['*:Encoding'] = 'utf8'
```

---

#### ❌ 느린 인덱싱 속도

**원인**: 대량의 문서 처리

**해결**:
- 인내심을 가지고 대기 (첫 실행은 20-30분 소요 가능)
- 불필요한 learning_resources 제거
- SSD 사용 권장

---

### 로그 확인

#### stdio 모드 로그
```powershell
python -m src 2> server_log.txt
```

#### HTTP 모드 로그
로그는 자동으로 stderr에 출력됩니다.

---

## 다음 단계

### 학습 리소스

1. **프로젝트 문서**
   - [메인 README](../../README.ko.md)
   - [RAG 시스템 가이드](../rag/README.ko.md)
   - [ADT 연동 가이드](../adt-integration/README.ko.md)

2. **SAP RAP 학습**
   - [RAP100 Workshop](../../learning_resources/abap-platform-rap100/)
   - [RAP110 Workshop](../../learning_resources/abap-platform-rap110/)
   - [ABAP Cheat Sheets](../../learning_resources/abap-cheat-sheets/)

3. **실습 예제**
   - [프로젝트 예제](../../projects/)
   - [코드 생성 예제](../../examples/)

---

## 빠른 참조

### 자주 사용하는 명령어

```powershell
# 가상 환경 활성화
.\venv\Scripts\Activate.ps1

# stdio 모드 실행
python -m src

# HTTP 모드 실행
python -m src --http

# 지식 베이스 재인덱싱
python -m src.rag.ingest

# 헬스 체크
curl http://localhost:8000/health

# API 문서
start http://localhost:8000/docs
```

---

### 주요 API 엔드포인트

| 엔드포인트 | 설명 |
|----------|------|
| `GET /health` | 서버 상태 확인 |
| `GET /docs` | Swagger UI |
| `POST /api/knowledge/query` | RAG 질의 |
| `POST /api/generate/full-program` | 전체 프로그램 생성 |
| `POST /api/generate/table` | 테이블 생성 |
| `POST /api/generate/cds` | CDS View 생성 |
| `POST /api/generate/behavior-definition` | Behavior 정의 생성 |
| `POST /api/validate/code` | 코드 검증 |

---

## 도움말

### 커뮤니티

- **이슈 리포트**: GitHub Issues
- **기능 요청**: GitHub Discussions
- **질문**: Stack Overflow (태그: sap-rap)

### 추가 지원

프로젝트 문서를 먼저 확인하세요:
- 📖 [메인 README](../../README.ko.md)
- 🔧 [개발 가이드](../development/README.ko.md)
- 🎯 [ADT 연동](../adt-integration/README.ko.md)

---

**🎉 축하합니다! 설치가 완료되었습니다.**

이제 SAP RAP Pattern Analyzer를 사용하여 고품질 RAP 코드를 생성할 준비가 되었습니다!
