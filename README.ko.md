# SAP RAP 패턴 분석기

SAP RAP(RESTful ABAP Programming) 패턴을 분석하고 개발 표준을 생성하는 MCP 서버입니다.

## 주요 기능

- 공식 SAP RAP 가이드 리포지토리 분석
- 커스텀 RAP 프로젝트 분석
- Fiori UI 애노테이션 패턴 추출
- 종합 개발 표준 가이드 생성

## 설치

1. 리포지토리 클론
2. 의존성 설치:

```bash
pip install -r requirements.txt
```

3. 환경 변수 설정:

```bash
cp .env.example .env
# .env 파일을 열어 GitHub 토큰과 선호 설정을 입력하세요
```

## 구성(Configuration)

서버는 환경 변수를 통해 설정됩니다. `.env.example`를 참고하여 `.env` 파일을 생성하세요:

```env
# GitHub 설정
GITHUB_TOKEN=your_github_token_here
GITHUB_API_BASE_URL=https://api.github.com
GITHUB_API_TIMEOUT=30
GITHUB_MAX_RETRIES=3

# 캐시 설정
CACHE_ENABLED=true
CACHE_TTL=3600
CACHE_DIR=.cache

# 분석 설정
ANALYSIS_DEPTH=full
MAX_FILE_SIZE=1048576

# 출력 형식
OUTPUT_FORMAT=markdown

# 로깅 설정
LOG_LEVEL=INFO
```

### 설정 옵션

| 변수                  | 타입   | 기본값                 | 설명                                                  |
| --------------------- | ------ | ---------------------- | ----------------------------------------------------- |
| `GITHUB_TOKEN`        | string | None                   | GitHub API 인증용 토큰                                |
| `GITHUB_API_BASE_URL` | string | https://api.github.com | GitHub API 기본 URL                                   |
| `GITHUB_API_TIMEOUT`  | int    | 30                     | API 요청 타임아웃(초)                                 |
| `GITHUB_MAX_RETRIES`  | int    | 3                      | API 요청 재시도 최대 횟수                              |
| `CACHE_ENABLED`       | bool   | true                   | 캐시 활성/비활성                                      |
| `CACHE_TTL`           | int    | 3600                   | 캐시 TTL(초)                                          |
| `CACHE_DIR`           | string | .cache                 | 캐시 디렉터리                                         |
| `ANALYSIS_DEPTH`      | string | full                   | 분석 강도: "full" 또는 "basic"                         |
| `MAX_FILE_SIZE`       | int    | 1048576                | 처리할 최대 파일 크기(바이트)                           |
| `OUTPUT_FORMAT`       | string | markdown               | 기본 출력 형식: "markdown" 또는 "json"                 |
| `LOG_LEVEL`           | string | INFO                   | 로깅 레벨: DEBUG, INFO, WARNING, ERROR, CRITICAL      |

### 설정 검증

- 잘못된 값은 친절한 에러 메시지와 함께 거부됩니다
- GitHub 토큰이 없으면 경고를 출력합니다(요청 한도 제한됨)
- 캐시 디렉터리가 없으면 자동 생성됩니다
- 서버 재시작 없이도 설정을 다시 불러올 수 있습니다

## 사용법

### 서버 초기화 사전 점검

서버 실행 전 구성이 올바른지 확인하세요:
-- phthon 3 확장을 설치후 진행
```bash
py -3 test_server.py
```

검증 항목:

- 구성 로딩
- 로깅 설정
- 도구 등록
- 서버 초기화

### MCP 서버 실행

stdio 전송으로 서버 시작:

```bash
py -3 -m src.server
```

또는 모듈 엔트리포인트 사용:

```bash
py -3 -m src
```

서버는 다음 순서로 동작합니다:

1. `.env` 또는 환경 변수에서 구성 로딩
2. 설정된 로깅 레벨로 로깅 초기화
3. MCP 도구 등록
4. stdio를 통해 MCP 프로토콜 메시지 처리 시작

### Kiro에서 설정

`.kiro/settings/mcp.json`에 추가:

```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/sap-rap-pattern-analyzer",
      "env": {
        "PYTHONPATH": "/path/to/sap-rap-pattern-analyzer"
      },
      "disabled": false,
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

Windows에서는 `command`에 `py`, `args`에 `["-3", "-m", "src"]`를 사용할 수도 있습니다.

## MCP 도구

### analyze_official_guide

공식 SAP RAP 가이드 리포지토리를 분석해 표준 패턴을 추출합니다.

- `repository_url` (string): GitHub 리포지토리
- `branch` (string, 선택): 분석 브랜치(기본값: "main")

### analyze_custom_project

커스텀 RAP 프로젝트를 분석하고 공식 패턴과 비교합니다.

- `repository_url` (string): GitHub 리포지토리
- `branch` (string, 선택): 분석 브랜치(기본값: "main")
- `compare_with_official` (boolean, 선택): 공식 패턴과 비교(기본값: true)

### analyze_fiori_patterns

Fiori Elements 쇼케이스에서 UI 애노테이션 패턴을 분석합니다.

- `repository_url` (string): GitHub 리포지토리
- `feature_docs` (array, 선택): 특정 문서 URL 목록

### generate_standards_guide

분석된 패턴으로 종합 개발 표준 가이드를 생성합니다.

- `include_official` (boolean, 선택): 공식 패턴 포함(기본값: true)
- `include_custom` (boolean, 선택): 커스텀 패턴 포함(기본값: true)
- `include_fiori` (boolean, 선택): Fiori 패턴 포함(기본값: true)
- `output_format` (string, 선택): "markdown" 또는 "json"(기본값: "markdown")

## 개발

### 테스트 실행

```bash
pytest
```

### 코드 포매팅

```bash
black src/ tests/
ruff check src/ tests/
```

## 라이선스

MIT
