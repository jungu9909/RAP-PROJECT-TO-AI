---
name: GS RAP Draft Pattern
description: Generate Draft-enabled RAP with Draft Table, managed behavior, and optimized draft actions. Use when implementing Fiori Elements apps with draft functionality for user-friendly editing.
---

# GS RAP Draft Pattern Skill

이 스킬은 회사의 Draft-enabled RAP 패턴을 구현합니다. Fiori Elements에서 사용자 친화적인 편집 환경을 제공하는 Draft 기능을 구현합니다.

## When to Use

- Fiori Elements List Report/Object Page 앱 개발 시
- 사용자가 여러 단계로 데이터를 입력/수정해야 할 때
- 저장 전 검증이 필요한 복잡한 입력 폼
- 임시 저장 기능이 필요할 때
- 회사 표준 RAP 패턴 준수 시

## Pattern Components

### 1. Draft Table Pattern

Draft 테이블은 원본 테이블명 + `d` 접미사를 사용합니다.

**원본 테이블 (ztgsco0010):**
```cds
@EndUserText.label : 'G/L 평가클래스 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0010;  // Business fields
  include zsgscm0000;  // Stamp fields (created_by, created_at, etc.)
}
```

**Draft 테이블 (ztgsco0010d):**
```cds
@EndUserText.label : 'G/L 평가클래스 Draft TBL'
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010d {
  key mandt              : mandt not null;
  key id                 : sysuuid_x16 not null;

  // Business fields (원본과 동일)
  matvaluationclass      : abap.char(4);
  matlvaluationclasstext : abap.char(50);
  glaccount              : abap.char(10);
  glaccountname          : abap.char(50);
  deleteflag             : abap_boolean;

  // Stamp fields
  createdby              : abp_creation_user;
  createdat              : abp_creation_tstmpl;
  lastchangedby          : abp_lastchange_user;
  lastchangedat          : abp_lastchange_tstmpl;

  // Draft Admin fields (필수!)
  "%admin"               : include sych_bdl_draft_admin_inc;
}
```

### 2. Behavior Definition Pattern

**Managed with Draft (회사 표준):**
```abap
managed implementation in class zbp_i_glmtvaluationclass_maste unique;
strict ( 2 );
with draft;

define behavior for ZI_GLMtValuationClass_Master alias GLVCMaster
with unmanaged save
draft table ztgsco0010d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  // Standard CRUD
  create;
  update;
  delete;

  // Read-only fields
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;

  // Instance Features (동적 제어)
  field ( features : instance ) Matvaluationclass;

  // Draft Actions
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;

  // Draft Determine Action (Prepare)
  draft determine action Prepare {
    validation beforesave;
  }

  // Validation
  validation beforesave on save {
    create;
  }
}
```

### 3. Key Pattern Elements

#### A. Table Naming
- **원본**: `ztgs[모듈][일련번호]` (예: ztgsco0010)
- **Draft**: `ztgs[모듈][일련번호]d` (예: ztgsco0010d)
- **History**: `ztgs[모듈][일련번호]h` (예: ztgsco0010h)

#### B. Draft Table 필수 요소
1. **client**: `mandt` 타입 사용 (draft 전용)
2. **Business fields**: 원본 테이블과 동일
3. **Stamp fields**: created_by, created_at, last_changed_by, last_changed_at
4. **"%admin"**: `include sych_bdl_draft_admin_inc` (필수!)

#### C. BDEF 필수 요소
1. **with draft**: Draft 기능 활성화
2. **draft table**: Draft 테이블 지정
3. **lock master total etag**: Total ETag 사용
4. **etag master**: LastChangedAt 필드 지정
5. **draft actions**: Edit, Activate, Discard, Resume
6. **draft determine action Prepare**: 검증 실행

### 4. Projection Behavior

**Consumption View Behavior:**
```abap
projection;
strict ( 2 );
use draft;

define behavior for ZC_GLMtValuationClass_Master
{
  use create;
  use update;
  use delete;

  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
```

### 5. Draft Lifecycle

```
┌─────────────┐
│   Active    │ ◄──── Saved data (원본 테이블)
└──────┬──────┘
       │ Edit
       ▼
┌─────────────┐
│    Draft    │ ◄──── Draft data (Draft 테이블)
└──────┬──────┘
       │
       ├─ Resume ──► Continue editing
       ├─ Discard ─► Delete draft
       └─ Activate ► Save to active (검증 → 원본 저장)
```

### 6. Activation Process

**Prepare → Validation → Activate 순서:**
1. **Prepare**: Draft determine action
2. **Validation**: beforesave 검증 실행
3. **Activate**: 원본 테이블 저장 + History 기록

### 7. Draft Admin Include

**sych_bdl_draft_admin_inc 포함 필드:**
- `draftentitycreationdatetime`
- `draftentitylastchangedatetime`
- `hasactiveentity`
- `isactiveentity`
- `draftentityoperationcode`
- 기타 Draft 관리 필드

### 8. Stamp Structure

**zsgscm0000 (회사 표준):**
```cds
@EndUserText.label : 'Stamp Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgscm0000 {
  created_by      : abp_creation_user;
  created_at      : abp_creation_tstmpl;
  last_changed_by : abp_lastchange_user;
  last_changed_at : abp_lastchange_tstmpl;
}
```

**사용 예:**
```cds
define table ztgsco0010 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0010;   // Business fields
  include zsgscm0000;   // Stamp fields
}
```

## Implementation Pattern

### Complete Example

**1. 원본 테이블 (ztgsco0010):**
```cds
@EndUserText.label : 'G/L 평가클래스 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0010;
  include zsgscm0000;
}
```

**2. Draft 테이블 (ztgsco0010d):**
```cds
@EndUserText.label : 'G/L 평가클래스 Draft TBL'
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010d {
  key mandt              : mandt not null;
  key id                 : sysuuid_x16 not null;
  matvaluationclass      : abap.char(4);
  matlvaluationclasstext : abap.char(50);
  glaccount              : abap.char(10);
  glaccountname          : abap.char(50);
  deleteflag             : abap_boolean;
  createdby              : abp_creation_user;
  createdat              : abp_creation_tstmpl;
  lastchangedby          : abp_lastchange_user;
  lastchangedat          : abp_lastchange_tstmpl;
  "%admin"               : include sych_bdl_draft_admin_inc;
}
```

**3. History 테이블 (ztgsco0010h):**
```cds
@EndUserText.label : 'G/L 평가클래스 기준정보 HTBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zdegscm00010;
  include zsgsco0010;
  include zsgscm0000;
}
```

**4. Interface View:**
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_GLMtValuationClass_Master
  as select from ztgsco0010 as Main
  association [*] to ZI_GLMtValuationClass_Master_H as _History
    on $projection.Id = _History.Refhead
{
  key id                     as Id,
      matvaluationclass      as Matvaluationclass,
      matlvaluationclasstext as Matlvaluationclasstext,
      glaccount              as Glaccount,
      glaccountname          as Glaccountname,
      delete_flag            as DeleteFlag,

      @Semantics.user.createdBy: true
      created_by             as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at             as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by        as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at        as LastChangedAt,

      _History
}
```

**5. Behavior Definition:**
```abap
managed implementation in class zbp_i_glmtvaluationclass_maste unique;
strict ( 2 );
with draft;

define behavior for ZI_GLMtValuationClass_Master alias GLVCMaster
with unmanaged save
draft table ztgsco0010d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  field ( features : instance ) Matvaluationclass;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }

  validation beforesave on save { create; }
}
```

**6. Consumption View:**
```cds
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 Projection View'
@Search.searchable: true
@UI: {
    headerInfo: {
        typeName: 'GL-평가클래스',
        typeNamePlural: 'GL-평가클래스',
        title: { type: #STANDARD, value: 'Matvaluationclass' },
        description: { type: #STANDARD, value: 'Matlvaluationclasstext' }
    },
    presentationVariant: [{
     sortOrder: [{ by: 'Glaccount', direction: #ASC }],
     visualizations: [{type: #AS_LINEITEM}]
    }]
}
define root view entity ZC_GLMtValuationClass_Master
  provider contract transactional_query
  as projection on ZI_GLMtValuationClass_Master
{
  @UI.facet: [
     {
        id: 'Header',
        purpose: #HEADER,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'FIELD_HEADER'
     },
     {
        id: 'Item',
        label: 'GL-평가클래스',
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'FIELD_INFO'
     }
    ]
  @UI.hidden: true
  key Id,

  @UI: {
      lineItem: [{ position: 10, label:'평가클래스', importance: #HIGH } ],
      fieldGroup: [
        { position: 10, qualifier: 'FIELD_HEADER', label:'평가클래스' },
        { position: 10, qualifier: 'FIELD_INFO', label:'평가클래스' }
      ],
      selectionField: [{ position: 10 }]
    }
  @Search: {
    defaultSearchElement: true,
    fuzzinessThreshold: 0.7,
    ranking: #HIGH
  }
  @EndUserText : {
    label: '평가클래스',
    quickInfo: '평가클래스'
  }
  Matvaluationclass,

  Matlvaluationclasstext,
  Glaccount,
  Glaccountname,

  _History
}
where
  DeleteFlag != 'X'
```

**7. Projection Behavior:**
```abap
projection;
strict ( 2 );
use draft;

define behavior for ZC_GLMtValuationClass_Master
{
  use create;
  use update;
  use delete;

  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
```

## Best Practices

### 1. Draft Table 생성 규칙
- **mandt** 타입 사용 (client 아님)
- **"%admin" include** 필수
- 원본과 동일한 비즈니스 필드
- **#EXTENSIBLE_ANY** enhancement category

### 2. BDEF 설정
- **with draft** 명시
- **draft table** 지정
- **etag master** 설정 (총 변경 시간)
- **optimized** 옵션 사용 (`draft action Activate optimized`)

### 3. Validation Timing
- **Prepare**: Draft determine action에서 실행
- **beforesave**: Create 시에만 실행
- 복잡한 검증은 Prepare에서, 간단한 검증은 beforesave

### 4. Field Control
- Key 필드는 **numbering : managed** + **readonly**
- Stamp 필드는 **readonly**
- 조건부 readonly는 **features : instance**

### 5. History Integration
- Activate 시점에 History 저장
- unmanaged save에서 save_modified 구현

## Draft vs Non-Draft 비교

| 항목 | Draft | Non-Draft |
|------|-------|-----------|
| 테이블 | 원본 + Draft (2개) | 원본 (1개) |
| 사용자 경험 | 임시 저장 가능 | 즉시 저장 |
| 검증 시점 | Activate 시 | Save 시 |
| UI 복잡도 | 높음 | 낮음 |
| 성능 | Draft 테이블 부하 | 가벼움 |
| 적용 시나리오 | 복잡한 입력 폼 | 간단한 마스터 |

## Implementation Checklist

Draft RAP 구현 체크리스트:

- [ ] 원본 테이블 생성 (ztgs*)
- [ ] Draft 테이블 생성 (ztgs*d)
  - [ ] mandt 타입 사용
  - [ ] "%admin" include 추가
  - [ ] #EXTENSIBLE_ANY 설정
- [ ] History 테이블 생성 (ztgs*h)
- [ ] Interface View 생성
- [ ] History View 생성
- [ ] Behavior Definition 작성
  - [ ] with draft 추가
  - [ ] draft table 지정
  - [ ] draft actions 정의
  - [ ] draft determine action Prepare
  - [ ] validation beforesave
- [ ] Consumption View 생성
- [ ] Projection Behavior 작성
  - [ ] use draft 추가
  - [ ] draft actions use
- [ ] Behavior Implementation
  - [ ] Handler class 구현
  - [ ] Saver class 구현
  - [ ] get_instance_features (옵션)
  - [ ] beforesave validation
- [ ] Service Definition 작성
- [ ] Service Binding 생성 (UI)

## Common Issues

### 1. "%admin" include 누락
```
Error: Draft functionality not working
Solution: Add "%admin" : include sych_bdl_draft_admin_inc
```

### 2. mandt vs client
```
Error: Draft table with abap.clnt
Solution: Use mandt type for draft tables
```

### 3. ETag 미설정
```
Error: Concurrent modifications not detected
Solution: Add etag master LastChangedAt
```

### 4. Draft actions 누락
```
Error: Edit button not showing
Solution: Add draft actions (Edit, Activate, etc.)
```

## Example Usage

사용자: "G/L Account Master를 Draft 기능으로 구현해주세요"

Assistant should:
1. ztgsco0010 원본 테이블 생성
2. ztgsco0010d Draft 테이블 생성 (mandt + "%admin")
3. ztgsco0010h History 테이블 생성
4. ZI_GLMtValuationClass_Master Interface View
5. ZI_GLMtValuationClass_Master_H History View
6. Behavior Definition (with draft, draft table 지정)
7. ZC_GLMtValuationClass_Master Consumption View
8. Projection Behavior (use draft)
9. Saver class에서 History 저장

## Important Notes

- Draft 테이블은 **반드시 mandt 타입** 사용
- **"%admin" include**는 필수 (Draft 관리 필드)
- Activate 시점에 원본 테이블 + History 저장
- **optimized** 옵션으로 성능 향상
- Draft는 복잡한 입력 화면에 적합
- 간단한 마스터는 Non-Draft 고려
- Fiori Elements List Report/Object Page 전용
