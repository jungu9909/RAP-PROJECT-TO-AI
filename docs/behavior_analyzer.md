# Behavior Definition 분석기

## 개요

`BehaviorDefinitionAnalyzer`는 SAP RAP Pattern Analyzer의 구성 요소로, behavior definition 파일(`.bdef`)을 분석하고 behavior 타입, 액션, 검증, 결정 및 기능을 포함한 패턴을 추출합니다.

## 기능

- **Behavior 타입 감지**: Managed, Unmanaged, Projection, Abstract behavior definition 식별
- **액션 추출**: 파라미터 및 결과가 있는 factory 및 internal 액션을 포함한 모든 액션 추출
- **검증 추출**: 트리거, 필드 및 작업이 포함된 검증 식별
- **결정 추출**: 트리거 및 영향을 받는 필드가 포함된 결정 추출
- **기능 감지**: Draft, ETag, Lock, Authorization, Numbering 등 활성화된 기능 감지

## 사용법

### 기본 사용법

```python
from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer

# 분석기 인스턴스 생성
analyzer = BehaviorDefinitionAnalyzer()

# Behavior definition 파일 분석
with open('path/to/behavior.bdef', 'r') as f:
    content = f.read()

result = analyzer.analyze(content, 'behavior.bdef')

# 결과 접근
print(f"엔티티: {result['entity_name']}")
print(f"타입: {result['behavior_type']}")
print(f"기능: {result['features']}")
print(f"액션 수: {len(result['actions'])}")
print(f"검증 수: {len(result['validations'])}")
print(f"결정 수: {len(result['determinations'])}")
```

### 결과 구조

`analyze()` 메서드는 다음 구조의 딕셔너리를 반환합니다:

```python
{
    "file_path": str,              # 분석된 파일 경로
    "entity_name": str,            # 엔티티 이름 (예: "ZI_TRAVEL_M")
    "behavior_type": str,          # 타입: "managed", "unmanaged", "projection", "abstract", "unknown"
    "actions": [                   # 액션 목록
        {
            "name": str,           # 액션 이름
            "is_internal": bool,   # Internal 액션 여부
            "is_factory": bool,    # Factory 액션 여부
            "parameters": str,     # 파라미터 타입 (선택사항)
            "result": str          # 결과 카디널리티 (선택사항)
        }
    ],
    "validations": [               # 검증 목록
        {
            "name": str,           # 검증 이름
            "trigger": str,        # 트리거: "save" 또는 "modify"
            "fields": [str],       # 필드 이름 목록
            "operations": [str]    # 작업 목록: "create", "update", "delete"
        }
    ],
    "determinations": [            # 결정 목록
        {
            "name": str,           # 결정 이름
            "trigger": str,        # 트리거: "save" 또는 "modify"
            "fields": [str],       # 필드 이름 목록
            "operations": [str]    # 작업 목록
        }
    ],
    "features": [str],             # 활성화된 기능 목록
    "error": str                   # 오류 메시지 (선택사항, 분석 실패 시에만)
}
```

## Behavior 타입

### Managed Behavior

Managed behavior는 프레임워크 관리 영속성과 함께 자동 CRUD 작업을 제공합니다.

```abap
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;
}
```

**감지됨**: `"managed"`

### Unmanaged Behavior

Unmanaged behavior는 모든 작업에 대한 사용자 정의 구현이 필요합니다.

```abap
unmanaged implementation in class zbp_i_custom unique;

define behavior for ZI_CUSTOM_ENTITY alias CustomEntity
{
  create;
  update;
  delete;
}
```

**감지됨**: `"unmanaged"`

### Projection Behavior

Projection behavior는 소비 뷰에 사용되며 기본 behavior에 위임합니다.

```abap
projection;

define behavior for ZC_TRAVEL_M alias TravelProjection
use etag
{
  use create;
  use update;
  use delete;
}
```

**감지됨**: `"projection"`

## 액션

액션은 엔티티에서 수행할 수 있는 작업을 정의합니다.

### 표준 액션

```abap
action acceptTravel;
```

**추출 결과**:

```python
{
    "name": "acceptTravel",
    "is_internal": False,
    "is_factory": False,
    "parameters": None,
    "result": None
}
```

### 결과가 있는 액션

```abap
action acceptTravel result [1] $self;
```

**추출 결과**:

```python
{
    "name": "acceptTravel",
    "is_internal": False,
    "is_factory": False,
    "parameters": None,
    "result": "1"
}
```

### 파라미터 및 결과가 있는 액션

```abap
action processData parameter ZI_PROCESS_PARAM result [0..*] ZI_RESULT;
```

**추출 결과**:

```python
{
    "name": "processData",
    "is_internal": False,
    "is_factory": False,
    "parameters": "ZI_PROCESS_PARAM",
    "result": "0..*"
}
```

### Internal 액션

```abap
internal action recalculateTotalPrice;
```

**추출 결과**:

```python
{
    "name": "recalculateTotalPrice",
    "is_internal": True,
    "is_factory": False,
    "parameters": None,
    "result": None
}
```

### Factory 액션

```abap
factory action createFromTemplate parameter ZI_TEMPLATE;
```

**추출 결과**:

```python
{
    "name": "createFromTemplate",
    "is_internal": False,
    "is_factory": True,
    "parameters": "ZI_TEMPLATE",
    "result": None
}
```

## 검증

검증은 라이프사이클의 특정 시점에서 실행되는 검사를 정의합니다.

### Save 시 검증

```abap
validation validateAgency on save { field AgencyID; create; }
```

**추출 결과**:

```python
{
    "name": "validateAgency",
    "trigger": "save",
    "fields": ["AgencyID"],
    "operations": ["create"]
}
```

### 여러 필드가 있는 검증

```abap
validation validateDates on save {
    field BeginDate, EndDate, BookingDate;
    create;
    update;
}
```

**추출 결과**:

```python
{
    "name": "validateDates",
    "trigger": "save",
    "fields": ["BeginDate", "EndDate", "BookingDate"],
    "operations": ["create", "update"]
}
```

## 결정

결정은 자동 필드 계산 또는 업데이트를 정의합니다.

### Modify 시 결정

```abap
determination calculateTotalPrice on modify { field BookingFee, CurrencyCode; }
```

**추출 결과**:

```python
{
    "name": "calculateTotalPrice",
    "trigger": "modify",
    "fields": ["BookingFee", "CurrencyCode"],
    "operations": []
}
```

### Save 시 결정

```abap
determination setInitialStatus on save { create; }
```

**추출 결과**:

```python
{
    "name": "setInitialStatus",
    "trigger": "save",
    "fields": [],
    "operations": ["create"]
}
```

## 기능

분석기는 다음 기능을 감지합니다:

| 기능               | 감지 패턴                   | 설명                         |
| ------------------ | --------------------------- | ---------------------------- |
| `draft`            | `use draft` 또는 `with draft` | Draft 처리 활성화            |
| `etag`             | `etag master` 또는 `use etag` | ETag를 사용한 낙관적 잠금     |
| `lock`             | `lock master`               | 비관적 잠금                   |
| `authorization`    | `authorization master`      | 권한 검사                     |
| `numbering`        | `numbering managed`         | 관리되는 넘버링               |
| `strict`           | `strict (`                  | Strict 모드 활성화            |
| `persistent_table` | `persistent table`          | 영속 테이블 지정              |
| `early_numbering`  | `early numbering`           | Early 넘버링 전략             |
| `late_numbering`   | `late numbering`            | Late 넘버링 전략              |
| `side_effects`     | `side effects`              | Side Effect 정의              |

### 여러 기능이 있는 예제

```abap
managed implementation in class zbp_i_booking unique;
strict ( 2 );
with draft;

define behavior for ZI_BOOKING_M alias Booking
persistent table /dmo/booking
draft table /dmo/booking_d
lock master
authorization master ( instance )
etag master LocalLastChangedAt
early numbering
{
  create;
  update;
  delete;

  side effects { field CarrierID affects field FlightPrice; }
}
```

**감지된 기능**:

```python
[
    "draft",
    "etag",
    "lock",
    "authorization",
    "strict",
    "persistent_table",
    "early_numbering",
    "side_effects"
]
```

## 오류 처리

분석기는 포괄적인 오류 처리를 포함합니다:

```python
result = analyzer.analyze(invalid_content, "test.bdef")

if "error" in result and result["error"]:
    print(f"분석 실패: {result['error']}")
else:
    print("분석 성공")
```

일반적인 오류 시나리오:

- 빈 콘텐츠 또는 잘못된 콘텐츠
- 엔티티 이름 누락
- 잘못된 behavior definition 구문

## 다른 구성 요소와의 통합

`BehaviorDefinitionAnalyzer`는 다른 분석기와 함께 작동하도록 설계되었습니다:

```python
from src.analyzers import CDSViewAnalyzer, BehaviorDefinitionAnalyzer

cds_analyzer = CDSViewAnalyzer()
behavior_analyzer = BehaviorDefinitionAnalyzer()

# CDS 뷰 분석
cds_result = cds_analyzer.analyze(cds_content, "view.cds")

# 해당 behavior definition 분석
behavior_result = behavior_analyzer.analyze(behavior_content, "behavior.bdef")

# 엔티티 이름 비교
if cds_result["entity_name"] == behavior_result["entity_name"]:
    print("CDS 뷰와 behavior definition이 일치합니다")
```

## 모범 사례

1. **항상 오류 확인**: 처리하기 전에 결과의 `error` 필드를 확인하세요
2. **파일 경로 사용**: 더 나은 추적을 위해 의미 있는 파일 경로를 제공하세요
3. **누락된 데이터 처리**: 반복하기 전에 목록이 비어 있는지 확인하세요
4. **분석 결과 로깅**: 디버깅을 위해 내장 로거를 사용하세요

## 예제: 전체 분석

```python
from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer

analyzer = BehaviorDefinitionAnalyzer()

behavior_content = """
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  action acceptTravel result [1] $self;
  internal action recalculateTotalPrice;

  validation validateAgency on save { field AgencyID; create; }
  determination calculateTotalPrice on modify { field BookingFee; }
}
"""

result = analyzer.analyze(behavior_content, "zi_travel_m.bdef")

# 요약 출력
print(f"{result['entity_name']}의 Behavior Definition 분석")
print(f"타입: {result['behavior_type']}")
print(f"\n기능: {', '.join(result['features'])}")
print(f"\n액션: {len(result['actions'])}개")
for action in result['actions']:
    print(f"  - {action['name']}")

print(f"\n검증: {len(result['validations'])}개")
for validation in result['validations']:
    print(f"  - {validation['name']} ({validation['trigger']} 시)")

print(f"\n결정: {len(result['determinations'])}개")
for determination in result['determinations']:
    print(f"  - {determination['name']} ({determination['trigger']} 시)")
```

## 참고 자료

- [CDS View 분석기](cds_analyzer.md)
- [GitHub 클라이언트](github_client.md)
- [파일 가져오기](file_fetcher.md)
