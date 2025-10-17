# 설계 문서

## 개요

SAP RAP 패턴 분석기는 Python 기반의 MCP (Model Context Protocol) 서버로 구현됩니다. 이 서버는 GitHub 저장소에서 SAP RAP 코드를 가져와 분석하고, 패턴을 추출하며, 표준 가이드를 생성하는 기능을 제공합니다. 또한 비즈니스 요구사항을 입력받아 테이블 설계부터 CDS 뷰, Behavior Definition, Service Definition, Service Binding까지 전체 RAP 프로그램 코드를 자동 생성하는 기능을 제공합니다. FastMCP 프레임워크를 사용하여 MCP 도구를 쉽게 정의하고 노출할 수 있습니다.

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
│  │  [분석 도구]                                          │   │
│  │  - analyze_official_guide                            │   │
│  │  - analyze_custom_project                            │   │
│  │  - analyze_fiori_patterns                            │   │
│  │  - generate_standards_guide                          │   │
│  │  [생성 도구]                                          │   │
│  │  - generate_table_design                             │   │
│  │  - generate_cds_views                                │   │
│  │  - generate_behavior_definition                      │   │
│  │  - generate_behavior_implementation                  │   │
│  │  - generate_service_definition                       │   │
│  │  - generate_service_binding                          │   │
│  │  - generate_full_rap_program                         │   │
│  │  - validate_generated_code                           │   │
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
│  │           Code Generation Engine                     │   │
│  │  - Requirements Parser                               │   │
│  │  - Table Designer                                    │   │
│  │  - CDS View Generator                                │   │
│  │  - Behavior Generator                                │   │
│  │  - Service Generator                                 │   │
│  │  - Code Validator                                    │   │
│  │  - Template Manager                                  │   │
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
│  - Pattern Knowledge Base (분석된 패턴 저장소)               │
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

#### Tool: generate_table_design

**입력 매개변수:**

```python
{
    "requirements": str,  # 비즈니스 요구사항 (자연어)
    "naming_prefix": str = "Z",  # 테이블 이름 접두사
    "include_audit_fields": bool = True  # 감사 필드 포함 여부
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "tables": [
        {
            "table_name": str,
            "description": str,
            "fields": [
                {
                    "field_name": str,
                    "data_type": str,
                    "length": int,
                    "is_key": bool,
                    "description": str
                }
            ],
            "relationships": [...]
        }
    ],
    "ddl_code": str,  # DDL 스타일 테이블 정의
    "error": str | None
}
```

#### Tool: generate_cds_views

**입력 매개변수:**

```python
{
    "table_design": Dict,  # generate_table_design 출력
    "view_type": "interface" | "consumption" | "both" = "both",
    "include_ui_annotations": bool = True,
    "include_value_help": bool = True
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "views": [
        {
            "view_name": str,
            "view_type": str,
            "code": str,  # CDS 뷰 코드
            "dependencies": [...]
        }
    ],
    "error": str | None
}
```

#### Tool: generate_behavior_definition

**입력 매개변수:**

```python
{
    "cds_view": Dict,  # CDS 뷰 정보
    "scenario": "managed" | "unmanaged" = "managed",
    "include_validations": bool = True,
    "include_determinations": bool = True,
    "include_actions": List[str] = []  # 예: ["approve", "reject"]
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "behavior_definition": {
        "code": str,  # Behavior Definition 코드
        "validations": [...],
        "determinations": [...],
        "actions": [...]
    },
    "error": str | None
}
```

#### Tool: generate_behavior_implementation

**입력 매개변수:**

```python
{
    "behavior_definition": Dict,  # Behavior Definition 정보
    "include_method_implementations": bool = True
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "implementation": {
        "class_name": str,
        "code": str,  # ABAP 클래스 코드
        "methods": [
            {
                "method_name": str,
                "code": str,
                "description": str
            }
        ]
    },
    "error": str | None
}
```

#### Tool: generate_service_definition

**입력 매개변수:**

```python
{
    "cds_views": List[Dict],  # CDS 뷰 목록
    "service_name": str,
    "expose_associations": bool = True
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "service_definition": {
        "service_name": str,
        "code": str,  # Service Definition 코드
        "exposed_entities": [...]
    },
    "error": str | None
}
```

#### Tool: generate_service_binding

**입력 매개변수:**

```python
{
    "service_definition": Dict,
    "binding_type": "odata_v2_ui" | "odata_v4_ui" | "odata_v2_web_api" | "odata_v4_web_api",
    "app_type": "list_report" | "object_page" | "freestyle" = "list_report"
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "service_binding": {
        "binding_name": str,
        "binding_type": str,
        "code": str,  # Service Binding 정의
        "activation_ready": bool
    },
    "error": str | None
}
```

#### Tool: generate_full_rap_program

**입력 매개변수:**

```python
{
    "requirements": str,  # 비즈니스 요구사항
    "naming_prefix": str = "Z",
    "scenario": "managed" | "unmanaged" = "managed",
    "binding_type": "odata_v2_ui" | "odata_v4_ui" = "odata_v4_ui",
    "include_validations": bool = True,
    "include_actions": List[str] = []
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "rap_program": {
        "project_name": str,
        "artifacts": {
            "tables": [...],
            "cds_views": [...],
            "behavior_definition": {...},
            "behavior_implementation": {...},
            "service_definition": {...},
            "service_binding": {...}
        },
        "deployment_guide": str,
        "test_guide": str
    },
    "error": str | None
}
```

#### Tool: validate_generated_code

**입력 매개변수:**

```python
{
    "code": str,  # 생성된 코드
    "code_type": "cds" | "behavior" | "service",
    "check_best_practices": bool = True
}
```

**출력:**

```python
{
    "status": "success" | "error",
    "validation_result": {
        "is_valid": bool,
        "quality_score": float,  # 0-100
        "issues": [
            {
                "severity": "error" | "warning" | "info",
                "message": str,
                "line": int,
                "suggestion": str
            }
        ],
        "best_practices_compliance": {...}
    },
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

### 2-1. Code Generation Engine

비즈니스 요구사항을 기반으로 RAP 코드를 생성하는 엔진입니다.

#### RequirementsParser

```python
class RequirementsParser:
    def parse(self, requirements: str) -> Dict:
        """자연어 요구사항을 구조화된 데이터로 파싱"""
        return {
            "entities": [
                {
                    "name": str,
                    "description": str,
                    "attributes": List[Dict],
                    "relationships": List[Dict]
                }
            ],
            "business_rules": [...],
            "ui_requirements": [...]
        }

    def extract_entities(self, text: str) -> List[Dict]:
        """엔티티 추출 (예: 공통코드, 코드그룹)"""
        pass

    def extract_attributes(self, entity_text: str) -> List[Dict]:
        """속성 추출 (예: 코드, 코드명, 설명)"""
        pass

    def infer_data_types(self, attribute: Dict) -> str:
        """속성에 적합한 ABAP 데이터 타입 추론"""
        pass
```

#### TableDesigner

```python
class TableDesigner:
    def __init__(self, patterns: Dict):
        self.patterns = patterns  # 분석된 패턴

    def design_tables(
        self,
        entities: List[Dict],
        naming_prefix: str = "Z"
    ) -> List[Dict]:
        """엔티티를 기반으로 테이블 설계"""
        return [
            {
                "table_name": str,
                "description": str,
                "fields": [...],
                "keys": [...],
                "indexes": [...]
            }
        ]

    def generate_table_name(self, entity_name: str, prefix: str) -> str:
        """SAP 명명 규칙에 따른 테이블 이름 생성"""
        pass

    def add_standard_fields(self, fields: List[Dict]) -> List[Dict]:
        """표준 필드 추가 (client, created_by, created_at 등)"""
        pass

    def generate_ddl_code(self, table_design: Dict) -> str:
        """DDL 스타일 테이블 정의 코드 생성"""
        pass
```

#### CDSViewGenerator

```python
class CDSViewGenerator:
    def __init__(self, patterns: Dict, templates: Dict):
        self.patterns = patterns
        self.templates = templates

    def generate_interface_view(self, table_design: Dict) -> Dict:
        """Interface 뷰 생성 (ZI_*)"""
        return {
            "view_name": str,
            "code": str,
            "annotations": [...]
        }

    def generate_consumption_view(
        self,
        interface_view: Dict,
        ui_requirements: Dict
    ) -> Dict:
        """Consumption 뷰 생성 (ZC_*) with UI annotations"""
        return {
            "view_name": str,
            "code": str,
            "ui_annotations": [...]
        }

    def add_associations(
        self,
        view_code: str,
        relationships: List[Dict]
    ) -> str:
        """Association 추가"""
        pass

    def add_value_help(self, view_code: str, field: Dict) -> str:
        """Value Help 어노테이션 추가"""
        pass
```

#### BehaviorGenerator

```python
class BehaviorGenerator:
    def __init__(self, patterns: Dict, templates: Dict):
        self.patterns = patterns
        self.templates = templates

    def generate_behavior_definition(
        self,
        cds_view: Dict,
        scenario: str = "managed",
        options: Dict = {}
    ) -> Dict:
        """Behavior Definition 생성"""
        return {
            "code": str,
            "validations": [...],
            "determinations": [...],
            "actions": [...],
            "implementation_class": str
        }

    def generate_behavior_implementation(
        self,
        behavior_def: Dict
    ) -> Dict:
        """Behavior Implementation 클래스 생성"""
        return {
            "class_name": str,
            "code": str,
            "methods": [
                {
                    "name": str,
                    "signature": str,
                    "implementation": str,
                    "description": str
                }
            ]
        }

    def generate_validation_method(
        self,
        validation: Dict
    ) -> str:
        """Validation 메소드 구현 생성"""
        pass

    def generate_determination_method(
        self,
        determination: Dict
    ) -> str:
        """Determination 메소드 구현 생성"""
        pass

    def generate_action_method(
        self,
        action: Dict
    ) -> str:
        """Action 메소드 구현 생성"""
        pass

    def generate_early_numbering(self, entity: Dict) -> str:
        """Early Numbering 구현 생성"""
        pass
```

#### ServiceGenerator

```python
class ServiceGenerator:
    def __init__(self, patterns: Dict, templates: Dict):
        self.patterns = patterns
        self.templates = templates

    def generate_service_definition(
        self,
        cds_views: List[Dict],
        service_name: str
    ) -> Dict:
        """Service Definition 생성"""
        return {
            "service_name": str,
            "code": str,
            "exposed_entities": [...]
        }

    def generate_service_binding(
        self,
        service_def: Dict,
        binding_type: str,
        app_type: str = "list_report"
    ) -> Dict:
        """Service Binding 생성"""
        return {
            "binding_name": str,
            "binding_type": str,
            "code": str,
            "metadata": {...}
        }
```

#### CodeValidator

```python
class CodeValidator:
    def __init__(self, patterns: Dict):
        self.patterns = patterns
        self.best_practices = self._load_best_practices()

    def validate_code(
        self,
        code: str,
        code_type: str
    ) -> Dict:
        """생성된 코드 검증"""
        return {
            "is_valid": bool,
            "quality_score": float,
            "issues": [...],
            "suggestions": [...]
        }

    def check_naming_conventions(self, code: str) -> List[Dict]:
        """명명 규칙 검증"""
        pass

    def check_required_annotations(self, code: str) -> List[Dict]:
        """필수 어노테이션 검증"""
        pass

    def check_best_practices(self, code: str) -> List[Dict]:
        """베스트 프랙티스 준수 검증"""
        pass

    def calculate_quality_score(self, issues: List[Dict]) -> float:
        """품질 점수 계산 (0-100)"""
        pass
```

#### TemplateManager

```python
class TemplateManager:
    def __init__(self, template_dir: str = "templates"):
        self.template_dir = template_dir
        self.templates = self._load_templates()

    def get_template(self, template_name: str) -> str:
        """템플릿 가져오기"""
        pass

    def render_template(
        self,
        template_name: str,
        context: Dict
    ) -> str:
        """템플릿 렌더링 (Jinja2 스타일)"""
        pass

    def _load_templates(self) -> Dict[str, str]:
        """모든 템플릿 로드"""
        return {
            "interface_view": "...",
            "consumption_view": "...",
            "behavior_definition": "...",
            "behavior_implementation": "...",
            "service_definition": "...",
            "service_binding": "..."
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

### Code Generation 모델

```python
class TableField(BaseModel):
    field_name: str
    data_type: str
    length: Optional[int]
    decimals: Optional[int] = 0
    is_key: bool = False
    is_not_null: bool = False
    description: str
    default_value: Optional[str] = None

class TableDesign(BaseModel):
    table_name: str
    description: str
    fields: List[TableField]
    keys: List[str]
    indexes: List[Dict] = []
    relationships: List[Dict] = []

class CDSView(BaseModel):
    view_name: str
    view_type: str  # "interface", "consumption"
    code: str
    annotations: List[Annotation]
    associations: List[Dict] = []
    dependencies: List[str] = []

class BehaviorDefinition(BaseModel):
    entity_name: str
    code: str
    scenario: str  # "managed", "unmanaged"
    validations: List[Dict] = []
    determinations: List[Dict] = []
    actions: List[Dict] = []
    implementation_class: str

class BehaviorImplementation(BaseModel):
    class_name: str
    code: str
    methods: List[Dict]

class ServiceDefinition(BaseModel):
    service_name: str
    code: str
    exposed_entities: List[str]

class ServiceBinding(BaseModel):
    binding_name: str
    binding_type: str
    code: str
    service_definition: str
    activation_ready: bool = True

class RAPProgram(BaseModel):
    project_name: str
    naming_prefix: str
    tables: List[TableDesign]
    cds_views: List[CDSView]
    behavior_definition: BehaviorDefinition
    behavior_implementation: BehaviorImplementation
    service_definition: ServiceDefinition
    service_binding: ServiceBinding
    created_at: str
    deployment_guide: str
    test_guide: str

class ValidationIssue(BaseModel):
    severity: str  # "error", "warning", "info"
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    suggestion: str

class ValidationResult(BaseModel):
    is_valid: bool
    quality_score: float  # 0-100
    issues: List[ValidationIssue]
    best_practices_compliance: Dict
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

class CodeGenerationConfig(BaseModel):
    default_naming_prefix: str = "Z"
    default_scenario: str = "managed"
    include_audit_fields: bool = True
    include_ui_annotations: bool = True
    include_value_help: bool = True
    template_dir: str = "templates"
    validation_enabled: bool = True
```

## 오류 처리

### 오류 유형

1. **GitHubAccessError**: GitHub API 접근 실패
2. **RateLimitError**: API 속도 제한 초과
3. **ParseError**: 파일 파싱 실패
4. **ValidationError**: 입력 매개변수 검증 실패
5. **CacheError**: 캐시 작업 실패
6. **CodeGenerationError**: 코드 생성 실패
7. **TemplateError**: 템플릿 렌더링 실패
8. **RequirementsParsingError**: 요구사항 파싱 실패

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
- 코드 생성기 컴포넌트 테스트 (TableDesigner, CDSViewGenerator 등)
- 요구사항 파서 테스트
- 템플릿 렌더링 테스트
- 코드 검증기 테스트
- 명명 규칙 감지 테스트

### 통합 테스트

- MCP 도구 엔드투엔드 테스트
- 실제 GitHub 저장소 분석 테스트 (테스트 저장소 사용)
- 보고서 생성 테스트
- 캐시 동작 테스트
- 전체 RAP 프로그램 생성 테스트 (요구사항 → 코드)
- 생성된 코드 검증 테스트
- 템플릿 렌더링 통합 테스트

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

```python
# tests/fixtures/sample_requirements.txt
공통코드 관리 시스템을 개발하고 싶습니다.

요구사항:
- 코드그룹과 공통코드를 관리해야 합니다
- 코드그룹은 그룹코드, 그룹명, 설명을 가집니다
- 공통코드는 코드, 코드명, 설명, 정렬순서를 가집니다
- 공통코드는 코드그룹에 속합니다
- 사용자는 코드를 조회, 생성, 수정, 삭제할 수 있어야 합니다
- Fiori Elements List Report 형태로 UI를 제공해야 합니다
```

```python
# tests/test_code_generation.py
def test_generate_table_from_requirements():
    """요구사항으로부터 테이블 설계 생성 테스트"""
    requirements = load_fixture("sample_requirements.txt")
    parser = RequirementsParser()
    designer = TableDesigner(patterns={})

    entities = parser.parse(requirements)
    tables = designer.design_tables(entities["entities"])

    assert len(tables) == 2  # 코드그룹, 공통코드
    assert tables[0]["table_name"].startswith("Z")
    assert any(f["is_key"] for f in tables[0]["fields"])

def test_generate_full_rap_program():
    """전체 RAP 프로그램 생성 테스트"""
    requirements = "공통코드 관리 시스템"

    result = generate_full_rap_program(
        requirements=requirements,
        naming_prefix="Z",
        scenario="managed"
    )

    assert result["status"] == "success"
    assert len(result["rap_program"]["tables"]) > 0
    assert len(result["rap_program"]["cds_views"]) > 0
    assert result["rap_program"]["behavior_definition"] is not None
    assert result["rap_program"]["service_binding"] is not None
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
│   │   ├── generate_guide.py
│   │   ├── generate_table.py
│   │   ├── generate_cds.py
│   │   ├── generate_behavior.py
│   │   ├── generate_service.py
│   │   ├── generate_full_program.py
│   │   └── validate_code.py
│   ├── analyzers/             # 패턴 분석기
│   │   ├── __init__.py
│   │   ├── cds_analyzer.py
│   │   ├── behavior_analyzer.py
│   │   ├── ui_analyzer.py
│   │   └── naming_detector.py
│   ├── generators/            # 코드 생성기
│   │   ├── __init__.py
│   │   ├── requirements_parser.py
│   │   ├── table_designer.py
│   │   ├── cds_generator.py
│   │   ├── behavior_generator.py
│   │   ├── service_generator.py
│   │   ├── code_validator.py
│   │   └── template_manager.py
│   ├── github/                # GitHub 접근
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── fetcher.py
│   │   └── cache.py
│   └── reports/               # 보고서 생성
│       ├── __init__.py
│       ├── pattern_report.py
│       └── standards_guide.py
├── templates/                 # 코드 생성 템플릿
│   ├── interface_view.cds.j2
│   ├── consumption_view.cds.j2
│   ├── behavior_definition.bdef.j2
│   ├── behavior_implementation.abap.j2
│   ├── service_definition.srvd.j2
│   └── service_binding.srvb.j2
├── tests/
│   ├── __init__.py
│   ├── test_analyzers.py
│   ├── test_generators.py
│   ├── test_github_client.py
│   ├── test_code_generation.py
│   └── fixtures/
│       ├── sample_cds_view.cds
│       ├── sample_behavior.bdef
│       └── sample_requirements.txt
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
