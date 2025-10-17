# 명명 규칙 감지기 문서

## 개요

`NamingConventionDetector` 클래스는 SAP RAP 프로젝트 전체의 명명 규칙을 분석하여 패턴을 식별하고, 일관성을 측정하며, 개선을 위한 권장사항을 제공합니다.

## 주요 기능

- **엔티티 접두사 감지**: 일반적인 엔티티 접두사 식별 (ZI*, ZC*, I*, C*, 네임스페이스 패턴)
- **뷰 명명 분석**: 뷰 계층 규칙 감지 (인터페이스, 소비, 프로젝션)
- **필드 명명 패턴**: 필드 명명 케이스 분석 (PascalCase, camelCase, snake_case)
- **일관성 점수**: 전체 일관성 점수 계산 (0.0 ~ 1.0)
- **권장사항**: 명명 일관성 개선을 위한 실행 가능한 권장사항 제공

## 사용법

### 기본 사용법

```python
from analyzers.naming_detector import NamingConventionDetector

# Detector 초기화
detector = NamingConventionDetector()

# 파일 분석 결과 준비
files = [
    {
        "entity_name": "ZI_TRAVEL_M",
        "view_type": "basic",
        "fields": [
            {"name": "TravelID", "is_key": True},
            {"name": "AgencyID", "is_key": False},
            {"name": "CustomerID", "is_key": False}
        ]
    },
    {
        "entity_name": "ZC_TRAVEL_M",
        "view_type": "consumption",
        "fields": [
            {"name": "TravelID", "is_key": True},
            {"name": "AgencyName", "is_key": False}
        ]
    }
]

# 명명 패턴 감지
result = detector.detect_patterns(files)

print(f"엔티티 접두사: {result['entity_prefix']}")
print(f"뷰 명명: {result['view_naming']}")
print(f"필드 명명: {result['field_naming']}")
print(f"일관성 점수: {result['consistency_score']}")
print(f"권장사항: {result['recommendations']}")
```

## 입력 형식

`detect_patterns` 메서드는 각 딕셔너리가 파일 분석 결과를 나타내는 딕셔너리 목록을 기대합니다:

```python
{
    "entity_name": str,          # CDS 엔티티 이름
    "view_type": str,            # 뷰 타입 (basic, composite, consumption)
    "fields": List[Dict],        # 필드 정의 목록
    "file_path": str             # 선택사항: 파일 경로
}
```

`fields` 목록의 각 필드는 다음을 가져야 합니다:

```python
{
    "name": str,                 # 필드 이름 또는 별칭
    "alias": str,                # 필드 별칭 (선택사항)
    "is_key": bool,              # 키 필드 여부
    "is_association": bool       # 연관관계 참조 여부
}
```

## 출력 형식

메서드는 다음 구조의 딕셔너리를 반환합니다:

```python
{
    "entity_prefix": str,              # 지배적 엔티티 접두사 패턴
    "view_naming": str,                # 뷰 명명 규칙
    "field_naming": str,               # 지배적 필드 명명 케이스
    "consistency_score": float,        # 전체 일관성 (0.0 ~ 1.0)
    "entity_patterns": {
        "dominant_prefix": str,
        "prefix_counts": Dict[str, int],
        "prefix_consistency": float,
        "total_entities": int,
        "view_type_mapping": Dict[str, str]
    },
    "field_patterns": {
        "dominant_case": str,
        "case_counts": Dict[str, int],
        "case_consistency": float,
        "total_fields": int,
        "common_prefixes": List[Dict],
        "common_suffixes": List[Dict]
    },
    "recommendations": List[str]
}
```

## 감지된 패턴

### 엔티티 접두사 패턴

- **ZI_**, **ZC_**, **ZP_**: 계층 표시자가 있는 커스텀 Z 접두사
- **I_**, **C_**, **P_**: 계층 표시자가 있는 SAP 표준
- **/NAMESPACE/I_**, **/NAMESPACE/C_**: 계층이 있는 네임스페이스
- **Z**: 일반 커스텀 접두사
- **none**: 명확한 접두사 패턴 없음

### 뷰 명명 규칙

- **custom_z_with_layers**: 인터페이스 및 소비 뷰에 ZI*/ZC* 접두사 사용
- **sap_standard_with_layers**: 인터페이스 및 소비 뷰에 I*/C* 접두사 사용
- **interface_only**: 인터페이스 뷰만 감지됨
- **consumption_only**: 소비 뷰만 감지됨
- **unknown**: 명확한 규칙 감지되지 않음

### 필드 명명 케이스

- **PascalCase**: FirstName, TravelID
- **camelCase**: firstName, travelId
- **snake_case**: first_name, travel_id
- **UPPER_CASE**: FIRST_NAME, TRAVEL_ID
- **lowercase**: firstname, travelid
- **mixed**: 일관되지 않은 케이스

## 일관성 점수 계산

일관성 점수는 세 가지 요소를 기반으로 계산됩니다:

1. **엔티티 접두사 일관성** (35% 가중치): 엔티티 접두사가 얼마나 일관되게 사용되는지
2. **뷰 명명 규칙** (30% 가중치): 명확한 뷰 계층 규칙을 따르는지 여부
3. **필드 명명 일관성** (35% 가중치): 필드 명명 케이스가 얼마나 일관되게 사용되는지

### 점수 해석

- **0.8 - 1.0**: 우수한 일관성
- **0.6 - 0.79**: 약간의 개선이 필요한 좋은 일관성
- **0.0 - 0.59**: 표준화 권장되는 낮은 일관성

## 예제

### 예제 1: 잘 구조화된 프로젝트

```python
files = [
    {"entity_name": "ZI_PRODUCT", "view_type": "basic",
     "fields": [{"name": "ProductID"}, {"name": "ProductName"}]},
    {"entity_name": "ZI_CUSTOMER", "view_type": "basic",
     "fields": [{"name": "CustomerID"}, {"name": "CustomerName"}]},
    {"entity_name": "ZC_PRODUCT", "view_type": "consumption",
     "fields": [{"name": "ProductID"}, {"name": "ProductName"}]},
    {"entity_name": "ZC_CUSTOMER", "view_type": "consumption",
     "fields": [{"name": "CustomerID"}, {"name": "CustomerName"}]}
]

result = detector.detect_patterns(files)
# 결과:
# {
#     "entity_prefix": "ZI_",
#     "view_naming": "custom_z_with_layers",
#     "field_naming": "PascalCase",
#     "consistency_score": 0.95,
#     "recommendations": [
#         "우수한 명명 일관성! 프로젝트가 명확한 규칙을 따릅니다."
#     ]
# }
```

### 예제 2: 일관되지 않은 프로젝트

```python
files = [
    {"entity_name": "ZI_PRODUCT", "view_type": "basic",
     "fields": [{"name": "product_id"}, {"name": "ProductName"}]},
    {"entity_name": "ZCUSTOMER", "view_type": "basic",
     "fields": [{"name": "customerId"}, {"name": "customer_name"}]},
    {"entity_name": "I_ORDER", "view_type": "basic",
     "fields": [{"name": "OrderID"}, {"name": "order_date"}]}
]

result = detector.detect_patterns(files)
# 결과:
# {
#     "entity_prefix": "ZI_",
#     "view_naming": "interface_only",
#     "field_naming": "snake_case",
#     "consistency_score": 0.45,
#     "recommendations": [
#         "명명 일관성 개선이 필요합니다. 규칙 표준화를 고려하세요.",
#         "엔티티 접두사 표준화를 고려하세요...",
#         "필드 명명 케이스가 일관되지 않습니다...",
#         "인터페이스와 소비 뷰 계층 모두 구현을 고려하세요..."
#     ]
# }
```

## 다른 분석기와의 통합

명명 감지기는 다른 분석기의 결과와 결합할 때 가장 잘 작동합니다:

```python
from analyzers.cds_analyzer import CDSViewAnalyzer
from analyzers.naming_detector import NamingConventionDetector

cds_analyzer = CDSViewAnalyzer()
naming_detector = NamingConventionDetector()

# 여러 CDS 파일 분석
cds_results = []
for file_path, file_content in cds_files:
    result = cds_analyzer.analyze(file_content, file_path)
    cds_results.append(result)

# 모든 파일에 걸쳐 명명 패턴 감지
naming_patterns = naming_detector.detect_patterns(cds_results)
```

## 모범 사례

1. **여러 파일 분석**: 정확한 패턴 감지를 위해 최소 5-10개 파일로 감지기가 가장 잘 작동합니다
2. **모든 뷰 타입 포함**: 종합적인 분석을 위해 인터페이스 및 소비 뷰 모두 포함
3. **정기적 분석**: 일관성을 유지하기 위해 명명 규칙 분석을 정기적으로 실행
4. **권장사항 따르기**: 생성된 권장사항을 사용하여 프로젝트 일관성 개선

## 오류 처리

Detector는 오류를 우아하게 처리합니다:

```python
result = detector.detect_patterns([])
# 반환: {"entity_prefix": "unknown", ..., "recommendations": ["분석할 파일이 제공되지 않았습니다"]}

result = detector.detect_patterns([{"invalid": "data"}])
# 반환: {"entity_prefix": "unknown", ..., "consistency_score": 0.0}
```

## 로깅

Detector는 Python의 로깅 모듈을 사용합니다:

```python
import logging

logging.basicConfig(level=logging.INFO)
detector = NamingConventionDetector()
# 분석 중 오류가 발생하면 로그가 출력됩니다
```
