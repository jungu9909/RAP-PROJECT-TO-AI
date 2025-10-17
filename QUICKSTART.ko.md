# SAP RAP 패턴 분석기 - 빠른 시작 가이드

## 사전 준비물

- Python 3.10 이상
- pip 패키지 관리자
- Git(리포지토리 클론용)
- GitHub 개인 액세스 토큰(선택이지만 권장)

## 설치

1. 리포지토리 클론

   ```bash
   git clone <repository-url>
   cd sap-rap-pattern-analyzer
   ```

2. 의존성 설치

   ```bash
   pip install -r requirements.txt
   ```

3. 환경 설정

   ```bash
   cp .env.example .env
   ```

   `.env`를 열고 GitHub 토큰을 입력하세요:

   ```env
   GITHUB_TOKEN=your_github_token_here
   ```

## 빠른 점검

서버가 정상 초기화되는지 확인:

```bash
python test_server.py
```

예상 출력:

```
============================================================
SAP RAP Pattern Analyzer MCP Server - Initialization Test
============================================================
Testing server initialization...
✅ Server initialized successfully
...
All tests passed! 🎉
============================================================
```

## 서버 실행

### 단독 실행(Standalone)

```bash
python -m src.server
```

서버는 stdio를 통해 MCP 프로토콜 메시지를 수신합니다.

### Kiro IDE와 함께 사용

1. MCP 서버 설정

   `.kiro/settings/mcp.json` 편집:

   ```json
   {
     "mcpServers": {
       "sap-rap-analyzer": {
         "command": "python",
         "args": ["-m", "src.server"],
         "cwd": "/absolute/path/to/sap-rap-pattern-analyzer",
         "env": {
           "PYTHONPATH": "/absolute/path/to/sap-rap-pattern-analyzer",
           "GITHUB_TOKEN": "your_token_here"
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

   Windows에서는 `command`를 `py`, `args`를 `["-3", "-m", "src"]`로 설정해도 됩니다.

2. Kiro 재시작 또는 MCP Server 뷰에서 서버 리로드

3. Kiro 채팅 또는 MCP 프로토콜로 도구 실행

## 도구 사용 예시

### 1. 공식 SAP RAP 가이드 분석

```json
{
  "tool": "analyze_official_guide",
  "arguments": {
    "repository_url": "SAP-samples/abap-platform-rap-workshops",
    "branch": "main"
  }
}
```

### 2. 커스텀 프로젝트 분석

```json
{
  "tool": "analyze_custom_project",
  "arguments": {
    "repository_url": "your-org/your-rap-project",
    "branch": "main",
    "compare_with_official": true
  }
}
```

### 3. Fiori 패턴 분석

```json
{
  "tool": "analyze_fiori_patterns",
  "arguments": {
    "repository_url": "SAP-samples/fiori-elements-feature-showcase"
  }
}
```

### 4. 표준 가이드 생성

```json
{
  "tool": "generate_standards_guide",
  "arguments": {
    "include_official": true,
    "include_custom": true,
    "include_fiori": true,
    "output_format": "markdown"
  }
}
```

## 환경 변수

### 필수(권장) 설정

| 설정            | 설명                | 기본값 |
| ---------------- | ------------------- | ------ |
| `GITHUB_TOKEN`   | GitHub API 토큰     | None   |
| `LOG_LEVEL`      | 로깅 상세 수준      | INFO   |
| `CACHE_ENABLED`  | 캐시 사용 여부      | true   |

### 고급 설정

| 설정             | 설명                     | 기본값  |
| ---------------- | ------------------------ | ------- |
| `CACHE_TTL`      | 캐시 유지 시간(초)       | 3600    |
| `MAX_FILE_SIZE`  | 최대 파일 크기(바이트)   | 1048576 |
| `ANALYSIS_DEPTH` | 분석 강도                | full    |
| `OUTPUT_FORMAT`  | 기본 출력 형식           | markdown|

자세한 옵션은 `.env.example`를 참고하세요.

## 문제 해결

### 서버가 시작되지 않을 때

**Python 버전 확인:**

```bash
python --version  # 3.10+ 이어야 합니다
```

**의존성 확인:**

```bash
pip install -r requirements.txt
```

**구성 점검:**

```bash
python test_server.py
```

### GitHub API 속도 제한

문제: "Rate limit exceeded" 에러 발생

해결: `.env`에 GitHub 토큰 추가

```env
GITHUB_TOKEN=your_token_here
```

인증 요청: 시간당 5000회  
비인증 요청: 시간당 60회

### 도구 실행 실패

- 서버 로그를 확인하세요(상세 정보 포함)
- 흔한 원인: 잘못된 리포지토리/브랜치, 비공개 리포지토리(토큰 필요), 네트워크 이슈
- 해결: 도구 응답의 에러 메시지를 참고해 수정

### 캐시 이슈

**캐시 삭제:**

```bash
rm -rf .cache
```

**일시적으로 캐시 비활성화:**

```env
CACHE_ENABLED=false
```

## 도움말

- 문서: `docs/`
- 서버 문서: `docs/mcp_server.md`
- 구성 문서: `docs/configuration.md`
- 예제: `examples/`

## 다음 단계

1. 도구 탐색: 다양한 리포지토리를 분석해 보세요
2. 구성 커스터마이징: 필요에 맞게 설정 조정
3. 가이드 생성: 팀 개발 표준 수립
4. 워크플로우 통합: 개발 과정에 접목

## 분석 대상 예시 리포지토리

### 공식 SAP RAP 예제

- `SAP-samples/abap-platform-rap-workshops`
- `SAP-samples/abap-platform-rap100`
- `SAP-samples/abap-platform-rap-opensap`

### Fiori 쇼케이스

- `SAP-samples/fiori-elements-feature-showcase`
- `SAP-samples/fiori-elements-v4-cap-advanced`

## 팁

1. 캐시 활용: 반복 분석 속도를 높입니다
2. GitHub 토큰 설정: 속도 제한을 피합니다
3. 공식 패턴부터: 기준선을 마련합니다
4. 커스텀 프로젝트 비교: 개선 기회를 찾습니다
5. 정기 가이드 생성: 표준을 최신 상태로 유지합니다

## 지원

1. `docs/` 문서를 먼저 확인
2. 위 문제 해결 섹션 검토
3. 서버 로그에서 상세 에러 메시지 확인
4. `test_server.py`로 구성 검증

---

**시작할 준비가 되셨나요?** `python test_server.py`로 설정을 확인하세요!
