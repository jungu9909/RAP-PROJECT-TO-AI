# 권한 모듈 설계 개선 상세 설계서

## 문서 정보
- **작성일**: 2025-10-23
- **대상 모듈**: authority-module-rap
- **기반 문서**: IMPROVEMENTS.md
- **목적**: 14개 개선 요구사항에 대한 상세 기술 설계 제공

---

## 목차
1. [Value Help Views 설계](#1-value-help-views-설계)
2. [조직 모듈 통합 설계](#2-조직-모듈-통합-설계)
3. [예산 모듈 통합 설계](#3-예산-모듈-통합-설계)
4. [Behavior Definition 개선](#4-behavior-definition-개선)
5. [Side Effects 구현](#5-side-effects-구현)
6. [UI 개선 설계](#6-ui-개선-설계)
7. [데이터베이스 인덱스](#7-데이터베이스-인덱스)
8. [보안 정책 (DCL)](#8-보안-정책-dcl)

---

## 1. Value Help Views 설계

### 1.1 역할 Value Help (REQ-IMP-001)

#### ZI_AUTHROLE_VH - Interface View
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '역할 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
@Metadata.allowExtensions: true

define view entity ZI_AUTHROLE_VH
  as select from ZI_AUTHROLE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['RoleName']
  key RoleId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      RoleName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.6
      @Search.ranking: #LOW
      Description,

      RoleType,
      _RoleTypeTxt.Text as RoleTypeText,

      RoleLevel,
      ParentRoleId,
      _ParentRole.RoleName as ParentRoleName,

      @UI.hidden: true
      IsActive,

      @UI.hidden: true
      ValidFrom,

      @UI.hidden: true
      ValidTo
}
where IsActive = 'Y'
  and ValidFrom <= $session.system_date
  and ValidTo   >= $session.system_date
```

#### ZC_AUTHROLE_VH - Consumption View
```abap
@EndUserText.label: '역할 Value Help (Consumption)'
@Metadata.allowExtensions: true
@Search.searchable: true

define view entity ZC_AUTHROLE_VH
  as projection on ZI_AUTHROLE_VH
{
      @EndUserText.label: '역할 ID'
  key RoleId,

      @EndUserText.label: '역할명'
      RoleName,

      @EndUserText.label: '설명'
      Description,

      @EndUserText.label: '역할 유형'
      RoleType,

      @EndUserText.label: '역할 유형명'
      RoleTypeText,

      @EndUserText.label: '역할 레벨'
      RoleLevel,

      @EndUserText.label: '상위 역할'
      ParentRoleName
}
```

#### Metadata Extension
```abap
@Metadata.layer: #CORE
@UI.presentationVariant: [
  {
    sortOrder: [
      { by: 'RoleLevel', direction: #ASC },
      { by: 'RoleName', direction: #ASC }
    ]
  }
]

annotate view ZC_AUTHROLE_VH with
{
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  RoleId;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  RoleName;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  RoleTypeText;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  RoleLevel;

  @UI.lineItem: [{ position: 50, importance: #LOW }]
  ParentRoleName;
}
```

---

### 1.2 사용자 Value Help (REQ-IMP-002)

**중요**: 조직 모듈의 ZI_ORGEMPLOYEE_VH 재사용

#### Consumption View에서 참조
```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZC_ORGEMPLOYEE_VH',
      element: 'EmployeeId'
    },
    additionalBinding: [
      { localElement: 'EmployeeName', element: 'EmployeeName' },
      { localElement: 'CompanyId', element: 'CompanyId' },
      { localElement: 'DepartmentId', element: 'DepartmentId' }
    ]
  }
]
EmployeeId,
```

---

### 1.3 권한 객체 Value Help (REQ-IMP-003)

#### ZI_AUTHPERMOBJECT_VH - Interface View
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '권한 객체 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
@Metadata.allowExtensions: true

define view entity ZI_AUTHPERMOBJECT_VH
  as select from ZI_AUTHPERMOBJECT
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['ObjectName']
  key PermObjectId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      ObjectCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      ObjectName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.6
      @Search.ranking: #LOW
      Description,

      Domain,
      _DomainTxt.Text as DomainText,

      ObjectType,
      _ObjectTypeTxt.Text as ObjectTypeText,

      @UI.hidden: true
      IsActive
}
where IsActive = 'Y'
```

#### ZC_AUTHPERMOBJECT_VH - Consumption View
```abap
@EndUserText.label: '권한 객체 Value Help (Consumption)'
@Metadata.allowExtensions: true
@Search.searchable: true

define view entity ZC_AUTHPERMOBJECT_VH
  as projection on ZI_AUTHPERMOBJECT_VH
{
      @EndUserText.label: '권한 객체 ID'
  key PermObjectId,

      @EndUserText.label: '객체 코드'
      ObjectCode,

      @EndUserText.label: '객체명'
      ObjectName,

      @EndUserText.label: '설명'
      Description,

      @EndUserText.label: '도메인'
      Domain,

      @EndUserText.label: '도메인명'
      DomainText,

      @EndUserText.label: '객체 유형'
      ObjectType,

      @EndUserText.label: '객체 유형명'
      ObjectTypeText
}
```

#### Metadata Extension
```abap
@Metadata.layer: #CORE
@UI.presentationVariant: [
  {
    sortOrder: [
      { by: 'Domain', direction: #ASC },
      { by: 'ObjectCode', direction: #ASC }
    ]
  }
]

annotate view ZC_AUTHPERMOBJECT_VH with
{
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  ObjectCode;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  ObjectName;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  DomainText;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  ObjectTypeText;

  @UI.lineItem: [{ position: 50, importance: #LOW }]
  Description;
}
```

---

### 1.4 권한 액션 Value Help (REQ-IMP-004)

#### ZI_AUTHPERMACTION_VH - Interface View
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '권한 액션 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
@Metadata.allowExtensions: true

define view entity ZI_AUTHPERMACTION_VH
  as select from ZI_AUTHPERMACTION
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['ActionName']
  key ActionId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      ActionCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      ActionName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.6
      @Search.ranking: #LOW
      Description,

      ActionType,
      _ActionTypeTxt.Text as ActionTypeText,

      RequiredLevel,

      @UI.hidden: true
      IsActive
}
where IsActive = 'Y'
```

#### ZC_AUTHPERMACTION_VH - Consumption View
```abap
@EndUserText.label: '권한 액션 Value Help (Consumption)'
@Metadata.allowExtensions: true
@Search.searchable: true

define view entity ZC_AUTHPERMACTION_VH
  as projection on ZI_AUTHPERMACTION_VH
{
      @EndUserText.label: '액션 ID'
  key ActionId,

      @EndUserText.label: '액션 코드'
      ActionCode,

      @EndUserText.label: '액션명'
      ActionName,

      @EndUserText.label: '설명'
      Description,

      @EndUserText.label: '액션 유형'
      ActionType,

      @EndUserText.label: '액션 유형명'
      ActionTypeText,

      @EndUserText.label: '필요 레벨'
      RequiredLevel
}
```

#### Metadata Extension
```abap
@Metadata.layer: #CORE
@UI.presentationVariant: [
  {
    sortOrder: [
      { by: 'ActionType', direction: #ASC },
      { by: 'ActionCode', direction: #ASC }
    ]
  }
]

annotate view ZC_AUTHPERMACTION_VH with
{
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  ActionCode;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  ActionName;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  ActionTypeText;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  RequiredLevel;

  @UI.lineItem: [{ position: 50, importance: #LOW }]
  Description;
}
```

---

## 2. 조직 모듈 통합 설계

### 2.1 user_id → employee_id 변경 (REQ-IMP-005)

#### 2.1.1 테이블 구조 변경

**ZEA_AUTH_USER_ROLE 테이블 수정**
```abap
@EndUserText.label : '사용자 역할 할당'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #ALLOWED

define table zea_auth_user_role {
  key client        : abap.clnt not null;
  key assignment_id : sysuuid_x16 not null;

  // 변경: user_id(CHAR12) → employee_id(UUID)
  employee_id       : sysuuid_x16 not null;  // FK -> ZEA_ORG_EMPLOYEE
  role_id           : sysuuid_x16 not null;  // FK -> ZEA_AUTH_ROLE

  assignment_type   : abap.char(10);
  assigned_by       : sysuuid_x16;           // FK -> ZEA_ORG_EMPLOYEE
  assigned_date     : abap.datn;
  valid_from        : abap.datn not null;
  valid_to          : abap.datn not null;

  // scope_restrictions 제거 - 별도 테이블로 분리 (2.2 참조)

  status            : abap.char(10);
  approval_status   : abap.char(10);
  approved_by       : sysuuid_x16;           // FK -> ZEA_ORG_EMPLOYEE
  approved_date     : abap.datn;
  rejection_reason  : abap.string(500);

  notes             : abap.string(1000);

  @Semantics.systemDateTime.createdAt : true
  created_at        : tzntstmpl;
  @Semantics.user.createdBy : true
  created_by        : syuname;
  @Semantics.systemDateTime.lastChangedAt : true
  last_changed_at   : tzntstmpl;
  @Semantics.user.lastChangedBy : true
  last_changed_by   : syuname;
  @Semantics.systemDateTime.localInstanceLastChangedAt : true
  local_last_changed_at : tzntstmpl;
}
```

#### 2.1.2 Foreign Key 정의
```abap
// Foreign Key: employee_id -> ZEA_ORG_EMPLOYEE
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_role~employee_id
  references zea_org_employee~employee_id
  on delete restrict
  on update restrict;

// Foreign Key: assigned_by -> ZEA_ORG_EMPLOYEE
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_role~assigned_by
  references zea_org_employee~employee_id
  on delete set null
  on update restrict;

// Foreign Key: approved_by -> ZEA_ORG_EMPLOYEE
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_role~approved_by
  references zea_org_employee~employee_id
  on delete set null
  on update restrict;
```

#### 2.1.3 Interface View 수정

**ZI_AUTHUSERROLE 수정**
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '사용자 역할 할당'

define view entity ZI_AUTHUSERROLE
  as select from zea_auth_user_role

  // 조직 모듈 Association 추가
  association [1..1] to ZI_ORGEMPLOYEE     as _Employee     on $projection.EmployeeId = _Employee.EmployeeId
  association [0..1] to ZI_ORGEMPLOYEE     as _AssignedBy   on $projection.AssignedBy = _AssignedBy.EmployeeId
  association [0..1] to ZI_ORGEMPLOYEE     as _ApprovedBy   on $projection.ApprovedBy = _ApprovedBy.EmployeeId

  // 기존 Association
  association [1..1] to ZI_AUTHROLE        as _Role         on $projection.RoleId = _Role.RoleId
  association [0..*] to ZI_AUTHAUDITLOG    as _AuditLog     on $projection.AssignmentId = _AuditLog.RelatedEntityId
  association [0..*] to ZI_AUTHSODMATRIX   as _SODCheck     on $projection.RoleId = _SODCheck.RoleId1

  // 신규: 범위 제약 Association
  association [0..*] to ZI_AUTHUSERSCOPE   as _Scopes       on $projection.AssignmentId = _Scopes.AssignmentId

  // 공통 코드 Association
  association [0..1] to ZI_COMMONCODE      as _AssignmentTypeTxt on _AssignmentTypeTxt.GroupCode = 'AUTH_ASSIGNMENT_TYPE'
                                                                  and _AssignmentTypeTxt.Code = $projection.AssignmentType
  association [0..1] to ZI_COMMONCODE      as _StatusTxt         on _StatusTxt.GroupCode = 'AUTH_ASSIGNMENT_STATUS'
                                                                  and _StatusTxt.Code = $projection.Status
  association [0..1] to ZI_COMMONCODE      as _ApprovalStatusTxt on _ApprovalStatusTxt.GroupCode = 'AUTH_APPROVAL_STATUS'
                                                                  and _ApprovalStatusTxt.Code = $projection.ApprovalStatus
{
  key assignment_id         as AssignmentId,

      employee_id           as EmployeeId,
      role_id               as RoleId,

      assignment_type       as AssignmentType,
      assigned_by           as AssignedBy,
      assigned_date         as AssignedDate,
      valid_from            as ValidFrom,
      valid_to              as ValidTo,

      status                as Status,
      approval_status       as ApprovalStatus,
      approved_by           as ApprovedBy,
      approved_date         as ApprovedDate,
      rejection_reason      as RejectionReason,

      notes                 as Notes,

      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt,

      // Associations
      _Employee,
      _AssignedBy,
      _ApprovedBy,
      _Role,
      _AuditLog,
      _SODCheck,
      _Scopes,
      _AssignmentTypeTxt,
      _StatusTxt,
      _ApprovalStatusTxt
}
```

#### 2.1.4 Root View 수정

**ZR_AUTHUSERROLE 수정**
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '사용자 역할 할당 (Root)'

define root view entity ZR_AUTHUSERROLE
  provider contract transactional_query
  as projection on ZI_AUTHUSERROLE
{
  key AssignmentId,

      EmployeeId,

      // 조직 정보 노출
      _Employee.EmployeeNumber,
      _Employee.EmployeeName,
      _Employee.Email,
      _Employee.CompanyId,
      _Employee._Company.CompanyName,
      _Employee.DepartmentId,
      _Employee._Department.DepartmentName,
      _Employee.PositionCode,
      _Employee.JobLevel,
      _Employee.EmploymentStatus,

      RoleId,
      _Role.RoleName,
      _Role.RoleType,
      _Role.RoleLevel,

      AssignmentType,
      _AssignmentTypeTxt.Text as AssignmentTypeText,

      AssignedBy,
      _AssignedBy.EmployeeName as AssignedByName,
      AssignedDate,

      ValidFrom,
      ValidTo,

      // 유효성 계산 필드
      case
        when ValidFrom <= $session.system_date
         and ValidTo >= $session.system_date
        then 'Y'
        else 'N'
      end as IsCurrentlyValid,

      Status,
      _StatusTxt.Text as StatusText,

      ApprovalStatus,
      _ApprovalStatusTxt.Text as ApprovalStatusText,

      ApprovedBy,
      _ApprovedBy.EmployeeName as ApprovedByName,
      ApprovedDate,
      RejectionReason,

      Notes,

      CreatedAt,
      CreatedBy,
      LastChangedAt,
      LastChangedBy,
      LocalLastChangedAt,

      /* Associations */
      _Employee,
      _AssignedBy,
      _ApprovedBy,
      _Role,
      _AuditLog,
      _SODCheck,
      _Scopes,
      _AssignmentTypeTxt,
      _StatusTxt,
      _ApprovalStatusTxt
}
```

---

### 2.2 범위 제약 구조화 (REQ-IMP-006)

#### 2.2.1 신규 테이블 생성

**ZEA_AUTH_USER_SCOPE 테이블**
```abap
@EndUserText.label : '사용자 역할 범위 제약'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #ALLOWED

define table zea_auth_user_scope {
  key client        : abap.clnt not null;
  key scope_id      : sysuuid_x16 not null;

  assignment_id     : sysuuid_x16 not null;  // FK -> ZEA_AUTH_USER_ROLE

  scope_type        : abap.char(10) not null;  // 'COMPANY', 'DEPARTMENT', 'PROJECT', 'COST_CENTER'

  // 조직 범위 (Optional, scope_type에 따라)
  company_id        : sysuuid_x16;             // FK -> ZEA_ORG_COMPANY
  department_id     : sysuuid_x16;             // FK -> ZEA_ORG_DEPARTMENT

  // 예산 범위 (Optional, scope_type에 따라)
  project_code      : abap.char(20);           // FK -> ZEA_BUDG_PROJECT (미래)
  cost_center_code  : abap.char(10);           // FK -> ZEA_BUDG_COST_CENTER (미래)
  budget_type       : abap.char(10);

  // 추가 필터 조건
  fiscal_year       : abap.numc(4);
  fiscal_period     : abap.numc(3);

  is_active         : abap_boolean default 'Y';
  valid_from        : abap.datn not null;
  valid_to          : abap.datn not null;

  notes             : abap.string(500);

  @Semantics.systemDateTime.createdAt : true
  created_at        : tzntstmpl;
  @Semantics.user.createdBy : true
  created_by        : syuname;
  @Semantics.systemDateTime.lastChangedAt : true
  last_changed_at   : tzntstmpl;
  @Semantics.user.lastChangedBy : true
  last_changed_by   : syuname;
  @Semantics.systemDateTime.localInstanceLastChangedAt : true
  local_last_changed_at : tzntstmpl;
}
```

#### 2.2.2 Foreign Key 정의
```abap
// FK: assignment_id -> ZEA_AUTH_USER_ROLE
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_scope~assignment_id
  references zea_auth_user_role~assignment_id
  on delete cascade
  on update restrict;

// FK: company_id -> ZEA_ORG_COMPANY (Optional)
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_scope~company_id
  references zea_org_company~company_id
  on delete restrict
  on update restrict;

// FK: department_id -> ZEA_ORG_DEPARTMENT (Optional)
@AbapCatalog.foreignKey.screenCheck: false
define foreign key zea_auth_user_scope~department_id
  references zea_org_department~department_id
  on delete restrict
  on update restrict;
```

#### 2.2.3 Check Table Constraint
```abap
// Check: scope_type별 필수 필드 검증
@AbapCatalog.constraint.check
define constraint zea_auth_user_scope~scope_type_check
  check scope_type in ('COMPANY', 'DEPARTMENT', 'PROJECT', 'COST_CENTER', 'BUDGET_TYPE');

// Business Rule Check (Validation에서 구현)
// - scope_type = 'COMPANY' → company_id 필수
// - scope_type = 'DEPARTMENT' → department_id 필수 (company_id 선택)
// - scope_type = 'PROJECT' → project_code 필수
// - scope_type = 'COST_CENTER' → cost_center_code 필수
```

#### 2.2.4 Interface View

**ZI_AUTHUSERSCOPE**
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '사용자 역할 범위 제약'

define view entity ZI_AUTHUSERSCOPE
  as select from zea_auth_user_scope

  association [1..1] to ZI_AUTHUSERROLE    as _Assignment  on $projection.AssignmentId = _Assignment.AssignmentId
  association [0..1] to ZI_ORGCOMPANY      as _Company     on $projection.CompanyId = _Company.CompanyId
  association [0..1] to ZI_ORGDEPARTMENT   as _Department  on $projection.DepartmentId = _Department.DepartmentId

  association [0..1] to ZI_COMMONCODE      as _ScopeTypeTxt on _ScopeTypeTxt.GroupCode = 'AUTH_SCOPE_TYPE'
                                                              and _ScopeTypeTxt.Code = $projection.ScopeType
  association [0..1] to ZI_COMMONCODE      as _BudgetTypeTxt on _BudgetTypeTxt.GroupCode = 'BUDG_TYPE'
                                                               and _BudgetTypeTxt.Code = $projection.BudgetType
{
  key scope_id            as ScopeId,

      assignment_id       as AssignmentId,

      scope_type          as ScopeType,

      company_id          as CompanyId,
      department_id       as DepartmentId,

      project_code        as ProjectCode,
      cost_center_code    as CostCenterCode,
      budget_type         as BudgetType,

      fiscal_year         as FiscalYear,
      fiscal_period       as FiscalPeriod,

      @Semantics.boolean: true
      is_active           as IsActive,
      valid_from          as ValidFrom,
      valid_to            as ValidTo,

      notes               as Notes,

      @Semantics.systemDateTime.createdAt: true
      created_at          as CreatedAt,
      @Semantics.user.createdBy: true
      created_by          as CreatedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at     as LastChangedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by     as LastChangedBy,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt,

      // Associations
      _Assignment,
      _Company,
      _Department,
      _ScopeTypeTxt,
      _BudgetTypeTxt
}
```

#### 2.2.5 Composition 관계 설정

**ZR_AUTHUSERROLE에 Composition 추가**
```abap
define root view entity ZR_AUTHUSERROLE
  provider contract transactional_query
  as projection on ZI_AUTHUSERROLE

  composition [0..*] of ZR_AUTHUSERSCOPE as _Scopes
{
  // ... 기존 필드들 ...

  /* Associations */
  _Scopes
}
```

**ZR_AUTHUSERSCOPE (신규)**
```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '사용자 역할 범위 제약 (Root)'

define view entity ZR_AUTHUSERSCOPE
  as projection on ZI_AUTHUSERSCOPE
{
  key ScopeId,
      AssignmentId,

      ScopeType,
      _ScopeTypeTxt.Text as ScopeTypeText,

      CompanyId,
      _Company.CompanyName,

      DepartmentId,
      _Department.DepartmentName,

      ProjectCode,
      CostCenterCode,
      BudgetType,
      _BudgetTypeTxt.Text as BudgetTypeText,

      FiscalYear,
      FiscalPeriod,

      IsActive,
      ValidFrom,
      ValidTo,

      Notes,

      CreatedAt,
      CreatedBy,
      LastChangedAt,
      LastChangedBy,
      LocalLastChangedAt,

      /* Associations */
      _Assignment,
      _Company,
      _Department,
      _ScopeTypeTxt,
      _BudgetTypeTxt
}
```

---

## 3. 예산 모듈 통합 설계

### 3.1 예산 도메인 권한 객체 정의 (REQ-IMP-007)

#### 3.1.1 권한 객체 시드 데이터

**예산 도메인 권한 객체 (ZEA_AUTH_PERM_OBJECT 삽입 데이터)**

| PermObjectId (UUID) | ObjectCode | ObjectName | Description | Domain | ObjectType |
|---------------------|------------|------------|-------------|--------|------------|
| [UUID-001] | BUD_PLANNING | 예산 편성 | 연간 예산 편성 및 수정 권한 | BUDGET | TRANSACTIONAL |
| [UUID-002] | BUD_EXECUTION | 예산 집행 | 예산 집행 및 변경 권한 | BUDGET | TRANSACTIONAL |
| [UUID-003] | BUD_TRANSFER | 예산 이체 | 예산 과목 간 이체 권한 | BUDGET | TRANSACTIONAL |
| [UUID-004] | BUD_APPROVAL | 예산 승인 | 예산 편성/집행 승인 권한 | BUDGET | APPROVAL |
| [UUID-005] | BUD_REPORT | 예산 보고 | 예산 보고서 조회 및 출력 권한 | BUDGET | REPORTING |
| [UUID-006] | BUD_FORECAST | 예산 예측 | 예산 예측 및 분석 권한 | BUDGET | REPORTING |
| [UUID-007] | BUD_CLOSE | 예산 마감 | 회계 기간 예산 마감 권한 | BUDGET | TRANSACTIONAL |
| [UUID-008] | BUD_ROLLOVER | 예산 이월 | 차기 연도 예산 이월 권한 | BUDGET | TRANSACTIONAL |
| [UUID-009] | BUD_ADMIN | 예산 관리 | 예산 마스터 데이터 관리 권한 | BUDGET | MASTER_DATA |
| [UUID-010] | BUD_AUDIT | 예산 감사 | 예산 감사 추적 조회 권한 | BUDGET | AUDITING |

#### 3.1.2 권한 액션 매핑

**예산 권한 객체별 액션 (ZEA_AUTH_ROLE_PERM 삽입 데이터)**

```abap
// BUD_PLANNING - 예산 편성
PermObjectId: [UUID-001]
Actions:
  - CREATE  (예산 편성안 생성)
  - READ    (예산 편성안 조회)
  - UPDATE  (예산 편성안 수정)
  - DELETE  (예산 편성안 삭제)
  - SUBMIT  (예산 편성안 제출)

// BUD_EXECUTION - 예산 집행
PermObjectId: [UUID-002]
Actions:
  - CREATE  (집행 요청 생성)
  - READ    (집행 내역 조회)
  - UPDATE  (집행 내역 수정)
  - DELETE  (집행 내역 삭제)
  - EXECUTE (집행 실행)

// BUD_TRANSFER - 예산 이체
PermObjectId: [UUID-003]
Actions:
  - CREATE  (이체 요청 생성)
  - READ    (이체 내역 조회)
  - EXECUTE (이체 실행)

// BUD_APPROVAL - 예산 승인
PermObjectId: [UUID-004]
Actions:
  - READ    (승인 대기 건 조회)
  - APPROVE (승인)
  - REJECT  (반려)
  - DELEGATE (위임)

// BUD_REPORT - 예산 보고
PermObjectId: [UUID-005]
Actions:
  - READ    (보고서 조회)
  - EXPORT  (보고서 내보내기)
  - PRINT   (보고서 출력)

// BUD_FORECAST - 예산 예측
PermObjectId: [UUID-006]
Actions:
  - READ    (예측 데이터 조회)
  - CREATE  (예측 모델 생성)
  - ANALYZE (예측 분석 실행)

// BUD_CLOSE - 예산 마감
PermObjectId: [UUID-007]
Actions:
  - READ    (마감 현황 조회)
  - EXECUTE (기간 마감 실행)
  - REOPEN  (마감 재개방)

// BUD_ROLLOVER - 예산 이월
PermObjectId: [UUID-008]
Actions:
  - READ    (이월 대상 조회)
  - EXECUTE (이월 실행)

// BUD_ADMIN - 예산 관리
PermObjectId: [UUID-009]
Actions:
  - CREATE  (마스터 생성)
  - READ    (마스터 조회)
  - UPDATE  (마스터 수정)
  - DELETE  (마스터 삭제)

// BUD_AUDIT - 예산 감사
PermObjectId: [UUID-010]
Actions:
  - READ    (감사 로그 조회)
  - EXPORT  (감사 로그 내보내기)
```

#### 3.1.3 표준 역할별 예산 권한 매핑

```abap
// ROLE-001: System Administrator
Permissions:
  - BUD_ADMIN (ALL)
  - BUD_AUDIT (ALL)

// ROLE-002: Finance Manager
Permissions:
  - BUD_PLANNING (ALL)
  - BUD_APPROVAL (ALL)
  - BUD_CLOSE (ALL)
  - BUD_ROLLOVER (ALL)
  - BUD_REPORT (ALL)
  - BUD_FORECAST (ALL)

// ROLE-003: Budget Manager
Permissions:
  - BUD_PLANNING (CREATE, READ, UPDATE, SUBMIT)
  - BUD_EXECUTION (READ)
  - BUD_TRANSFER (CREATE, READ, EXECUTE)
  - BUD_REPORT (READ, EXPORT)
  - BUD_FORECAST (READ, CREATE, ANALYZE)

// ROLE-004: Department Manager
Permissions:
  - BUD_PLANNING (CREATE, READ, UPDATE, SUBMIT) - 부서 범위만
  - BUD_EXECUTION (CREATE, READ, UPDATE, EXECUTE) - 부서 범위만
  - BUD_TRANSFER (CREATE, READ) - 부서 범위만
  - BUD_REPORT (READ, EXPORT) - 부서 범위만

// ROLE-005: Project Manager
Permissions:
  - BUD_EXECUTION (CREATE, READ, UPDATE, EXECUTE) - 프로젝트 범위만
  - BUD_REPORT (READ) - 프로젝트 범위만

// ROLE-006: Budget Analyst
Permissions:
  - BUD_PLANNING (READ)
  - BUD_EXECUTION (READ)
  - BUD_REPORT (READ, EXPORT, PRINT)
  - BUD_FORECAST (READ, CREATE, ANALYZE)

// ROLE-009: Read-only User
Permissions:
  - BUD_PLANNING (READ) - 허용 범위만
  - BUD_EXECUTION (READ) - 허용 범위만
  - BUD_REPORT (READ) - 허용 범위만

// ROLE-010: Auditor
Permissions:
  - BUD_AUDIT (READ, EXPORT)
  - BUD_PLANNING (READ)
  - BUD_EXECUTION (READ)
  - BUD_TRANSFER (READ)
```

---

### 3.2 예산 승인 워크플로우 권한 체크 API (REQ-IMP-008)

#### 3.2.1 권한 체크 클래스 정의

**ZCL_AUTH_BUDGET_CHECK**
```abap
CLASS zcl_auth_budget_check DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.

    TYPES:
      BEGIN OF ty_auth_result,
        is_authorized     TYPE abap_boolean,
        employee_id       TYPE sysuuid_x16,
        role_id           TYPE sysuuid_x16,
        role_name         TYPE string,
        permission_object TYPE string,
        permission_action TYPE string,
        scope_type        TYPE string,
        scope_value       TYPE string,
        checked_at        TYPE tzntstmpl,
        message           TYPE string,
      END OF ty_auth_result,

      ty_auth_results TYPE STANDARD TABLE OF ty_auth_result WITH EMPTY KEY.

    METHODS:
      "! 예산 승인 권한 체크
      "! @parameter iv_employee_id | 직원 ID
      "! @parameter iv_budget_type | 예산 유형 (PLANNING, EXECUTION, TRANSFER)
      "! @parameter iv_company_id | 회사 ID
      "! @parameter iv_department_id | 부서 ID (Optional)
      "! @parameter iv_project_code | 프로젝트 코드 (Optional)
      "! @parameter iv_amount | 금액 (금액 범위 체크용)
      "! @parameter ev_is_authorized | 권한 여부
      "! @parameter et_auth_details | 권한 상세 정보
      check_budget_approval_authority
        IMPORTING
          iv_employee_id    TYPE sysuuid_x16
          iv_budget_type    TYPE string
          iv_company_id     TYPE sysuuid_x16
          iv_department_id  TYPE sysuuid_x16 OPTIONAL
          iv_project_code   TYPE string OPTIONAL
          iv_amount         TYPE abap.dec(15,2) OPTIONAL
        EXPORTING
          ev_is_authorized  TYPE abap_boolean
          et_auth_details   TYPE ty_auth_results,

      "! 예산 권한 객체 액션 체크
      "! @parameter iv_employee_id | 직원 ID
      "! @parameter iv_perm_object_code | 권한 객체 코드
      "! @parameter iv_perm_action_code | 권한 액션 코드
      "! @parameter ev_is_authorized | 권한 여부
      check_budget_permission
        IMPORTING
          iv_employee_id        TYPE sysuuid_x16
          iv_perm_object_code   TYPE string
          iv_perm_action_code   TYPE string
        EXPORTING
          ev_is_authorized      TYPE abap_boolean
          et_auth_details       TYPE ty_auth_results,

      "! SOD 위배 체크
      "! @parameter iv_employee_id | 직원 ID
      "! @parameter iv_new_role_id | 추가하려는 역할 ID
      "! @parameter ev_has_conflict | SOD 위배 여부
      "! @parameter et_conflicts | SOD 위배 상세
      check_sod_violation
        IMPORTING
          iv_employee_id    TYPE sysuuid_x16
          iv_new_role_id    TYPE sysuuid_x16
        EXPORTING
          ev_has_conflict   TYPE abap_boolean
          et_conflicts      TYPE ty_auth_results,

      "! 범위 기반 권한 체크
      "! @parameter iv_employee_id | 직원 ID
      "! @parameter iv_scope_type | 범위 유형
      "! @parameter iv_scope_value | 범위 값 (회사ID, 부서ID 등)
      "! @parameter ev_has_access | 접근 권한 여부
      check_scope_access
        IMPORTING
          iv_employee_id    TYPE sysuuid_x16
          iv_scope_type     TYPE string
          iv_scope_value    TYPE string
        EXPORTING
          ev_has_access     TYPE abap_boolean
          et_scope_details  TYPE ty_auth_results.

  PROTECTED SECTION.
  PRIVATE SECTION.
    METHODS:
      get_active_user_roles
        IMPORTING
          iv_employee_id TYPE sysuuid_x16
        RETURNING
          VALUE(rt_roles) TYPE STANDARD TABLE OF sysuuid_x16,

      get_role_permissions
        IMPORTING
          iv_role_id TYPE sysuuid_x16
        RETURNING
          VALUE(rt_perms) TYPE STANDARD TABLE OF string,

      get_user_scopes
        IMPORTING
          iv_employee_id TYPE sysuuid_x16
        RETURNING
          VALUE(rt_scopes) TYPE STANDARD TABLE OF string,

      log_auth_check
        IMPORTING
          iv_employee_id TYPE sysuuid_x16
          iv_result      TYPE abap_boolean
          iv_context     TYPE string.

ENDCLASS.



CLASS zcl_auth_budget_check IMPLEMENTATION.

  METHOD check_budget_approval_authority.

    DATA: lt_user_roles TYPE STANDARD TABLE OF sysuuid_x16,
          lv_has_bud_approval TYPE abap_boolean VALUE abap_false,
          lv_scope_matches TYPE abap_boolean VALUE abap_false,
          ls_auth_result TYPE ty_auth_result.

    CLEAR: ev_is_authorized, et_auth_details.

    " 1. 직원의 활성 역할 조회
    lt_user_roles = get_active_user_roles( iv_employee_id ).

    IF lt_user_roles IS INITIAL.
      ls_auth_result-is_authorized = abap_false.
      ls_auth_result-employee_id = iv_employee_id.
      ls_auth_result-message = '할당된 역할이 없습니다.'.
      ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
      APPEND ls_auth_result TO et_auth_details.
      RETURN.
    ENDIF.

    " 2. 각 역할별로 BUD_APPROVAL 권한 체크
    LOOP AT lt_user_roles INTO DATA(lv_role_id).

      SELECT SINGLE FROM zi_authroleperm
        FIELDS role_id, role_name, perm_object_code, perm_action_code
        WHERE role_id = @lv_role_id
          AND perm_object_code = 'BUD_APPROVAL'
          AND perm_action_code = 'APPROVE'
          AND is_active = 'Y'
        INTO @DATA(ls_role_perm).

      IF sy-subrc = 0.
        lv_has_bud_approval = abap_true.

        " 3. 범위 체크
        SELECT FROM zi_authuserscope
          FIELDS scope_type, company_id, department_id, project_code
          WHERE assignment_id IN (
            SELECT assignment_id FROM zi_authuserrole
            WHERE employee_id = @iv_employee_id
              AND role_id = @lv_role_id
              AND is_currently_valid = 'Y'
          )
          AND is_active = 'Y'
        INTO TABLE @DATA(lt_scopes).

        IF lt_scopes IS INITIAL.
          " 범위 제약 없음 = 전체 권한
          lv_scope_matches = abap_true.
        ELSE.
          " 범위 매칭 체크
          LOOP AT lt_scopes INTO DATA(ls_scope).
            CASE ls_scope-scope_type.
              WHEN 'COMPANY'.
                IF ls_scope-company_id = iv_company_id.
                  lv_scope_matches = abap_true.
                ENDIF.
              WHEN 'DEPARTMENT'.
                IF ls_scope-department_id = iv_department_id.
                  lv_scope_matches = abap_true.
                ENDIF.
              WHEN 'PROJECT'.
                IF ls_scope-project_code = iv_project_code.
                  lv_scope_matches = abap_true.
                ENDIF.
            ENDCASE.

            IF lv_scope_matches = abap_true.
              EXIT.
            ENDIF.
          ENDLOOP.
        ENDIF.

        " 결과 기록
        CLEAR ls_auth_result.
        ls_auth_result-is_authorized = lv_scope_matches.
        ls_auth_result-employee_id = iv_employee_id.
        ls_auth_result-role_id = lv_role_id.
        ls_auth_result-role_name = ls_role_perm-role_name.
        ls_auth_result-permission_object = 'BUD_APPROVAL'.
        ls_auth_result-permission_action = 'APPROVE'.
        ls_auth_result-scope_type = iv_budget_type.
        ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).

        IF lv_scope_matches = abap_true.
          ls_auth_result-message = '승인 권한 있음'.
          ev_is_authorized = abap_true.
        ELSE.
          ls_auth_result-message = '범위 제약으로 승인 권한 없음'.
        ENDIF.

        APPEND ls_auth_result TO et_auth_details.

      ENDIF.
    ENDLOOP.

    " 4. 감사 로그 기록
    log_auth_check(
      iv_employee_id = iv_employee_id
      iv_result = ev_is_authorized
      iv_context = |예산 승인 권한 체크: { iv_budget_type }|
    ).

  ENDMETHOD.

  METHOD check_budget_permission.

    DATA: lt_user_roles TYPE STANDARD TABLE OF sysuuid_x16,
          ls_auth_result TYPE ty_auth_result.

    CLEAR: ev_is_authorized, et_auth_details.

    " 직원의 활성 역할 조회
    lt_user_roles = get_active_user_roles( iv_employee_id ).

    " 각 역할별로 권한 체크
    LOOP AT lt_user_roles INTO DATA(lv_role_id).

      SELECT SINGLE FROM zi_authroleperm
        FIELDS role_id, perm_object_code, perm_action_code
        WHERE role_id = @lv_role_id
          AND perm_object_code = @iv_perm_object_code
          AND perm_action_code = @iv_perm_action_code
          AND is_active = 'Y'
        INTO @DATA(ls_perm).

      IF sy-subrc = 0.
        ev_is_authorized = abap_true.

        CLEAR ls_auth_result.
        ls_auth_result-is_authorized = abap_true.
        ls_auth_result-employee_id = iv_employee_id.
        ls_auth_result-role_id = lv_role_id.
        ls_auth_result-permission_object = iv_perm_object_code.
        ls_auth_result-permission_action = iv_perm_action_code.
        ls_auth_result-message = '권한 있음'.
        ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
        APPEND ls_auth_result TO et_auth_details.

        EXIT. " 하나라도 권한 있으면 중단
      ENDIF.
    ENDLOOP.

    IF ev_is_authorized = abap_false.
      CLEAR ls_auth_result.
      ls_auth_result-is_authorized = abap_false.
      ls_auth_result-employee_id = iv_employee_id.
      ls_auth_result-permission_object = iv_perm_object_code.
      ls_auth_result-permission_action = iv_perm_action_code.
      ls_auth_result-message = '권한 없음'.
      ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
      APPEND ls_auth_result TO et_auth_details.
    ENDIF.

    " 감사 로그
    log_auth_check(
      iv_employee_id = iv_employee_id
      iv_result = ev_is_authorized
      iv_context = |권한 체크: { iv_perm_object_code }-{ iv_perm_action_code }|
    ).

  ENDMETHOD.

  METHOD check_sod_violation.

    DATA: lt_current_roles TYPE STANDARD TABLE OF sysuuid_x16,
          ls_auth_result TYPE ty_auth_result.

    CLEAR: ev_has_conflict, et_conflicts.

    " 현재 보유 역할 조회
    lt_current_roles = get_active_user_roles( iv_employee_id ).

    " SOD Matrix 체크
    LOOP AT lt_current_roles INTO DATA(lv_current_role).

      SELECT SINGLE FROM zi_authsodmatrix
        FIELDS conflict_id, role_id1, role1_name, role_id2, role2_name,
               conflict_type, severity, description
        WHERE ( role_id1 = @lv_current_role AND role_id2 = @iv_new_role_id )
           OR ( role_id1 = @iv_new_role_id AND role_id2 = @lv_current_role )
          AND is_active = 'Y'
        INTO @DATA(ls_sod).

      IF sy-subrc = 0.
        ev_has_conflict = abap_true.

        CLEAR ls_auth_result.
        ls_auth_result-is_authorized = abap_false.
        ls_auth_result-employee_id = iv_employee_id.
        ls_auth_result-role_id = iv_new_role_id.
        ls_auth_result-message = |SOD 위배: { ls_sod-description }|.
        ls_auth_result-scope_type = ls_sod-severity.
        ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
        APPEND ls_auth_result TO et_conflicts.
      ENDIF.
    ENDLOOP.

    " 감사 로그
    log_auth_check(
      iv_employee_id = iv_employee_id
      iv_result = COND #( WHEN ev_has_conflict = abap_true THEN abap_false ELSE abap_true )
      iv_context = |SOD 체크: 신규 역할 { iv_new_role_id }|
    ).

  ENDMETHOD.

  METHOD check_scope_access.

    DATA: ls_auth_result TYPE ty_auth_result.

    CLEAR: ev_has_access, et_scope_details.

    " 사용자의 범위 조회
    SELECT FROM zi_authuserscope
      FIELDS scope_id, assignment_id, scope_type, company_id, department_id, project_code
      WHERE assignment_id IN (
        SELECT assignment_id FROM zi_authuserrole
        WHERE employee_id = @iv_employee_id
          AND is_currently_valid = 'Y'
      )
      AND scope_type = @iv_scope_type
      AND is_active = 'Y'
    INTO TABLE @DATA(lt_scopes).

    LOOP AT lt_scopes INTO DATA(ls_scope).
      CASE ls_scope-scope_type.
        WHEN 'COMPANY'.
          IF ls_scope-company_id = iv_scope_value.
            ev_has_access = abap_true.
          ENDIF.
        WHEN 'DEPARTMENT'.
          IF ls_scope-department_id = iv_scope_value.
            ev_has_access = abap_true.
          ENDIF.
        WHEN 'PROJECT'.
          IF ls_scope-project_code = iv_scope_value.
            ev_has_access = abap_true.
          ENDIF.
      ENDCASE.

      IF ev_has_access = abap_true.
        CLEAR ls_auth_result.
        ls_auth_result-is_authorized = abap_true.
        ls_auth_result-employee_id = iv_employee_id.
        ls_auth_result-scope_type = iv_scope_type.
        ls_auth_result-scope_value = iv_scope_value.
        ls_auth_result-message = '범위 접근 권한 있음'.
        ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
        APPEND ls_auth_result TO et_scope_details.
        EXIT.
      ENDIF.
    ENDLOOP.

    IF ev_has_access = abap_false.
      CLEAR ls_auth_result.
      ls_auth_result-is_authorized = abap_false.
      ls_auth_result-employee_id = iv_employee_id.
      ls_auth_result-scope_type = iv_scope_type.
      ls_auth_result-scope_value = iv_scope_value.
      ls_auth_result-message = '범위 접근 권한 없음'.
      ls_auth_result-checked_at = cl_abap_context_info=>get_system_time( ).
      APPEND ls_auth_result TO et_scope_details.
    ENDIF.

  ENDMETHOD.

  METHOD get_active_user_roles.

    SELECT role_id
      FROM zi_authuserrole
      WHERE employee_id = @iv_employee_id
        AND is_currently_valid = 'Y'
        AND status = 'ACTIVE'
        AND approval_status = 'APPROVED'
      INTO TABLE @rt_roles.

  ENDMETHOD.

  METHOD get_role_permissions.
    " 구현 예정
  ENDMETHOD.

  METHOD get_user_scopes.
    " 구현 예정
  ENDMETHOD.

  METHOD log_auth_check.

    " 감사 로그 테이블에 기록
    DATA: ls_audit_log TYPE zea_auth_audit_log.

    ls_audit_log-log_id = cl_system_uuid=>create_uuid_x16_static( ).
    ls_audit_log-event_type = 'AUTH_CHECK'.
    ls_audit_log-action = iv_context.
    ls_audit_log-performed_by = iv_employee_id.
    ls_audit_log-performed_at = cl_abap_context_info=>get_system_time( ).
    ls_audit_log-result = COND #( WHEN iv_result = abap_true THEN 'SUCCESS' ELSE 'FAILURE' ).
    ls_audit_log-ip_address = cl_abap_context_info=>get_user_technical_name( ).

    INSERT INTO zea_auth_audit_log VALUES @ls_audit_log.
    COMMIT WORK.

  ENDMETHOD.

  METHOD if_oo_adt_classrun~main.
    " 테스트 코드
    out->write( '권한 체크 클래스 로드 완료' ).
  ENDMETHOD.

ENDCLASS.
```

#### 3.2.2 API 사용 예시

**예산 승인 워크플로우에서 사용**
```abap
DATA: lo_auth_check TYPE REF TO zcl_auth_budget_check,
      lv_is_authorized TYPE abap_boolean,
      lt_auth_details TYPE zcl_auth_budget_check=>ty_auth_results.

CREATE OBJECT lo_auth_check.

" 예산 편성 승인 권한 체크
lo_auth_check->check_budget_approval_authority(
  EXPORTING
    iv_employee_id = lv_current_user_employee_id
    iv_budget_type = 'PLANNING'
    iv_company_id = lv_budget_company_id
    iv_department_id = lv_budget_department_id
    iv_amount = lv_budget_amount
  IMPORTING
    ev_is_authorized = lv_is_authorized
    et_auth_details = lt_auth_details
).

IF lv_is_authorized = abap_false.
  " 권한 없음 - 에러 메시지
  APPEND VALUE #( id = 'ZEA_BUDG' number = '001'
                  message_v1 = '예산 승인 권한이 없습니다.' ) TO reported-budget.
  failed-budget = VALUE #( ( %tky = budget-%tky ) ).
  RETURN.
ENDIF.

" 승인 처리 계속 진행...
```

---

## 4. Behavior Definition 개선

### 4.1 Early Numbering 지정 (REQ-IMP-009)

#### ZR_AUTHROLE Behavior Definition
```cds
managed implementation in class zbp_r_authrole unique;
strict ( 2 );
with draft;

define behavior for ZR_AUTHROLE alias Role
persistent table zea_auth_role
draft table zea_auth_role_d
early numbering  // ← 추가
lock master total etag LastChangedAt
authorization master ( global )
{
  create;
  update;
  delete;

  field ( readonly ) RoleId;
  field ( mandatory ) RoleName, RoleType, RoleLevel;

  association _RolePermissions { create; with draft; }

  determination setDefaultValues on save { create; }
  determination calculateRoleLevel on save { field ParentRoleId; }

  validation validateRoleHierarchy on save { field ParentRoleId; create; update; }
  validation validateRoleName on save { field RoleName; create; update; }

  draft action Edit;
  draft action Activate;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_auth_role {
    RoleId = role_id;
    RoleName = role_name;
    Description = description;
    RoleType = role_type;
    RoleLevel = role_level;
    ParentRoleId = parent_role_id;
    IsActive = is_active;
    ValidFrom = valid_from;
    ValidTo = valid_to;
    CreatedAt = created_at;
    CreatedBy = created_by;
    LastChangedAt = last_changed_at;
    LastChangedBy = last_changed_by;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### ZBP_R_AUTHROLE Early Numbering 구현
```abap
CLASS lhc_role DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE role.

    METHODS earlynumbering_cba_rolepermissions FOR NUMBERING
      IMPORTING entities FOR CREATE role\_rolepermissions.

ENDCLASS.

CLASS lhc_role IMPLEMENTATION.

  METHOD earlynumbering_create.

    DATA: lt_entity TYPE TABLE FOR CREATE zr_authrole,
          ls_entity TYPE STRUCTURE FOR CREATE zr_authrole.

    " RoleId가 초기값인 경우만 UUID 생성
    LOOP AT entities INTO DATA(ls_entity_in)
         WHERE %cid IS NOT INITIAL
           AND RoleId IS INITIAL.

      ls_entity = CORRESPONDING #( ls_entity_in ).
      ls_entity-RoleId = cl_system_uuid=>create_uuid_x16_static( ).

      APPEND VALUE #( %cid = ls_entity_in-%cid
                      %is_draft = ls_entity_in-%is_draft
                      RoleId = ls_entity-RoleId )
             TO mapped-role.
    ENDLOOP.

  ENDMETHOD.

  METHOD earlynumbering_cba_rolepermissions.

    DATA: lv_max_seq TYPE i.

    " Composition 생성 시 자동 번호 부여
    LOOP AT entities INTO DATA(ls_entity)
         WHERE %cid_ref IS NOT INITIAL.

      LOOP AT ls_entity-%target INTO DATA(ls_perm)
           WHERE AssignmentId IS INITIAL.

        APPEND VALUE #( %cid_ref = ls_entity-%cid_ref
                        %is_draft = ls_entity-%is_draft
                        %target = VALUE #( (
                          %cid = ls_perm-%cid
                          %is_draft = ls_perm-%is_draft
                          AssignmentId = cl_system_uuid=>create_uuid_x16_static( )
                        ) ) )
               TO mapped-role.
      ENDLOOP.
    ENDLOOP.

  ENDMETHOD.

ENDCLASS.
```

#### ZR_AUTHUSERROLE Behavior Definition
```cds
managed implementation in class zbp_r_authuserrole unique;
strict ( 2 );
with draft;

define behavior for ZR_AUTHUSERROLE alias UserRole
persistent table zea_auth_user_role
draft table zea_auth_user_role_d
early numbering  // ← 추가
lock master total etag LastChangedAt
authorization master ( global )
{
  create;
  update;
  delete;

  field ( readonly ) AssignmentId;
  field ( mandatory ) EmployeeId, RoleId, ValidFrom, ValidTo;

  association _Scopes { create; with draft; }

  determination setDefaultValues on save { create; }
  determination checkEmployeeStatus on save { field EmployeeId; }

  validation validateSOD on save { field RoleId; create; }
  validation validateDateRange on save { field ValidFrom, ValidTo; create; update; }
  validation validateEmployeeExists on save { field EmployeeId; create; update; }

  action ( features : instance ) approve result [1] $self;
  action ( features : instance ) reject parameter ZA_AUTHUSERROLE_REJECT result [1] $self;

  draft action Edit;
  draft action Activate;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare {
    validation validateSOD;
    validation validateDateRange;
    validation validateEmployeeExists;
  }

  mapping for zea_auth_user_role {
    AssignmentId = assignment_id;
    EmployeeId = employee_id;
    RoleId = role_id;
    AssignmentType = assignment_type;
    AssignedBy = assigned_by;
    AssignedDate = assigned_date;
    ValidFrom = valid_from;
    ValidTo = valid_to;
    Status = status;
    ApprovalStatus = approval_status;
    ApprovedBy = approved_by;
    ApprovedDate = approved_date;
    RejectionReason = rejection_reason;
    Notes = notes;
    CreatedAt = created_at;
    CreatedBy = created_by;
    LastChangedAt = last_changed_at;
    LastChangedBy = last_changed_by;
    LocalLastChangedAt = local_last_changed_at;
  }
}

define behavior for ZR_AUTHUSERSCOPE alias UserScope
persistent table zea_auth_user_scope
draft table zea_auth_user_scope_d
early numbering  // ← 추가
lock dependent by _Assignment
authorization dependent by _Assignment
{
  update;
  delete;

  field ( readonly ) ScopeId, AssignmentId;
  field ( mandatory ) ScopeType, ValidFrom, ValidTo;

  determination setDefaultValues on save { create; }

  validation validateScopeReferences on save { field CompanyId, DepartmentId; create; update; }

  mapping for zea_auth_user_scope {
    ScopeId = scope_id;
    AssignmentId = assignment_id;
    ScopeType = scope_type;
    CompanyId = company_id;
    DepartmentId = department_id;
    ProjectCode = project_code;
    CostCenterCode = cost_center_code;
    BudgetType = budget_type;
    FiscalYear = fiscal_year;
    FiscalPeriod = fiscal_period;
    IsActive = is_active;
    ValidFrom = valid_from;
    ValidTo = valid_to;
    Notes = notes;
    CreatedAt = created_at;
    CreatedBy = created_by;
    LastChangedAt = last_changed_at;
    LastChangedBy = last_changed_by;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

---

## 5. Side Effects 구현

### 5.1 SOD 검증 Side Effects (REQ-IMP-010)

#### ZC_AUTHUSERROLE Metadata Extension
```abap
@Metadata.layer: #CORE
@UI.headerInfo: {
  typeName: '사용자 역할 할당',
  typeNamePlural: '사용자 역할 할당 목록',
  title: { value: 'EmployeeName' },
  description: { value: 'RoleName' }
}

annotate view ZC_AUTHUSERROLE with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      label: '기본 정보',
      type: #COLLECTION,
      position: 10
    },
    {
      id: 'GeneralInfoGroup',
      parentId: 'GeneralInfo',
      label: '할당 정보',
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'GeneralInfo',
      position: 10
    },
    {
      id: 'SODWarning',
      label: 'SOD 검증 결과',
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'SODWarning',
      position: 20
    },
    {
      id: 'ScopeInfo',
      label: '범위 제약',
      type: #LINEITEM_REFERENCE,
      targetElement: '_Scopes',
      position: 30
    },
    {
      id: 'ApprovalInfo',
      label: '승인 정보',
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ApprovalInfo',
      position: 40
    }
  ]

  // Side Effect: RoleId 변경 시 SOD 검증 및 역할 정보 자동 새로고침
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZC_AUTHROLE_VH', element: 'RoleId' },
    additionalBinding: [
      { localElement: 'RoleName', element: 'RoleName' },
      { localElement: 'RoleType', element: 'RoleType' },
      { localElement: 'RoleLevel', element: 'RoleLevel' }
    ]
  }]
  @UI.fieldGroup: [{ qualifier: 'GeneralInfo', position: 20 }]
  RoleId;

  @UI.fieldGroup: [{ qualifier: 'GeneralInfo', position: 30 }]
  @UI.textArrangement: #TEXT_ONLY
  RoleName;

  // SOD 검증 결과 필드 (가상 필드)
  @UI.fieldGroup: [{
    qualifier: 'SODWarning',
    position: 10,
    criticality: 'SODCriticality',
    criticalityRepresentation: #WITH_ICON
  }]
  SODConflictMessage;

  @UI.hidden: true
  SODCriticality;
}
```

#### ZR_AUTHUSERROLE Root View에 가상 필드 추가
```abap
define root view entity ZR_AUTHUSERROLE
  provider contract transactional_query
  as projection on ZI_AUTHUSERROLE
{
  // ... 기존 필드들 ...

  // SOD 검증 결과 (가상 필드 - Behavior에서 계산)
  @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_AUTH_SOD_CALCULATOR'
  cast( '' as abap.string(500) ) as SODConflictMessage,

  @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_AUTH_SOD_CALCULATOR'
  cast( 0 as abap.int1 ) as SODCriticality,  // 0=정상, 2=경고, 3=오류

  // ... 나머지 필드들 ...
}
```

#### ZBP_R_AUTHUSERROLE Behavior Implementation
```abap
CLASS lhc_userrole DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateSOD FOR VALIDATE ON SAVE
      IMPORTING keys FOR UserRole~validateSOD.

    METHODS get_instance_features FOR INSTANCE FEATURES
      IMPORTING keys REQUEST requested_features FOR UserRole RESULT result.

ENDCLASS.

CLASS lhc_userrole IMPLEMENTATION.

  METHOD validateSOD.

    READ ENTITIES OF zr_authuserrole IN LOCAL MODE
      ENTITY UserRole
      FIELDS ( AssignmentId EmployeeId RoleId )
      WITH CORRESPONDING #( keys )
      RESULT DATA(lt_user_roles).

    LOOP AT lt_user_roles INTO DATA(ls_user_role).

      " 권한 체크 클래스 호출
      DATA(lo_auth_check) = NEW zcl_auth_budget_check( ).

      DATA: lv_has_conflict TYPE abap_boolean,
            lt_conflicts TYPE zcl_auth_budget_check=>ty_auth_results.

      lo_auth_check->check_sod_violation(
        EXPORTING
          iv_employee_id = ls_user_role-EmployeeId
          iv_new_role_id = ls_user_role-RoleId
        IMPORTING
          ev_has_conflict = lv_has_conflict
          et_conflicts = lt_conflicts
      ).

      IF lv_has_conflict = abap_true.

        " SOD 위배 발견
        LOOP AT lt_conflicts INTO DATA(ls_conflict).

          " Severity에 따라 오류 또는 경고 발생
          IF ls_conflict-scope_type = 'CRITICAL'.
            " CRITICAL: 차단 (오류)
            APPEND VALUE #( %tky = ls_user_role-%tky ) TO failed-userrole.

            APPEND VALUE #( %tky = ls_user_role-%tky
                            %msg = new_message_with_text(
                              severity = if_abap_behv_message=>severity-error
                              text = |SOD 위배 (심각): { ls_conflict-message }| )
                            %element-RoleId = if_abap_behv=>mk-on )
                   TO reported-userrole.
          ELSE.
            " WARNING: 경고만
            APPEND VALUE #( %tky = ls_user_role-%tky
                            %msg = new_message_with_text(
                              severity = if_abap_behv_message=>severity-warning
                              text = |SOD 경고: { ls_conflict-message }| )
                            %element-RoleId = if_abap_behv=>mk-on )
                   TO reported-userrole.
          ENDIF.
        ENDLOOP.
      ENDIF.
    ENDLOOP.

  ENDMETHOD.

  METHOD get_instance_features.

    READ ENTITIES OF zr_authuserrole IN LOCAL MODE
      ENTITY UserRole
      FIELDS ( ApprovalStatus )
      WITH CORRESPONDING #( keys )
      RESULT DATA(lt_user_roles).

    result = VALUE #( FOR ls_user_role IN lt_user_roles
      ( %tky = ls_user_role-%tky
        %action-approve = COND #(
          WHEN ls_user_role-ApprovalStatus = 'PENDING'
          THEN if_abap_behv=>fc-o-enabled
          ELSE if_abap_behv=>fc-o-disabled )
        %action-reject = COND #(
          WHEN ls_user_role-ApprovalStatus = 'PENDING'
          THEN if_abap_behv=>fc-o-enabled
          ELSE if_abap_behv=>fc-o-disabled )
      ) ).

  ENDMETHOD.

ENDCLASS.
```

#### ZCL_AUTH_SOD_CALCULATOR (Virtual Element 계산)
```abap
CLASS zcl_auth_sod_calculator DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_sadl_exit_calc_element_read.

ENDCLASS.

CLASS zcl_auth_sod_calculator IMPLEMENTATION.

  METHOD if_sadl_exit_calc_element_read~calculate.

    DATA: lt_original_data TYPE STANDARD TABLE OF zr_authuserrole WITH DEFAULT KEY.

    lt_original_data = CORRESPONDING #( it_original_data ).

    LOOP AT lt_original_data ASSIGNING FIELD-SYMBOL(<fs_data>).

      " SOD 체크
      DATA(lo_auth_check) = NEW zcl_auth_budget_check( ).

      DATA: lv_has_conflict TYPE abap_boolean,
            lt_conflicts TYPE zcl_auth_budget_check=>ty_auth_results.

      lo_auth_check->check_sod_violation(
        EXPORTING
          iv_employee_id = <fs_data>-EmployeeId
          iv_new_role_id = <fs_data>-RoleId
        IMPORTING
          ev_has_conflict = lv_has_conflict
          et_conflicts = lt_conflicts
      ).

      IF lv_has_conflict = abap_true.
        DATA(lv_severity) = lt_conflicts[ 1 ]-scope_type.
        <fs_data>-SODConflictMessage = lt_conflicts[ 1 ]-message.
        <fs_data>-SODCriticality = COND #(
          WHEN lv_severity = 'CRITICAL' THEN 3  " 오류
          ELSE 2  " 경고
        ).
      ELSE.
        <fs_data>-SODConflictMessage = '충돌 없음'.
        <fs_data>-SODCriticality = 0.  " 정상
      ENDIF.
    ENDLOOP.

    ct_calculated_data = CORRESPONDING #( lt_original_data ).

  ENDMETHOD.

ENDCLASS.
```

---

### 5.2 승인/반려 Action Side Effects (REQ-IMP-011)

#### ZR_AUTHUSERROLE Behavior Definition에 Side Effects 추가
```cds
define behavior for ZR_AUTHUSERROLE alias UserRole
// ... 기존 정의 ...
{
  // ... 기존 필드들 ...

  // Side Effects 정의
  side effects
  {
    // RoleId 변경 시 SOD 검증 결과 자동 갱신
    field RoleId affects field SODConflictMessage, field SODCriticality;

    // EmployeeId 변경 시 직원 정보 자동 갱신
    field EmployeeId affects field EmployeeName, field CompanyName, field DepartmentName;

    // 승인 Action 실행 시 전체 엔티티 새로고침
    action approve affects entity UserRole;

    // 반려 Action 실행 시 전체 엔티티 새로고침
    action reject affects entity UserRole;
  }

  // ... 나머지 정의 ...
}
```

#### Approve Action 구현
```abap
CLASS lhc_userrole IMPLEMENTATION.

  METHOD approve.

    READ ENTITIES OF zr_authuserrole IN LOCAL MODE
      ENTITY UserRole
      ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT DATA(lt_user_roles).

    DATA: lv_current_user TYPE sysuuid_x16,
          lv_current_date TYPE abap.datn.

    " 현재 사용자 및 날짜 가져오기
    lv_current_user = zcl_auth_helper=>get_current_employee_id( ).
    lv_current_date = cl_abap_context_info=>get_system_date( ).

    LOOP AT lt_user_roles INTO DATA(ls_user_role).

      " 승인 권한 체크
      DATA(lo_auth_check) = NEW zcl_auth_budget_check( ).
      DATA: lv_is_authorized TYPE abap_boolean.

      lo_auth_check->check_budget_permission(
        EXPORTING
          iv_employee_id = lv_current_user
          iv_perm_object_code = 'AUTH_ADMIN'
          iv_perm_action_code = 'APPROVE'
        IMPORTING
          ev_is_authorized = lv_is_authorized
      ).

      IF lv_is_authorized = abap_false.
        APPEND VALUE #( %tky = ls_user_role-%tky ) TO failed-userrole.
        APPEND VALUE #( %tky = ls_user_role-%tky
                        %msg = new_message_with_text(
                          severity = if_abap_behv_message=>severity-error
                          text = '승인 권한이 없습니다.' ) )
               TO reported-userrole.
        CONTINUE.
      ENDIF.

      " 승인 처리
      MODIFY ENTITIES OF zr_authuserrole IN LOCAL MODE
        ENTITY UserRole
        UPDATE FIELDS ( ApprovalStatus ApprovedBy ApprovedDate Status )
        WITH VALUE #( ( %tky = ls_user_role-%tky
                        ApprovalStatus = 'APPROVED'
                        ApprovedBy = lv_current_user
                        ApprovedDate = lv_current_date
                        Status = 'ACTIVE' ) ).

      " 성공 메시지
      APPEND VALUE #( %tky = ls_user_role-%tky
                      %msg = new_message_with_text(
                        severity = if_abap_behv_message=>severity-success
                        text = '역할 할당이 승인되었습니다.' ) )
             TO reported-userrole.
    ENDLOOP.

    " 변경된 데이터 재조회
    READ ENTITIES OF zr_authuserrole IN LOCAL MODE
      ENTITY UserRole
      ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT result.

  ENDMETHOD.

ENDCLASS.
```

---

### 5.3 역할 계층 Side Effects (REQ-IMP-012)

#### ZR_AUTHROLE Behavior Definition에 Side Effects 추가
```cds
define behavior for ZR_AUTHROLE alias Role
// ... 기존 정의 ...
{
  // ... 기존 필드들 ...

  side effects
  {
    // 상위 역할 변경 시 역할 레벨 자동 계산
    field ParentRoleId affects field RoleLevel;
  }

  // ... 나머지 정의 ...
}
```

#### Determination 구현
```abap
CLASS lhc_role IMPLEMENTATION.

  METHOD calculateRoleLevel.

    READ ENTITIES OF zr_authrole IN LOCAL MODE
      ENTITY Role
      FIELDS ( RoleId ParentRoleId )
      WITH CORRESPONDING #( keys )
      RESULT DATA(lt_roles).

    LOOP AT lt_roles INTO DATA(ls_role).

      DATA: lv_level TYPE i VALUE 1.

      IF ls_role-ParentRoleId IS NOT INITIAL.
        " 상위 역할의 레벨 조회
        SELECT SINGLE role_level
          FROM zea_auth_role
          WHERE role_id = @ls_role-ParentRoleId
          INTO @DATA(lv_parent_level).

        IF sy-subrc = 0.
          lv_level = lv_parent_level + 1.
        ENDIF.
      ENDIF.

      " 레벨 업데이트
      MODIFY ENTITIES OF zr_authrole IN LOCAL MODE
        ENTITY Role
        UPDATE FIELDS ( RoleLevel )
        WITH VALUE #( ( %tky = ls_role-%tky
                        RoleLevel = lv_level ) ).
    ENDLOOP.

  ENDMETHOD.

ENDCLASS.
```

---

## 6. UI 개선 설계

### 6.1 감사 로그 Analytical List Page 고려 (REQ-IMP-013)

#### ZC_AUTHAUDITLOG Consumption View (ALP용)
```abap
@EndUserText.label: '권한 감사 로그 (Analytical)'
@Metadata.allowExtensions: true
@Analytics.dataCategory: #CUBE

define view entity ZC_AUTHAUDITLOG_ALP
  as projection on ZI_AUTHAUDITLOG
{
      @EndUserText.label: '로그 ID'
  key LogId,

      @EndUserText.label: '이벤트 유형'
      @Analytics.dimension: true
      EventType,

      @EndUserText.label: '액션'
      @Analytics.dimension: true
      Action,

      @EndUserText.label: '수행자'
      @Analytics.dimension: true
      PerformedBy,

      @EndUserText.label: '수행 시간'
      @Analytics.dimension: true
      PerformedAt,

      @EndUserText.label: '결과'
      @Analytics.dimension: true
      Result,

      @EndUserText.label: '관련 엔티티'
      @Analytics.dimension: true
      RelatedEntityType,

      @EndUserText.label: '관련 엔티티 ID'
      @Analytics.dimension: true
      RelatedEntityId,

      @EndUserText.label: 'IP 주소'
      @Analytics.dimension: true
      IpAddress,

      @EndUserText.label: '로그 건수'
      @Analytics.measure: true
      @Aggregation.default: #SUM
      cast( 1 as abap.int4 ) as LogCount,

      /* Associations */
      _EventTypeTxt,
      _ResultTxt
}
```

#### Metadata Extension (ALP 어노테이션)
```abap
@Metadata.layer: #CORE
@UI.chart: [{
  chartType: #COLUMN,
  dimensions: ['EventType'],
  measures: ['LogCount'],
  dimensionAttributes: [{
    dimension: 'EventType',
    role: #CATEGORY
  }],
  measureAttributes: [{
    measure: 'LogCount',
    role: #AXIS_1
  }]
}]
@UI.presentationVariant: [{
  sortOrder: [{ by: 'PerformedAt', direction: #DESC }],
  visualizations: [{type: #AS_CHART}, {type: #AS_LINEITEM}]
}]

annotate view ZC_AUTHAUDITLOG_ALP with
{
  @UI.lineItem: [{ position: 10, importance: #HIGH }]
  @UI.selectionField: [{ position: 10 }]
  EventType;

  @UI.lineItem: [{ position: 20, importance: #HIGH }]
  Action;

  @UI.lineItem: [{ position: 30, importance: #MEDIUM }]
  @UI.selectionField: [{ position: 20 }]
  PerformedBy;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  @UI.selectionField: [{ position: 30 }]
  PerformedAt;

  @UI.lineItem: [{ position: 50, importance: #MEDIUM }]
  @UI.selectionField: [{ position: 40 }]
  Result;

  @UI.lineItem: [{ position: 60, importance: #LOW }]
  RelatedEntityType;
}
```

---

### 6.2 SOD Matrix UI 개선 (REQ-IMP-014)

#### ZC_AUTHSODMATRIX Metadata Extension 개선
```abap
@Metadata.layer: #CORE
@UI.headerInfo: {
  typeName: 'SOD 충돌',
  typeNamePlural: 'SOD 충돌 매트릭스',
  title: { value: 'Role1Name' },
  description: { value: 'Role2Name' }
}

annotate view ZC_AUTHSODMATRIX with
{
  @UI.facet: [
    {
      id: 'ConflictInfo',
      label: '충돌 정보',
      type: #COLLECTION,
      position: 10
    },
    {
      id: 'ConflictDetails',
      parentId: 'ConflictInfo',
      label: '충돌 상세',
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ConflictDetails',
      position: 10
    },
    {
      id: 'ResolutionInfo',
      label: '해결 방안',
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ResolutionInfo',
      position: 20
    }
  ]

  @UI.lineItem: [{
    position: 10,
    importance: #HIGH,
    criticality: 'SeverityCriticality'
  }]
  @UI.fieldGroup: [{ qualifier: 'ConflictDetails', position: 10 }]
  @UI.textArrangement: #TEXT_ONLY
  Role1Name;

  @UI.lineItem: [{
    position: 20,
    importance: #HIGH,
    criticality: 'SeverityCriticality'
  }]
  @UI.fieldGroup: [{ qualifier: 'ConflictDetails', position: 20 }]
  @UI.textArrangement: #TEXT_ONLY
  Role2Name;

  @UI.lineItem: [{
    position: 30,
    importance: #HIGH,
    criticality: 'SeverityCriticality',
    criticalityRepresentation: #WITH_ICON
  }]
  @UI.fieldGroup: [{ qualifier: 'ConflictDetails', position: 30 }]
  @UI.textArrangement: #TEXT_ONLY
  SeverityText;

  @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
  @UI.fieldGroup: [{ qualifier: 'ConflictDetails', position: 40 }]
  @UI.textArrangement: #TEXT_ONLY
  ConflictTypeText;

  @UI.lineItem: [{ position: 50, importance: #MEDIUM }]
  @UI.fieldGroup: [{ qualifier: 'ConflictDetails', position: 50 }]
  @UI.multiLineText: true
  Description;

  @UI.fieldGroup: [{ qualifier: 'ResolutionInfo', position: 10 }]
  @UI.multiLineText: true
  ResolutionGuidance;

  @UI.fieldGroup: [{ qualifier: 'ResolutionInfo', position: 20 }]
  @UI.textArrangement: #TEXT_ONLY
  ApprovalRequiredText;

  @UI.hidden: true
  SeverityCriticality;
}
```

#### ZR_AUTHSODMATRIX에 Criticality 계산 필드 추가
```abap
define view entity ZR_AUTHSODMATRIX
  as projection on ZI_AUTHSODMATRIX
{
  // ... 기존 필드들 ...

  // Criticality 계산
  case Severity
    when 'CRITICAL' then 3  // 오류 (빨강)
    when 'WARNING'  then 2  // 경고 (노랑)
    else 0                  // 정상 (회색)
  end as SeverityCriticality,

  // ... 나머지 필드들 ...
}
```

---

## 7. 데이터베이스 인덱스

### 7.1 권한 체크 성능 최적화 인덱스

```sql
-- ZEA_AUTH_USER_ROLE 인덱스
CREATE INDEX zea_auth_user_role~idx1
  ON zea_auth_user_role ( employee_id, approval_status, status, valid_from, valid_to );

CREATE INDEX zea_auth_user_role~idx2
  ON zea_auth_user_role ( role_id, status );

CREATE INDEX zea_auth_user_role~idx3
  ON zea_auth_user_role ( assigned_date DESC );

-- ZEA_AUTH_USER_SCOPE 인덱스
CREATE INDEX zea_auth_user_scope~idx1
  ON zea_auth_user_scope ( assignment_id, scope_type, is_active );

CREATE INDEX zea_auth_user_scope~idx2
  ON zea_auth_user_scope ( company_id, is_active );

CREATE INDEX zea_auth_user_scope~idx3
  ON zea_auth_user_scope ( department_id, is_active );

-- ZEA_AUTH_ROLE_PERM 인덱스
CREATE INDEX zea_auth_role_perm~idx1
  ON zea_auth_role_perm ( role_id, perm_object_id, is_active );

CREATE INDEX zea_auth_role_perm~idx2
  ON zea_auth_role_perm ( perm_object_id, is_active );

-- ZEA_AUTH_PERM_OBJECT 인덱스
CREATE INDEX zea_auth_perm_object~idx1
  ON zea_auth_perm_object ( object_code, is_active );

CREATE INDEX zea_auth_perm_object~idx2
  ON zea_auth_perm_object ( domain, is_active );

-- ZEA_AUTH_SOD_MATRIX 인덱스
CREATE INDEX zea_auth_sod_matrix~idx1
  ON zea_auth_sod_matrix ( role_id1, role_id2, is_active );

CREATE INDEX zea_auth_sod_matrix~idx2
  ON zea_auth_sod_matrix ( severity, is_active );

-- ZEA_AUTH_AUDIT_LOG 인덱스 (파티셔닝 고려)
CREATE INDEX zea_auth_audit_log~idx1
  ON zea_auth_audit_log ( performed_by, performed_at DESC );

CREATE INDEX zea_auth_audit_log~idx2
  ON zea_auth_audit_log ( event_type, performed_at DESC );

CREATE INDEX zea_auth_audit_log~idx3
  ON zea_auth_audit_log ( related_entity_type, related_entity_id );
```

---

## 8. 보안 정책 (DCL)

### 8.1 ZI_AUTHUSERROLE DCL

```abap
@EndUserText.label: '사용자 역할 할당 접근 제어'
@MappingRole: true

define role ZI_AUTHUSERROLE {
  grant select on ZI_AUTHUSERROLE
    where
      // 1. System Administrator: 전체 접근
      ( $user.ZEA_ROLE = 'ROLE-001' )

      // 2. HR Manager: 전체 접근
      or ( $user.ZEA_ROLE = 'ROLE-007' )

      // 3. Department Manager: 본인 부서 직원만
      or ( $user.ZEA_ROLE = 'ROLE-004'
           and _Employee.DepartmentId = $user.ZEA_DEPARTMENT_ID )

      // 4. 본인 것만 조회
      or ( EmployeeId = $user.ZEA_EMPLOYEE_ID );
}
```

### 8.2 ZI_AUTHROLE DCL

```abap
@EndUserText.label: '역할 접근 제어'
@MappingRole: true

define role ZI_AUTHROLE {
  grant select on ZI_AUTHROLE
    where
      // 1. System Administrator, HR Manager: 전체 접근
      ( $user.ZEA_ROLE in ( 'ROLE-001', 'ROLE-007' ) )

      // 2. 활성화된 역할만 일반 사용자에게 노출
      or ( IsActive = 'Y'
           and ValidFrom <= $session.system_date
           and ValidTo >= $session.system_date );
}
```

### 8.3 ZI_AUTHAUDITLOG DCL

```abap
@EndUserText.label: '감사 로그 접근 제어'
@MappingRole: true

define role ZI_AUTHAUDITLOG {
  grant select on ZI_AUTHAUDITLOG
    where
      // 1. System Administrator, Auditor: 전체 접근
      ( $user.ZEA_ROLE in ( 'ROLE-001', 'ROLE-010' ) )

      // 2. 본인이 수행한 액션만
      or ( PerformedBy = $user.ZEA_EMPLOYEE_ID );
}
```

---

## 부록

### A. 공통 코드 추가 요구사항

**AUTH_SCOPE_TYPE (범위 유형)**
```
COMPANY      | 회사
DEPARTMENT   | 부서
PROJECT      | 프로젝트
COST_CENTER  | 코스트센터
BUDGET_TYPE  | 예산 유형
```

---

## 마무리

### 예상 소요 시간
- **Phase 1 (Value Help Views)**: 3일
- **Phase 2 (조직 모듈 통합)**: 4일
- **Phase 3 (예산 모듈 통합)**: 3일
- **Phase 4 (Behavior & UI 개선)**: 3일
- **Phase 5 (테스트 & 검증)**: 2일

**총 15일 (3주)**

### 다음 단계
1. IMPROVEMENTS_TASKS.md 작성
2. 조직 모듈 완료 확인
3. Phase 1 착수 (Value Help Views)

---

**문서 끝**
