# CacheManager 문서

## 개요

`CacheManager` 클래스는 GitHub API 응답과 파일 콘텐츠를 위한 TTL(Time-To-Live) 지원이 포함된 파일 시스템 기반 캐싱 솔루션을 제공합니다. 자주 액세스하는 데이터를 로컬에 저장하여 API 호출을 줄이고 성능을 향상시킵니다.

## 주요 기능

- **TTL 기반 만료**: 구성 가능한 유효 기간(Time-To-Live)을 기반으로 한 자동 캐시 무효화
- **파일 시스템 스토리지**: JSON 파일로 저장되는 영구 캐시
- **캐시 키 생성**: 저장소 URL과 파일 경로로부터 자동 키 생성
- **캐시 관리**: 특정 항목, 모든 항목 또는 만료된 항목 삭제
- **통계**: 캐시 사용량 및 성능에 대한 인사이트 제공
- **유니코드 지원**: 국제 문자가 포함된 콘텐츠 처리
- **오류 처리**: 손상된 캐시 파일의 우아한 처리

## 설치

CacheManager는 `src.github` 모듈의 일부입니다:

```python
from src.github import CacheManager
```

## 기본 사용법

### Cache Manager 초기화

```python
from src.github import CacheManager

# 기본 설정으로 캐시 매니저 생성
cache = CacheManager()

# 또는 캐시 디렉토리와 TTL 커스터마이징
cache = CacheManager(
    cache_dir=".cache",      # 캐시 디렉토리 경로
    default_ttl=3600         # 기본 TTL(초 단위) (1시간)
)
```

### 캐시 키 생성

```python
# 저장소 URL과 파일 경로로부터 키 생성
cache_key = cache.generate_cache_key(
    repo_url="https://github.com/owner/repo",
    file_path="path/to/file.cds"
)

# 저장소 URL만으로 키 생성
cache_key = cache.generate_cache_key(
    repo_url="https://github.com/owner/repo"
)
```

### 캐시에 콘텐츠 저장

```python
# 기본 TTL로 저장
cache.set_cached_content(
    key=cache_key,
    content="파일 콘텐츠 여기"
)

# 커스텀 TTL로 저장 (2시간)
cache.set_cached_content(
    key=cache_key,
    content="파일 콘텐츠 여기",
    ttl=7200
)
```

### 캐시에서 콘텐츠 조회

```python
# 캐시된 콘텐츠 가져오기 시도
content = cache.get_cached_content(cache_key)

if content:
    print("캐시 히트!")
    # 캐시된 콘텐츠 사용
else:
    print("캐시 미스")
    # 소스에서 가져와서 캐시에 저장
```

## GitHubClient와의 통합

CacheManager는 GitHubClient와 원활하게 작동하도록 설계되었습니다:

```python
import asyncio
from src.github import CacheManager, GitHubClient

async def fetch_with_cache(repo_url: str, file_path: str):
    cache = CacheManager(cache_dir=".cache", default_ttl=3600)

    # 캐시 키 생성
    cache_key = cache.generate_cache_key(repo_url, file_path)

    # 먼저 캐시 확인
    cached_content = cache.get_cached_content(cache_key)

    if cached_content:
        print("캐시된 콘텐츠 사용")
        return cached_content

    # 캐시 미스 - GitHub에서 가져오기
    async with GitHubClient() as github:
        content = await github.fetch_file_content(repo_url, file_path)

        # 캐시에 저장
        cache.set_cached_content(cache_key, content, ttl=3600)

        return content

# 실행
asyncio.run(fetch_with_cache(
    "https://github.com/SAP-samples/abap-platform-rap-workshops",
    "README.md"
))
```

## 캐시 관리

### 특정 항목 삭제

```python
# 특정 캐시 항목 삭제
cleared = cache.clear_cache(key=cache_key)
print(f"{cleared}개 항목 삭제됨")
```

### 모든 항목 삭제

```python
# 모든 캐시 항목 삭제
cleared = cache.clear_cache()
print(f"{cleared}개 항목 삭제됨")
```

### 만료된 항목 삭제

```python
# 만료된 항목만 제거
cleared = cache.clear_expired_cache()
print(f"{cleared}개 만료된 항목 삭제됨")
```

## 캐시 통계

캐시 사용량에 대한 인사이트 얻기:

```python
stats = cache.get_cache_stats()

print(f"전체 항목: {stats['total_entries']}")
print(f"유효 항목: {stats['valid_entries']}")
print(f"만료된 항목: {stats['expired_entries']}")
print(f"전체 크기: {stats['total_size_bytes']} bytes")
print(f"캐시 디렉토리: {stats['cache_dir']}")
```

## 캐시 키 생성

캐시 키는 정규화된 저장소 URL과 파일 경로의 SHA256 해시를 사용하여 생성됩니다:

```python
# 다음은 모두 동일한 키를 생성합니다 (URL 정규화)
key1 = cache.generate_cache_key("https://github.com/owner/repo")
key2 = cache.generate_cache_key("https://github.com/owner/repo/")
key3 = cache.generate_cache_key("https://github.com/owner/repo.git")

assert key1 == key2 == key3
```

## 캐시 파일 형식

캐시 파일은 다음 구조의 JSON으로 저장됩니다:

```json
{
  "content": "파일 콘텐츠 여기",
  "cached_at": 1234567890.123,
  "expires_at": 1234571490.123,
  "ttl": 3600
}
```

## 구성

### 캐시 디렉토리

기본적으로 캐시 파일은 `.cache/` 디렉토리에 저장됩니다. 다음과 같이 커스터마이징할 수 있습니다:

```python
cache = CacheManager(cache_dir="custom/cache/path")
```

### 기본 TTL

기본 TTL은 3600초(1시간)입니다. 초기화 시 커스터마이징:

```python
# 기본적으로 2시간 동안 캐시
cache = CacheManager(default_ttl=7200)

# 기본적으로 30분 동안 캐시
cache = CacheManager(default_ttl=1800)
```

### 항목별 TTL

특정 항목에 대해 기본 TTL 재정의:

```python
# 24시간 동안 캐시
cache.set_cached_content(key, content, ttl=86400)

# 5분 동안 캐시
cache.set_cached_content(key, content, ttl=300)
```

## 오류 처리

CacheManager는 오류를 우아하게 처리합니다:

- **손상된 캐시 파일**: 자동으로 삭제되고 로그에 기록됨
- **누락된 캐시 디렉토리**: 자동으로 생성됨
- **만료된 항목**: 액세스 시 자동으로 제거됨
- **I/O 오류**: 로그에 기록되지만 애플리케이션을 중단하지 않음

```python
# 캐시 작업이 실패하더라도 안전하게 사용 가능
content = cache.get_cached_content(key)
if content is None:
    # 캐시 미스 또는 오류 - 소스에서 가져오기
    content = fetch_from_source()
```

## 모범 사례

### 1. 적절한 TTL 값 사용

```python
# 단기 데이터 (5분)
cache.set_cached_content(key, content, ttl=300)

# 중기 데이터 (1시간) - 기본값
cache.set_cached_content(key, content, ttl=3600)

# 장기 데이터 (24시간)
cache.set_cached_content(key, content, ttl=86400)
```

### 2. 주기적인 캐시 정리

```python
import schedule

def cleanup_cache():
    cache = CacheManager()
    cleared = cache.clear_expired_cache()
    print(f"{cleared}개 만료된 항목 삭제됨")

# 매일 정리 실행
schedule.every().day.at("03:00").do(cleanup_cache)
```

### 3. 캐시 키 일관성

캐시 키 생성 시 항상 동일한 형식 사용:

```python
# 좋은 예 - 일관된 형식
key = cache.generate_cache_key(repo_url, file_path)

# 피해야 할 예 - 일관되지 않은 형식
key = f"{repo_url}:{file_path}"  # 이렇게 하지 마세요
```

### 4. 캐시 크기 모니터링

```python
stats = cache.get_cache_stats()

# 캐시가 너무 큰 경우 알림
if stats['total_size_bytes'] > 100_000_000:  # 100MB
    print("경고: 캐시 크기가 100MB를 초과했습니다")
    cache.clear_expired_cache()
```

## 성능 고려사항

### 캐시 히트율

캐시 효과 모니터링:

```python
cache_hits = 0
cache_misses = 0

content = cache.get_cached_content(key)
if content:
    cache_hits += 1
else:
    cache_misses += 1

hit_rate = cache_hits / (cache_hits + cache_misses)
print(f"캐시 히트율: {hit_rate:.2%}")
```

### 메모리 vs 디스크 트레이드오프

CacheManager는 디스크 스토리지를 사용하는데, 이는:

- ✓ 애플리케이션 재시작 후에도 지속됨
- ✓ 애플리케이션 메모리를 소비하지 않음
- ✗ 인메모리 캐시보다 느림
- ✗ 디스크 I/O가 필요함

고성능 시나리오의 경우 인메모리 캐시와 결합 고려:

```python
from functools import lru_cache

# 핫 데이터를 위한 인메모리 캐시
@lru_cache(maxsize=100)
def get_hot_content(key: str) -> str:
    # 디스크 캐시 확인
    return cache.get_cached_content(key)
```

## 예제

완전한 작동 예제는 `examples/cache_manager_example.py`를 참조하세요:

```bash
python examples/cache_manager_example.py
```

## API 레퍼런스

### CacheManager

#### `__init__(cache_dir: str = ".cache", default_ttl: int = 3600)`

캐시 매니저를 초기화합니다.

**매개변수:**

- `cache_dir`: 캐시 파일을 저장할 디렉토리
- `default_ttl`: 기본 유효 시간(초 단위)

#### `generate_cache_key(repo_url: str, file_path: str = "") -> str`

저장소 URL과 파일 경로로부터 캐시 키를 생성합니다.

**반환값:** 16진수 문자열로 된 SHA256 해시

#### `get_cached_content(key: str) -> Optional[str]`

키로 캐시된 콘텐츠를 조회합니다.

**반환값:** 캐시된 콘텐츠 또는 찾을 수 없거나 만료된 경우 None

#### `set_cached_content(key: str, content: str, ttl: Optional[int] = None) -> None`

TTL과 함께 콘텐츠를 캐시에 저장합니다.

**매개변수:**

- `key`: 캐시 키
- `content`: 캐시할 콘텐츠
- `ttl`: 유효 시간(초 단위) (지정되지 않은 경우 default_ttl 사용)

#### `clear_cache(key: Optional[str] = None) -> int`

캐시 항목을 삭제합니다.

**매개변수:**

- `key`: 삭제할 특정 캐시 키, 또는 모두 삭제하려면 None

**반환값:** 삭제된 항목 수

#### `clear_expired_cache() -> int`

모든 만료된 캐시 항목을 제거합니다.

**반환값:** 제거된 만료 항목 수

#### `get_cache_stats() -> dict`

캐시 통계를 가져옵니다.

**반환값:** 캐시 통계가 포함된 딕셔너리

## 문제 해결

### 캐시가 작동하지 않음

1. 캐시 디렉토리 권한 확인
2. TTL이 너무 짧지 않은지 확인
3. 디스크 공간 가용성 확인

### 캐시 파일이 너무 커짐

1. 기본 TTL 줄이기
2. 주기적 정리 실행: `cache.clear_expired_cache()`
3. 모든 캐시 삭제: `cache.clear_cache()`

### 손상된 캐시 파일

CacheManager는 다음과 같이 손상된 파일을 자동으로 처리합니다:

1. 오류 로깅
2. 손상된 파일 삭제
3. None 반환 (캐시 미스)

## 관련 문서

- [GitHubClient 문서](./github_client.md)
- [FileContentFetcher 문서](./file_fetcher.md)
