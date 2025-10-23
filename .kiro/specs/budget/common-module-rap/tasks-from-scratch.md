# Common Module RAP - 처음부터 구현 가이드 (SAP BTP)

## 📌 개요

이 문서는 **SAP BTP 환경**에서 완전히 새로운 프로젝트로 Common Module RAP을 처음부터 구현하는 순서를 정의합니다.

**환경:**

- SAP BTP ABAP Environment (Steampunk)
- 개발 도구: ADT (ABAP Development Tools - Eclipse)
- ⚠️ SE11, SE80 같은 GUI 트랜잭션 사용 불가
- ⚠️ 도메인/데이터 엘리먼트 직접 생성 불가 (Built-in Types 사용)

**모든 작업은 ADT에서만 수행됩니다.**

---

## 🎯 전체 구현 순서 (High-Level)

```
1. 패키지 생성 (ADT)
   ↓
2. 데이터베이스 테이블 생성 (CDS Table Definition)
   ↓
3. 공통코드 RAP 구현 (핵심 엔티티)
   ↓
4. 시스템 설정 RAP 구현 (공통코드 의존)
   ↓
5. 회계연도 RAP 구현 (독립적)
   ↓
6. 고급 기능 추가 (Functions, Events, Optimization)
   ↓
7. 통합 및 테스트
```

---

## Phase 0: 기반 설정

### 0.1 패키지 생성

**작업 순서 (ADT):**

1. Project Explorer에서 프로젝트 우클릭
2. New → ABAP Package
3. 패키지 정보 입력:
   - Name: `ZEA_CMM`
   - Description: `공통 모듈 (Common Module)`
   - Package Type: `Development`
4. Transport Request 선택 또는 생성
5. Finish

**체크포인트:**

- [ ] ZEA_CMM 패키지 생성 완료
- [ ] Transport Request 생성 완료

---

## Phase 1: 데이터베이스 테이블 생성

### 1.1 공통코드 테이블 (ZEA_CODE)

**작업 순서 (ADT):**

1. ZEA_CMM 패키지 우클릭
2. New → Other ABAP Repository Object
3. Core Data Services → Data Definition 선택
4. Name: `ZEA_CODE`
5. Description: `공통코드 테이블`
6. 코드 작성:

```abap
@EndUserText.label : '공통코드 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_code {
  key client            : abap.clnt not null;
  key code_id           : sysuuid_x16 not null;

  code_group            : abap.char(20) not null;
  code_value            : abap.char(20) not null;
  code_name_ko          : abap.char(100) not null;
  code_name_en          : abap.char(100);
  code_desc             : abap.char(500);

  parent_code_id        : sysuuid_x16;
  sort_order            : abap.int4;
  is_system             : abap.char(1);
  is_active             : abap.char(1);

  @Semantics.user.createdBy : true
  created_by            : abp_creation_user;
  @Semantics.systemDateTime.createdAt : true
  created_at            : abp_creation_tstmpl;
  @Semantics.user.lastChangedBy : true
  last_changed_by       : abp_locinst_lastchange_user;
  @Semantics.systemDateTime.lastChangedAt : true
  last_changed_at       : abp_locinst_lastchange_tstmpl;
  @Semantics.systemDateTime.localInstanceLastChangedAt : true
  local_last_changed_at : abp_locinst_lastchange_tstmpl;
}
```

7. 활성화 (Ctrl+F3)

**체크포인트:**

- [ ] ZEA_CODE 테이블 생성 완료
- [ ] 모든 필드 정의 완료
- [ ] 활성화 완료

### 1.2 시스템 설정 테이블 (ZEA_SETTING)

**작업 순서 (ADT):**

1. New → Other ABAP Repository Object → Data Definition
2. Name: `ZEA_SETTING`
3. 코드 작성:

```abap
@EndUserText.label : '시스템 설정 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_setting {
  key client            : abap.clnt not null;
  key setting_id        : sysuuid_x16 not null;

  setting_key           : abap.char(50) not null;
  setting_name          : abap.char(100) not null;
  setting_value         : abap.string(0);
  setting_type          : abap.char(20) not null;
  setting_category      : abap.char(20);
  setting_desc          : abap.char(500);

  is_editable           : abap.char(1);
  is_encrypted          : abap.char(1);

  @Semantics.user.createdBy : true
  created_by            : abp_creation_user;
  @Semantics.systemDateTime.createdAt : true
  created_at            : abp_creation_tstmpl;
  @Semantics.user.lastChangedBy : true
  last_changed_by       : abp_locinst_lastchange_user;
  @Semantics.systemDateTime.lastChangedAt : true
  last_changed_at       : abp_locinst_lastchange_tstmpl;
  @Semantics.systemDateTime.localInstanceLastChangedAt : true
  local_last_changed_at : abp_locinst_lastchange_tstmpl;
}
```

4. 활성화

**체크포인트:**

- [ ] ZEA_SETTING 테이블 생성 완료
- [ ] 활성화 완료

### 1.3 회계연도 테이블 (ZEA_FISCAL_YEAR)

**작업 순서 (ADT):**

1. New → Other ABAP Repository Object → Data Definition
2. Name: `ZEA_FISCAL_YEAR`
3. 코드 작성:

```abap
@EndUserText.label : '회계연도 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_fiscal_year {
  key client            : abap.clnt not null;
  key fiscal_year_id    : sysuuid_x16 not null;

  fiscal_year           : abap.numc(4) not null;
  start_date            : abap.dats not null;
  end_date              : abap.dats not null;
  is_current            : abap.char(1);
  is_closed             : abap.char(1);

  @Semantics.user.createdBy : true
  created_by            : abp_creation_user;
  @Semantics.systemDateTime.createdAt : true
  created_at            : abp_creation_tstmpl;
  @Semantics.user.lastChangedBy : true
  last_changed_by       : abp_locinst_lastchange_user;
  @Semantics.systemDateTime.lastChangedAt : true
  last_changed_at       : abp_locinst_lastchange_tstmpl;
  @Semantics.systemDateTime.localInstanceLastChangedAt : true
  local_last_changed_at : abp_locinst_lastchange_tstmpl;
}
```

4. 활성화

**체크포인트:**

- [ ] ZEA_FISCAL_YEAR 테이블 생성 완료
- [ ] 활성화 완료

---

## Phase 2: 공통코드 (ZEA_CODE) RAP 구현

### 2.1 ADT Generate ABAP Repository Objects

**작업 순서 (ADT):**

1. ZEA_CODE 테이블 우클릭
2. Generate ABAP Repository Objects 선택
3. Generator 설정:
   - Generator: `ABAP RESTful Application Programming Model: UI Service`
   - Package: `ZEA_CMM`
   - Data Definition:
     - Name: `ZR_EACODE`
     - Description: `공통코드 Root View`
   - Behavior Definition: ✅ 체크
   - Service Definition: ✅ 체크
   - Service Binding:
     - Binding Type: `OData V4 - UI`
     - Name: `ZUI_EACODE_O4`
4. Next → Finish

**생성되는 오브젝트:**

- `ZR_EACODE` - Root View (CDS)
- `ZC_EACODE` - Consumption View (CDS)
- `ZR_EACODE` - Behavior Definition
- `ZBP_R_EACODE` - Behavior Implementation (Class)
- `ZUI_EACODE_O4` - Service Definition
- `ZUI_EACODE_O4` - Service Binding

**체크포인트:**

- [ ] Generate 실행 완료
- [ ] 6개 오브젝트 생성 확인
- [ ] 모든 오브젝트 활성화 완료

### 2.2 Interface View 생성 (수동)

**⚠️ 중요: ADT Generate는 Interface View를 생성하지 않습니다!**

**작업 순서 (ADT):**

1. ZEA_CMM 패키지 우클릭
2. New → Other ABAP Repository Object
3. Core Data Services → Data Definition
4. Name: `ZI_EACODE`
5. Description: `공통코드 - 인터페이스 뷰`
6. Referenced Object: (비워둠)
7. 코드 작성:

```abap
@VDM.viewType: #BASIC
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_EACODE
  as select from zea_code

  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId
{
  key code_id as CodeId,

  @ObjectModel.text.element: ['CodeNameKo']
  code_group as CodeGroup,

  @ObjectModel.text.element: ['CodeNameKo']
  code_value as CodeValue,

  @Semantics.text: true
  code_name_ko as CodeNameKo,

  @Semantics.text: true
  code_name_en as CodeNameEn,

  code_desc as CodeDesc,

  parent_code_id as ParentCodeId,
  sort_order as SortOrder,

  @Semantics.boolean: true
  cast( case is_system
    when 'X' then 'true'
    else 'false'
  end as abap_boolean preserving type ) as IsSystem,

  @Semantics.boolean: true
  cast( case is_active
    when 'Y' then 'true'
    else 'false'
  end as abap_boolean preserving type ) as IsActive,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,

  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,

  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,

  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,

  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt,

  _ParentCode
}
```

8. 활성화 (Ctrl+F3)

**체크포인트:**

- [ ] ZI_EACODE 생성 완료
- [ ] @VDM.viewType: #BASIC 확인
- [ ] Association 정의 확인
- [ ] 활성화 완료

### 2.3 Root View 수정

**작업 순서 (ADT):**

1. ZR_EACODE 파일 열기
2. 테이블 직접 참조를 Interface View 참조로 변경:
   - 변경 전: `as select from zea_code`
   - 변경 후: `as select from ZI_EACODE`
3. 필요시 Association 추가
4. 활성화 (Ctrl+F3)

**예시 코드:**

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Root View'
@Metadata.allowExtensions: true
define root view entity ZR_EACODE
  as select from ZI_EACODE  // ⬅️ Interface View 참조
{
  key CodeId,
  CodeGroup,
  CodeValue,
  CodeNameKo,
  CodeNameEn,
  CodeDesc,
  ParentCodeId,
  SortOrder,
  IsSystem,
  IsActive,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  _ParentCode  // ⬅️ Association 노출
}
```

**체크포인트:**

- [ ] Interface View 참조로 변경 완료
- [ ] 활성화 완료

### 2.4 Consumption View 수정

**작업 순서 (ADT):**

1. ZC_EACODE 파일 열기
2. @Search 어노테이션 추가
3. 활성화

**예시 코드:**

```abap
@EndUserText.label: '공통코드 Consumption View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
@Search.searchable: true  // ⬅️ 추가
define root view entity ZC_EACODE
  provider contract transactional_query
  as projection on ZR_EACODE
{
  @Search.defaultSearchElement: true  // ⬅️ 추가
  key CodeId,

  @Search.defaultSearchElement: true  // ⬅️ 추가
  CodeGroup,

  @Search.defaultSearchElement: true  // ⬅️ 추가
  CodeValue,

  @Search.defaultSearchElement: true  // ⬅️ 추가
  CodeNameKo,

  CodeNameEn,
  CodeDesc,
  ParentCodeId,
  SortOrder,
  IsSystem,
  IsActive,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  _ParentCode : redirected to ZC_EACODE
}
```

**체크포인트:**

- [ ] @Search 어노테이션 추가 완료
- [ ] 활성화 완료

### 2.5 Behavior Definition 수정

**작업 순서 (ADT):**

1. ZR_EACODE.bdef 파일 열기 (Behavior Definition)
2. Validation, Determination, Action, Side Effects 추가
3. 활성화

**예시 코드:**

```abap
managed implementation in class ZBP_R_EACODE unique;
strict ( 2 );
with draft;

define behavior for ZR_EACODE alias Code
persistent table zea_code
draft table zeacode_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master( global )
{
  field ( readonly )
   CodeId,
   CreatedBy,
   CreatedAt,
   LastChangedBy,
   LastChangedAt,
   LocalLastChangedAt;

  field ( numbering : managed )
   CodeId;

  create;
  update;
  delete;

  // Validations
  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }
  validation validateParentCode on save { field ParentCodeId; }
  validation validateSystemCode on save { field IsSystem; }
  validation checkDuplicateCode on save { field CodeGroup, CodeValue; }

  // Determinations
  determination setDefaultValues on modify { create; }

  // Actions
  action setActive result [1] $self;
  action setInactive result [1] $self;

  // Side Effects
  side effects
  {
    field CodeGroup affects field CodeValue;
    field CodeNameKo affects field CodeValue;
    field CodeNameEn affects field CodeValue;

    determine action validateCodeGroup
      executed on field CodeGroup
      affects messages;

    determine action validateCodeValue
      executed on field CodeValue
      affects messages;

    determine action validateParentCode
      executed on field ParentCodeId
      affects messages;

    determine action checkDuplicateCode
      executed on field CodeGroup, CodeValue
      affects messages;
  }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare
  {
    validation validateCodeGroup;
    validation validateCodeValue;
    validation validateParentCode;
    validation validateSystemCode;
    validation checkDuplicateCode;
  }

  mapping for zea_code
  {
    CodeId = code_id;
    CodeGroup = code_group;
    CodeValue = code_value;
    CodeNameKo = code_name_ko;
    CodeNameEn = code_name_en;
    CodeDesc = code_desc;
    ParentCodeId = parent_code_id;
    SortOrder = sort_order;
    IsSystem = is_system;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

**체크포인트:**

- [ ] Validation 메서드 5개 추가 완료
- [ ] Determination 메서드 1개 추가 완료
- [ ] Action 메서드 2개 추가 완료
- [ ] Side Effects 추가 완료
- [ ] 활성화 완료

### 2.6 Behavior Implementation 구현

**작업 순서 (ADT):**

1. ZBP_R_EACODE 클래스 열기
2. Local Types 탭 클릭 (또는 zbp_r_eacode.clas.locals_imp.abap 파일 열기)
3. 메서드 선언 및 구현 추가
4. 활성화

**메서드 구현 예시는 기존 zbp_r_eacode.clas.locals_imp.abap 파일 참조**

**체크포인트:**

- [ ] 모든 메서드 선언 완료
- [ ] 모든 메서드 구현 완료
- [ ] 한글 에러 메시지 작성 완료
- [ ] 활성화 완료

### 2.7 Metadata Extension 생성

**작업 순서 (ADT):**

1. ZEA_CMM 패키지 우클릭
2. New → Other ABAP Repository Object
3. Core Data Services → Metadata Extension
4. Name: `ZC_EACODE`
5. CDS Entity: `ZC_EACODE` 선택
6. 코드 작성 (UI Annotations)
7. 활성화

**체크포인트:**

- [ ] Metadata Extension 생성 완료
- [ ] UI Annotations 추가 완료
- [ ] 활성화 완료

### 2.8 Service Binding Publish

**작업 순서 (ADT):**

1. ZUI_EACODE_O4 (Service Binding) 더블클릭
2. Publish 버튼 클릭
3. Service URL 확인
4. Fiori Elements Preview 실행

**체크포인트:**

- [ ] Service Binding Publish 완료
- [ ] Fiori Preview 실행 확인

---

## Phase 3-7: 나머지 엔티티 및 고급 기능

Phase 3 (시스템 설정), Phase 4 (회계연도)는 Phase 2와 동일한 순서로 진행합니다:

1. 테이블 생성 (이미 완료)
2. ADT Generate
3. Interface View 생성
4. Root View 수정
5. Consumption View 수정
6. Behavior Definition 수정
7. Behavior Implementation 구현
8. Metadata Extension 생성
9. Service Binding Publish

Phase 5-7 (고급 기능, 통합, 테스트)는 `tasks-reorganized.md` 참조

---

## 📊 SAP BTP 환경 특이사항 요약

| 항목                   | On-Premise      | SAP BTP                         |
| ---------------------- | --------------- | ------------------------------- |
| 개발 도구              | SE11, SE80, ADT | ADT만 사용                      |
| 도메인/데이터 엘리먼트 | 직접 생성 가능  | 생성 불가 (Built-in Types 사용) |
| 테이블 생성            | SE11            | CDS Table Definition            |
| Transport              | 수동 관리       | Git 통합 가능                   |
| 디버깅                 | GUI Debugger    | ADT Debugger                    |

---

**문서 끝**
