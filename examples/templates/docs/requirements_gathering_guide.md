# SAP RAP Requirements Gathering Guide

## Overview

This guide provides a systematic, step-by-step approach to gathering business requirements for SAP RAP (RESTFUL ABAP Programming) applications. By following this structured process, you'll collect all necessary information to generate complete, production-ready RAP artifacts using the MCP template system.

**Purpose**: Transform business needs into structured co

**결과물**:

- 완전한 요구사항 문서
- 템플릿 생성을 위한 Context 데이터
- 생성될 아티팩트 목록

---

## Step 1: 비즈니스 엔티티 식별

### 목적

애플리케이션의 핵심 비즈니스 엔티티와 그들 간의 관계를 파악합니다.

### 질문 템플릿

#### 1.1 주요 엔티티 식별

**질문**: "어떤 비즈니스 객체를 관리하고 싶으신가요?"

**예제 답변** (Fiori Feature Showcase 기반):

- "Root 엔티티 (메인 비즈니스 객체)"
- "Child 엔티티 (Root의 하위 항목)"
- "Grandchild 엔티티 (Child의 하위 항목)"
- "Chart 엔티티 (Root의 차트 데이터)"

**수집 정보**:

```json
{
  "entities": [
    {
      "name": "Root",
      "type": "transactional",
      "description": "Main business object"
    },
    {
      "name": "Child",
      "type": "transactional",
      "description": "Child items of Root"
    }
  ]
}
```

#### 1.2 엔티티 타입 구분

**질문**: "각 엔티티는 마스터 데이터인가요, 트랜잭션 데이터인가요?"

**선택지**:

- **마스터 데이터**: 자주 변경되지 않는 기준 정보 (예: 고객, 제품, 부서)
- **트랜잭션 데이터**: 비즈니스 프로세스에서 생성되는 데이터 (예: 주문, 송장, 여행)

**예제 답변**:

- "Root는 트랜잭션 데이터입니다"
- "Contact는 마스터 데이터입니다"

**수집 정보**:

```json
{
  "entities": [
    {
      "name": "Root",
      "type": "transactional",
      "vdm_type": "TRANSACTIONAL"
    },
    {
      "name": "Contact",
      "type": "master",
      "vdm_type": "BASIC"
    }
  ]
}
```

#### 1.3 엔티티 간 관계

**질문**: "엔티티들 간의 관계는 어떻게 되나요?"

**관계 타입**:

- **Composition (구성)**: 부모가 삭제되면 자식도 삭제 (예: 주문-주문항목)
- **Association (연관)**: 독립적인 엔티티 간 참조 (예: 주문-고객)

**예제 답변** (Fiori Feature Showcase):

- "Root는 Child를 composition으로 가집니다 (1:N)"
- "Child는 Grandchild를 composition으로 가집니다 (1:N)"
- "Root는 Contact를 association으로 참조합니다 (N:1)"
- "Root는 Country를 association으로 참조합니다 (N:1)"

**수집 정보**:

```json
{
  "relationships": [
    {
      "parent": "Root",
      "child": "Child",
      "type": "composition",
      "cardinality": "0..*"
    },
    {
      "source": "Root",
      "target": "Contact",
      "type": "association",
      "cardinality": "0..1"
    }
  ]
}
```

### 체크리스트

- [ ] 모든 주요 엔티티 식별 완료
- [ ] 각 엔티티의 타입 (마스터/트랜잭션) 결정
- [ ] 엔티티 간 관계 (Composition/Association) 정의
- [ ] 관계의 Cardinality 결정

---

## Step 2: UI 요구사항 수집

### 목적

Fiori Elements 애플리케이션의 UI 구성 요소를 정의합니다.

### 질문 템플릿

#### 2.1 List Report 요구사항

**질문**: "List Report 화면에 어떤 컬럼을 표시하고 싶으신가요?"

**예제 답변** (Fiori Feature Showcase):

- "StringProperty (문자열 필드, 검색 가능)"
- "FieldWithPrice (가격 필드, 통화 포함)"
- "ContactID (연락처, Value Help 포함)"
- "CriticalityCode (상태, Criticality 표시)"

**수집 정보**:

```json
{
  "list_report": {
    "columns": [
      {
        "field": "StringProperty",
        "position": 10,
        "importance": "HIGH",
        "searchable": true,
        "fuzziness_threshold": 0.9
      },
      {
        "field": "FieldWithPrice",
        "position": 20,
        "importance": "HIGH",
        "searchable": true
      }
    ]
  }
}
```

**질문**: "어떤 필터를 제공하고 싶으신가요?"

**예제 답변**:

- "Country (국가 필터)"
- "CriticalityCode (상태 필터)"
- "ValidFrom/ValidTo (날짜 범위 필터)"

**수집 정보**:

```json
{
  "list_report": {
    "filters": [
      {
        "field": "Country",
        "position": 10,
        "value_help": "I_Country"
      },
      {
        "field": "CriticalityCode",
        "position": 20,
        "value_help": "/DMO/FSA_I_Criticality"
      }
    ]
  }
}
```

**질문**: "List Report에서 어떤 액션을 제공하고 싶으신가요?"

**예제 답변** (Fiori Feature Showcase):

- "Create (새 항목 생성)"
- "Copy (기존 항목 복사)"
- "Change Progress (진행률 변경)"
- "Change Criticality (상태 변경)"

**수집 정보**:

```json
{
  "list_report": {
    "actions": [
      {
        "name": "copyInstance",
        "type": "factory",
        "label": "Copy",
        "features": "instance"
      },
      {
        "name": "changeProgress",
        "type": "instance",
        "label": "Change Progress",
        "parameter": true
      }
    ]
  }
}
```

#### 2.2 Object Page 요구사항

**질문**: "Object Page를 어떤 섹션으로 구성하고 싶으신가요?"

**예제 답변**:

- "General Information (일반 정보)"
- "Contact Details (연락처 정보)"
- "Date & Time (날짜 및 시간)"
- "Child Items (하위 항목 테이블)"

**수집 정보**:

```json
{
  "object_page": {
    "sections": [
      {
        "id": "GeneralInfo",
        "label": "General Information",
        "position": 10,
        "type": "fieldGroup"
      },
      {
        "id": "ChildItems",
        "label": "Child Items",
        "position": 20,
        "type": "lineItem",
        "target": "_Child"
      }
    ]
  }
}
```

**질문**: "각 섹션에 어떤 필드를 표시하고 싶으신가요?"

**예제 답변** (General Information 섹션):

- "StringProperty (문자열)"
- "FieldWithPrice (가격)"
- "ContactID (연락처)"
- "Country (국가)"

**수집 정보**:

```json
{
  "object_page": {
    "field_groups": [
      {
        "qualifier": "GeneralInfo",
        "fields": [
          {
            "field": "StringProperty",
            "position": 10,
            "importance": "HIGH"
          },
          {
            "field": "FieldWithPrice",
            "position": 20,
            "importance": "HIGH"
          }
        ]
      }
    ]
  }
}
```

**질문**: "Object Page 헤더에 무엇을 표시하고 싶으신가요?"

**예제 답변**:

- "타이틀: StringProperty"
- "설명: Description"
- "이미지: ImageUrl"
- "상태: CriticalityCode"

**수집 정보**:

```json
{
  "object_page": {
    "header": {
      "type_name": "Root",
      "type_name_plural": "Roots",
      "title": "StringProperty",
      "description": "Description",
      "image_url": "ImageUrl"
    }
  }
}
```

### 체크리스트

- [ ] List Report 컬럼 정의 완료
- [ ] List Report 필터 정의 완료
- [ ] List Report 액션 정의 완료
- [ ] Object Page 섹션 구조 정의 완료
- [ ] 각 섹션의 필드 정의 완료
- [ ] Object Page 헤더 정의 완료

---

## Step 3: 비즈니스 로직 요구사항

### 목적

Validations, Determinations, Actions 등 비즈니스 로직을 정의합니다.

### 질문 템플릿

#### 3.1 Validations (검증)

**질문**: "어떤 데이터 검증이 필요한가요?"

**예제 답변** (Fiori Feature Showcase):

- "ValidTo는 ValidFrom보다 나중이어야 합니다"
- "Timezone은 유효한 값이어야 합니다"
- "Child의 Percentage는 0-100 사이여야 합니다"

**수집 정보**:

```json
{
  "validations": [
    {
      "name": "validateValidTo",
      "description": "Validate that ValidTo is after ValidFrom",
      "trigger": "save",
      "operations": ["create", "update"],
      "fields": ["ValidTo"],
      "logic": "ValidTo must be greater than ValidFrom"
    },
    {
      "name": "validateTimezone",
      "description": "Validate timezone value",
      "trigger": "save",
      "operations": ["create", "update"],
      "fields": ["SAPTimezone"]
    }
  ]
}
```

#### 3.2 Determinations (자동 설정)

**질문**: "어떤 값을 자동으로 계산하거나 설정해야 하나요?"

**예제 답변** (Fiori Feature Showcase):

- "IntegerValue가 변경되면 ProgressIntegerValue와 RadialIntegerValue를 자동 업데이트"
- "SAPTimezone이 변경되면 IANATimezone을 자동 설정"
- "Child가 생성되면 Root의 TimesChildCreated를 증가"

**수집 정보**:

```json
{
  "determinations": [
    {
      "name": "setIntegerValue",
      "description": "Update progress values when IntegerValue changes",
      "trigger": "modify",
      "fields": ["IntegerValue"],
      "affected_fields": ["ProgressIntegerValue", "RadialIntegerValue"]
    },
    {
      "name": "setTime",
      "description": "Set IANA timezone when SAP timezone changes",
      "trigger": "modify",
      "fields": ["SAPTimezone", "Timestamp"],
      "affected_fields": ["IANATimezone", "IANATimestamp"]
    }
  ]
}
```

#### 3.3 Actions (비즈니스 액션)

**질문**: "사용자가 실행할 수 있는 비즈니스 액션은 무엇인가요?"

**액션 타입**:

- **Instance Action**: 특정 인스턴스에 대해 실행
- **Factory Action**: 새 인스턴스 생성
- **Static Action**: 인스턴스와 무관하게 실행
- **Determine Action**: Validation/Determination 트리거

**예제 답변** (Fiori Feature Showcase):

- "Copy Instance (기존 항목 복사)"
- "Change Progress (진행률 변경, 파라미터 필요)"
- "Change Criticality (상태 변경, 파라미터 필요)"
- "Overwrite Timezone (타임존 덮어쓰기, deep parameter)"
- "Validate Date (날짜 검증 실행)"

**수집 정보**:

```json
{
  "actions": [
    {
      "name": "copyInstance",
      "type": "factory",
      "features": "instance",
      "cardinality": "[1]",
      "description": "Copy existing instance"
    },
    {
      "name": "changeProgress",
      "type": "instance",
      "features": "instance",
      "parameter": "/DMO/FSA_D_ChangeProgressP",
      "result": "[1] $self",
      "description": "Change progress value"
    },
    {
      "name": "overwriteTimezone",
      "type": "instance",
      "features": "instance",
      "parameter": "/DMO/FSA_D_OverwriteTimezoneP",
      "deep": true,
      "description": "Overwrite timezone"
    },
    {
      "name": "validateDate",
      "type": "determine",
      "validations": ["validateValidTo"],
      "description": "Trigger date validation"
    }
  ]
}
```

#### 3.4 Side Effects

**질문**: "필드나 액션 실행 시 자동으로 업데이트되어야 하는 다른 필드가 있나요?"

**Side Effects 타입**:

- **Field → Field**: 필드 변경 시 다른 필드 업데이트
- **Field → Entity**: 필드 변경 시 연관 엔티티 리프레시
- **Action → Field**: 액션 실행 시 필드 업데이트
- **Action → Permissions**: 액션 실행 시 권한 재계산

**예제 답변** (Fiori Feature Showcase):

- "IntegerValue 변경 시 ProgressIntegerValue, RadialIntegerValue 업데이트"
- "SAPTimezone 변경 시 IANATimestamp, IANATimezone 업데이트"
- "changeCriticality 액션 실행 시 CriticalityCode 업데이트"
- "Child 엔티티 변경 시 Root의 TotalPieces 업데이트"

**수집 정보**:

```json
{
  "side_effects": [
    {
      "source_type": "field",
      "source": "IntegerValue",
      "affects_type": "field",
      "affects": ["ProgressIntegerValue", "RadialIntegerValue"]
    },
    {
      "source_type": "action",
      "source": "changeCriticality",
      "affects_type": "field",
      "affects": ["CriticalityCode"]
    },
    {
      "source_type": "determine_action",
      "source": "validateDate",
      "executed_on": "field ValidTo",
      "affects_type": "messages",
      "affects": []
    }
  ]
}
```

### 체크리스트

- [ ] 모든 Validations 정의 완료
- [ ] 모든 Determinations 정의 완료
- [ ] 모든 Actions 정의 완료
- [ ] Side Effects 정의 완료

---

## Step 4: 데이터 모델 요구사항

### 목적

테이블 구조, 필드 타입, Value Help 등을 정의합니다.

### 질문 템플릿

#### 4.1 필드 정의

**질문**: "각 엔티티에 어떤 필드가 필요한가요?"

**필드 카테고리**:

- **Key Fields**: 기술 키 (ID, UUID 등)
- **Business Fields**: 비즈니스 데이터
- **ABP Fields**: 표준 감사 필드 (CreatedBy, CreatedAt 등)

**예제 답변** (Fiori Feature Showcase Root 엔티티):

**Key Fields**:

- "ID (UUID, 자동 생성)"

**Business Fields**:

- "StringProperty (문자열, 필수, Semantic Key)"
- "FieldWithPrice (금액, 통화: IsoCurrency)"
- "FieldWithQuantity (수량, 단위: Uom)"
- "ContactID (외래 키 → Contact)"
- "CriticalityCode (외래 키 → Criticality)"
- "Email (이메일 주소)"
- "Telephone (전화번호)"
- "ImageUrl (이미지 URL)"
- "ValidFrom (날짜)"
- "ValidTo (날짜)"
- "SAPTimezone (타임존)"
- "Timestamp (타임스탬프)"

**ABP Fields**:

- "CreatedBy, CreatedAt, LocalLastChangedBy, LocalLastChangedAt, LastChangedAt"

**수집 정보**:

```json
{
  "fields": [
    {
      "name": "ID",
      "cds_name": "ID",
      "db_name": "id",
      "type": "key",
      "data_type": "UUID",
      "length": 16,
      "is_key": true,
      "numbering": "managed"
    },
    {
      "name": "StringProperty",
      "cds_name": "StringProperty",
      "db_name": "string_property",
      "type": "business",
      "data_type": "CHAR",
      "length": 40,
      "is_key": false,
      "mandatory": true,
      "readonly_update": true,
      "semantic_key": true
    },
    {
      "name": "FieldWithPrice",
      "cds_name": "FieldWithPrice",
      "db_name": "field_with_price",
      "type": "business",
      "data_type": "CURR",
      "length": 15,
      "decimals": 2,
      "semantics": "amount.currencyCode",
      "currency_field": "IsoCurrency"
    }
  ]
}
```

#### 4.2 Value Help 요구사항

**질문**: "어떤 필드에 Value Help (검색 도움)가 필요한가요?"

**Value Help 타입**:

- **Standard VH**: 표준 SAP Value Help (I_Currency, I_Country 등)
- **Custom VH**: 커스텀 Value Help View
- **Dependent VH**: 다른 필드에 종속적인 Value Help
- **Collective VH**: 여러 필드를 동시에 채우는 Value Help

**예제 답변** (Fiori Feature Showcase):

- "ContactID → /DMO/FSA_I_Contact (Dependent on Country)"
- "Country → /DMO/FSA_D_CountryCVH (Collective with Region)"
- "Region → I_RegionVH (Dependent on Country, useForValidation)"
- "IsoCurrency → I_CurrencyStdVH"
- "Uom → I_UnitOfMeasureStdVH"

**수집 정보**:

```json
{
  "value_helps": [
    {
      "field": "ContactID",
      "entity": "/DMO/FSA_I_Contact",
      "element": "ID",
      "label": "Contacts",
      "type": "dependent",
      "additional_binding": [
        {
          "element": "Country",
          "local_element": "Country",
          "usage": "FILTER"
        }
      ]
    },
    {
      "field": "Country",
      "entity": "/DMO/FSA_D_CountryCVH",
      "element": "Country",
      "type": "collective",
      "additional_binding": [
        {
          "element": "Region",
          "local_element": "Region",
          "usage": "RESULT"
        }
      ]
    },
    {
      "field": "Region",
      "entity": "I_RegionVH",
      "element": "Region",
      "qualifier": "RegionValueHelp",
      "use_for_validation": true,
      "type": "dependent",
      "additional_binding": [
        {
          "element": "Country",
          "local_element": "Country",
          "usage": "FILTER"
        }
      ]
    }
  ]
}
```

#### 4.3 Semantic 어노테이션

**질문**: "특별한 의미를 가진 필드가 있나요?"

**Semantic 타입**:

- **@Semantics.imageUrl**: 이미지 URL
- **@Semantics.eMail.address**: 이메일 주소
- **@Semantics.telephone.type**: 전화번호
- **@Semantics.amount.currencyCode**: 금액 (통화 참조)
- **@Semantics.quantity.unitOfMeasure**: 수량 (단위 참조)
- **@Semantics.user.createdBy**: 생성자
- **@Semantics.systemDateTime.createdAt**: 생성일시
- **@Semantics.timeZone**: 타임존
- **@Semantics.timeZoneReference**: 타임존 참조
- **@Semantics.largeObject**: 첨부파일

**예제 답변** (Fiori Feature Showcase):

- "ImageUrl → imageUrl"
- "Email → eMail.address"
- "Telephone → telephone.type: [#CELL]"
- "FieldWithPrice → amount.currencyCode: 'IsoCurrency'"
- "FieldWithQuantity → quantity.unitOfMeasure: 'Uom'"
- "SAPTimezone → timeZone"
- "IANATimestamp → timeZoneReference: 'IANATimezone'"

**수집 정보**:

```json
{
  "semantic_fields": [
    {
      "field": "ImageUrl",
      "semantic": "imageUrl"
    },
    {
      "field": "Email",
      "semantic": "eMail.address"
    },
    {
      "field": "Telephone",
      "semantic": "telephone.type",
      "type": "#CELL"
    },
    {
      "field": "FieldWithPrice",
      "semantic": "amount.currencyCode",
      "reference_field": "IsoCurrency"
    }
  ]
}
```

#### 4.4 첨부파일 지원

**질문**: "첨부파일을 저장해야 하는 필드가 있나요?"

**예제 답변** (Fiori Feature Showcase):

- "TypeRawstring (첨부파일 바이너리)"
- "StreamMimeType (MIME 타입)"
- "TypeSstring (파일명)"

**수집 정보**:

```json
{
  "attachments": [
    {
      "field": "TypeRawstring",
      "mime_type_field": "StreamMimeType",
      "file_name_field": "TypeSstring",
      "acceptable_mime_types": ["image/*", "application/*"],
      "cache_control_max_age": "MEDIUM",
      "content_disposition": "ATTACHMENT"
    }
  ]
}
```

### 체크리스트

- [ ] 모든 필드 정의 완료 (Key, Business, ABP)
- [ ] 필드 타입 및 길이 결정
- [ ] Value Help 정의 완료
- [ ] Semantic 어노테이션 정의 완료
- [ ] 첨부파일 필드 정의 완료 (필요 시)

---

## Step 5: 권한 및 보안 요구사항

### 목적

필드 레벨, 액션 레벨, 인스턴스 레벨 권한을 정의합니다.

### 질문 템플릿

#### 5.1 필드 레벨 권한

**질문**: "어떤 필드를 읽기 전용으로 만들어야 하나요?"

**필드 제어 타입**:

- **readonly**: 항상 읽기 전용
- **readonly : update**: 업데이트 시에만 읽기 전용
- **mandatory**: 필수 입력
- **mandatory : create**: 생성 시에만 필수
- **features : instance**: 인스턴스별 동적 제어

**예제 답변** (Fiori Feature Showcase):

- "ID는 항상 읽기 전용 (자동 생성)"
- "StringProperty는 업데이트 시 읽기 전용"
- "Email은 필수 입력"
- "TimesChildCreated는 인스턴스별 동적 제어"

**수집 정보**:

```json
{
  "field_controls": [
    {
      "field": "ID",
      "readonly": true,
      "numbering": "managed"
    },
    {
      "field": "StringProperty",
      "mandatory_create": true,
      "readonly_update": true
    },
    {
      "field": "Email",
      "mandatory": true
    },
    {
      "field": "TimesChildCreated",
      "features": "instance"
    }
  ]
}
```

#### 5.2 액션 레벨 권한

**질문**: "어떤 액션을 동적으로 활성화/비활성화해야 하나요?"

**예제 답변** (Fiori Feature Showcase):

- "copyInstance는 특정 조건에서만 활성화"
- "overwriteTimezone은 권한이 있는 사용자만 실행 가능"
- "resetTimesChildCreated는 TimesChildCreated > 0일 때만 활성화"

**수집 정보**:

```json
{
  "action_controls": [
    {
      "action": "copyInstance",
      "features": "instance",
      "condition": "Custom logic in get_instance_features"
    },
    {
      "action": "overwriteTimezone",
      "features": "instance",
      "condition": "User has authorization"
    },
    {
      "action": "resetTimesChildCreated",
      "features": "instance",
      "condition": "TimesChildCreated > 0"
    }
  ]
}
```

#### 5.3 인스턴스 기반 권한

**질문**: "CRUD 작업을 인스턴스별로 제어해야 하나요?"

**예제 답변** (Fiori Feature Showcase):

- "Update는 특정 상태에서만 가능"
- "Delete는 DeleteHidden 필드 값에 따라 제어"
- "Child 생성은 Root의 DisableChildOperation 필드에 따라 제어"

**수집 정보**:

```json
{
  "instance_controls": [
    {
      "operation": "update",
      "features": "instance",
      "condition": "Status allows update"
    },
    {
      "operation": "delete",
      "features": "instance",
      "condition": "DeleteHidden = false"
    }
  ]
}
```

#### 5.4 Authorization Master/Dependent

**질문**: "권한 체크를 어떻게 수행해야 하나요?"

**권한 타입**:

- **authorization master (instance)**: 인스턴스별 권한 체크
- **authorization master (global)**: 전역 권한 체크
- **authorization dependent by \_Parent**: 부모 엔티티의 권한 상속

**예제 답변** (Fiori Feature Showcase):

- "Root는 인스턴스별 권한 체크"
- "Child는 Root의 권한 상속"
- "Grandchild는 Root의 권한 상속"

**수집 정보**:

```json
{
  "authorization": {
    "Root": {
      "type": "master",
      "level": "instance"
    },
    "Child": {
      "type": "dependent",
      "parent": "_Root"
    },
    "Grandchild": {
      "type": "dependent",
      "parent": "_Root"
    }
  }
}
```

### 체크리스트

- [ ] 필드 레벨 권한 정의 완료
- [ ] 액션 레벨 권한 정의 완료
- [ ] 인스턴스 기반 CRUD 권한 정의 완료
- [ ] Authorization 구조 정의 완료

---

## 요구사항 수집 완료 체크리스트

### 전체 체크리스트

- [ ] **Step 1**: 비즈니스 엔티티 식별 완료
- [ ] **Step 2**: UI 요구사항 수집 완료
- [ ] **Step 3**: 비즈니스 로직 요구사항 완료
- [ ] **Step 4**: 데이터 모델 요구사항 완료
- [ ] **Step 5**: 권한 및 보안 요구사항 완료

### 생성될 아티팩트 목록

수집된 요구사항을 바탕으로 다음 아티팩트가 생성됩니다:

1. **Table Definitions** (`.tabl`)

   - Root 테이블
   - Root Draft 테이블
   - Child 테이블
   - Child Draft 테이블

2. **CDS Views** (`.ddls`)

   - Interface Views (ZI\_\*)
   - Root Views (ZR\_\*)
   - Consumption Views (ZC\_\*)
   - Value Help Views (\*\_STDVH)

3. **Behavior Definitions** (`.bdef`)

   - Root Behavior Definition (ZR\_\*)
   - Projection Behavior Definition (ZC\_\*)

4. **Behavior Implementations** (`.abap`)

   - Root Behavior Implementation Class
   - Projection Behavior Implementation Class

5. **Service Definition** (`.srvd`)

   - OData Service Definition

6. **Service Binding** (`.srvb`)

   - OData V4 UI Service Binding

7. **Metadata Extensions** (`.ddlx`) - Optional
   - UI Annotations

---

## 다음 단계: Context 데이터 생성 및 템플릿 실행

### 1. Context 데이터 생성 방법

수집된 요구사항을 템플릿 실행을 위한 Context JSON 데이터로 변환합니다.

#### 1.1 Root Entity Context 생성

**파일**: `context/root_entity_context.json`

```json
{
  "entity": {
    "view_name": "ZR_ROOT",
    "description": "Root Entity",
    "table_name": "zroot",
    "draft_table_name": "ZROOT_D",
    "vdm_type": "TRANSACTIONAL",
    "semantic_key": ["StringProperty"],
    "fields": [
      {
        "source_name": "id",
        "cds_name": "ID",
        "is_key": true,
        "data_type": "UUID",
        "length": 16,
        "description": "Root ID",
        "numbering": "managed"
      },
      {
        "source_name": "string_property",
        "cds_name": "StringProperty",
        "is_key": false,
        "data_type": "CHAR",
        "length": 40,
        "description": "String Property",
        "mandatory": true,
        "readonly_update": true,
        "semantic_key": true,
        "search": {
          "default_element": true,
          "fuzziness_threshold": 0.9
        }
      },
      {
        "source_name": "field_with_price",
        "cds_name": "FieldWithPrice",
        "data_type": "CURR",
        "length": 15,
        "decimals": 2,
        "description": "Price Field",
        "semantics": "amount.currencyCode",
        "currency_field": "IsoCurrency",
        "search": {
          "default_element": true
        }
      },
      {
        "source_name": "contact_id",
        "cds_name": "ContactID",
        "data_type": "UUID",
        "length": 16,
        "description": "Contact ID",
        "value_help": {
          "entity": "/DMO/FSA_I_Contact",
          "element": "ID",
          "label": "Contacts",
          "additional_binding": [
            {
              "element": "Country",
              "local_element": "Country",
              "usage": "FILTER"
            }
          ]
        }
      },
      {
        "source_name": "email",
        "cds_name": "Email",
        "data_type": "CHAR",
        "length": 241,
        "description": "Email Address",
        "semantics": "eMail.address",
        "mandatory": true
      },
      {
        "source_name": "image_url",
        "cds_name": "ImageUrl",
        "data_type": "CHAR",
        "length": 255,
        "description": "Image URL",
        "semantics": "imageUrl"
      }
    ],
    "compositions": [
      {
        "alias": "_Child",
        "target_entity": "ZI_CHILD",
        "cardinality": "0..*"
      }
    ],
    "associations": [
      {
        "alias": "_Contact",
        "target_entity": "/DMO/FSA_I_Contact",
        "cardinality": "0..1",
        "source_field": "ContactID",
        "target_field": "ID"
      },
      {
        "alias": "_Currency",
        "target_entity": "I_Currency",
        "cardinality": "0..1",
        "source_field": "IsoCurrency",
        "target_field": "Currency"
      }
    ]
  }
}
```

#### 1.2 Behavior Definition Context 생성

**파일**: `context/behavior_context.json`

```json
{
  "behavior": {
    "entity_name": "ZR_ROOT",
    "alias": "_Root",
    "scenario": "managed",
    "implementation_class": "ZBP_R_ROOT",
    "strict_mode": 2,
    "with_draft": true,
    "persistent_table": "zroot",
    "draft_table": "ZROOT_D",
    "etag_master": "LocalLastChangedAt",
    "lock_master": "total etag LastChangedAt",
    "authorization_master": "instance",
    "early_numbering": false,
    "create_enabled": true,
    "update_enabled": true,
    "delete_enabled": true,
    "features_control": {
      "update": "instance",
      "delete": "instance"
    },
    "mandatory_fields": ["StringProperty", "Email"],
    "readonly_fields": ["ID", "CreatedBy", "CreatedAt"],
    "readonly_update_fields": ["StringProperty"],
    "field_mappings": [
      { "cds_field": "ID", "db_field": "id" },
      { "cds_field": "StringProperty", "db_field": "string_property" },
      { "cds_field": "FieldWithPrice", "db_field": "field_with_price" }
    ],
    "validations": [
      {
        "name": "validateValidTo",
        "description": "Validate that ValidTo is after ValidFrom",
        "trigger": "save",
        "operations": ["create", "update"],
        "fields": ["ValidTo"]
      },
      {
        "name": "validateTimezone",
        "description": "Validate timezone value",
        "trigger": "save",
        "operations": ["create", "update"],
        "fields": ["SAPTimezone"]
      }
    ],
    "determinations": [
      {
        "name": "setIntegerValue",
        "description": "Update progress values when IntegerValue changes",
        "trigger": "modify",
        "fields": ["IntegerValue"]
      },
      {
        "name": "setTime",
        "description": "Set IANA timezone when SAP timezone changes",
        "trigger": "modify",
        "fields": ["SAPTimezone", "Timestamp"]
      }
    ],
    "actions": [
      {
        "name": "copyInstance",
        "type": "factory",
        "features": "instance",
        "cardinality": "[1]",
        "description": "Copy existing instance"
      },
      {
        "name": "changeProgress",
        "type": "instance",
        "features": "instance",
        "parameter": "/DMO/FSA_D_ChangeProgressP",
        "result": "[1] $self",
        "description": "Change progress value"
      },
      {
        "name": "overwriteTimezone",
        "type": "instance",
        "features": "instance",
        "parameter": "/DMO/FSA_D_OverwriteTimezoneP",
        "deep": true,
        "description": "Overwrite timezone with deep parameter"
      },
      {
        "name": "validateDate",
        "type": "determine",
        "validations": ["validateValidTo"],
        "description": "Trigger date validation"
      }
    ],
    "side_effects": [
      {
        "source_type": "field",
        "source": "IntegerValue",
        "affects_type": "field",
        "affects": ["ProgressIntegerValue", "RadialIntegerValue"]
      },
      {
        "source_type": "field",
        "source": "SAPTimezone",
        "affects_type": "field",
        "affects": ["IANATimestamp", "IANATimezone"]
      },
      {
        "source_type": "action",
        "source": "changeCriticality",
        "affects_type": "field",
        "affects": ["CriticalityCode"]
      },
      {
        "source_type": "determine_action",
        "source": "validateDate",
        "executed_on": "field ValidTo",
        "affects_type": "messages",
        "affects": []
      }
    ],
    "draft_actions": {
      "edit": true,
      "activate": true,
      "discard": true,
      "resume": true,
      "prepare": {
        "enabled": true,
        "validations": ["validateValidTo", "validateTimezone"]
      }
    },
    "associations": [
      {
        "alias": "_Child",
        "create": true,
        "with_draft": true
      }
    ],
    "child_behaviors": [
      {
        "entity_name": "ZI_CHILD",
        "alias": "_Child",
        "implementation_class": "ZBP_I_CHILD",
        "persistent_table": "zchild",
        "draft_table": "ZCHILD_D",
        "etag_master": "LocalLastChangedAt",
        "lock_dependent_by": "_Root",
        "authorization_dependent_by": "_Root",
        "late_numbering": true,
        "update_enabled": true,
        "delete_enabled": true,
        "parent_association": "_Root"
      }
    ]
  }
}
```

#### 1.3 UI Annotations Context 생성

**파일**: `context/ui_annotations_context.json`

```json
{
  "ui": {
    "entity_name": "ZC_ROOT",
    "list_report": {
      "columns": [
        {
          "field": "StringProperty",
          "position": 10,
          "importance": "HIGH"
        },
        {
          "field": "FieldWithPrice",
          "position": 20,
          "importance": "HIGH"
        },
        {
          "field": "ContactID",
          "position": 30,
          "importance": "MEDIUM"
        },
        {
          "field": "CriticalityCode",
          "position": 40,
          "importance": "HIGH",
          "criticality": "CriticalityCode"
        }
      ],
      "filters": [
        {
          "field": "Country",
          "position": 10
        },
        {
          "field": "CriticalityCode",
          "position": 20
        },
        {
          "field": "ValidFrom",
          "position": 30
        },
        {
          "field": "ValidTo",
          "position": 40
        }
      ]
    },
    "object_page": {
      "header": {
        "type_name": "Root",
        "type_name_plural": "Roots",
        "title": "StringProperty",
        "description": "Description",
        "image_url": "ImageUrl"
      },
      "facets": [
        {
          "id": "GeneralInfo",
          "purpose": "STANDARD",
          "type": "FIELDGROUP_REFERENCE",
          "label": "General Information",
          "position": 10,
          "target_qualifier": "GeneralInfo"
        },
        {
          "id": "ContactDetails",
          "purpose": "STANDARD",
          "type": "FIELDGROUP_REFERENCE",
          "label": "Contact Details",
          "position": 20,
          "target_qualifier": "ContactDetails"
        },
        {
          "id": "ChildItems",
          "purpose": "STANDARD",
          "type": "LINEITEM_REFERENCE",
          "label": "Child Items",
          "position": 30,
          "target_element": "_Child"
        }
      ],
      "field_groups": [
        {
          "qualifier": "GeneralInfo",
          "fields": [
            {
              "field": "StringProperty",
              "position": 10,
              "importance": "HIGH"
            },
            {
              "field": "FieldWithPrice",
              "position": 20,
              "importance": "HIGH"
            },
            {
              "field": "FieldWithQuantity",
              "position": 30,
              "importance": "MEDIUM"
            }
          ]
        },
        {
          "qualifier": "ContactDetails",
          "fields": [
            {
              "field": "ContactID",
              "position": 10,
              "importance": "HIGH"
            },
            {
              "field": "Email",
              "position": 20,
              "importance": "HIGH"
            },
            {
              "field": "Telephone",
              "position": 30,
              "importance": "MEDIUM"
            }
          ]
        }
      ]
    }
  }
}
```

### 2. 템플릿 실행 방법

#### 2.1 MCP 도구를 통한 실행

**Option 1: 전체 RAP 프로그램 생성**

```python
# MCP Tool: generate_full_rap_program
{
  "requirements": "수집된 요구사항 전체 텍스트",
  "naming_prefix": "Z_",
  "scenario": "managed",
  "include_uuid_key": true,
  "include_audit_fields": true,
  "include_validations": true,
  "include_actions": ["copyInstance", "changeProgress", "changeCriticality"],
  "app_type": "list_report",
  "binding_type": "odata_v4_ui"
}
```

**Option 2: 개별 아티팩트 생성**

```python
# Step 1: Table Definition 생성
# MCP Tool: generate_table_design
{
  "requirements": "Root 엔티티 요구사항",
  "table_name": "ZROOT",
  "naming_prefix": "Z_",
  "include_uuid_key": true,
  "include_audit_fields": true
}

# Step 2: CDS Views 생성
# MCP Tool: generate_cds_views
{
  "table_design": {
    # generate_table_design의 출력 사용
  },
  "view_type": "both",  # interface, consumption, both
  "include_ui_annotations": true,
  "include_value_help": true,
  "associations": [
    {
      "alias": "_Contact",
      "target": "/DMO/FSA_I_Contact",
      "cardinality": "0..1",
      "on_condition": "$projection.ContactID = _Contact.ID"
    }
  ]
}

# Step 3: Behavior Definition 생성
# MCP Tool: generate_behavior_definition
{
  "cds_view": {
    # generate_cds_views의 출력 사용
  },
  "scenario": "managed",
  "include_validations": true,
  "include_determinations": true,
  "include_actions": true,
  "requirements": {
    "validations": [...],
    "determinations": [...],
    "actions": [...]
  }
}

# Step 4: Behavior Implementation 생성
# MCP Tool: generate_behavior_implementation
{
  "behavior_definition": {
    # generate_behavior_definition의 출력 사용
  },
  "include_method_implementations": true
}

# Step 5: Service Definition 생성
# MCP Tool: generate_service_definition
{
  "cds_views": [
    # generate_cds_views의 출력 배열
  ],
  "service_name": "Z_ROOT_SERVICE",
  "description": "Root Service",
  "expose_associations": true
}

# Step 6: Service Binding 생성
# MCP Tool: generate_service_binding
{
  "service_definition": {
    # generate_service_definition의 출력 사용
  },
  "binding_type": "odata_v4_ui",
  "app_type": "list_report",
  "binding_name": "Z_ROOT_SERVICE_UI"
}
```

#### 2.2 Python 스크립트를 통한 실행

**파일**: `generate_rap_app.py`

```python
import json
from src.tools.template_manager import TemplateManager

# Context 데이터 로드
with open('context/root_entity_context.json', 'r') as f:
    entity_context = json.load(f)

with open('context/behavior_context.json', 'r') as f:
    behavior_context = json.load(f)

# Template Manager 초기화
tm = TemplateManager(base_template_dir='templates')

# 1. Root View 생성
root_view = tm.render_template('cds/root_view.cds.j2', entity_context)
with open('output/ZR_ROOT.ddls', 'w') as f:
    f.write(root_view)

# 2. Consumption View 생성
consumption_view = tm.render_template('cds/consumption_view.cds.j2', entity_context)
with open('output/ZC_ROOT.ddls', 'w') as f:
    f.write(consumption_view)

# 3. Behavior Definition 생성
behavior_def = tm.render_template('behavior/behavior_definition.bdef.j2', behavior_context)
with open('output/ZR_ROOT.bdef', 'w') as f:
    f.write(behavior_def)

# 4. Behavior Implementation 생성
behavior_impl = tm.render_template('behavior/behavior_implementation.abap.j2', behavior_context)
with open('output/ZBP_R_ROOT.abap', 'w') as f:
    f.write(behavior_impl)

print("✓ All artifacts generated successfully!")
```

#### 2.3 CLI를 통한 실행

```bash
# 전체 RAP 프로그램 생성
python -m src.tools.generate_full_rap \
  --requirements "requirements.txt" \
  --prefix "Z_" \
  --scenario "managed" \
  --output-dir "output/"

# 개별 아티팩트 생성
python -m src.tools.generate_cds_views \
  --context "context/root_entity_context.json" \
  --view-type "both" \
  --output-dir "output/"
```

### 3. 생성된 코드 검증

#### 3.1 구문 검증

```python
# MCP Tool: validate_generated_code
{
  "code": "생성된 CDS View 코드",
  "code_type": "cds_view",
  "check_best_practices": true
}
```

**검증 항목**:

- Jinja2 구문 오류
- SAP RAP 네이밍 컨벤션
- 필수 어노테이션 존재 여부
- Association/Composition 구문
- Field mapping 정확성

#### 3.2 Fiori Feature Showcase와 비교

**비교 체크리스트**:

- [ ] 모든 주요 어노테이션 포함 (`@VDM.viewType`, `@ObjectModel`, `@Semantics` 등)
- [ ] Value Help 정의 정확성 (additionalBinding, usage)
- [ ] Side Effects 정의 완전성
- [ ] Behavior 패턴 일치 (strict mode, features control)
- [ ] Draft 지원 구문 정확성
- [ ] Association/Composition 구조 일치

#### 3.3 수동 검증

```bash
# 1. 생성된 파일 목록 확인
ls -la output/

# 2. 각 파일 내용 확인
cat output/ZR_ROOT.ddls
cat output/ZC_ROOT.ddls
cat output/ZR_ROOT.bdef
cat output/ZBP_R_ROOT.abap

# 3. Fiori Feature Showcase 예제와 비교
diff output/ZR_ROOT.ddls abap-platform-fiori-feature-showcase/src/...
```

### 4. ABAP 시스템 배포

#### 4.1 abapGit을 통한 배포

```bash
# 1. abapGit 저장소 생성
# 2. 생성된 파일을 저장소에 복사
cp output/* abapgit-repo/src/

# 3. abapGit에서 Pull 실행
# 4. 활성화 및 테스트
```

#### 4.2 ADT (ABAP Development Tools)를 통한 배포

1. Eclipse ADT에서 프로젝트 열기
2. 생성된 파일을 해당 패키지에 복사
3. 각 아티팩트 활성화
4. Service Binding 게시
5. Fiori Elements 앱 미리보기

### 5. 테스트 및 검증

#### 5.1 기능 테스트

- [ ] List Report 화면 로드
- [ ] 필터 동작 확인
- [ ] Value Help 동작 확인
- [ ] Object Page 네비게이션
- [ ] CRUD 작업 (Create, Read, Update, Delete)
- [ ] Draft 기능 (Edit, Save, Activate, Discard)
- [ ] Validations 실행 확인
- [ ] Determinations 실행 확인
- [ ] Actions 실행 확인
- [ ] Side Effects 동작 확인

#### 5.2 성능 테스트

- [ ] 대량 데이터 로드 시간
- [ ] 검색 응답 시간
- [ ] Value Help 응답 시간
- [ ] Draft 저장 시간

#### 5.3 보안 테스트

- [ ] 권한 체크 동작 확인
- [ ] 필드 레벨 권한 확인
- [ ] 액션 레벨 권한 확인
- [ ] 인스턴스 기반 권한 확인

---

## 참고 자료

### SAP 공식 문서

- [SAP RAP100 Workshop](https://github.com/SAP-samples/abap-platform-rap100)
- [SAP RAP110 Workshop](https://github.com/SAP-samples/abap-platform-rap110)
- [SAP Fiori Feature Showcase](https://github.com/SAP-samples/abap-platform-fiori-feature-showcase)

### 프로젝트 문서

- [Template README](../README.md)
- [Pattern Comparison](./pattern_comparison.md)
- [SAP Official Patterns](./sap_official_patterns.md)
- [Fiori Feature Showcase Patterns](./fiori_feature_showcase_patterns.md)

### 예제

- [Full Program Example](../../examples/generate_full_program_example.md)
- [CDS Generator Example](../../examples/cds_generator_example.py)
- [Behavior Generator Example](../../examples/generate_behavior_example.md)

---

**문서 작성일**: 2025-10-20  
**작성자**: Kiro AI Assistant  
**버전**: 1.0
