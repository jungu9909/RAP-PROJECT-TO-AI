# GitHub Client 문서

## 개요

`GitHubClient`는 GitHub API와 상호작용하기 위한 비동기 HTTP 클라이언트입니다. 저장소 콘텐츠 가져오기, 인증 처리, 레이트 제한 관리 및 재시도 로직 구현을 위한 메서드를 제공합니다.

## 주요 기능

- **비동기 작업** - `httpx` 사용
- **인증** - GitHub 개인 액세스 토큰 지원
- **레이트 제한 처리** - 자동 감지 포함
- **재시도 로직** - 지수 백오프 포함
- **배치 작업** - 여러 파일 동시 가져오기
- **다양한 URL 형식** 지원 - HTTPS, SSH, owner/repo

## 설치

```bash
pip install httpx structlog
```

## 기본 사용법

### 클라이언트 초기화

```python
from src.github.client import GitHubClient

# 인증 없이 (낮은 레이트 제한)
client = GitHubClient()

# 인증 사용 (높은 레이트 제한)
client = GitHubClient(token="your_github_token")

# 커스텀 설정 사용
client = GitHubClient(
    token="your_token",
    timeout=60,
    max_retries=5
)
```

### 컨텍스트 매니저 사용 (권장)

```python
async with GitHubClient(token="your_token") as client:
    # 여기서 클라이언트 사용
    tree = await client.fetch_repository_tree("owner/repo")
# 클라이언트가 자동으로 닫힘
```

## API 메서드

### fetch_repository_tree()

저장소의 전체 파일 트리를 가져옵니다.

**매개변수:**

- `repo_url` (str): GitHub 저장소 URL
- `branch` (str): 브랜치 이름 (기본값: "main")
- `recursive` (bool): 재귀적으로 트리 가져오기 (기본값: True)

**반환값:** 파일/디렉토리 객체 목록

**예제:**

```python
tree = await client.fetch_repository_tree(
    "https://github.com/owner/repo",
    branch="main"
)

for item in tree:
    print(f"{item['type']}: {item['path']}")
```

### fetch_file_content()

저장소에서 단일 파일의 콘텐츠를 가져옵니다.

**매개변수:**

- `repo_url` (str): GitHub 저장소 URL
- `file_path` (str): 저장소 내 파일 경로
- `branch` (str): 브랜치 이름 (기본값: "main")

**반환값:** 문자열로 된 파일 콘텐츠

**예제:**

```python
content = await client.fetch_file_content(
    "owner/repo",
    "src/main.py",
    branch="main"
)
print(content)
```

### fetch_multiple_files()

저장소에서 여러 파일을 동시에 가져옵니다.

**매개변수:**

- `repo_url` (str): GitHub 저장소 URL
- `file_paths` (List[str]): 가져올 파일 경로 목록
- `branch` (str): 브랜치 이름 (기본값: "main")
- `max_concurrent` (int): 최대 동시 요청 수 (기본값: 10)

**반환값:** 파일 경로를 콘텐츠에 매핑하는 딕셔너리

**예제:**

```python
files = await client.fetch_multiple_files(
    "owner/repo",
    ["file1.py", "file2.py", "file3.py"],
    max_concurrent=5
)

for path, content in files.items():
    print(f"{path}: {len(content)} bytes")
```

### get_rate_limit_status()

현재 GitHub API 레이트 제한 상태를 가져옵니다.

**반환값:** 레이트 제한 정보가 포함된 딕셔너리

**예제:**

```python
status = await client.get_rate_limit_status()
print(f"남은 요청: {status['remaining']}/{status['limit']}")
```

## 예외 처리

클라이언트는 다양한 오류 시나리오에 대해 특정 예외를 발생시킵니다:

```python
from src.github.exceptions import (
    GitHubAccessError,
    RateLimitError,
    RepositoryNotFoundError,
    AuthenticationError,
    FileNotFoundError
)

try:
    content = await client.fetch_file_content("owner/repo", "file.txt")
except RateLimitError as e:
    print(f"레이트 제한 초과. {e.retry_after}초 후 재시도")
except RepositoryNotFoundError as e:
    print(f"저장소를 찾을 수 없음: {e.repo_url}")
except AuthenticationError:
    print("인증 실패. 토큰을 확인하세요.")
except FileNotFoundError as e:
    print(f"파일을 찾을 수 없음: {e.file_path}")
except GitHubAccessError as e:
    print(f"GitHub 오류: {e.message}")
```

## 레이트 제한

GitHub API에는 레이트 제한이 있습니다:

- **인증 없음**: 시간당 60회 요청
- **인증 사용**: 시간당 5,000회 요청

클라이언트는 자동으로:

- 레이트 제한 오류 감지
- 재시도 정보 제공
- 레이트 제한 상태 로깅

## 재시도 로직

클라이언트는 재시도를 위한 지수 백오프를 구현합니다:

- 서버 오류(5xx) 시 재시도
- 레이트 제한 오류(429) 시 재시도
- 클라이언트 오류(4xx, 429 제외)는 재시도하지 않음
- 구성 가능한 최대 재시도 횟수 (기본값: 3)

## 모범 사례

1. **인증 사용** - 높은 레이트 제한을 위해
2. **컨텍스트 매니저 사용** - 자동 정리를 위해
3. **배치 작업** - 여러 파일을 가져올 때
4. **예외 처리** - 적절하게
5. **레이트 제한 모니터링** - 프로덕션 환경에서

## 완전한 예제

완전한 작동 예제는 `examples/github_client_example.py`를 참조하세요.
