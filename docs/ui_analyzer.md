# UI Annotation Analyzer

## 개요

UI Annotation Analyzer는 SAP RAP CDS 뷰에서 UI 어노테이션을 분석하고 패턴을 추출하는 컴포넌트입니다. Fiori Elements 애플리케이션에서 사용되는 UI.lineItem, UI.fieldGroup, UI.facet, UI.headerInfo 등의 어노테이션을 파싱하고 분류합니다.

## 주요 기능

- **UI.lineItem 추출**: 목록 보고서의 컬럼 정의 분석
- **UI.fieldGroup 추출**: 객체 페이지의 필드 그룹 분석
- **UI.facet 추출**: 객체 페이지의 섹션 및 하위 섹션 분석
- **UI.headerInfo 추출**: 헤더 정보 구성 분석
- **패턴 분류**: UI 어노테이션 패턴 자동 감지 및 분류

## 클래스 구조

### UIAnnotationAnalyzer

```python
class UIAnnotationAnalyzer:
    def __init__(self):
        """UI Annotation Analyzer 초기화"""

    def analyze(self, file_content: str, file_path: str = "") -> Dict:
        """CDS 뷰 파일의 UI 어노테이션 분석"""
```

## 사용 방법

### 기본 사용

```python
from src.analyzers.ui_analyzer import UIAnnotationAnalyzer

# Analyzer 인스턴스 생성
analyzer = UIAnnotationAnalyzer()

# CDS 뷰 콘텐츠 분석
cds_content = """
@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' }
}
define view entity ZC_TRAVEL_M as select from table
{
    @UI.lineItem: [{ position: 10, importance: #HIGH }]
    @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 10 }]
    key TravelID,

    @UI.lineItem: [{ position: 20, label: 'Agency' }]
    AgencyID
}
"""

result = analyzer.analyze(cds_content, "ZC_TRAVEL_M.cds")
```

### 결과 구조

```python
{
    "file_path": "ZC_TRAVEL_M.cds",
    "entity_name": "ZC_TRAVEL_M",
    "ui_line_items": [
        {
            "field": "TravelID",
            "position": 10,
            "importance": "#HIGH",
            "label": None,
            "type": None,
            "criticality": None,
            "criticalityRepresentation": None,
            "raw_value": "[{ position: 10, importance: #HIGH }]"
        }
    ],
    "ui_field_groups": [
        {
            "field": "TravelID",
            "qualifier": "GeneralData",
            "position": 10,
            "importance": None,
            "label": None,
            "hidden": None,
            "raw_value": "[{ qualifier: 'GeneralData', position: 10 }]"
        }
    ],
    "ui_facets": [],
    "ui_header_info": {
        "typeName": "Travel",
        "typeNamePlural": "Travels",
        "title": {
            "value": "TravelID"
        }
    },
    "patterns": [
        "list_report",
        "object_page",
        "with_header_info",
        "with_dynamic_title"
    ]
}
```

## UI 어노테이션 유형

### 1. UI.lineItem

목록 보고서(List Report)의 컬럼을 정의합니다.

```cds
@UI.lineItem: [{
    position: 10,
    importance: #HIGH,
    label: 'Travel ID',
    criticality: 'StatusCriticality',
    criticalityRepresentation: #WITH_ICON
}]
TravelID
```

**추출되는 속성:**

- `position`: 컬럼 위치
- `importance`: 중요도 (#HIGH, #MEDIUM, #LOW)
- `label`: 컬럼 레이블
- `criticality`: 중요도 표시 필드
- `criticalityRepresentation`: 중요도 표현 방식
- `type`: 어노테이션 타입 (#FOR_ACTION 등)

### 2. UI.fieldGroup

객체 페이지(Object Page)의 필드 그룹을 정의합니다.

```cds
@UI.fieldGroup: [{
    qualifier: 'GeneralData',
    position: 10,
    importance: #HIGH,
    label: 'Travel ID',
    hidden: false
}]
TravelID
```

**추출되는 속성:**

- `qualifier`: 필드 그룹 식별자
- `position`: 필드 위치
- `importance`: 중요도
- `label`: 필드 레이블
- `hidden`: 숨김 여부

### 3. UI.facet

객체 페이지의 섹션과 하위 섹션을 정의합니다.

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
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'DetailGroup',
        label: 'Details',
        position: 20
    },
    {
        id: 'Items',
        purpose: #STANDARD,
        type: #LINEITEM_REFERENCE,
        targetElement: '_Items',
        label: 'Items',
        position: 30
    }
]
```

**Facet 유형:**

- `#IDENTIFICATION_REFERENCE`: 식별 참조
- `#FIELDGROUP_REFERENCE`: 필드 그룹 참조
- `#LINEITEM_REFERENCE`: 라인 아이템 참조 (테이블)
- `#COLLECTION`: 섹션 컬렉션
- `#DATAPOINT_REFERENCE`: 데이터 포인트 참조

**추출되는 속성:**

- `id`: Facet 식별자
- `purpose`: 목적 (#STANDARD, #HEADER)
- `type`: Facet 유형
- `label`: 섹션 레이블
- `position`: 위치
- `targetQualifier`: 대상 필드 그룹 qualifier
- `targetElement`: 대상 요소 (연관관계)
- `parentId`: 부모 Facet ID (중첩된 경우)

### 4. UI.headerInfo

객체 페이지의 헤더 정보를 정의합니다.

```cds
@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' },
    description: { value: 'Description' },
    imageUrl: 'ImageURL'
}
```

**추출되는 속성:**

- `typeName`: 단수 타입 이름
- `typeNamePlural`: 복수 타입 이름
- `title`: 제목 구성 (중첩 구조)
- `description`: 설명 구성 (중첩 구조)
- `imageUrl`: 이미지 URL 필드

## 패턴 분류

Analyzer는 다음과 같은 UI 패턴을 자동으로 감지합니다:

### List Report 패턴

- **`list_report`**: UI.lineItem 어노테이션이 있는 경우
- **`list_with_criticality`**: Criticality 표시가 있는 경우
- **`list_with_actions`**: 인라인 액션이 있는 경우 (#FOR_ACTION)

### Object Page 패턴

- **`object_page`**: UI.fieldGroup 또는 UI.facet이 있는 경우
- **`object_page_with_groups`**: 여러 필드 그룹이 있는 경우
- **`object_page_with_sections`**: #COLLECTION 타입 facet이 있는 경우
- **`object_page_with_fieldgroups`**: #FIELDGROUP_REFERENCE facet이 있는 경우
- **`object_page_with_tables`**: #LINEITEM_REFERENCE facet이 있는 경우

### Header 패턴

- **`with_header_info`**: UI.headerInfo가 있는 경우
- **`with_dynamic_title`**: 동적 제목이 구성된 경우
- **`with_header_image`**: 헤더 이미지가 있는 경우

### 종합 패턴

- **`full_fiori_elements`**: lineItem, fieldGroup, facet, headerInfo가 모두 있는 경우

## 예제

### 완전한 Fiori Elements 애플리케이션

```python
from src.analyzers.ui_analyzer import UIAnnotationAnalyzer

cds_content = """
@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' },
    description: { value: 'Description' }
}

@UI.facet: [
    {
        id: 'GeneralInfo',
        purpose: #STANDARD,
        type: #IDENTIFICATION_REFERENCE,
        label: 'General Information',
        position: 10
    },
    {
        id: 'AdminData',
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'AdminGroup',
        label: 'Administrative Data',
        position: 20
    }
]

define view entity ZC_TRAVEL_M as select from table
{
    @UI.lineItem: [{ position: 10, importance: #HIGH }]
    @UI.identification: [{ position: 10 }]
    key TravelID,

    @UI.lineItem: [{ position: 20 }]
    @UI.fieldGroup: [{ qualifier: 'AdminGroup', position: 10 }]
    CreatedBy
}
"""

analyzer = UIAnnotationAnalyzer()
result = analyzer.analyze(cds_content)

print(f"Entity: {result['entity_name']}")
print(f"Patterns: {', '.join(result['patterns'])}")
print(f"Line Items: {len(result['ui_line_items'])}")
print(f"Field Groups: {len(result['ui_field_groups'])}")
print(f"Facets: {len(result['ui_facets'])}")
```

### 필드 그룹별 분석

```python
result = analyzer.analyze(cds_content)

# 필드 그룹별로 그룹화
field_groups_by_qualifier = {}
for fg in result['ui_field_groups']:
    qualifier = fg.get('qualifier', 'None')
    if qualifier not in field_groups_by_qualifier:
        field_groups_by_qualifier[qualifier] = []
    field_groups_by_qualifier[qualifier].append(fg)

# 각 그룹 출력
for qualifier, fields in field_groups_by_qualifier.items():
    print(f"\nField Group: {qualifier}")
    for field in fields:
        print(f"  - {field['field']} (position: {field['position']})")
```

### Criticality 분석

```python
result = analyzer.analyze(cds_content)

# Criticality가 있는 필드 찾기
critical_fields = [
    item for item in result['ui_line_items']
    if item.get('criticality')
]

print(f"Fields with criticality: {len(critical_fields)}")
for field in critical_fields:
    print(f"  - {field['field']}: {field['criticality']}")
```

## 오류 처리

Analyzer는 다음과 같은 경우 오류를 처리합니다:

```python
result = analyzer.analyze(invalid_content)

if 'error' in result:
    print(f"Analysis failed: {result['error']}")
else:
    print("Analysis successful")
```

## 제한사항

1. **복잡한 중첩 구조**: 매우 복잡하게 중첩된 어노테이션은 부분적으로만 파싱될 수 있습니다.
2. **동적 표현식**: CDS의 동적 표현식은 문자열로 추출됩니다.
3. **주석 처리**: 주석 내의 어노테이션은 무시되지 않을 수 있습니다.

## 성능 고려사항

- 정규표현식 기반 파싱으로 빠른 처리
- 대용량 CDS 파일도 효율적으로 처리
- 메모리 사용량 최소화

## 관련 컴포넌트

- **CDSViewAnalyzer**: CDS 뷰 구조 분석
- **BehaviorDefinitionAnalyzer**: 동작 정의 분석
- **NamingConventionDetector**: 명명 규칙 감지

## 참고 자료

- [SAP Fiori Elements Documentation](https://ui5.sap.com/test-resources/sap/fe/core/fpmExplorer/index.html)
- [CDS Annotations Reference](https://help.sap.com/docs/SAP_NETWEAVER_AS_ABAP_752/cc0c305d2fab47bd808adcad3ca7ee9d/630ce9b386b84e80baee58a72e3e1b89.html)
- [UI Annotations Guide](https://help.sap.com/docs/SAP_NETWEAVER_AS_ABAP_752/cc0c305d2fab47bd808adcad3ca7ee9d/f09e9c2c8ff14f9d8e7c6c8396621f8c.html)
