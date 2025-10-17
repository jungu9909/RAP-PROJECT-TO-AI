# MCP 서버 구현

## 개요

SAP RAP 패턴 분석기 MCP 서버는 `src/server.py`에 구현되어 있으며, GitHub 저장소에서 SAP RAP 패턴을 분석하기 위한 Model Context Protocol(MCP) 인터페이스를 제공합니다.

## 아키텍처

### 서버 컴포넌트

1. **서버 초기화** (`initialize_server`)

   - 환경 변수와 `.env` 파일에서 구성 로드
   - 구성 가능한 로그 레벨로 구조화된 로깅 구성
   - "sap-rap-pattern-analyzer" 이름으로 MCP 서버 인스턴스 생성
   - 캐싱이 활성화된 경우 캐시 디렉토리 존재 확인

2. **도구 등록** (`register_tools`)

   - 서버에 4개의 MCP 도구 등록
   - 입력 매개변수와 설명이 포함된 도구 스키마 정의
   - 요청 라우팅을 위한 도구 호출 핸들러 설정

3. **서버 런타임** (`run_server`)
   - stdio transport로 서버 실행
   - KeyboardInterrupt 시 우아한 종료 처리
   - 모든 서버 라이프사이클 이벤트 로깅

## 등록된 도구

### 1. analyze_official_guide

공식 SAP RAP 가이드 저장소를 분석하여 표준 패턴을 추출합니다.

**입력 스키마:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')"
}
```

**구현:**

- 입력 매개변수 검증
- GitHub 저장소에서 RAP 파일 가져오기
- CDS 뷰, 동작 정의, UI 어노테이션 분석
- 요약 통계와 함께 구조화된 패턴 반환
- generate_standards_guide에서 사용하기 위해 결과 캐싱

### 2. analyze_custom_project

커스텀 SAP RAP 프로젝트를 분석하고 공식 패턴과 비교합니다.

**입력 스키마:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')",
  "compare_with_official": "boolean (default: true)"
}
```

**구현:**

- 커스텀 프로젝트 파일 가져오기 및 분석
- 명명 규칙 및 패턴 감지
- 요청 시 공식 패턴과 비교
- 개선을 위한 권장사항 제공
- 표준 가이드 생성을 위해 결과 캐싱

### 3. analyze_fiori_patterns

SAP Fiori Elements 기능 쇼케이스에서 UI 어노테이션 패턴을 분석합니다.

**입력 스키마:**

```json
{
  "repository_url": "string (required)",
  "branch": "string (default: 'main')",
  "feature_docs": "array of strings (default: [])"
}
```

**구현:**

- Fiori 쇼케이스 문서 및 예제 가져오기
- UI 어노테이션 패턴 추출
- 기능 타입별로 분류 (list report, object page 등)
- UI 어노테이션 참조 가이드 생성
- 표준 가이드를 위한 결과 캐싱

### 4. generate_standards_guide

분석된 패턴으로부터 종합 표준 가이드를 생성합니다.

**입력 스키마:**

```json
{
  "include_official": "boolean (default: true)",
  "include_custom": "boolean (default: true)",
  "include_fiori": "boolean (default: true)",
  "output_format": "string (enum: ['markdown', 'json'], default: 'markdown')"
}
```

**구현:**

- 캐시된 분석 결과 검색
- 여러 소스의 패턴 컴파일
- 다음을 포함한 종합 가이드 생성:
  - 명명 규칙
  - CDS 뷰 패턴
  - 동작 정의 패턴
  - UI 어노테이션 패턴
  - 모범 사례 및 안티 패턴
- 마크다운 또는 JSON 형식으로 출력

## 오류 처리

서버는 종합적인 오류 처리를 구현합니다:

### 검증 오류

- Pydantic 모델을 사용한 입력 매개변수 검증
- 도움이 되는 메시지와 함께 구조화된 오류 응답 반환
- 세부 정보와 함께 검증 실패 로깅

### GitHub API 오류

- 재시도 로직으로 레이트 제한 처리
- 인증 실패에 대한 명확한 오류 메시지 제공
- 솔루션 제안 (예: GitHub 토큰 구성)

### 분석 오류

- 개별 파일의 파싱 오류 포착 및 로깅
- 일부 파일이 실패해도 분석 계속
- 분석 결과에 경고 포함

### 서버 오류

- KeyboardInterrupt 시 우아한 종료
- 컨텍스트와 함께 모든 오류 로깅
- 클라이언트에 구조화된 오류 응답 반환

## 로깅

서버는 다음 기능을 가진 구조화된 로깅(structlog)을 사용합니다:

### 로그 레벨

- DEBUG: 상세한 진단 정보
- INFO: 일반 정보 메시지 (기본값)
- WARNING: 경고 메시지 (예: GitHub 토큰 누락)
- ERROR: 컨텍스트가 있는 오류 메시지
- CRITICAL: 즉각적인 주의가 필요한 치명적 오류

### 로그 이벤트

- `server_initializing`: 구성과 함께 서버 시작
- `server_initialized`: 서버 준비 완료
- `registering_tools`: 도구 등록 시작
- `tools_registered`: 모든 도구 등록 성공
- `tool_called`: 인수와 함께 도구 호출
- `tool_completed`: 도구 실행 완료
- `tool_execution_failed`: 도구 실행 오류
- `server_starting`: 서버 런타임 시작
- `server_ready`: 서버가 요청 대기 중
- `server_shutdown_requested`: 우아한 종료 시작
- `server_stopped`: 서버 중지됨

### 로그 형식

- 콘솔 형식: 색상이 있는 사람이 읽을 수 있는 형식 (개발용)
- JSON 형식: 기계가 읽을 수 있는 형식 (프로덕션용)

## 구성

서버는 다음에서 구성을 로드합니다:

1. 환경 변수
2. 프로젝트 루트의 `.env` 파일
3. 기본값

모든 구성 옵션은 `src/config.py`를 참조하세요.

## 서버 실행

### 개발 모드

```bash
# 초기화 테스트
python test_server.py

# 서버 실행
python -m src.server

# 또는
python -m src
```

### 프로덕션 모드

```bash
# 프로덕션 환경 변수 설정
export LOG_LEVEL=WARNING
export CACHE_ENABLED=true
export GITHUB_TOKEN=your_token_here

# 서버 실행
python -m src.server
```

### Kiro와 함께

`.kiro/settings/mcp.json`에서 구성:

```json
{
  "mcpServers": {
    "sap-rap-analyzer": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/absolute/path/to/sap-rap-pattern-analyzer",
      "env": {
        "PYTHONPATH": "/absolute/path/to/sap-rap-pattern-analyzer",
        "GITHUB_TOKEN": "your_token_here",
        "LOG_LEVEL": "INFO"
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

## 테스트

### 단위 테스트

개별 컴포넌트 테스트:

```bash
pytest tests/test_server.py
```

### 통합 테스트

서버 초기화 테스트:

```bash
python test_server.py
```

### 수동 테스트

1. 한 터미널에서 서버 시작:

   ```bash
   python -m src.server
   ```

2. MCP 클라이언트(Kiro 등)를 사용하여 도구 호출

3. 적절한 실행을 위해 로그 확인

## 문제 해결

### 서버가 시작되지 않음

**문제:** 서버 초기화 실패

**해결 방법:**

- `.env` 파일이 존재하고 유효한지 확인
- Python 버전 확인 (3.10+ 필요)
- 모든 의존성 설치: `pip install -r requirements.txt`
- 특정 오류 메시지는 로그 확인

### GitHub API 레이트 제한

**문제:** "Rate limit exceeded" 오류

**해결 방법:**

- `.env` 파일에 `GITHUB_TOKEN` 구성
- 인증된 요청은 더 높은 레이트 제한 (시간당 5000회 vs 60회)
- API 호출을 줄이기 위해 캐싱 활성화

### 도구 실행 실패

**문제:** 도구가 오류 상태 반환

**해결 방법:**

- 저장소 URL이 유효하고 액세스 가능한지 확인
- 브랜치 이름이 존재하는지 확인
- GitHub 토큰에 필요한 권한이 있는지 확인
- 상세한 오류 메시지는 로그 검토

### 캐시 문제

**문제:** 오래되거나 손상된 캐시 데이터

**해결 방법:**

- 캐시 디렉토리 삭제: `rm -rf .cache`
- 일시적으로 캐싱 비활성화: `CACHE_ENABLED=false`
- 캐시 TTL 줄이기: `CACHE_TTL=300` (5분)

## 성능 고려사항

### 캐싱 전략

- GitHub API 응답은 1시간 동안 캐싱됨 (기본값)
- 표준 가이드 생성을 위해 분석 결과 캐싱
- 저장소 URL과 파일 경로 기반 캐시 키

### 비동기 처리

- 모든 GitHub API 호출은 비동기
- 여러 파일 동시 가져오기
- 병렬 패턴 분석

### 메모리 관리

- 파일 크기 제한 적용 (기본값: 1MB)
- 큰 파일은 경고와 함께 건너뜀
- 대용량 저장소를 위한 스트리밍

## 보안

### GitHub 토큰

- `.env` 파일에 저장 (git에 커밋하지 않음)
- 환경 변수를 통해 제공 가능
- GitHub API 인증에 사용

### 입력 검증

- Pydantic으로 모든 도구 입력 검증
- 저장소 URL 정제
- 디렉토리 순회 방지를 위한 파일 경로 검증

### API 레이트 제한

- GitHub API 레이트 제한 준수
- 백오프와 함께 재시도 로직 구현
- 명확한 오류 메시지 제공

## 향후 개선사항

서버에 대한 잠재적 개선사항:

1. **WebSocket Transport**: stdio 외에 WebSocket 지원
2. **배치 처리**: 한 번의 호출로 여러 저장소 분석
3. **증분 분석**: 변경된 파일만 분석
4. **패턴 비교**: 여러 프로젝트에 걸쳐 패턴 비교
5. **커스텀 분석기**: 커스텀 패턴 분석기를 위한 플러그인 시스템
6. **실시간 업데이트**: 저장소 변경사항 감시
7. **메트릭**: 서버 메트릭 노출 (요청, 오류, 지연시간)
8. **헬스 체크**: 헬스 모니터링을 위한 HTTP 엔드포인트
