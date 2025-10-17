# FileContentFetcher 문서

## 개요

`FileContentFetcher` 클래스는 GitHub 저장소에서 SAP RAP 관련 파일을 효율적으로 가져오고 필터링합니다. 대용량 저장소에 최적화되어 있으며 다양한 파일 타입의 카테고리화와 함께 배치 작업을 지원합니다.

## 주요 기능

- **확장자 기반 필터링**: 확장자별 파일 필터링 (.cds, .abap, .md 등)
- **RAP 전용 카테고리화**: CDS 뷰, 동작 정의, 서비스 정의 등으로 파일 자동 분류
- **효율적인 배치 가져오기**: 구성 가능한 제한으로 여러 파일을 동시에 가져오기
- **크기 제한**: 메모리 문제를 방지하기 위해 최대 크기를 초과하는 파일 건너뛰기
- **대용량 저장소 지원**: 수천 개의 파일이 있는 저장소를 효율적으로 처리

## 설치

`FileContentFetcher`는 `src.github` 모듈의 일부입니다:

```python
from src.github import GitHubClient, FileContentFetcher
```

## 기본 사용법

### Fetcher 초기화

```python
import asyncio
from src.github import GitHubClient, FileContentFetcher

async def main():
    # GitHub 클라이언트 생성
    async with GitHubClient(token="your_github_token") as client:
        # 파일 fetcher 생성
        fetcher = FileContentFetcher(
            github_client=client,
            max_file_size=1024 * 1024,  # 1MB
            max_concurrent=10,
        )

        # fetcher 사용...

asyncio.run(main())
```

### RAP 파일 가져오기

메인 메서드 `fetch_rap_files()`는 모든 RAP 관련 파일을 가져오고 분류합니다:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=True,
)

# 분류된 파일 액세스
print(f"CDS 파일: {len(rap_files['cds_files'])}")
print(f"동작 파일: {len(rap_files['behavior_files'])}")
print(f"서비스 파일: {len(rap_files['service_files'])}")
```

### 확장자별 파일 필터링

커스텀 필터링을 위해 `filter_by_extension()` 사용:

```python
# 저장소에서 모든 파일 가져오기
all_files = await client.fetch_repository_tree(
    repo_url="https://github.com/owner/repo",
    branch="main",
    recursive=True,
)

# CDS 파일만 필터링
cds_files = fetcher.filter_by_extension(all_files, [".cds", ".asddls"])

# 마크다운 파일 필터링
md_files = fetcher.filter_by_extension(all_files, [".md"])
```

## API 레퍼런스

### 클래스: FileContentFetcher

#### 생성자

```python
FileContentFetcher(
    github_client: GitHubClient,
    max_file_size: int = 1024 * 1024,
    max_concurrent: int = 10,
)
```

**매개변수:**

- `github_client`: API 작업을 위한 GitHubClient 인스턴스
- `max_file_size`: 가져올 최대 파일 크기(바이트 단위) (기본값: 1MB)
- `max_concurrent`: 최대 동시 파일 가져오기 수 (기본값: 10)

#### 메서드: fetch_rap_files

```python
async def fetch_rap_files(
    repo_url: str,
    branch: str = "main",
    include_content: bool = True,
) -> Dict[str, List[Dict]]
```

저장소에서 RAP 관련 파일을 가져오고 분류합니다.

**매개변수:**

- `repo_url`: GitHub 저장소 URL
- `branch`: 가져올 브랜치 이름 (기본값: "main")
- `include_content`: 파일 콘텐츠를 가져올지 여부 (기본값: True)

**반환값:**

분류된 파일이 포함된 딕셔너리:

```python
{
    "cds_files": [
        {
            "path": "src/view.cds",
            "type": "blob",
            "size": 1234,
            "sha": "abc123",
            "content": "..."  # include_content=True인 경우
        },
        ...
    ],
    "behavior_files": [...],
    "service_files": [...],
    "metadata_files": [...],
    "abap_files": [...],
    "documentation": [...],
}
```

**파일 카테고리:**

| 카테고리           | 확장자             | 설명                   |
| ------------------ | ------------------ | ---------------------- |
| `cds_files`        | `.cds`, `.asddls`  | CDS 뷰 정의            |
| `behavior_files`   | `.asddbdef`        | 동작 정의              |
| `service_files`    | `.asdsrvd`         | 서비스 정의            |
| `metadata_files`   | `.asdmex`          | 메타데이터 확장        |
| `abap_files`       | `.abap`            | ABAP 코드 파일         |
| `documentation`    | `.md`              | 마크다운 문서          |

#### 메서드: filter_by_extension

```python
def filter_by_extension(
    files: List[Dict],
    extensions: List[str],
) -> List[Dict]
```

확장자별로 파일을 필터링합니다.

**매개변수:**

- `files`: 저장소 트리의 파일 객체 목록
- `extensions`: 필터링할 확장자 목록 (예: `[".cds", ".abap"]`)

**반환값:**

필터링된 파일 객체 목록.

**기능:**

- 대소문자 구분 없는 매칭
- 앞에 점이 있거나 없는 확장자 모두 허용
- 디렉토리 제외 (blob 타입만 반환)
- `max_file_size` 제한 준수

## 예제

### 예제 1: 메타데이터만 가져오기 (빠름)

파일 콘텐츠를 다운로드하지 않고 빠른 분석을 위해:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=False,  # 콘텐츠 가져오지 않음
)

# 파일 구조 분석
for category, files in rap_files.items():
    print(f"{category}: {len(files)}개 파일")
    for file_obj in files[:3]:
        print(f"  - {file_obj['path']} ({file_obj['size']} bytes)")
```

### 예제 2: 분석을 위해 콘텐츠와 함께 가져오기

상세한 패턴 분석을 위해:

```python
rap_files = await fetcher.fetch_rap_files(
    repo_url="https://github.com/SAP-samples/abap-platform-rap-workshops",
    branch="main",
    include_content=True,
)

# CDS 뷰 콘텐츠 분석
for cds_file in rap_files["cds_files"]:
    content = cds_file.get("content", "")
    if "@UI" in content:
        print(f"UI 어노테이션 발견: {cds_file['path']}")
```

### 예제 3: 커스텀 필터링

특정 파일 타입 필터링:

```python
# 모든 파일 가져오기
all_files = await client.fetch_repository_tree(
    repo_url="https://github.com/owner/repo",
    recursive=True,
)

# 문서만 필터링
docs = fetcher.filter_by_extension(all_files, [".md", ".txt"])

# CDS 관련 파일만 필터링
cds_files = fetcher.filter_by_extension(
    all_files,
    [".cds", ".asddls", ".asddbdef"]
)
```

### 예제 4: 대용량 저장소 처리

대용량 저장소의 경우 설정 조정:

```python
# 커스텀 제한으로 fetcher 생성
fetcher = FileContentFetcher(
    github_client=client,
    max_file_size=512 * 1024,  # 512KB 제한
    max_concurrent=20,  # 더 많은 동시 요청
)

# 먼저 콘텐츠 없이 가져와서 무엇이 있는지 확인
metadata = await fetcher.fetch_rap_files(
    repo_url="https://github.com/large/repo",
    include_content=False,
)

# 그 다음 특정 카테고리에 대해서만 콘텐츠 가져오기
if len(metadata["cds_files"]) < 100:
    # 파일 수가 합리적인 경우에만 콘텐츠 가져오기
    full_data = await fetcher.fetch_rap_files(
        repo_url="https://github.com/large/repo",
        include_content=True,
    )
```

## 성능 고려사항

### 파일 크기 제한

`max_file_size`를 초과하는 파일은 경고 로그와 함께 자동으로 건너뜁니다:

```python
# 필요에 따라 적절한 크기 제한 설정
fetcher = FileContentFetcher(
    github_client=client,
    max_file_size=2 * 1024 * 1024,  # 2MB
)
```

### 동시 가져오기

레이트 제한 및 네트워크에 따라 `max_concurrent` 조정:

```python
# 보수적 (레이트 제한 시나리오에 적합)
fetcher = FileContentFetcher(client, max_concurrent=5)

# 공격적 (인증 및 좋은 네트워크 환경에 적합)
fetcher = FileContentFetcher(client, max_concurrent=20)
```

### 2단계 가져오기

대용량 저장소의 경우 2단계 접근 방식 사용:

1. **1단계**: 메타데이터만 가져오기 (`include_content=False`)
2. **2단계**: 특정 파일에 대해서만 선택적으로 콘텐츠 가져오기

```python
# 1단계: 파일 목록 가져오기
metadata = await fetcher.fetch_rap_files(
    repo_url=repo_url,
    include_content=False,
)

# 2단계: 특정 파일에 대한 콘텐츠 가져오기
important_files = [
    f["path"] for f in metadata["cds_files"]
    if "consumption" in f["path"].lower()
]

contents = await client.fetch_multiple_files(
    repo_url=repo_url,
    file_paths=important_files,
)
```

## 오류 처리

Fetcher는 오류를 우아하게 처리합니다:

```python
try:
    rap_files = await fetcher.fetch_rap_files(
        repo_url="https://github.com/owner/repo",
    )
except RepositoryNotFoundError:
    print("저장소를 찾을 수 없거나 액세스할 수 없습니다")
except RateLimitError as e:
    print(f"레이트 제한 초과. {e.retry_after}초 후 재시도")
except GitHubAccessError as e:
    print(f"GitHub API 오류: {e}")
```

### 부분 실패

콘텐츠를 가져올 때 개별 파일 실패가 전체 작업을 중단시키지 않습니다:

```python
# 일부 파일이 가져오기에 실패하더라도 다른 파일은 성공함
rap_files = await fetcher.fetch_rap_files(
    repo_url=repo_url,
    include_content=True,
)

# 어떤 파일에 콘텐츠가 있는지 확인
for file_obj in rap_files["cds_files"]:
    if "content" in file_obj:
        print(f"✓ {file_obj['path']}")
    else:
        print(f"✗ {file_obj['path']} (가져오기 실패)")
```

## 로깅

Fetcher는 디버깅을 위한 구조화된 로깅을 사용합니다:

```python
import structlog

# fetcher 작업을 보기 위한 로깅 구성
structlog.configure(
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

# 이제 fetcher 작업이 로그에 기록됨
rap_files = await fetcher.fetch_rap_files(repo_url=repo_url)
```

로그 이벤트 포함:

- `file_content_fetcher_initialized`: Fetcher 생성됨
- `fetching_rap_files`: 가져오기 작업 시작
- `repository_tree_fetched`: 트리 검색됨
- `rap_files_filtered`: 확장자별로 파일 필터링됨
- `file_category_count`: 카테고리별 파일 수
- `fetching_content_for_files`: 콘텐츠 가져오기 시작
- `file_contents_fetched`: 콘텐츠 가져오기 완료
- `file_too_large_skipped`: 크기로 인해 파일 건너뜀

## 참고

- [GitHubClient 문서](./github_client.md)
- [예제](../examples/file_fetcher_example.py)
- [테스트](../tests/test_file_fetcher.py)
