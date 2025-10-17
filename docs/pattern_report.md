# 패턴 보고서 생성기

## 개요

`PatternReportGenerator` 클래스는 SAP RAP 패턴 분석 결과로부터 종합적인 마크다운 보고서를 생성합니다. CDS 뷰, 동작 정의, UI 어노테이션 및 명명 규칙의 분석 데이터를 읽기 쉬운 문서로 포맷합니다.

## 주요 기능

- **종합 보고서**: 모든 분석 결과를 포함한 완전한 마크다운 보고서 생성
- **패턴 섹션**: 다양한 패턴 타입(CDS, Behavior, UI, Naming)을 일관되게 포맷
- **코드 예제**: 감지된 패턴을 기반으로 코드 예제 자동 생성
- **요약 통계**: 요약 정보 및 메트릭 포함
- **권장사항**: 명명 규칙 권장사항 통합

## 클래스: PatternReportGenerator

### 메서드

#### `__init__()`

패턴 보고서 생성기를 초기화합니다.

```python
generator = PatternReportGenerator()
```

#### `generate_report(analysis_results: Dict) -> str`

분석 결과로부터 종합적인 마크다운 보고서를 생성합니다.

**매개변수:**

- `analysis_results` (Dict): 다음을 포함하는 딕셔너리:
  - `repository_url`: 분석된 저장소의 URL
  - `branch`: 브랜치 이름
  - `analyzed_at`: 분석 타임스탬프 (선택사항)
  - `cds_patterns`: CDS 뷰 분석 결과 목록
  - `behavior_patterns`: 동작 정의 분석 결과 목록
  - `ui_patterns`: UI 어노테이션 분석 결과 목록
  - `naming_conventions`: 명명 규칙 분석 결과
  - `summary`: 요약 통계 (선택사항)

**반환값:**

- `str`: 마크다운 형식의 보고서

**예제:**

```python
analysis_results = {
    "repository_url": "https://github.com/SAP-samples/abap-platform-rap-workshops",
    "branch": "main",
    "analyzed_at": "2024-01-15T10:30:00",
    "cds_patterns": [...],
    "behavior_patterns": [...],
    "ui_patterns": [...],
    "naming_conventions": {...},
    "summary": {
        "total_files": 25,
        "cds_count": 10,
        "behavior_count": 8,
        "ui_count": 7,
        "patterns_found": 45
    }
}

report = generator.generate_report(analysis_results)
print(report)
```

#### `format_pattern_section(title: str, patterns: List[Dict], pattern_type: str) -> str`

일관된 스타일로 패턴 섹션을 포맷합니다.

**매개변수:**

- `title` (str): 섹션 제목
- `patterns` (List[Dict]): 패턴 딕셔너리 목록
- `pattern_type` (str): 패턴 타입 ('cds', 'behavior', 'ui', 'naming')

**반환값:**

- `str`: 포맷된 마크다운 섹션

**예제:**

```python
cds_patterns = [
    {
        "entity_name": "ZI_TRAVEL_M",
        "view_type": "basic",
        "annotations": [...],
        "associations": [...],
        "fields": [...]
    }
]

section = generator.format_pattern_section(
    "CDS 뷰 패턴",
    cds_patterns,
    "cds"
)
```

#### `add_code_examples(pattern: Dict, pattern_type: str = "cds") -> str`

패턴 설명에 코드 예제를 추가합니다.

**매개변수:**

- `pattern` (Dict): 패턴 세부 정보를 포함하는 패턴 딕셔너리
- `pattern_type` (str): 패턴 타입 ('cds', 'behavior', 'ui')

**반환값:**

- `str`: 포맷된 코드 예제 섹션

**예제:**

```python
pattern = {
    "entity_name": "ZI_TRAVEL_M",
    "view_type": "basic",
    "annotations": [
        {"name": "EndUserText.label", "value": "'Travel'"}
    ],
    "fields": [
        {"name": "TravelID", "is_key": True}
    ]
}

code_example = generator.add_code_examples(pattern, "cds")
```

## 보고서 구조

생성된 보고서는 다음 섹션을 포함합니다:

### 1. 헤더

- 저장소 정보
- 브랜치 이름
- 분석 타임스탬프

### 2. 요약

- 분석된 전체 파일 수
- 패턴 타입별 개수
- 발견된 패턴 카테고리

### 3. CDS 뷰 패턴

- 엔티티 이름 및 뷰 타입
- 발견된 어노테이션
- 정의된 연관관계
- 필드 정보
- 코드 예제

### 4. 동작 정의 패턴

- 엔티티 이름 및 동작 타입
- 활성화된 기능 (draft, etag, lock 등)
- 정의된 액션
- 검증 및 결정
- 코드 예제

### 5. UI 어노테이션 패턴

- 감지된 UI 패턴
- 라인 아이템 구성
- 필드 그룹 및 facet
- 헤더 정보
- 코드 예제

### 6. 명명 규칙

- 엔티티 접두사 패턴
- 뷰 명명 규칙
- 필드 명명 패턴
- 일관성 점수
- 상세 패턴 분포
- 개선 권장사항

### 7. 푸터

- 보고서 생성 출처

## 예제 보고서 출력

```markdown
# SAP RAP 패턴 분석 보고서

## 저장소 정보

- **저장소:** https://github.com/SAP-samples/abap-platform-rap-workshops
- **브랜치:** main
- **분석 날짜:** 2024-01-15T10:30:00

## 요약

- **분석된 전체 파일:** 25
- **CDS 뷰:** 10
- **동작 정의:** 8
- **UI 어노테이션:** 7
- **발견된 패턴:** 45

## CDS 뷰 패턴

10개의 cds 패턴이 발견되었습니다.

### 1. ZI_TRAVEL_M (basic)

**파일:** `src/zi_travel_m.ddls.asddls`

**뷰 타입:** basic
**명명 패턴:** custom_z

**어노테이션:** 5개 발견

- `@EndUserText.label`: 'Travel View'
- `@AccessControl.authorizationCheck`: #CHECK
  ...

**코드 예제:**

\`\`\`abap
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZI_TRAVEL_M
as select from /dmo/travel
{
key travel_id as TravelID,
agency_id as AgencyID
}
\`\`\`

...
```

## 사용 팁

1. **완전한 분석 결과**: 종합 보고서를 위해 모든 분석기 결과가 analysis_results 딕셔너리에 포함되어 있는지 확인

2. **커스텀 섹션**: 일관된 포맷으로 커스텀 섹션을 생성하려면 `format_pattern_section()` 사용

3. **코드 예제**: 코드 예제는 분석에서 감지된 패턴을 기반으로 자동 생성됩니다

4. **오류 처리**: 생성기는 오류 처리를 포함하며 생성 실패 시 오류 보고서를 반환합니다

5. **대용량 보고서**: 많은 패턴이 있는 대규모 저장소의 경우 보고서가 광범위할 수 있습니다. 보고서 생성 전에 패턴 필터링을 고려하세요.

## 통합

PatternReportGenerator는 다음과 통합됩니다:

- **CDSViewAnalyzer**: CDS 뷰 분석 결과 포맷
- **BehaviorDefinitionAnalyzer**: 동작 정의 결과 포맷
- **UIAnnotationAnalyzer**: UI 어노테이션 결과 포맷
- **NamingConventionDetector**: 명명 규칙 분석 포맷

## 오류 처리

생성기는 종합적인 오류 처리를 포함합니다:

- 로깅 모듈을 사용한 오류 로깅
- 생성 실패 시 오류 보고서 반환
- 누락되거나 불완전한 데이터를 우아하게 처리
- 선택적 필드에 대한 기본값 제공

## 성능 고려사항

- 보고서 생성은 동기식
- 대규모 분석 결과는 포맷하는 데 시간이 걸릴 수 있음
- 패턴당 표시되는 예제 수 제한 고려
- 생성기는 기본적으로 섹션당 최대 5개 항목으로 예제를 제한합니다
