# 설계 문서

## 개요

SAP RAP 패턴 분석기는 Python 기반의 MCP (Model Context Protocol) 서버로 구현됩니다. 이 서버는 GitHub 저장소에서 SAP RAP 코드를 가져와 분석하고, 패턴을 추출하며, 표준 가이드를 생성하는 기능을 제공합니다. FastMCP 프레임워크를 사용하여 MCP 도구를 쉽게 정의하고 노출할 수 있습니다.

## 아키텍처

### 시스템 구성요소

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP 클라이언트 (Kiro)                      │
└────────────────────┬────────────────────────────────────────┘
                     │ MCP Protocol
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              SAP RAP Pattern Analyzer MCP Server            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              MCP Tools Layer                         │   │
│  │  - analyze_official_guide                            │   │
│  │  - analyze_custom_project                            │   │
│  │  - analyze_fiori_patterns                            │   │
│  │  - generate_standards_guide                          │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Pattern Analysis Engine                    │   │
│  │  - CDS View Analyzer                                 │   │
│  │  - Behavior Definition Analyzer                      │   │
│  │  - Service Definition Analyzer                       │   │
│  │  - UI Annotation Analyzer                            │   │
│  │  - Naming Convention Detector                        │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Repository Access Layer                    │   │
│  │  - GitHub API Client                                 │   │
│  │  - File Content Fetcher                              │   │
│  │  - Cache Manager                                     │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Report Generation Layer                    │   │
│  │  - Pattern Report Generator                          │   │
│  │  - Standards Guide Compiler                          │   │
│  │  - Markdown Formatter                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                    External Services                         │
│  - GitHub API                                                │
│  - Local File System (캐시)                                  │
└─────────────────────────────────────────────────────────────┘
```

### 기술 스택

- **언어**: Python 3.10+
- **MCP 프레임워크**: FastMCP
- **HTTP 클라이언트**: httpx (비동기 지원)
- **GitHub API**: PyGithub 또는 직접 REST API 호출
- **파싱**: 정규표현식 + 커스텀 파서
- **구성 관리**: python-dotenv, pydantic
- **로깅**: structlog

## 컴포넌트 및 인터페이스

### 1. MCP Tools Layer

MCP 프로토콜을 통해 노출되는 도구들입니다.

#### Tool: analyze_official_guide

**입력 매개변수:**
```python
{
    "repository_url": str,  # GitHub 저장소 URL
    "branch": str = "main"  # 분석할 브랜치 (선택사항)
}
```

**출력:**
```python
{
    "status": "success" | "error",
    "patterns": {
        "cds_views": [...],
        "behavior_definitions": [...],
        "service_definitions": [...],
        "annotations": [...]
    },
    "summary": {
        "total_files": int,
        "patterns_found": int,
        "categories": [...]
    },
    "error": str | None
}
```

#### Tool: analyze_custom_project

**입력 매개변수:**
```python
{
    "repository_url": str,
    "branch": str = "main",
    "compare_with_official": bool = True
}
```

**출력:**
```python
{
    "status": "success" | "error",
    "patterns": {...},
    "naming_conventions": {...},
    "deviations": [...],  # 공식 패턴과의 차이점
    "recommendations": [...],
    "error": str | None
}
```

#### Tool: analyze_fiori_patterns

**입력 매개변수:**
```python
{
    "repository_url": str,
    "feature_docs": List[str] = []  # 특정 문서 URL 목록
}
```

**출력:**
```python
{
    "status": "success" | "error",
    "ui_patterns": {
        "list_report": [...],
        "object_page": [...],
        "header_patterns": [...],
        "content_patterns": [...]
    },
    "annotation_reference": {...},
    "error": str | None
}
```

#### Tool: generate_standards_guide

**입력 매개변수:**
```python
{
    "include_official": bool = True,
    "include_custom": bool = True,
    "include_fiori": bool = True,
    "output_format": "markdown" | "json" = "markdown"
}
```

**출력:**
```python
{
    "status": "success" | "error",
    "guide_content": str,  # 마크다운 또는 JSON 형식
    "sections": [...],
    "error": str | None
}
```

### 2. Pattern Analysis Engine

각 SAP RAP 아티팩트 유형에 대한 분석기를 제공합니다.

#### CDSViewAnalyzer

```python
class CDSViewAnalyzer:
    def analyze(self, file_content: str) -> Dict:
        """CDS 뷰 파일을 분석하여 패턴 추출"""
        return {
            "entity_name": str,
            "annotations": List[Dict],
            "associations": List[Dict],
            "fields": List[Dict],
            "naming_pattern": str
        }
    
    def extract_annotations(self, content: str) -> List[Dict]:
        """어노테이션 추출 (@UI, @ObjectModel 등)"""
        pass
    
    def extract_associations(self, content: str) -> List[Dict]:
        """연관관계 추출"""
        pass
```

#### BehaviorDefinitionAnalyzer

```python
class BehaviorDefinitionAnalyzer:
    def analyze(self, file_content: str) -> Dict:
        """동작 정의 파일 분석"""
        return {
            "entity_name": str,
            "behavior_type": "managed" | "unmanaged",
            "actions": List[Dict],
            "validations": List[Dict],
            "determinations": List[Dict],
            "features": List[str]
        }
```

#### UIAnnotationAnalyzer

```python
class UIAnnotationAnalyzer:
    def analyze(self, file_content: str) -> Dict:
        """UI 어노테이션 분석"""
        return {
            "ui_line_items": List[Dict],
            "ui_field_groups": List[Dict],
            "ui_facets": List[Dict],
            "ui_header_info": Dict,
            "patterns": List[str]
        }
```

#### NamingConventionDetector

```python
class NamingConventionDetector:
    def detect_patterns(self, files: List[Dict]) -> Dict:
        """명명 규칙 패턴 감지"""
        return {
            "entity_prefix": str,
            "view_naming": str,
            "field_naming": str,
            "consistency_score": float
        }
```

### 3. Repository Access Layer

GitHub 저장소에 접근하고 파일을 가져오는 계층입니다.

#### GitHubClient

```python
class GitHubClient:
    def __init__(self, token: Optional[str] = None):
        self.token = token
        self.client = httpx.AsyncClient()
    
    async def fetch_repository_tree(
        self, 
        repo_url: str, 
        branch: str = "main"
    ) -> List[Dict]:
        """저장소의 파일 트리 가져오기"""
        pass
    
    async def fetch_file_content(
        self, 
        repo_url: str, 
        file_path: str, 
        branch: str = "main"
    ) -> str:
        """특정 파일 내용 가져오기"""
        pass
    
    async def fetch_multiple_files(
        self, 
        repo_url: str, 
        file_paths: List[str], 
        branch: str = "main"
    ) -> Dict[str, str]:
        """여러 파일 동시 가져오기"""
        pass
```

#### FileContentFetcher

```python
class FileContentFetcher:
    def __init__(self, github_client: GitHubClient):
        self.github_client = github_client
    
    async def fetch_rap_files(
        self, 
        repo_url: str, 
        branch: str = "main"
    ) -> Dict[str, List[Dict]]:
        """RAP 관련 파일만 필터링하여 가져오기"""
        return {
            "cds_files": [...],
            "behavior_files": [...],
            "service_files": [...],
            "metadata_files": [...]
        }
    
    def filter_by_extension(
        self, 
        files: List[Dict], 
        extensions: List[str]
    ) -> List[Dict]:
        """확장자로 파일 필터링"""
        pass
```

#### CacheManager

```python
class CacheManager:
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = cache_dir
    
    def get_cached_content(self, key: str) -> Optional[str]:
        """캐시된 콘텐츠 가져오기"""
        pass
    
    def set_cached_content(self, key: str, content: str, ttl: int = 3600):
        """콘텐츠 캐시에 저장"""
        pass
    
    def generate_cache_key(self, repo_url: str, file_path: str) -> str:
        """캐시 키 생성"""
        pass
```

### 4. Report Generation Layer

분석 결과를 보고서로 생성하는 계층입니다.

#### PatternReportGenerator

```python
class PatternReportGenerator:
    def generate_report(self, analysis_results: Dict) -> str:
        """분석 결과를 마크다운 보고서로 생성"""
        pass
    
    def format_pattern_section(self, patterns: List[Dict]) -> str:
        """패턴 섹션 포맷팅"""
        pass
    
    def add_code_examples(self, pattern: Dict) -> str:
        """코드 예제 추가"""
        pass
```

#### StandardsGuideCompiler

```python
class StandardsGuideCompiler:
    def compile_guide(
        self, 
        official_patterns: Dict,
        custom_patterns: Dict,
        fiori_patterns: Dict
    ) -> str:
        """종합 표준 가이드 컴파일"""
        pass
    
    def create_naming_conventions_section(self, patterns: Dict) -> str:
        """명명 규칙 섹션 생성"""
        pass
    
    def create_pattern_catalog(self, patterns: Dict) -> str:
        """패턴 카탈로그 생성"""
        pass
    
    def highlight_best_practices(self, patterns: Dict) -> str:
        """베스트 프랙티스 강조"""
        pass
```

## 데이터 모델

### Pattern 모델

```python
from pydantic import BaseModel
from typing import List, Optional, Dict

class Annotation(BaseModel):
    name: str
    value: Optional[str]
    parameters: Dict[str, str] = {}

class CDSViewPattern(BaseModel):
    file_path: str
    entity_name: str
    view_type: str  # "basic", "composite", "consumption"
    annotations: List[Annotation]
    associations: List[Dict]
    fields: List[Dict]
    naming_convention: str

class BehaviorPattern(BaseModel):
    file_path: str
    entity_name: str
    behavior_type: str  # "managed", "unmanaged"
    actions: List[Dict]
    validations: List[Dict]
    determinations: List[Dict]
    features: List[str]

class UIAnnotationPattern(BaseModel):
    file_path: str
    entity_name: str
    line_items: List[Dict]
    field_groups: List[Dict]
    facets: List[Dict]
    header_info: Optional[Dict]

class AnalysisResult(BaseModel):
    repository_url: str
    branch: str
    analyzed_at: str
    cds_patterns: List[CDSViewPattern]
    behavior_patterns: List[BehaviorPattern]
    ui_patterns: List[UIAnnotationPattern]
    naming_conventions: Dict
    summary: Dict
```

### Configuration 모델

```python
class ServerConfig(BaseModel):
    github_token: Optional[str] = None
    cache_enabled: bool = True
    cache_ttl: int = 3600
    max_file_size: int = 1024 * 1024  # 1MB
    analysis_depth: str = "full"  # "full", "basic"
    output_format: str = "markdown"
    log_level: str = "INFO"
```

## 오류 처리

### 오류 유형

1. **GitHubAccessError**: GitHub API 접근 실패
2. **RateLimitError**: API 속도 제한 초과
3. **ParseError**: 파일 파싱 실패
4. **ValidationError**: 입력 매개변수 검증 실패
5. **CacheError**: 캐시 작업 실패

### 오류 처리 전략

```python
class ErrorHandler:
    @staticmethod
    def handle_github_error(error: Exception) -> Dict:
        """GitHub 관련 오류 처리"""
        if isinstance(error, RateLimitError):
            return {
                "status": "error",
                "error": "GitHub API 속도 제한 초과",
                "retry_after": error.retry_after,
                "suggestion": "잠시 후 다시 시도하거나 GitHub 토큰을 설정하세요"
            }
        # 기타 오류 처리...
    
    @staticmethod
    def handle_parse_error(file_path: str, error: Exception) -> Dict:
        """파싱 오류 처리"""
        return {
            "status": "warning",
            "file": file_path,
            "error": f"파일 파싱 실패: {str(error)}",
            "suggestion": "파일 형식을 확인하세요"
        }
```

## 테스트 전략

### 단위 테스트

- 각 분석기 컴포넌트 테스트 (CDSViewAnalyzer, BehaviorDefinitionAnalyzer 등)
- GitHub 클라이언트 테스트 (모의 응답 사용)
- 패턴 추출 로직 테스트
- 명명 규칙 감지 테스트

### 통합 테스트

- MCP 도구 엔드투엔드 테스트
- 실제 GitHub 저장소 분석 테스트 (테스트 저장소 사용)
- 보고서 생성 테스트
- 캐시 동작 테스트

### 테스트 데이터

```python
# tests/fixtures/sample_cds_view.cds
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define root view entity ZI_TRAVEL_M
  as select from /dmo/travel as Travel
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
{
  key travel_id as TravelID,
      agency_id as AgencyID,
      customer_id as CustomerID,
      // ...
      _Agency
}
```

## 배포 및 설정

### 프로젝트 구조

```
sap-rap-pattern-analyzer/
├── src/
│   ├── __init__.py
│   ├── server.py              # MCP 서버 진입점
│   ├── config.py              # 구성 관리
│   ├── tools/                 # MCP 도구 정의
│   │   ├── __init__.py
│   │   ├── analyze_official.py
│   │   ├── analyze_custom.py
│   │   ├── analyze_fiori.py
│   │   └── generate_guide.py
│   ├── analyzers/             # 패턴 분석기
│   │   ├── __init__.py
│   │   ├── cds_analyzer.py
│   │   ├── behavior_analyzer.py
│   │   ├── ui_analyzer.py
│   │   └── naming_detector.py
│   ├── github/                # GitHub 접근
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── fetcher.py
│   │   └── cache.py
│   └── reports/               # 보고서 생성
│       ├── __init__.py
│       ├── pattern_report.py
│       └── standards_guide.py
├── tests/
│   ├── __init__.py
│   ├── test_analyzers.py
│   ├── test_github_client.py
│   └── fixtures/
├── .env.example
├── pyproject.toml
├── README.md
└── requirements.txt
```

### 설치 및 실행

#### 1. 의존성 설치

```bash
pip install fastmcp httpx pydantic python-dotenv structlog
```

#### 2. 환경 변수 설정

`.env` 파일 생성:
```
GITHUB_TOKEN=your_github_token_here
CACHE_ENABLED=true
CACHE_TTL=3600
LOG_LEVEL=INFO
```

#### 3. MCP 서버 실행

```bash
# 개발 모드
python -m src.server

# 또는 FastMCP CLI 사용
fastmcp run src.server:mcp
```

#### 4. Kiro에서 MCP 서버 구성

`.kiro/settings/mcp.json`:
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

## 성능 고려사항

### 캐싱 전략

- GitHub API 응답 캐싱 (기본 1시간)
- 분석 결과 캐싱
- 파일 내용 캐싱

### 비동기 처리

- httpx를 사용한 비동기 HTTP 요청
- 여러 파일 동시 가져오기
- 병렬 패턴 분석

### 메모리 관리

- 대용량 파일 스트리밍 처리
- 파일 크기 제한 (기본 1MB)
- 분석 결과 페이지네이션

## 보안 고려사항

- GitHub 토큰 안전한 저장 (.env 파일, 환경 변수)
- API 키 노출 방지
- 입력 검증 (URL, 파일 경로)
- 속도 제한 준수
