# ADT (ABAP Development Tools) 연동 가이드

이 가이드는 SAP RAP Pattern Analyzer를 ADT(Eclipse 기반 ABAP Development Tools)에서 사용하는 방법을 설명합니다.

## 📋 목차

1. [개요](#개요)
2. [HTTP 서버 설정](#http-서버-설정)
3. [GitHub Copilot Chat 연동](#github-copilot-chat-연동)
4. [ADT에서 External Tool 설정](#adt에서-external-tool-설정)
5. [Python 스크립트 연동](#python-스크립트-연동)
6. [Postman 활용](#postman-활용)
7. [사용 예시](#사용-예시)
8. [문제 해결](#문제-해결)

---

## 개요

ADT는 MCP(Model Context Protocol)을 직접 지원하지 않기 때문에, **HTTP REST API 모드**를 사용하여 통합합니다.

### 아키텍처

```
┌─────────────────┐
│   ADT/Eclipse   │
│                 │
│  - External Tool│
│  - REST Client  │
│  - Python Script│
└────────┬────────┘
         │ HTTP
         │
    ┌────▼─────────────┐
    │  HTTP Server     │
    │  (port 8000)     │
    │                  │
    │  FastAPI/uvicorn │
    └────┬─────────────┘
         │
    ┌────▼─────────────┐
    │  Core Logic      │
    │  - Code Gen      │
    │  - RAG System    │
    │  - Analyzers     │
    └──────────────────┘
```

---

## HTTP 서버 설정

### 1. 서버 실행

```bash
# 기본 실행 (localhost:8000)
python -m src --http

# 커스텀 포트
python -m src --http --port 8080

# 외부 접속 허용
python -m src --http --host 0.0.0.0 --port 8000
```


### 2. 서버 확인

브라우저에서 접속:
- 헬스 체크: http://localhost:8000/health
- API 문서: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 3. 백그라운드 실행 (Windows)

**배치 스크립트 생성** (`start_http_server.bat`):
```batch
@echo off
cd /d C:\neo\sap_rap
start /B python -m src --http
echo HTTP Server started on port 8000
echo Press any key to stop...
pause
taskkill /F /IM python.exe
```

**PowerShell 스크립트** (`start_http_server.ps1`):
```powershell
$scriptPath = "C:\neo\sap_rap"
Set-Location $scriptPath
Start-Process python -ArgumentList "-m", "src", "--http" -NoNewWindow
Write-Host "HTTP Server started on port 8000"
Write-Host "Check: http://localhost:8000/health"
```

---

## GitHub Copilot Chat 연동

ADT에서 GitHub Copilot Chat을 사용 중이라면, MCP 서버를 직접 등록하거나 HTTP API를 통해 활용할 수 있습니다.

### 전제 조건

- ✅ ADT에 GitHub Copilot 확장 설치됨
- ✅ Copilot Chat 사용 가능
- ✅ 다음 중 하나:
  - **stdio 방식**: MCP 서버 직접 등록 (HTTP 서버 불필요)
  - **HTTP 방식**: HTTP 서버 실행 중 (`python -m src --http`)

### 방법 0: MCP 서버 직접 등록 (GitHub Copilot)

GitHub Copilot이 MCP 프로토콜을 지원하는 경우, 서버를 직접 등록하여 사용할 수 있습니다.

#### 0.1 stdio 방식 (로컬 MCP 서버) - 권장 ⭐

> **중요**: 이 방식은 **HTTP 서버 실행이 불필요**합니다.

**설정 위치**: GitHub Copilot 확장 설정 또는 `.copilot/mcp-servers.json`

```json
{
  "servers": {
    "sap-rap-analyzer": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "src.server"],
      "env": {
        "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
      }
    }
  }
}
```

**특징**:
- ✅ **HTTP 서버 실행 불필요** - 리소스 절약
- ✅ 가장 빠른 응답 속도 (직접 프로세스 통신)
- ✅ MCP 프로토콜 네이티브 지원
- ✅ RAG 지식베이스 직접 접근
- ⚠️ 로컬 환경만 가능

**사용 방법**:
```
@sap-rap-analyzer 고객 주문 관리 시스템을 위한 RAP 프로그램을 생성해주세요.
```

#### 0.2 HTTP 방식 (원격 API) - 대안

> **주의**: 이 방식은 **HTTP 서버 실행이 필수**입니다. `python -m src --http` 실행

HTTP 서버를 원격 서버처럼 등록:

```json
{
  "servers": {
    "sap-rap-api": {
      "type": "remote",
      "url": "http://localhost:8000",
      "requestInit": {
        "headers": {
          "Content-Type": "application/json"
        }
      }
    }
  }
}
```

**특징**:
- ✅ 원격 서버 지원 가능
- ✅ 외부 접속 가능
- ⚠️ MCP 프로토콜이 아닌 REST API
- ⚠️ GitHub Copilot이 HTTP 방식을 지원하는지 확인 필요

**제한사항**:
- GitHub Copilot의 MCP 구현에 따라 HTTP 방식이 지원되지 않을 수 있음
- 이 경우 방법 1-4 활용 권장

#### 0.3 설정 파일 위치

**VS Code에서 사용하는 경우**:
- **Continue 확장**: `.continue/config.json`
  ```json
  {
    "mcpServers": {
      "sap-rap-analyzer": {
        "command": "python",
        "args": ["-m", "src.server"],
        "cwd": "D:/workspace/saprap/sap_rap_mcp"
      }
    }
  }
  ```

- **Kiro 확장**: `.kiro/settings/mcp.json`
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

- **GitHub Copilot (실험적)**: `.copilot/mcp-servers.json` 또는 확장 설정
  ```json
  {
    "servers": {
      "sap-rap-analyzer": {
        "type": "stdio",
        "command": "python",
        "args": ["-m", "src.server"],
        "env": {
          "PYTHONPATH": "D:/workspace/saprap/sap_rap_mcp"
        }
      }
    }
  }
  ```

**Eclipse/ADT에서 사용하는 경우**:
- Eclipse는 MCP 프로토콜을 네이티브로 지원하지 않음
- 대신 방법 1-4 (HTTP API 활용) 사용 권장

#### 0.4 MCP 서버 등록 확인

**VS Code/Continue/Kiro**:
1. 확장 설정에서 MCP 서버 목록 확인
2. `sap-rap-analyzer` 서버가 활성화되었는지 확인
3. Chat에서 `@sap-rap-analyzer` 입력 시 자동완성 확인

**테스트 쿼리**:
```
@sap-rap-analyzer RAP에서 Early Numbering 구현 방법을 알려주세요.
```

응답이 RAG 지식베이스에서 검색된 내용이면 성공!

### 🚀 빠른 시작

#### **Step 1**: 서버 실행 (필수 여부 선택에 따라)

**stdio 방식으로 등록한 경우** (MCP 프로토콜):
```powershell
# IDE가 자동으로 프로세스 시작 - 수동 실행 불필요 ✅
```

**HTTP 방식으로 등록한 경우** (REST API):
```powershell
cd C:\neo\sap_rap
python -m src --http  # 필수 - 반드시 실행해야 함
```

#### **Step 2**: MCP 서버 등록

- IDE의 MCP 설정에 위의 JSON 추가
- IDE/확장 재시작

#### **Step 3**: 테스트

**stdio 방식**:
```
@sap-rap-analyzer RAP에서 Side Effects 구현 방법을 알려주세요.
```

**HTTP 방식 (Copilot Chat)**:
```
HTTP API로 SAP RAP 코드를 생성해줘.

curl -X POST http://localhost:8000/api/generate/full-program \
  -H "Content-Type: application/json" \
  -d '{"requirements":"고객 관리 시스템","naming_prefix":"Z_","scenario":"managed"}'
```

응답이 RAG 지식베이스에서 검색된 내용이면 성공! ✨

#### 0.5 문제 해결

**"Server not found" 오류**:
```powershell
# Python 경로 확인
where python

# 프로젝트 경로 확인
cd D:/workspace/saprap/sap_rap_mcp
python -m src.server

# 정상 실행되는지 확인
```

**"Connection failed" 오류**:
```powershell
# 의존성 재설치
pip install -r requirements.txt

# ChromaDB 확인
dir chroma_db
```

**설정이 적용되지 않음**:
- IDE/확장 재시작
- 설정 파일 경로 확인 (절대 경로 사용)
- 로그 확인 (stderr 출력)

### 방법 1: Chat에서 직접 API 호출 요청

#### 1.1 기본 사용 패턴

Copilot Chat에서 다음과 같이 요청:

```
@workspace HTTP API를 호출해서 SAP RAP 코드를 생성해줘.

API 엔드포인트: http://localhost:8000/api/generate/full-program
요청 데이터:
{
  "requirements": "고객 주문 관리 시스템",
  "naming_prefix": "ZSD_",
  "scenario": "managed"
}

curl 명령어로 호출하고 결과를 보여줘.
```

Copilot이 자동으로 curl 명령어를 생성하고 실행 방법을 안내합니다.

#### 1.2 RAG 지식 검색

```
HTTP API로 SAP RAP 지식베이스를 검색해줘.

curl -X POST http://localhost:8000/api/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{"query_text": "RAP에서 validation 구현 방법", "n_results": 3}'

결과를 요약해서 알려줘.
```

### 방법 2: VS Code와 병행 사용 (권장)

ADT와 VS Code를 함께 사용하는 하이브리드 워크플로우:

#### 2.1 워크플로우 개요

```
1. ADT (Eclipse)
   └─ ABAP 코드 편집, 디버깅, 배포
   
2. VS Code (MCP 연동)
   └─ RAP 코드 생성, 패턴 분석
   └─ GitHub Copilot + MCP 통합 사용
   
3. 코드 공유
   └─ 파일 시스템 또는 Git 통해 동기화
```

#### 2.2 VS Code MCP 설정

**`.vscode/settings.json` 또는 MCP 설정 파일**:

```json
{
  "github.copilot.advanced": {
    "mcp": {
      "servers": {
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
  }
}
```

#### 2.3 사용 방법

**VS Code에서 (MCP 연동)**:
```
@sap-rap-analyzer 고객 주문 관리 시스템을 위한 전체 RAP 프로그램을 생성해주세요.
테이블, CDS View, Behavior Definition 모두 포함.
```

생성된 코드를 ADT 프로젝트로 복사하여 사용.

### 방법 3: Python 스크립트를 Copilot과 연계

#### 3.1 스크립트 생성

Copilot Chat에 요청:

```
Python 스크립트를 만들어줘.
- HTTP API (http://localhost:8000/api/generate/full-program) 호출
- 요구사항을 입력받아서 RAP 프로그램 생성
- 결과를 ./generated 폴더에 저장
- 스크립트 이름: generate_rap.py
```

Copilot이 스크립트를 생성하면, ADT Terminal에서 실행:

```bash
python generate_rap.py "고객 주문 관리"
```

#### 3.2 Copilot Chat 커스텀 명령어

**워크스페이스에 `.github/copilot-instructions.md` 생성**:

```markdown
# SAP RAP Code Generator Commands

## Available API Endpoints

Base URL: http://localhost:8000

### Generate Full Program
POST /api/generate/full-program

Example:
```bash
curl -X POST http://localhost:8000/api/generate/full-program \
  -H "Content-Type: application/json" \
  -d '{"requirements":"고객 관리 시스템","naming_prefix":"ZSD_"}'
```

### Query Knowledge Base
POST /api/knowledge/query

Example:
```bash
curl -X POST http://localhost:8000/api/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{"query_text":"RAP validation patterns","n_results":5}'
```

## Usage in Copilot Chat

When I ask to generate SAP RAP code, use the above API endpoints.
Always show the curl command and the results.
```

이제 Copilot Chat에서:
```
RAP 코드 생성해줘: 재고 관리 시스템
```

Copilot이 자동으로 API를 호출하는 방법을 제안합니다.

### 방법 4: Eclipse REST Client 확장 사용

#### 4.1 REST Client 확장 설치

1. Eclipse Marketplace에서 "REST Client" 검색
2. 설치 (예: **HTTP4e** 또는 **Postman for Eclipse**)

#### 4.2 API 요청 파일 생성

**`rap_api_requests.http`**:

```http
### Health Check
GET http://localhost:8000/health

### Generate Full Program
POST http://localhost:8000/api/generate/full-program
Content-Type: application/json

{
  "requirements": "고객 주문 관리 시스템",
  "naming_prefix": "ZSD_",
  "scenario": "managed",
  "include_validations": true
}

### Query Knowledge Base
POST http://localhost:8000/api/knowledge/query
Content-Type: application/json

{
  "query_text": "RAP에서 determination 구현",
  "n_results": 5
}

### Generate Table Only
POST http://localhost:8000/api/generate/table
Content-Type: application/json

{
  "requirements": "제품 정보 (제품코드, 제품명, 가격, 재고)",
  "naming_prefix": "ZMM_",
  "include_audit_fields": true
}
```

#### 4.3 사용 방법

1. Eclipse에서 `.http` 파일 열기
2. 요청 블록 선택 후 우클릭 → **Send Request**
3. 응답 확인 및 코드 복사

### 실전 활용 시나리오

#### 시나리오 1: 빠른 코드 생성

**Copilot Chat에서**:
```
다음 API로 RAP 코드를 생성하고 결과를 파일로 저장해줘:

curl -X POST http://localhost:8000/api/generate/full-program \
  -H "Content-Type: application/json" \
  -d '{
    "requirements": "직원 휴가 관리 시스템",
    "naming_prefix": "ZHR_",
    "scenario": "managed"
  }' -o vacation_system.json

JSON 파일에서 각 artifact를 개별 파일로 추출하는 명령어도 알려줘.
```

#### 시나리오 2: 문제 해결

**Copilot Chat에서**:
```
RAP validation이 동작하지 않아. 
먼저 API로 올바른 패턴을 검색해줘:

curl -X POST http://localhost:8000/api/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{"query_text":"RAP validation not working troubleshooting","n_results":5}'

그리고 내 코드를 분석해서 문제를 찾아줘.
```

#### 시나리오 3: 베스트 프랙티스 확인

**Copilot Chat에서**:
```
현재 코드를 API로 검증해줘:

curl -X POST http://localhost:8000/api/validate/code \
  -H "Content-Type: application/json" \
  -d '{
    "code": "[내 CDS View 코드]",
    "code_type": "cds_view",
    "check_best_practices": true
  }'

문제점과 개선 방안을 알려줘.
```

### GitHub Copilot 활용 팁

#### 💡 효과적인 프롬프트 작성

**좋은 예시**:
```
@workspace HTTP API (localhost:8000)를 사용해서:
1. 고객 주문 관리 시스템 RAP 코드 생성
2. 테이블, CDS, Behavior 모두 포함
3. 결과를 ./generated 폴더에 저장
4. 각 파일을 적절한 이름으로 분리

명령어와 실행 방법을 단계별로 알려줘.
```

**나쁜 예시**:
```
RAP 코드 생성해줘
```

#### 💡 컨텍스트 제공

API 문서를 Copilot에 제공:

```
이 API 명세를 참고해서 작업해줘:
- Swagger UI: http://localhost:8000/docs
- 엔드포인트: /api/generate/full-program
- 필수 파라미터: requirements (string)
- 선택 파라미터: naming_prefix, scenario, include_validations

요구사항: 재고 관리 시스템
```

#### 💡 반복 작업 자동화

Copilot에 자동화 스크립트 요청:

```
다음 작업을 자동화하는 PowerShell 스크립트를 만들어줘:
1. HTTP 서버 실행 확인 (health check)
2. 사용자에게 요구사항 입력받기
3. API 호출로 RAP 코드 생성
4. 생성된 artifacts를 개별 파일로 저장
5. ADT 프로젝트 폴더 구조에 맞게 정리
```

### 제한 사항 및 우회 방법

#### ⚠️ 제한사항

1. **MCP 직접 연동 불가**
   - Eclipse/ADT는 MCP 프로토콜을 네이티브로 지원하지 않음

2. **Copilot Chat 컨텍스트 제한**
   - RAG 지식베이스에 직접 접근 불가
   - HTTP API를 통한 우회 필요

3. **실시간 동기화 없음**
   - API 호출 결과를 수동으로 ADT에 반영

#### ✅ 우회 방법

1. **VS Code 병행 사용**
   - VS Code에서 MCP로 코드 생성
   - ADT에서 최종 편집 및 배포

2. **HTTP API 적극 활용**
   - Copilot Chat에 API 호출 명령어 요청
   - 결과를 ADT로 복사

3. **자동화 스크립트**
   - Python/PowerShell 스크립트로 워크플로우 자동화
   - Copilot이 스크립트 생성 지원

### 추천 워크플로우

#### 최적화된 개발 프로세스

```
┌─────────────────────────────────────────┐
│ 1. VS Code + GitHub Copilot + MCP      │
│    - RAP 코드 생성                      │
│    - 패턴 분석                          │
│    - 지식 검색                          │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ 2. Git 또는 파일 시스템                 │
│    - 생성된 코드 공유                   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ 3. ADT (Eclipse)                        │
│    - 코드 검토 및 수정                  │
│    - 컴파일 및 테스트                   │
│    - SAP 시스템 배포                    │
└─────────────────────────────────────────┘
```

---

## ADT에서 External Tool 설정

### 방법 1: curl 명령어 사용

#### 설정 단계

1. ADT 메뉴에서 **Run → External Tools → External Tools Configurations...**
2. **Program** 선택 후 우클릭 → **New Configuration**
3. 다음과 같이 설정:

**Name**: `Generate Full RAP Program`

**Location**: `C:\Windows\System32\curl.exe`

**Working Directory**: `${workspace_loc}`

**Arguments**:
```
-X POST http://localhost:8000/api/generate/full-program 
-H "Content-Type: application/json" 
-d "{\"requirements\":\"${string_prompt:Enter requirements}\",\"naming_prefix\":\"Z_\",\"scenario\":\"managed\"}"
-o "${workspace_loc}/generated_${string_prompt:Enter filename}.json"
```

#### 사용 방법

1. ADT에서 **Run → External Tools → Generate Full RAP Program**
2. 요구사항 입력
3. 파일명 입력
4. 생성된 JSON 파일 확인

### 방법 2: Python 스크립트 사용 (권장)

더 유연한 방식으로 Python 스크립트를 External Tool로 등록:

**스크립트 생성** (`adt_generate.py`):
```python
"""
ADT External Tool Script
Usage: python adt_generate.py <requirements>
"""

import sys
import json
import requests
from pathlib import Path

API_BASE = "http://localhost:8000"

def generate_full_program(requirements: str, output_dir: str = "."):
    """Generate full RAP program"""
    
    url = f"{API_BASE}/api/generate/full-program"
    payload = {
        "requirements": requirements,
        "naming_prefix": "Z_",
        "scenario": "managed",
        "include_validations": True,
        "app_type": "list_report"
    }
    
    print(f"Generating RAP program for: {requirements}")
    print(f"API endpoint: {url}")
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("status") == "success":
            # Save artifacts
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            artifacts = result.get("artifacts", {})
            
            for name, content in artifacts.items():
                file_path = output_path / f"{name}"
                file_path.write_text(content, encoding="utf-8")
                print(f"✓ Created: {file_path}")
            
            # Save full result
            result_file = output_path / "generation_result.json"
            result_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"✓ Result saved: {result_file}")
            
            return True
        else:
            print(f"✗ Generation failed: {result.get('error')}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ API request failed: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python adt_generate.py <requirements> [output_dir]")
        sys.exit(1)
    
    requirements = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./generated"
    
    success = generate_full_program(requirements, output_dir)
    sys.exit(0 if success else 1)
```

**ADT External Tool 설정**:

**Name**: `RAP Code Generator`

**Location**: `C:\Python312\python.exe` (Python 경로)

**Working Directory**: `${workspace_loc}`

**Arguments**:
```
C:\neo\sap_rap\scripts\adt_generate.py "${string_prompt:Enter requirements}" "${workspace_loc}/generated"
```

---

## Python 스크립트 연동

### 단독 실행 스크립트

ADT 밖에서도 사용 가능한 스크립트:

**`generate_for_adt.py`**:
```python
"""
Standalone script for generating RAP code from command line
Can be used with ADT or independently
"""

import sys
import json
import argparse
from pathlib import Path
import requests

API_BASE = "http://localhost:8000"

def generate_table(requirements: str, naming_prefix: str = "Z_"):
    """Generate table design"""
    url = f"{API_BASE}/api/generate/table"
    response = requests.post(url, json={
        "requirements": requirements,
        "naming_prefix": naming_prefix,
        "include_audit_fields": True,
        "include_uuid_key": False
    })
    response.raise_for_status()
    return response.json()

def generate_cds(table_design: dict):
    """Generate CDS views"""
    url = f"{API_BASE}/api/generate/cds"
    response = requests.post(url, json={
        "table_design": table_design,
        "view_type": "both",
        "include_ui_annotations": True,
        "include_value_help": True
    })
    response.raise_for_status()
    return response.json()

def generate_behavior(cds_view: dict, requirements: dict):
    """Generate behavior definition"""
    url = f"{API_BASE}/api/generate/behavior-definition"
    response = requests.post(url, json={
        "cds_view": cds_view,
        "scenario": "managed",
        "include_validations": True,
        "include_determinations": True,
        "requirements": requirements
    })
    response.raise_for_status()
    return response.json()

def main():
    parser = argparse.ArgumentParser(description="Generate SAP RAP code")
    parser.add_argument("requirements", help="Business requirements")
    parser.add_argument("-o", "--output", default="./generated", help="Output directory")
    parser.add_argument("-p", "--prefix", default="Z_", help="Naming prefix")
    parser.add_argument("--full", action="store_true", help="Generate full program")
    
    args = parser.parse_args()
    
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Generating RAP code...")
    print(f"Requirements: {args.requirements}")
    print(f"Output: {output_path}")
    
    if args.full:
        # Full program generation
        url = f"{API_BASE}/api/generate/full-program"
        response = requests.post(url, json={
            "requirements": args.requirements,
            "naming_prefix": args.prefix,
            "scenario": "managed"
        })
        response.raise_for_status()
        result = response.json()
    else:
        # Step by step
        print("Step 1: Generating table...")
        table = generate_table(args.requirements, args.prefix)
        
        print("Step 2: Generating CDS views...")
        cds = generate_cds(table["data"])
        
        print("Step 3: Generating behavior...")
        behavior = generate_behavior(cds["data"]["root_view"], {"requirements": args.requirements})
        
        result = {
            "status": "success",
            "artifacts": {
                "table.ddl": table["data"]["ddl_code"],
                "interface_view.ddls": cds["data"]["interface_view"]["code"],
                "root_view.ddls": cds["data"]["root_view"]["code"],
                "consumption_view.ddls": cds["data"]["consumption_view"]["code"],
                "behavior.bdef": behavior["data"]["bdef_code"]
            }
        }
    
    # Save artifacts
    for name, content in result.get("artifacts", {}).items():
        file_path = output_path / name
        file_path.write_text(content, encoding="utf-8")
        print(f"✓ Created: {file_path}")
    
    print("\n✅ Generation complete!")
    print(f"📁 Output directory: {output_path.absolute()}")

if __name__ == "__main__":
    main()
```

**사용 예시**:
```bash
# Full program
python generate_for_adt.py "고객 주문 관리 시스템" --full -o ./generated

# Step by step
python generate_for_adt.py "직원 관리 시스템" -o ./generated --prefix "ZHR_"
```

---

## Postman 활용

### 1. Collection 생성

**SAP_RAP_Generator.postman_collection.json**:

```json
{
  "info": {
    "name": "SAP RAP Code Generator",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "header": [],
        "url": {
          "raw": "http://localhost:8000/health",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["health"]
        }
      }
    },
    {
      "name": "Generate Full Program",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"requirements\": \"고객 주문 관리 시스템\",\n  \"naming_prefix\": \"Z_\",\n  \"scenario\": \"managed\",\n  \"include_validations\": true,\n  \"app_type\": \"list_report\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/api/generate/full-program",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["api", "generate", "full-program"]
        }
      }
    },
    {
      "name": "Query Knowledge Base",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"query_text\": \"How to implement side effects in RAP?\",\n  \"n_results\": 5\n}"
        },
        "url": {
          "raw": "http://localhost:8000/api/knowledge/query",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["api", "knowledge", "query"]
        }
      }
    }
  ]
}
```

### 2. Postman에서 Import

1. Postman 실행
2. **Import** 버튼 클릭
3. JSON 파일 선택
4. Collection 테스트

---

## 사용 예시

### 예시 1: 간단한 테이블 생성

```bash
curl -X POST http://localhost:8000/api/generate/table \
  -H "Content-Type: application/json" \
  -d '{
    "requirements": "직원 기본 정보 (사번, 이름, 부서, 직급, 입사일)",
    "naming_prefix": "ZHR_",
    "include_audit_fields": true
  }' | python -m json.tool > employee_table.json
```

### 예시 2: CDS Views 생성

```bash
# 1. 먼저 테이블 생성
TABLE_JSON=$(curl -X POST http://localhost:8000/api/generate/table \
  -H "Content-Type: application/json" \
  -d '{"requirements":"고객 정보","naming_prefix":"ZCM_"}')

# 2. CDS Views 생성
echo $TABLE_JSON | curl -X POST http://localhost:8000/api/generate/cds \
  -H "Content-Type: application/json" \
  -d @- | python -m json.tool > customer_cds.json
```

### 예시 3: 전체 프로그램 생성 (권장)

```bash
curl -X POST http://localhost:8000/api/generate/full-program \
  -H "Content-Type: application/json" \
  -d '{
    "requirements": "제품 재고 관리 시스템. 제품코드, 제품명, 재고수량, 최소재고, 창고위치를 관리. 재고 부족 시 알림 필요.",
    "naming_prefix": "ZMM_",
    "scenario": "managed",
    "include_validations": true,
    "include_actions": ["reorder", "adjust_stock"],
    "app_type": "list_report"
  }' > inventory_full.json

# 결과에서 artifacts 추출
cat inventory_full.json | python -c "
import json, sys
data = json.load(sys.stdin)
for name, content in data.get('artifacts', {}).items():
    with open(name, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'Created: {name}')
"
```

### 예시 4: 지식 베이스 질의

```bash
curl -X POST http://localhost:8000/api/knowledge/query \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "RAP에서 validation 구현 방법",
    "n_results": 3
  }' | python -m json.tool
```

---

## 문제 해결

### 1. 서버가 시작되지 않음

**증상**: `python -m src --http` 실행 시 오류

**해결**:
```bash
# 의존성 재설치
pip install -r requirements.txt

# 포트 충돌 확인
netstat -ano | findstr :8000

# 다른 포트 사용
python -m src --http --port 8080
```

### 2. ADT에서 curl 실행 실패

**증상**: External Tool 실행 시 "curl not found"

**해결**:
```bash
# curl 경로 확인
where curl

# Windows 10 이상: 기본 포함
# 없다면 다운로드: https://curl.se/windows/
```

### 3. 한글 깨짐

**증상**: 생성된 코드의 한글이 깨짐

**해결**:
```bash
# PowerShell에서 UTF-8 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# 스크립트에서 명시적으로 인코딩 지정
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write(content)
```

### 4. 타임아웃 오류

**증상**: 큰 프로그램 생성 시 타임아웃

**해결**:
```bash
# curl 타임아웃 설정
curl --max-time 600 -X POST ...

# Python requests
response = requests.post(url, json=payload, timeout=600)
```

### 5. 서버 접속 불가 (외부)

**증상**: localhost는 되지만 외부 IP로 접속 안 됨

**해결**:
```bash
# 모든 인터페이스에 바인딩
python -m src --http --host 0.0.0.0

# 방화벽 확인
netsh advfirewall firewall add rule name="SAP RAP API" dir=in action=allow protocol=TCP localport=8000
```

---

## 다음 단계

- [HTTP API 레퍼런스](./http-api-reference.md)
- [Python 클라이언트 라이브러리](./python-client.md)
- [Eclipse 플러그인 개발 가이드](./eclipse-plugin.md) (향후)

---

## 추가 리소스

- [메인 README](../../README.ko.md)
- [RAG 시스템 가이드](../rag/README.ko.md)
- [개발 가이드](../development/README.ko.md)
