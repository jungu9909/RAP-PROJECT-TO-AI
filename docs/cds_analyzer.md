# CDS View Analyzer

## 개요

CDS View Analyzer는 SAP RAP 패턴 분석기의 컴포넌트로서 CDS(Core Data Services) 뷰 파일에서 패턴을 추출하고 분석합니다. 엔티티 이름, 뷰 타입, 어노테이션, 연관관계, 필드 및 명명 규칙을 식별합니다.

## 주요 기능

- **엔티티 이름 추출**: 뷰 정의에서 CDS 엔티티 이름 식별
- **뷰 타입 감지**: 뷰를 기본(basic), 복합(composite) 또는 소비(consumption)로 분류
- **어노테이션 추출**: UI, 메타데이터, 접근 제어를 포함한 모든 어노테이션 파싱
- **연관관계 분석**: 카디널리티(cardinality)와 조건을 포함한 엔티티 간의 관계 추출
- **필드 파싱**: 키 필드, 별칭, 연관관계 참조를 포함한 모든 필드 식별
- **명명 패턴 감지**: SAP 표준, 커스텀 Z, 네임스페이스 패턴 인식

## 사용법

### 기본 사용법

```python
from src.analyzers import CDSViewAnalyzer

# Analyzer 인스턴스 생성
analyzer = CDSViewAnalyzer()

# CDS 뷰 콘텐츠 읽기
with open('path/to/view.cds', 'r') as f:
    content = f.read()

# 뷰 분석
result = analyzer.analyze(content, file_path='path/to/view.cds')

# 결과 액세스
print(f"엔티티: {result['entity_name']}")
print(f"뷰 타입: {result['view_type']}")
print(f"어노테이션: {len(result['annotations'])}")
print(f"연관관계: {len(result['associations'])}")
print(f"필드: {len(result['fields'])}")
```

### 특정 컴포넌트 추출

```python
# 어노테이션만 추출
annotations = analyzer.extract_annotations(content)
for ann in annotations:
    print(f"{ann['name']}: {ann['value']}")

# 연관관계만 추출
associations = analyzer.extract_associations(content)
for assoc in associations:
    print(f"{assoc['alias']} -> {assoc['target_entity']} [{assoc['cardinality']}]")
```

## 출력 형식

### 분석 결과

```python
{
    "file_path": str,              # CDS 파일 경로
    "entity_name": str,            # CDS 엔티티 이름
    "view_type": str,              # "basic", "composite", 또는 "consumption"
    "annotations": List[Dict],     # 어노테이션 목록
    "associations": List[Dict],    # 연관관계 목록
    "fields": List[Dict],          # 필드 목록
    "naming_pattern": str,         # 감지된 명명 패턴
    "error": str                   # 오류 메시지 (분석 실패 시에만)
}
```

### 어노테이션 구조

```python
{
    "name": str,                   # 어노테이션 이름 (예: "EndUserText.label")
    "value": str,                  # 어노테이션 값
    "parameters": Dict[str, str]   # 파싱된 매개변수 (있는 경우)
}
```

### 연관관계 구조

```python
{
    "cardinality": str,            # 예: "0..1", "1..*"
    "target_entity": str,          # 대상 엔티티 이름
    "alias": str,                  # 연관관계 별칭 (예: "_Agency")
    "on_condition": str            # ON 절 조건
}
```

### 필드 구조

```python
{
    "name": str,                   # 필드 이름/별칭
    "source": str,                 # 소스 필드 이름
    "alias": str,                  # 필드 별칭
    "is_key": bool,                # 키 필드 여부
    "is_association": bool         # 연관관계 참조 여부
}
```

## 뷰 타입 감지

Analyzer는 세 가지 타입의 CDS 뷰를 감지합니다:

### Basic Views (기본 뷰)

- 기본 데이터 액세스를 제공하는 인터페이스 뷰
- 일반적으로 `I_` 또는 `ZI_`로 시작
- 종종 `define root view entity`로 표시됨
- 예: `ZI_TRAVEL_M`

### Composite Views (복합 뷰)

- 여러 데이터 소스를 결합하는 뷰
- 조인(join) 또는 여러 select 문을 포함할 수 있음
- 예: 복잡한 데이터 집계가 있는 뷰

### Consumption Views (소비 뷰)

- UI 소비용으로 설계된 뷰
- 일반적으로 `C_` 또는 `ZC_`로 시작
- 종종 UI 어노테이션을 포함
- 예: `ZC_TRAVEL_M`

## 명명 패턴 감지

Analyzer는 다음 명명 패턴을 인식합니다:

- **sap_standard**: SAP 표준 엔티티 (예: `I_Product`, `C_SalesOrder`)
- **custom_z**: 커스텀 Z 엔티티 (예: `ZI_TRAVEL`, `ZC_BOOKING`)
- **namespace**: 네임스페이스가 있는 엔티티 (예: `/DMO/I_Travel`)
- **custom**: Z로 시작하는 일반 커스텀 엔티티
- **other**: 기타 명명 패턴

## 지원되는 어노테이션

Analyzer는 다음을 포함한 모든 CDS 어노테이션을 추출합니다:

- **메타데이터**: `@EndUserText.label`, `@Metadata.allowExtensions`
- **접근 제어**: `@AccessControl.authorizationCheck`
- **객체 모델**: `@ObjectModel.semanticKey`, `@ObjectModel.representativeKey`
- **UI**: `@UI.headerInfo`, `@UI.lineItem`, `@UI.fieldGroup`, `@UI.facet`
- **검색**: `@Search.searchable`, `@Search.defaultSearchElement`
- **분석**: `@Analytics.dataCategory`, `@Analytics.query`

## CDS 뷰 예제

### 기본 인터페이스 뷰

```cds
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
      _Agency
}
```

### UI 어노테이션이 있는 소비 뷰

```cds
@EndUserText.label: 'Travel Consumption View'
@UI.headerInfo: { typeName: 'Travel', typeNamePlural: 'Travels' }
define view entity ZC_TRAVEL_M
  as projection on ZI_TRAVEL_M
{
  key TravelID,
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
      AgencyID,
      @UI.lineItem: [{ position: 20 }]
      CustomerID
}
```

## 오류 처리

Analyzer는 오류를 우아하게 처리합니다:

- 가능한 경우 부분 결과 반환
- 엔티티 이름을 추출할 수 없을 때 결과에 `error` 필드 포함
- 디버깅을 위한 오류 로깅
- 호출자에게 예외를 던지지 않음

## 테스트

테스트 스위트 실행:

```bash
python -m pytest tests/test_cds_analyzer.py -v
```

## 요구사항

- Python 3.10+
- 외부 의존성 없음 (표준 라이브러리만 사용)

## 관련 컴포넌트

- **BehaviorDefinitionAnalyzer**: 동작 정의 분석
- **UIAnnotationAnalyzer**: 특화된 UI 어노테이션 분석
- **NamingConventionDetector**: 여러 파일에 걸친 명명 패턴 감지
