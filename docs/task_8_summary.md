# Task 8 Summary: UI 어노테이션 분석기 구현

## 완료 날짜

2025-01-XX

## 구현 내용

### 1. UIAnnotationAnalyzer 클래스 구현

- **파일**: `src/analyzers/ui_analyzer.py`
- **기능**: SAP RAP CDS 뷰의 UI 어노테이션 분석 및 패턴 추출

### 2. 주요 메서드

#### analyze()

CDS 뷰 파일의 UI 어노테이션을 종합적으로 분석하여 다음을 추출:

- UI.lineItem 어노테이션
- UI.fieldGroup 어노테이션
- UI.facet 어노테이션
- UI.headerInfo 어노테이션
- 감지된 UI 패턴

#### \_extract_line_items()

목록 보고서(List Report)의 컬럼 정의를 추출:

- position, importance, label
- criticality, criticalityRepresentation
- type (예: #FOR_ACTION)

#### \_extract_field_groups()

객체 페이지(Object Page)의 필드 그룹을 추출:

- qualifier (그룹 식별자)
- position, importance, label
- hidden 속성

#### \_extract_facets()

객체 페이지의 섹션 및 하위 섹션을 추출:

- id, purpose, type
- label, position
- targetQualifier, targetElement
- parentId (중첩된 facet의 경우)

#### \_extract_header_info()

객체 페이지의 헤더 정보를 추출:

- typeName, typeNamePlural
- title (중첩 구조)
- description (중첩 구조)
- imageUrl

#### \_classify_patterns()

UI 어노테이션 패턴을 자동으로 분류:

- **List Report 패턴**: list_report, list_with_criticality, list_with_actions
- **Object Page 패턴**: object_page, object_page_with_groups, object_page_with_sections, object_page_with_fieldgroups, object_page_with_tables
- **Header 패턴**: with_header_info, with_dynamic_title, with_header_image
- **종합 패턴**: full_fiori_elements

### 3. 파싱 유틸리티 메서드

#### \_parse_key_value_pairs()

어노테이션의 키-값 쌍을 파싱:

- 문자열 값 ('value')
- 열거형 값 (#VALUE)
- 숫자 값 (10)
- 중첩 구조 ({ nested: 'value' })

#### \_split_by_top_level_comma()

중괄호/대괄호 내부가 아닌 최상위 레벨의 쉼표로 분할

#### \_split_facet_objects()

Facet 배열을 개별 facet 객체로 분할

#### \_find_field_for_annotation()

어노테이션이 속한 필드 이름을 찾음

### 4. 테스트 구현

- **파일**: `tests/test_ui_analyzer.py`
- **테스트 케이스**: 18개
- **커버리지**: 모든 주요 기능 및 엣지 케이스

#### 테스트 카테고리

1. **초기화 테스트**: Analyzer 인스턴스 생성
2. **UI.lineItem 추출 테스트**: position, importance, label, criticality
3. **UI.fieldGroup 추출 테스트**: qualifier, position
4. **UI.facet 추출 테스트**: 다양한 facet 타입
5. **UI.headerInfo 추출 테스트**: 중첩 구조 파싱
6. **패턴 분류 테스트**: List Report, Object Page, Header 패턴
7. **엣지 케이스 테스트**: 최소 CDS, 오류 처리, 복잡한 구조

### 5. 예제 구현

- **파일**: `examples/ui_analyzer_example.py`
- **내용**: 종합적인 Fiori Elements 애플리케이션 분석 예제

#### 예제 기능

- UI 어노테이션 추출 및 표시
- 필드 그룹별 분류
- Facet 구조 분석
- 패턴 감지 및 분석
- 통계 요약

### 6. 문서 작성

- **파일**: `docs/ui_analyzer.md`
- **내용**:
  - 개요 및 주요 기능
  - 클래스 구조 및 API
  - 사용 방법 및 예제
  - UI 어노테이션 유형 설명
  - 패턴 분류 가이드
  - 제한사항 및 성능 고려사항

## 지원하는 UI 어노테이션

### 1. UI.lineItem

```cds
@UI.lineItem: [{
    position: 10,
    importance: #HIGH,
    label: 'Travel ID',
    criticality: 'StatusCriticality',
    criticalityRepresentation: #WITH_ICON,
    type: #FOR_ACTION,
    dataAction: 'acceptTravel'
}]
```

### 2. UI.fieldGroup

```cds
@UI.fieldGroup: [{
    qualifier: 'GeneralData',
    position: 10,
    importance: #HIGH,
    label: 'Travel ID',
    hidden: false
}]
```

### 3. UI.facet

```cds
@UI.facet: [
    {
        id: 'GeneralInfo',
        purpose: #STANDARD,
        type: #IDENTIFICATION_REFERENCE,
        label: 'General Information',
        position: 10
    },
    {
        id: 'Details',
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'DetailGroup',
        position: 20
    },
    {
        id: 'Items',
        type: #LINEITEM_REFERENCE,
        targetElement: '_Items',
        position: 30
    }
]
```

### 4. UI.headerInfo

```cds
@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' },
    description: { value: 'Description' },
    imageUrl: 'ImageURL'
}
```

## 감지되는 패턴

### List Report 패턴

- `list_report`: UI.lineItem이 있는 경우
- `list_with_criticality`: Criticality 표시가 있는 경우
- `list_with_actions`: 인라인 액션이 있는 경우

### Object Page 패턴

- `object_page`: UI.fieldGroup 또는 UI.facet이 있는 경우
- `object_page_with_groups`: 여러 필드 그룹이 있는 경우
- `object_page_with_sections`: #COLLECTION 타입 facet이 있는 경우
- `object_page_with_fieldgroups`: #FIELDGROUP_REFERENCE facet이 있는 경우
- `object_page_with_tables`: #LINEITEM_REFERENCE facet이 있는 경우

### Header 패턴

- `with_header_info`: UI.headerInfo가 있는 경우
- `with_dynamic_title`: 동적 제목이 구성된 경우
- `with_header_image`: 헤더 이미지가 있는 경우

### 종합 패턴

- `full_fiori_elements`: lineItem, fieldGroup, facet, headerInfo가 모두 있는 경우

## 테스트 결과

```
tests/test_ui_analyzer.py::test_analyzer_initialization PASSED
tests/test_ui_analyzer.py::test_analyze_with_ui_annotations PASSED
tests/test_ui_analyzer.py::test_extract_line_items PASSED
tests/test_ui_analyzer.py::test_extract_field_groups PASSED
tests/test_ui_analyzer.py::test_extract_facets PASSED
tests/test_ui_analyzer.py::test_extract_header_info PASSED
tests/test_ui_analyzer.py::test_classify_patterns_list_report PASSED
tests/test_ui_analyzer.py::test_classify_patterns_object_page PASSED
tests/test_ui_analyzer.py::test_classify_patterns_with_header PASSED
tests/test_ui_analyzer.py::test_classify_patterns_full_fiori PASSED
tests/test_ui_analyzer.py::test_analyze_minimal_cds PASSED
tests/test_ui_analyzer.py::test_analyze_with_error PASSED
tests/test_ui_analyzer.py::test_extract_entity_name PASSED
tests/test_ui_analyzer.py::test_parse_key_value_pairs PASSED
tests/test_ui_analyzer.py::test_split_by_top_level_comma PASSED
tests/test_ui_analyzer.py::test_complex_facet_structure PASSED
tests/test_ui_analyzer.py::test_multiple_line_items_per_field PASSED
tests/test_ui_analyzer.py::test_facet_with_line_item_reference PASSED

18 passed in 0.11s
```

## 사용 예제

```python
from src.analyzers.ui_analyzer import UIAnnotationAnalyzer

# Analyzer 생성
analyzer = UIAnnotationAnalyzer()

# CDS 뷰 분석
result = analyzer.analyze(cds_content, "ZC_TRAVEL_M.cds")

# 결과 확인
print(f"Entity: {result['entity_name']}")
print(f"Line Items: {len(result['ui_line_items'])}")
print(f"Field Groups: {len(result['ui_field_groups'])}")
print(f"Facets: {len(result['ui_facets'])}")
print(f"Patterns: {', '.join(result['patterns'])}")

# 필드 그룹별 분류
for fg in result['ui_field_groups']:
    print(f"{fg['qualifier']}: {fg['field']} (pos: {fg['position']})")
```

## 기술적 특징

### 파싱 전략

- 정규표현식 기반 패턴 매칭
- 중첩 구조 지원 (재귀적 파싱)
- 다양한 어노테이션 형식 지원

### 오류 처리

- 잘못된 CDS 구문에 대한 graceful degradation
- 부분적 파싱 결과 반환
- 명확한 오류 메시지

### 성능

- 효율적인 정규표현식 사용
- 메모리 효율적인 파싱
- 대용량 CDS 파일 지원

## 다음 단계

이 구현은 다음 작업의 기반이 됩니다:

- Task 9: 명명 규칙 감지기 구현
- Task 11: 패턴 보고서 생성기 구현
- Task 13-15: MCP 도구 구현 (analyze_official_guide, analyze_custom_project, analyze_fiori_patterns)

## 요구사항 충족

✅ **요구사항 3.2**: UI 어노테이션 패턴 추출 (UI.lineItem, UI.fieldGroup 등)
✅ **요구사항 3.3**: 기능 유형별 분류 (목록 보고서, 객체 페이지, 헤더, 콘텐츠)

## 파일 목록

### 구현 파일

- `src/analyzers/ui_analyzer.py` (520 lines)

### 테스트 파일

- `tests/test_ui_analyzer.py` (380 lines)

### 예제 파일

- `examples/ui_analyzer_example.py` (280 lines)

### 문서 파일

- `docs/ui_analyzer.md` (450 lines)

## 총 코드 라인 수

약 1,630 lines (주석 및 공백 포함)
