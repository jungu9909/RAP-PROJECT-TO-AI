# StandardsGuideCompiler 문서

## 개요

`StandardsGuideCompiler`는 SAP RAP 패턴 분석기의 컴포넌트로서, 공식 SAP 패턴, 커스텀 프로젝트 패턴, Fiori UI 패턴을 통합된 참조 문서로 결합하여 종합적인 표준 가이드를 컴파일합니다.

## 목적

컴파일러는 개발 팀을 돕습니다:

- 프로젝트 전반에 걸쳐 일관된 코딩 표준 수립
- 공식 SAP 패턴을 기반으로 한 모범 사례 문서화
- 안티 패턴 식별 및 방지
- 개발자를 위한 종합 참조 가이드 생성
- 공식 표준 대비 커스텀 구현 비교

## 클래스: StandardsGuideCompiler

### 초기화

```python
from src.reports.standards_guide import StandardsGuideCompiler

compiler = StandardsGuideCompiler()
```

### 주요 메서드

#### compile_guide()

여러 패턴 소스로부터 종합적인 표준 가이드를 컴파일합니다.

**시그니처:**

```python
def compile_guide(
    self,
    official_patterns: Optional[Dict] = None,
    custom_patterns: Optional[Dict] = None,
    fiori_patterns: Optional[Dict] = None,
    output_format: str = "markdown"
) -> str
```

**매개변수:**

- `official_patterns` (Optional[Dict]): 공식 SAP RAP 저장소의 분석 결과
- `custom_patterns` (Optional[Dict]): 커스텀 프로젝트 저장소의 분석 결과
- `fiori_patterns` (Optional[Dict]): Fiori 쇼케이스 저장소의 분석 결과
- `output_format` (str): 출력 형식 - "markdown" (기본값) 또는 "json"

**반환값:**

- `str`: 지정된 형식의 컴파일된 표준 가이드

**예제:**

```python
compiler = StandardsGuideCompiler()

guide = compiler.compile_guide(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis,
    output_format="markdown"
)

print(guide)
```

#### create_naming_conventions_section()

종합적인 명명 규칙 섹션을 생성합니다.

**시그니처:**

```python
def create_naming_conventions_section(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict]
) -> str
```

**매개변수:**

- `official_patterns` (Optional[Dict]): 공식 SAP 패턴 분석 결과
- `custom_patterns` (Optional[Dict]): 커스텀 프로젝트 패턴 분석 결과

**반환값:**

- `str`: 마크다운 형식의 명명 규칙 섹션

**기능:**

- 엔티티 명명 규칙 (I*, C*, Z 접두사)
- 뷰 타입 명명 가이드라인
- 필드 명명 패턴 (PascalCase, camelCase 등)
- 일관성 점수 및 권장사항
- 공식 및 커스텀 패턴 간 비교

**예제:**

```python
section = compiler.create_naming_conventions_section(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis
)
```

#### create_pattern_catalog()

감지된 패턴의 종합 카탈로그를 생성합니다.

**시그니처:**

```python
def create_pattern_catalog(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict],
    fiori_patterns: Optional[Dict]
) -> str
```

**매개변수:**

- `official_patterns` (Optional[Dict]): 공식 SAP 패턴 분석 결과
- `custom_patterns` (Optional[Dict]): 커스텀 프로젝트 패턴 분석 결과
- `fiori_patterns` (Optional[Dict]): Fiori 쇼케이스 패턴 분석 결과

**반환값:**

- `str`: 마크다운 형식의 패턴 카탈로그 섹션

**포함 내용:**

- CDS 뷰 패턴 (뷰 타입, 어노테이션, 연관관계)
- 동작 정의 패턴 (managed/unmanaged, 액션, 검증)
- UI 어노테이션 패턴 (lineItem, fieldGroup, facet)
- 각 패턴 타입에 대한 코드 예제

**예제:**

```python
catalog = compiler.create_pattern_catalog(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)
```

#### highlight_best_practices()

패턴 분석에서 도출된 모범 사례를 강조합니다.

**시그니처:**

```python
def highlight_best_practices(
    self,
    official_patterns: Optional[Dict],
    custom_patterns: Optional[Dict],
    fiori_patterns: Optional[Dict]
) -> str
```

**매개변수:**

- `official_patterns` (Optional[Dict]): 공식 SAP 패턴 분석 결과
- `custom_patterns` (Optional[Dict]): 커스텀 프로젝트 패턴 분석 결과
- `fiori_patterns` (Optional[Dict]): Fiori 쇼케이스 패턴 분석 결과

**반환값:**

- `str`: 마크다운 형식의 모범 사례 섹션

**다루는 내용:**

- CDS 뷰 개발 모범 사례
- 동작 정의 모범 사례
- UI 어노테이션 모범 사례
- 일반 개발 사례
- 코드 조직 및 문서화

**예제:**

```python
best_practices = compiler.highlight_best_practices(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)
```

## 입력 데이터 구조

### 공식/커스텀 패턴 구조

```python
{
    "repository_url": "https://github.com/...",
    "branch": "main",
    "cds_patterns": [
        {
            "entity_name": "ZI_TravelTP",
            "view_type": "basic",
            "annotations": [
                {"name": "EndUserText.label", "value": "'Travel'"}
            ],
            "associations": [
                {
                    "cardinality": "0..1",
                    "target_entity": "/DMO/I_Agency",
                    "alias": "_Agency"
                }
            ],
            "fields": [
                {"name": "TravelID", "is_key": True}
            ]
        }
    ],
    "behavior_patterns": [
        {
            "entity_name": "ZI_TravelTP",
            "behavior_type": "managed",
            "features": ["draft", "etag"],
            "actions": [
                {"name": "acceptTravel", "is_internal": False}
            ],
            "validations": [
                {"name": "validateDates", "trigger": "save"}
            ]
        }
    ],
    "ui_patterns": [
        {
            "entity_name": "ZC_TravelTP",
            "patterns": ["lineItem", "fieldGroup"],
            "ui_line_items": [
                {"field": "TravelID", "position": 10, "importance": "#HIGH"}
            ]
        }
    ],
    "naming_conventions": {
        "entity_prefix": "sap_interface",
        "view_naming": "strict_sap_standard",
        "field_naming": "PascalCase",
        "consistency_score": 0.95,
        "entity_patterns": {...},
        "field_patterns": {...},
        "recommendations": [...]
    },
    "summary": {
        "total_files": 15,
        "cds_count": 10,
        "behavior_count": 5
    }
}
```

### Fiori 패턴 구조

```python
{
    "ui_patterns": {
        "list_report": [...],
        "object_page": [...],
        "header_patterns": [...],
        "content_patterns": [...]
    }
}
```

## 출력 형식

### 마크다운 형식

마크다운 형식은 다음을 포함한 종합 문서를 생성합니다:

1. **헤더** - 제목, 생성 날짜, 설명
2. **목차** - 내비게이션 링크
3. **요약** - 분석 개요 및 주요 권장사항
4. **명명 규칙** - 엔티티, 뷰, 필드 명명 표준
5. **패턴 카탈로그** - 타입별로 조직된 패턴과 예제
6. **모범 사례** - 각 아티팩트 타입에 대한 권장 사례
7. **안티 패턴** - 피해야 할 일반적인 실수
8. **구현 가이드라인** - 단계별 개발 워크플로
9. **푸터** - 추가 리소스 및 메타데이터

### JSON 형식

JSON 형식은 구조화된 데이터를 제공합니다:

```json
{
    "metadata": {
        "generated_at": "2024-01-15T10:30:00",
        "version": "1.0",
        "sources": {
            "official": true,
            "custom": true,
            "fiori": true
        }
    },
    "naming_conventions": {...},
    "pattern_catalog": {...},
    "best_practices": {...},
    "anti_patterns": {...}
}
```

## 가이드 섹션

### 1. 명명 규칙

- **엔티티 명명**: 접두사 패턴 (I*, C*, Z*)
- **뷰 타입 명명**: 인터페이스 vs 소비 뷰
- **필드 명명**: PascalCase, camelCase, snake_case
- **일관성 점수**: 전체 일관성 메트릭
- **권장사항**: 특정 개선 제안

### 2. 패턴 카탈로그

- **CDS 패턴**: 뷰 타입, 어노테이션, 연관관계
- **동작 패턴**: Managed/unmanaged, 액션, 검증
- **UI 패턴**: 리스트 리포트, 객체 페이지, facet
- **코드 예제**: 실제 패턴 예제

### 3. 모범 사례

- **CDS 개발**: 뷰 조직, 어노테이션 사용
- **동작 개발**: 액션 설계, 검증 전략
- **UI 개발**: 어노테이션 패턴, 사용자 경험
- **일반 사례**: 코드 조직, 문서화

### 4. 안티 패턴

- **명명 안티 패턴**: 일관되지 않은 접두사, 불명확한 약어
- **CDS 안티 패턴**: 인터페이스 뷰의 UI, 접근 제어 누락
- **동작 안티 패턴**: Unmanaged 과다 사용, 복잡한 검증
- **UI 안티 패턴**: 하드코딩된 위치, 레이블 누락

### 5. 구현 가이드라인

- **시작하기**: 단계별 RAP 개발
- **개발 워크플로**: 데이터 모델부터 서비스까지
- **테스트 전략**: 단위, 통합, UI 테스트
- **코드 리뷰 체크리스트**: 품질 보증 포인트

## 사용 예제

### 예제 1: 완전한 표준 가이드

```python
from src.reports.standards_guide import StandardsGuideCompiler

compiler = StandardsGuideCompiler()

# 모든 소스로 완전한 가이드 컴파일
guide = compiler.compile_guide(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis,
    output_format="markdown"
)

# 파일로 저장
with open("standards_guide.md", "w", encoding="utf-8") as f:
    f.write(guide)
```

### 예제 2: 명명 규칙만

```python
compiler = StandardsGuideCompiler()

# 명명 규칙 섹션만 생성
naming_section = compiler.create_naming_conventions_section(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis
)

print(naming_section)
```

### 예제 3: API용 JSON 출력

```python
compiler = StandardsGuideCompiler()

# API 사용을 위한 JSON 생성
guide_json = compiler.compile_guide(
    official_patterns=official_analysis,
    output_format="json"
)

# 파싱 및 사용
import json
guide_data = json.loads(guide_json)
consistency_score = guide_data["naming_conventions"]["consistency"]["score"]
```

### 예제 4: 모범 사례 참조

```python
compiler = StandardsGuideCompiler()

# 팀 참조용 모범 사례 생성
best_practices = compiler.highlight_best_practices(
    official_patterns=official_analysis,
    custom_patterns=custom_analysis,
    fiori_patterns=fiori_analysis
)

# 팀과 공유
with open("best_practices.md", "w", encoding="utf-8") as f:
    f.write(best_practices)
```

## MCP 도구와의 통합

StandardsGuideCompiler는 MCP 도구와 함께 작동하도록 설계되었습니다:

```python
# MCP 도구에서: generate_standards_guide
from src.reports.standards_guide import StandardsGuideCompiler

@mcp.tool()
async def generate_standards_guide(
    include_official: bool = True,
    include_custom: bool = True,
    include_fiori: bool = True,
    output_format: str = "markdown"
):
    """종합 표준 가이드를 생성합니다."""

    compiler = StandardsGuideCompiler()

    # 이전 분석에서 패턴 수집
    official = get_official_patterns() if include_official else None
    custom = get_custom_patterns() if include_custom else None
    fiori = get_fiori_patterns() if include_fiori else None

    # 가이드 컴파일
    guide = compiler.compile_guide(
        official_patterns=official,
        custom_patterns=custom,
        fiori_patterns=fiori,
        output_format=output_format
    )

    return {
        "status": "success",
        "guide_content": guide,
        "format": output_format
    }
```

## 컴파일러 사용 모범 사례

1. **여러 소스 제공**: 종합 가이드를 위해 공식, 커스텀, Fiori 패턴 포함
2. **정기적 업데이트**: 프로젝트 진화에 따라 가이드 재생성
3. **팀 배포**: 개발 팀과 가이드 공유
4. **권장사항 커스터마이징**: 팀 요구에 맞게 권장사항 조정
5. **버전 관리**: 시간에 따른 가이드 변경사항 추적
6. **통합**: 자동화된 표준 검사를 위해 CI/CD와 통합

## 오류 처리

컴파일러는 오류를 우아하게 처리합니다:

```python
try:
    guide = compiler.compile_guide(
        official_patterns=patterns,
        output_format="markdown"
    )
except Exception as e:
    # 가이드 형식으로 오류 메시지 반환
    print(f"오류: {e}")
```

## 성능 고려사항

- **대규모 패턴 세트**: 컴파일러는 대규모 패턴 컬렉션을 효율적으로 처리
- **메모리 사용**: 패턴은 증분 방식으로 처리
- **출력 크기**: 마크다운 가이드는 일반적으로 50-200KB, JSON은 더 작음
- **생성 시간**: 일반적인 패턴 세트의 경우 보통 1초 미만

## 관련 컴포넌트

- **PatternReportGenerator**: 개별 패턴 보고서 생성
- **NamingConventionDetector**: 명명 패턴 감지
- **CDSViewAnalyzer**: CDS 뷰 분석
- **BehaviorDefinitionAnalyzer**: 동작 정의 분석
- **UIAnnotationAnalyzer**: UI 어노테이션 분석

## 참고

- [패턴 보고서 생성기 문서](pattern_report.md)
- [명명 규칙 감지기 문서](naming_detector.md)
- [예제](../examples/standards_guide_example.py)
