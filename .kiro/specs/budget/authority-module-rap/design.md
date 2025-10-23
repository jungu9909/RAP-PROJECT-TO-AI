# 권한 모듈 설계 문서 (SAP RAP) - 통합 버전

## 문서 정보

- **작성일**: 2025-01-22 (최종 수정: 2025-10-23)
- **버전**: 2.0 (개선사항 통합)
- **상태**: 최종 승인 대기
- **기반 요구사항**: requirements.md v2.0

## 개요

본 문서는 SAP BTP ABAP Environment 기반 권한 모듈의 설계를 정의합니다.

공통코드(ZEA_CODE) 기반 일관된 코드 관리와 SAP RAP 3계층 아키텍처를 활용하여 체계적인 RBAC, SOD, 감사 기능을 구현하며, 조직 모듈 및 예산 모듈과 완전히 통합됩니다.

### 설계 원칙

1. **공통코드 중앙 관리**: 모든 코드성 필드는 ZEA_CODE 테이블 참조
2. **SAP RAP 3계층 아키텍처**: Interface View -> Root View -> Consumption View
3. **Draft 지원**: 트랜잭션 처리가 필요한 엔티티는 Draft 테이블 생성
4. **외래키 제약조건**: 데이터 무결성 보장
5. **한글 레이블**: 모든 사용자 대면 필드는 한글 레이블 사용
6. **조직 모듈 통합**: 직원(Employee) 기반 권한 관리, UUID 참조
7. **Value Help 패턴**: 모든 선택 필드에 검색 가능한 Value Help 제공
8. **Side Effects**: 실시간 UI 업데이트로 사용자 경험 향상
9. **Early Numbering**: RAP Best Practice에 따른 UUID 자동 생성

### 기술 스택

- 플랫폼: SAP BTP ABAP Environment (Cloud)
- 개발 모델: RAP Managed Scenario
- 데이터베이스: SAP HANA Cloud
- UI: SAP Fiori Elements (OData V4)
- 언어: ABAP Cloud

## 아키텍처

### SAP RAP 3계층 아키텍처

```
Database Table (ZEA_AUTH_*)
    |
    v
Interface View (ZI_EAAUTH*) - 재사용 가능한 데이터 모델
    - Associations (표준, 텍스트, Value Help)
    - 계산 필드
    - WHERE 절 필터링
    - 조직 모듈 연동 (Employee, Company, Department)
    |
    v
Root View (ZR_EAAUTH*) - 트랜잭셔널 동작 레이어
    - Interface View 참조
    - Compositions (부모-자식)
    - 비즈니스 로직 오케스트레이션
    - Side Effects 정의
    |
    v
Consumption View (ZC_EAAUTH*) - UI 프로젝션
    - UI 전용 필드
    - 리다이렉트된 연관
    - Value Help 정의
```

### 패키지 구조

```
ZEACCOUNTING/src/
  ├── zea_dmo/                    # DMO (Domain Model Objects) 패키지
  │   └── zea_dmo_auth/           # 권한 모듈 도메인 객체
  │       ├── domains/            # 도메인 정의 (ZE_AUTH_*)
  │       └── data_elements/      # 데이터 엘리먼트 (ZE_AUTH_*)
  │
  └── zea_auth/                   # 권한 모듈 메인 패키지
      ├── tables/                 # 데이터베이스 테이블 (ZEA_AUTH_*)
      ├── views/                  # CDS Views (ZI_*, ZR_*, ZC_*)
      │   ├── interface/          # Interface Views
      │   ├── root/               # Root Views
      │   ├── consumption/        # Consumption Views
      │   └── valuehelp/          # Value Help Views (신규)
      ├── behaviors/              # Behavior Definitions & Implementations
      ├── services/               # Service Definitions & Bindings
      ├── metadata/               # Metadata Extensions (UI Annotations)
      ├── classes/                # Helper Classes (권한 체크 API 등)
      └── dcl/                    # Data Control Language (보안 정책)
```

## 데이터베이스 설계

### 테이블 명명 규칙

- Active 테이블: ZEA*AUTH*\* (예: ZEA_AUTH_ROLE, ZEA_AUTH_USER_ROLE)
- Draft 테이블: ZEA*AUTH*\*\_D (예: ZEA_AUTH_ROLE_D)
- 필드명: snake_case 사용
- 공통코드 참조: \*\_code_id (예: role_type_code_id)
- 조직 모듈 참조: employee_id, company_id, department_id (UUID)
- 플래그: is\_\* (예: is_active, is_system_role)

### 주요 테이블 목록 및 변경사항

#### 1. ZEA_AUTH_ROLE (역할) - 변경 없음

목적: 시스템 역할 마스터 데이터 관리

주요 필드:

- role_id (PK): 역할 ID (UUID)
- role_code: 역할 코드 (유니크)
- role_name_ko: 역할명 (한글)
- role_name_en: 역할명 (영문)
- role_desc: 역할 설명
- role_type_code_id: 역할 타입 코드 (FK -> ZEA_CODE)
- sod_group_code_id: SOD 그룹 코드 (FK -> ZEA_CODE)
- domain_scope_code_id: 도메인 범위 코드 (FK -> ZEA_CODE)
- org_scope_code_id: 조직 범위 코드 (FK -> ZEA_CODE)
- parent_role_id: 부모 역할 ID (자기 참조)
- role_level: 역할 레벨 (1-5)
- role_path: 역할 경로 (Materialized Path)
- max_session_hours: 최대 세션 시간
- require_mfa: MFA 필수 여부
- ip_restrictions: IP 제한
- time_restrictions: 시간 제한
- is_system_role: 시스템 역할 여부
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_ROLE_D)

#### 2. ZEA_AUTH_USER_ROLE (사용자 역할 할당) - **주요 변경**

목적: 직원에게 역할 할당

**변경사항**:

- ~~user_id (CHAR 12)~~ → **employee_id (UUID)** - 조직 모듈 ZEA_ORG_EMPLOYEE 참조
- ~~scope_restrictions (텍스트)~~ → **별도 테이블 ZEA_AUTH_USER_SCOPE로 분리**
- **assigned_by (UUID)** - 조직 모듈 직원 참조
- **approved_by (UUID)** - 조직 모듈 직원 참조

주요 필드:

- assignment_id (PK): 할당 ID (UUID)
- **employee_id (FK)**: 직원 ID (UUID) → ZEA_ORG_EMPLOYEE.employee_id
- role_id (FK): 역할 ID → ZEA_AUTH_ROLE.role_id
- assignment_type: 할당 타입 (PERMANENT, TEMPORARY, EMERGENCY)
- **assigned_by (FK)**: 할당자 (UUID) → ZEA_ORG_EMPLOYEE.employee_id
- assigned_date: 할당 날짜
- valid_from: 유효 시작일
- valid_to: 유효 종료일
- status: 상태 (ACTIVE, INACTIVE, SUSPENDED, EXPIRED)
- approval_status: 승인 상태 (PENDING, APPROVED, REJECTED)
- **approved_by (FK)**: 승인자 (UUID) → ZEA_ORG_EMPLOYEE.employee_id
- approved_date: 승인 날짜
- rejection_reason: 반려 사유
- notes: 비고
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_USER_ROLE_D)

외래키:

- employee_id → ZEA_ORG_EMPLOYEE.employee_id (ON DELETE RESTRICT)
- role_id → ZEA_AUTH_ROLE.role_id (ON DELETE RESTRICT)
- assigned_by → ZEA_ORG_EMPLOYEE.employee_id (ON DELETE SET NULL)
- approved_by → ZEA_ORG_EMPLOYEE.employee_id (ON DELETE SET NULL)

유니크 제약조건:

- (employee_id, role_id, valid_from) 복합 유니크

#### 3. ZEA_AUTH_USER_SCOPE (사용자 역할 범위 제약) - **신규 테이블**

목적: 역할 할당의 조직/예산 범위 제약 관리

주요 필드:

- scope_id (PK): 범위 ID (UUID)
- assignment_id (FK): 할당 ID → ZEA_AUTH_USER_ROLE.assignment_id
- scope_type: 범위 타입 (COMPANY, DEPARTMENT, PROJECT, COST_CENTER, BUDGET_TYPE)
- **company_id (FK)**: 회사 ID (UUID) → ZEA_ORG_COMPANY.company_id (nullable)
- **department_id (FK)**: 부서 ID (UUID) → ZEA_ORG_DEPARTMENT.department_id (nullable)
- project_code: 프로젝트 코드 (nullable)
- cost_center_code: 코스트센터 코드 (nullable)
- budget_type: 예산 타입 (nullable)
- fiscal_year: 회계 연도 (nullable)
- fiscal_period: 회계 기간 (nullable)
- is_active: 활성화 여부
- valid_from: 유효 시작일
- valid_to: 유효 종료일
- notes: 비고

Draft 지원: 예 (ZEA_AUTH_USER_SCOPE_D)

외래키:

- assignment_id → ZEA_AUTH_USER_ROLE.assignment_id (ON DELETE CASCADE)
- company_id → ZEA_ORG_COMPANY.company_id (ON DELETE RESTRICT)
- department_id → ZEA_ORG_DEPARTMENT.department_id (ON DELETE RESTRICT)

Composition: ZEA_AUTH_USER_ROLE의 자식 엔티티

#### 4. ZEA_AUTH_PERM_OBJECT (권한 객체) - 변경 없음

목적: 권한 객체 마스터 데이터 관리

주요 필드:

- object_id (PK): 객체 ID (UUID)
- object_code: 객체 코드 (유니크)
- object_name_ko: 객체명 (한글)
- object_name_en: 객체명 (영문)
- object_desc: 객체 설명
- domain_code_id: 도메인 코드 (FK -> ZEA_CODE)
- object_type_code_id: 객체 타입 코드 (FK -> ZEA_CODE)
- module_name: 모듈명
- security_class_code_id: 보안 분류 코드 (FK -> ZEA_CODE)
- pii_level_code_id: PII 레벨 코드 (FK -> ZEA_CODE)
- parent_object_id: 부모 객체 ID (자기 참조)
- object_level: 객체 레벨
- object_path: 객체 경로
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_PERM_OBJECT_D)

#### 5. ZEA_AUTH_PERM_ACTION (권한 작업) - 변경 없음

목적: 권한 객체에 대한 작업 정의

주요 필드:

- action_id (PK): 작업 ID (UUID)
- object_id (FK): 객체 ID → ZEA_AUTH_PERM_OBJECT.object_id
- action_code: 작업 코드
- action_name_ko: 작업명 (한글)
- action_name_en: 작업명 (영문)
- action_desc: 작업 설명
- action_type_code_id: 작업 타입 코드 (FK -> ZEA_CODE)
- risk_level_code_id: 리스크 레벨 코드 (FK -> ZEA_CODE)
- rate_limit_per_hour: 레이트 리미트
- requires_approval: 승인 필요 여부
- requires_mfa: MFA 필요 여부
- audit_level_code_id: 감사 레벨 코드 (FK -> ZEA_CODE)
- is_active: 활성화 여부

Draft 지원: 아니오 (부모 객체의 Composition)

Composition: ZEA_AUTH_PERM_OBJECT의 자식 엔티티

#### 6. ZEA_AUTH_ROLE_PERM (역할-권한 매핑) - 변경 없음

목적: 역할에 권한 할당

주요 필드:

- mapping_id (PK): 매핑 ID (UUID)
- role_id (FK): 역할 ID → ZEA_AUTH_ROLE.role_id
- object_id (FK): 객체 ID → ZEA_AUTH_PERM_OBJECT.object_id
- action_id (FK): 작업 ID → ZEA_AUTH_PERM_ACTION.action_id
- permission_conditions: 권한 조건
- rate_limit_override: 레이트 리미트 오버라이드
- max_records_per_query: 대량 조회 제한
- inherited_from_parent: 상속 여부
- can_delegate: 위임 허용 여부
- is_active: 활성화 여부

Draft 지원: 아니오 (부모 역할의 Composition)

유니크 제약조건:

- (role_id, object_id, action_id) 복합 유니크

#### 7. ZEA_AUTH_SOD_MATRIX (SOD 매트릭스) - 변경 없음

목적: 역할 간 직무 분리 규칙 정의

주요 필드:

- sod_rule_id (PK): SOD 규칙 ID (UUID)
- role1_id (FK): 역할1 ID → ZEA_AUTH_ROLE.role_id
- role2_id (FK): 역할2 ID → ZEA_AUTH_ROLE.role_id
- sod_type_code_id: SOD 타입 코드 (FK -> ZEA_CODE)
- violation_reason: 위반 사유
- business_justification: 업무 정당성
- auto_block: 자동 차단 여부
- require_approval: 승인 필요 여부
- max_override_duration: 최대 허용 기간
- emergency_override: 긴급 허용 여부
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_SOD_MATRIX_D)

체크 제약조건:

- role1_id != role2_id (자기 참조 방지)

#### 8. ZEA_AUTH_AUDIT_LOG (감사 로그) - 변경 없음

목적: 권한 변경 이력 추적

주요 필드:

- log_id (PK): 로그 ID (UUID)
- change_type_code_id: 변경 타입 코드 (FK -> ZEA_CODE)
- target_type_code_id: 대상 타입 코드 (FK -> ZEA_CODE)
- target_id: 대상 ID
- old_data: 변경 전 데이터
- new_data: 변경 후 데이터
- changed_by: 변경자
- change_reason: 변경 사유
- business_justification: 업무 정당성
- approved_by: 승인자
- approved_at: 승인 시간
- approval_reason: 승인 사유
- created_at: 생성 시간

Draft 지원: 아니오 (읽기 전용)

특이사항:

- 읽기 전용 테이블
- 파티셔닝 고려 (연도별)

## CDS View 설계

### 명명 규칙

- Interface View: ZI_EAAUTH\* (예: ZI_EAAUTHROLE, ZI_EAAUTHPERMOBJECT)
- Root View: ZR_EAAUTH\* (예: ZR_EAAUTHROLE, ZR_EAAUTHPERMOBJECT)
- Consumption View: ZC_EAAUTH\* (예: ZC_EAAUTHROLE, ZC_EAAUTHPERMOBJECT)
- **Value Help View: ZI_EAAUTH*\_VH, ZC_EAAUTH*\_VH (신규)**

### 1. 역할 관리 CDS Views

#### ZI_EAAUTHROLE (Interface View)

```cds
@EndUserText.label: '권한 역할 - Interface'
define view entity ZI_EAAUTHROLE
  as select from zea_auth_role
  association [0..1] to ZI_EACODE as _RoleType on $projection.RoleTypeCodeId = _RoleType.CodeId
  association [0..1] to ZI_EACODE as _SodGroup on $projection.SodGroupCodeId = _SodGroup.CodeId
  association [0..1] to ZI_EACODE as _DomainScope on $projection.DomainScopeCodeId = _DomainScope.CodeId
  association [0..1] to ZI_EACODE as _OrgScope on $projection.OrgScopeCodeId = _OrgScope.CodeId
  association [0..1] to ZI_EAAUTHROLE as _ParentRole on $projection.ParentRoleId = _ParentRole.RoleId
{
  key role_id as RoleId,
  role_code as RoleCode,
  role_name_ko as RoleNameKo,
  role_name_en as RoleNameEn,
  role_desc as RoleDesc,
  role_type_code_id as RoleTypeCodeId,
  sod_group_code_id as SodGroupCodeId,
  domain_scope_code_id as DomainScopeCodeId,
  org_scope_code_id as OrgScopeCodeId,
  parent_role_id as ParentRoleId,
  role_level as RoleLevel,
  role_path as RolePath,
  max_session_hours as MaxSessionHours,
  require_mfa as RequireMfa,
  ip_restrictions as IpRestrictions,
  time_restrictions as TimeRestrictions,
  is_system_role as IsSystemRole,
  is_active as IsActive,

  // Associations
  _RoleType,
  _SodGroup,
  _DomainScope,
  _OrgScope,
  _ParentRole,

  // Administrative fields
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
```

#### ZI_EAAUTHROLE_VH (Value Help View) - **신규**

```cds
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '권한 역할 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS

define view entity ZI_EAAUTHROLE_VH
  as select from ZI_EAAUTHROLE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['RoleNameKo']
  key RoleId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      RoleCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.7
      @Search.ranking: #MEDIUM
      RoleNameKo,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.6
      @Search.ranking: #LOW
      RoleDesc,

      RoleTypeCodeId,
      _RoleType.CodeValue as RoleTypeText,

      SodGroupCodeId,
      _SodGroup.CodeValue as SodGroupText,

      RoleLevel,
      ParentRoleId,
      _ParentRole.RoleNameKo as ParentRoleName,

      @UI.hidden: true
      IsActive
}
where IsActive = 'X'
```

#### ZR_EAAUTHROLE (Root View)

```cds
@EndUserText.label: '권한 역할 - Root'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZR_EAAUTHROLE
  provider contract transactional_query
  as projection on ZI_EAAUTHROLE
{
  key RoleId,
  RoleCode,
  RoleNameKo,
  RoleNameEn,
  RoleDesc,
  RoleTypeCodeId,
  SodGroupCodeId,
  DomainScopeCodeId,
  OrgScopeCodeId,
  ParentRoleId,
  RoleLevel,
  RolePath,
  MaxSessionHours,
  RequireMfa,
  IpRestrictions,
  TimeRestrictions,
  IsSystemRole,
  IsActive,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  // Associations
  _RoleType,
  _SodGroup,
  _DomainScope,
  _OrgScope,
  _ParentRole
}
```

#### ZC_EAAUTHROLE (Consumption View)

```cds
@EndUserText.label: '권한 역할 - Consumption'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define root view entity ZC_EAAUTHROLE
  provider contract transactional_query
  as projection on ZR_EAAUTHROLE
{
  key RoleId,
  RoleCode,
  RoleNameKo,
  RoleNameEn,
  RoleDesc,
  RoleTypeCodeId,
  SodGroupCodeId,
  DomainScopeCodeId,
  OrgScopeCodeId,
  ParentRoleId,
  RoleLevel,
  RolePath,
  MaxSessionHours,
  RequireMfa,
  IpRestrictions,
  TimeRestrictions,
  IsSystemRole,
  IsActive,
  CreatedBy,
  CreatedAt,
  LastChangedBy,
  LastChangedAt,
  LocalLastChangedAt,

  // Redirected Associations
  _RoleType : redirected to ZC_EACODE,
  _SodGroup : redirected to ZC_EACODE,
  _DomainScope : redirected to ZC_EACODE,
  _OrgScope : redirected to ZC_EACODE,
  _ParentRole : redirected to ZC_EAAUTHROLE
}
```

### 2. 사용자 역할 할당 CDS Views (조직 모듈 통합)

#### ZI_EAAUTHUSERROLE (Interface View) - **주요 변경**

```cds
@EndUserText.label: '사용자 역할 할당 - Interface'
define view entity ZI_EAAUTHUSERROLE
  as select from zea_auth_user_role

  // 조직 모듈 Association 추가
  association [1..1] to ZI_ORGEMPLOYEE as _Employee on $projection.EmployeeId = _Employee.EmployeeId
  association [0..1] to ZI_ORGEMPLOYEE as _AssignedBy on $projection.AssignedBy = _AssignedBy.EmployeeId
  association [0..1] to ZI_ORGEMPLOYEE as _ApprovedBy on $projection.ApprovedBy = _ApprovedBy.EmployeeId

  // 기존 Association
  association [1..1] to ZI_EAAUTHROLE as _Role on $projection.RoleId = _Role.RoleId
  association [0..1] to ZI_EACODE as _AssignmentType on $projection.AssignmentType = _AssignmentType.CodeValue
                                                      and _AssignmentType.CodeGroup = 'AUTH_ASSIGNMENT_TYPE'
  association [0..1] to ZI_EACODE as _Status on $projection.Status = _Status.CodeValue
                                             and _Status.CodeGroup = 'AUTH_ASSIGNMENT_STATUS'
  association [0..1] to ZI_EACODE as _ApprovalStatus on $projection.ApprovalStatus = _ApprovalStatus.CodeValue
                                                      and _ApprovalStatus.CodeGroup = 'AUTH_APPROVAL_STATUS'

  // 신규: 범위 제약 Association
  association [0..*] to ZI_EAAUTHUSERSCOPE as _Scopes on $projection.AssignmentId = _Scopes.AssignmentId
{
  key assignment_id as AssignmentId,

      employee_id as EmployeeId,
      role_id as RoleId,

      assignment_type as AssignmentType,
      assigned_by as AssignedBy,
      assigned_date as AssignedDate,
      valid_from as ValidFrom,
      valid_to as ValidTo,

      status as Status,
      approval_status as ApprovalStatus,
      approved_by as ApprovedBy,
      approved_date as ApprovedDate,
      rejection_reason as RejectionReason,

      notes as Notes,

      @Semantics.systemDateTime.createdAt: true
      created_at as CreatedAt,
      @Semantics.user.createdBy: true
      created_by as CreatedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at as LastChangedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt,

      // Associations
      _Employee,
      _AssignedBy,
      _ApprovedBy,
      _Role,
      _AssignmentType,
      _Status,
      _ApprovalStatus,
      _Scopes
}
```

#### ZI_EAAUTHUSERSCOPE (Interface View) - **신규**

```cds
@EndUserText.label: '사용자 역할 범위 제약 - Interface'
define view entity ZI_EAAUTHUSERSCOPE
  as select from zea_auth_user_scope

  association [1..1] to ZI_EAAUTHUSERROLE as _Assignment on $projection.AssignmentId = _Assignment.AssignmentId
  association [0..1] to ZI_ORGCOMPANY as _Company on $projection.CompanyId = _Company.CompanyId
  association [0..1] to ZI_ORGDEPARTMENT as _Department on $projection.DepartmentId = _Department.DepartmentId
  association [0..1] to ZI_EACODE as _ScopeType on $projection.ScopeType = _ScopeType.CodeValue
                                                 and _ScopeType.CodeGroup = 'AUTH_SCOPE_TYPE'
{
  key scope_id as ScopeId,

      assignment_id as AssignmentId,

      scope_type as ScopeType,

      company_id as CompanyId,
      department_id as DepartmentId,

      project_code as ProjectCode,
      cost_center_code as CostCenterCode,
      budget_type as BudgetType,

      fiscal_year as FiscalYear,
      fiscal_period as FiscalPeriod,

      is_active as IsActive,
      valid_from as ValidFrom,
      valid_to as ValidTo,

      notes as Notes,

      @Semantics.systemDateTime.createdAt: true
      created_at as CreatedAt,
      @Semantics.user.createdBy: true
      created_by as CreatedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at as LastChangedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt,

      // Associations
      _Assignment,
      _Company,
      _Department,
      _ScopeType
}
```

#### ZR_EAAUTHUSERROLE (Root View) - **주요 변경**

```cds
@EndUserText.label: '사용자 역할 할당 - Root'
@AccessControl.authorizationCheck: #CHECK
define root view entity ZR_EAAUTHUSERROLE
  provider contract transactional_query
  as projection on ZI_EAAUTHUSERROLE

  composition [0..*] of ZR_EAAUTHUSERSCOPE as _Scopes
{
  key AssignmentId,

      EmployeeId,

      // 조직 정보 노출
      _Employee.EmployeeCode,
      _Employee.EmployeeName,
      _Employee.Email,
      _Employee.CompanyId,
      _Employee._Company.CompanyName,
      _Employee.DepartmentId,
      _Employee._Department.DepartmentName,
      _Employee.PositionCode,
      _Employee.JobLevel,

      RoleId,
      _Role.RoleNameKo as RoleName,
      _Role.RoleTypeCodeId as RoleType,
      _Role.RoleLevel,

      AssignmentType,
      _AssignmentType.CodeValue as AssignmentTypeText,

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
      _Status.CodeValue as StatusText,

      ApprovalStatus,
      _ApprovalStatus.CodeValue as ApprovalStatusText,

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
      _AssignmentType,
      _Status,
      _ApprovalStatus,
      _Scopes
}
```

#### ZR_EAAUTHUSERSCOPE (Root View) - **신규**

```cds
@EndUserText.label: '사용자 역할 범위 제약 - Root'
@AccessControl.authorizationCheck: #CHECK
define view entity ZR_EAAUTHUSERSCOPE
  as projection on ZI_EAAUTHUSERSCOPE
{
  key ScopeId,
      AssignmentId,

      ScopeType,
      _ScopeType.CodeValue as ScopeTypeText,

      CompanyId,
      _Company.CompanyName,

      DepartmentId,
      _Department.DepartmentName,

      ProjectCode,
      CostCenterCode,
      BudgetType,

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
      _Assignment : redirected to parent ZR_EAAUTHUSERROLE,
      _Company : redirected to ZC_ORGCOMPANY,
      _Department : redirected to ZC_ORGDEPARTMENT,
      _ScopeType : redirected to ZC_EACODE
}
```

#### ZC_EAAUTHUSERROLE (Consumption View) - **주요 변경**

```cds
@EndUserText.label: '사용자 역할 할당 - Consumption'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define root view entity ZC_EAAUTHUSERROLE
  provider contract transactional_query
  as projection on ZR_EAAUTHUSERROLE
{
  key AssignmentId,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZC_ORGEMPLOYEE_VH', element: 'EmployeeId' },
        additionalBinding: [
          { localElement: 'EmployeeCode', element: 'EmployeeCode' },
          { localElement: 'EmployeeName', element: 'EmployeeName' },
          { localElement: 'CompanyId', element: 'CompanyId' },
          { localElement: 'DepartmentId', element: 'DepartmentId' }
        ]
      }]
      EmployeeId,

      EmployeeCode,
      EmployeeName,
      Email,
      CompanyId,
      CompanyName,
      DepartmentId,
      DepartmentName,
      PositionCode,
      JobLevel,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZC_EAAUTHROLE_VH', element: 'RoleId' },
        additionalBinding: [
          { localElement: 'RoleName', element: 'RoleNameKo' },
          { localElement: 'RoleType', element: 'RoleTypeCodeId' },
          { localElement: 'RoleLevel', element: 'RoleLevel' }
        ]
      }]
      RoleId,

      RoleName,
      RoleType,
      RoleLevel,

      AssignmentType,
      AssignmentTypeText,

      AssignedBy,
      AssignedByName,
      AssignedDate,

      ValidFrom,
      ValidTo,
      IsCurrentlyValid,

      Status,
      StatusText,

      ApprovalStatus,
      ApprovalStatusText,

      ApprovedBy,
      ApprovedByName,
      ApprovedDate,
      RejectionReason,

      Notes,

      CreatedAt,
      CreatedBy,
      LastChangedAt,
      LastChangedBy,
      LocalLastChangedAt,

      /* Associations */
      _Employee : redirected to ZC_ORGEMPLOYEE,
      _AssignedBy : redirected to ZC_ORGEMPLOYEE,
      _ApprovedBy : redirected to ZC_ORGEMPLOYEE,
      _Role : redirected to ZC_EAAUTHROLE,
      _AssignmentType : redirected to ZC_EACODE,
      _Status : redirected to ZC_EACODE,
      _ApprovalStatus : redirected to ZC_EACODE,
      _Scopes : redirected to ZC_EAAUTHUSERSCOPE
}
```

#### ZC_EAAUTHUSERSCOPE (Consumption View) - **신규**

```cds
@EndUserText.label: '사용자 역할 범위 제약 - Consumption'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
define view entity ZC_EAAUTHUSERSCOPE
  as projection on ZR_EAAUTHUSERSCOPE
{
  key ScopeId,
      AssignmentId,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZC_EACODE_VH', element: 'CodeId' },
        additionalBinding: [
          { localElement: 'ScopeTypeText', element: 'CodeValue' }
        ]
      }]
      ScopeType,
      ScopeTypeText,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZC_ORGCOMPANY_VH', element: 'CompanyId' },
        additionalBinding: [
          { localElement: 'CompanyName', element: 'CompanyName' }
        ]
      }]
      CompanyId,
      CompanyName,

      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZC_ORGDEPARTMENT_VH', element: 'DepartmentId' },
        additionalBinding: [
          { localElement: 'DepartmentName', element: 'DepartmentName' }
        ]
      }]
      DepartmentId,
      DepartmentName,

      ProjectCode,
      CostCenterCode,
      BudgetType,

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
      _ScopeType
}
```

## Behavior 설계

### 1. 역할 관리 Behavior (ZR_EAAUTHROLE)

```cds
managed implementation in class zbp_r_eaauthrole unique;
strict ( 2 );
with draft;

define behavior for ZR_EAAUTHROLE alias Role
persistent table zea_auth_role
draft table zea_auth_role_d
early numbering
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    RoleId,
    RoleLevel,
    RolePath,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  field ( mandatory )
    RoleCode,
    RoleNameKo,
    RoleTypeCodeId,
    SodGroupCodeId,
    DomainScopeCodeId,
    OrgScopeCodeId;

  create;
  update ( features : instance );
  delete ( features : instance );

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  side effects
  {
    field ParentRoleId affects field RoleLevel, field RolePath;
  }

  validation validateRoleCode on save { field RoleCode; }
  validation validateSystemRole on save { update; }
  validation validateHierarchy on save { field ParentRoleId; }
  validation validateCodeReferences on save {
    field RoleTypeCodeId, SodGroupCodeId, DomainScopeCodeId, OrgScopeCodeId;
  }

  determination calculateHierarchy on modify { field ParentRoleId; }
  determination setDefaultValues on modify { create; }

  mapping for zea_auth_role
  {
    RoleId = role_id;
    RoleCode = role_code;
    RoleNameKo = role_name_ko;
    RoleNameEn = role_name_en;
    RoleDesc = role_desc;
    RoleTypeCodeId = role_type_code_id;
    SodGroupCodeId = sod_group_code_id;
    DomainScopeCodeId = domain_scope_code_id;
    OrgScopeCodeId = org_scope_code_id;
    ParentRoleId = parent_role_id;
    RoleLevel = role_level;
    RolePath = role_path;
    MaxSessionHours = max_session_hours;
    RequireMfa = require_mfa;
    IpRestrictions = ip_restrictions;
    TimeRestrictions = time_restrictions;
    IsSystemRole = is_system_role;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### Behavior Implementation 주요 메서드

**ZBP_R_EAAUTHROLE**

1. **earlynumbering_create**: UUID 자동 생성
2. **validateRoleCode**: 역할 코드 중복 검증
3. **validateSystemRole**: 시스템 역할 수정 방지
4. **validateHierarchy**: 최대 5단계 계층, 순환 참조 방지
5. **validateCodeReferences**: 공통코드 존재 확인
6. **calculateHierarchy**: role_level, role_path 자동 계산
7. **setDefaultValues**: 기본값 설정 (is_active = 'X', role_level = 1)

### 2. 사용자 역할 할당 Behavior (ZR_EAAUTHUSERROLE) - **주요 변경**

```cds
managed implementation in class zbp_r_eaauthuserrole unique;
strict ( 2 );
with draft;

define behavior for ZR_EAAUTHUSERROLE alias UserRole
persistent table zea_auth_user_role
draft table zea_auth_user_role_d
early numbering
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    AssignmentId,
    AssignedBy,
    AssignedDate,
    ApprovedBy,
    ApprovedDate,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  field ( mandatory )
    EmployeeId,
    RoleId,
    ValidFrom,
    ValidTo;

  create;
  update;
  delete;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  association _Scopes { create; with draft; }

  action ( features : instance ) approve result [1] $self;
  action ( features : instance ) reject parameter ZA_EAAUTHUSERROLE_REJECT result [1] $self;

  side effects
  {
    field RoleId affects field SODConflictMessage, field SODCriticality;
    field EmployeeId affects field EmployeeName, field CompanyName, field DepartmentName;
    action approve affects entity UserRole;
    action reject affects entity UserRole;
  }

  validation validateEmployeeExists on save { field EmployeeId; }
  validation validateEmployeeActive on save { field EmployeeId; }
  validation validateSOD on save { field RoleId; create; }
  validation validateMaxRoles on save { create; }
  validation validateDateRange on save { field ValidFrom, ValidTo; }

  determination setAssignedInfo on modify { create; }
  determination checkEmployeeStatus on modify { field EmployeeId; }
  determination checkSODWarning on modify { field RoleId; }

  mapping for zea_auth_user_role
  {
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
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}

define behavior for ZR_EAAUTHUSERSCOPE alias UserScope
persistent table zea_auth_user_scope
draft table zea_auth_user_scope_d
early numbering
etag master LocalLastChangedAt
lock dependent by _Assignment
authorization dependent by _Assignment
{
  field ( readonly )
    ScopeId,
    AssignmentId,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  field ( mandatory )
    ScopeType,
    ValidFrom,
    ValidTo;

  update;
  delete;

  association _Assignment { with draft; }

  validation validateScopeReferences on save {
    field CompanyId, DepartmentId;
  }
  validation validateScopeType on save { field ScopeType; }

  determination setDefaultValues on modify { create; }

  mapping for zea_auth_user_scope
  {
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
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### Behavior Implementation 주요 메서드

**ZBP_R_EAAUTHUSERROLE**

1. **earlynumbering_create**: UUID 자동 생성
2. **validateEmployeeExists**: 직원이 조직 모듈에 존재하는지 확인
3. **validateEmployeeActive**: 직원이 활성 상태인지 확인 (퇴사자 차단)
4. **validateSOD**: SOD 매트릭스 조회, CRITICAL 위반 시 차단
5. **validateMaxRoles**: 최대 역할 수 검증 (ZEA_SETTING 조회)
6. **validateDateRange**: 유효 기간 검증
7. **setAssignedInfo**: assigned_by, assigned_date 자동 설정
8. **checkEmployeeStatus**: 직원 상태 확인
9. **checkSODWarning**: WARNING SOD 위반 시 approval_status = PENDING 설정
10. **approve**: 승인 Action, 권한 체크 후 승인 처리
11. **reject**: 반려 Action, 권한 체크 후 반려 처리

**ZBP_R_EAAUTHUSERSCOPE**

1. **earlynumbering_create**: UUID 자동 생성
2. **validateScopeReferences**: scope_type별 필수 필드 검증
   - COMPANY: company_id 필수
   - DEPARTMENT: department_id 필수
   - 조직 모듈 엔티티 존재 확인
3. **validateScopeType**: scope_type 유효성 검증
4. **setDefaultValues**: 기본값 설정

## 예산 모듈 통합 설계

### 권한 체크 API 클래스

**ZCL_AUTH_BUDGET_CHECK**

목적: 예산 모듈에서 호출할 권한 체크 API 제공

주요 메서드:

1. **check_budget_approval_authority**

   - 입력: employee_id, budget_type, company_id, department_id, project_code, amount
   - 출력: is_authorized, auth_details
   - 기능: 예산 승인 권한 체크 (역할, 권한 객체, 범위 확인)

2. **check_budget_permission**

   - 입력: employee_id, perm_object_code, perm_action_code
   - 출력: is_authorized, auth_details
   - 기능: 권한 객체 액션 체크

3. **check_sod_violation**

   - 입력: employee_id, new_role_id
   - 출력: has_conflict, conflicts
   - 기능: SOD 위배 체크

4. **check_scope_access**
   - 입력: employee_id, scope_type, scope_value
   - 출력: has_access, scope_details
   - 기능: 범위 기반 권한 체크

### 예산 권한 객체 시드 데이터

| 객체 코드     | 객체명    | 도메인 | 객체 타입     | 설명                     |
| ------------- | --------- | ------ | ------------- | ------------------------ |
| BUD_PLANNING  | 예산 편성 | BUD    | TRANSACTIONAL | 연간 예산 편성 및 수정   |
| BUD_EXECUTION | 예산 집행 | BUD    | TRANSACTIONAL | 예산 집행 및 변경        |
| BUD_TRANSFER  | 예산 이체 | BUD    | TRANSACTIONAL | 예산 과목 간 이체        |
| BUD_APPROVAL  | 예산 승인 | BUD    | APPROVAL      | 예산 편성/집행 승인      |
| BUD_REPORT    | 예산 보고 | BUD    | REPORTING     | 예산 보고서 조회 및 출력 |
| BUD_FORECAST  | 예산 예측 | BUD    | REPORTING     | 예산 예측 및 분석        |
| BUD_CLOSE     | 예산 마감 | BUD    | TRANSACTIONAL | 회계 기간 예산 마감      |
| BUD_ROLLOVER  | 예산 이월 | BUD    | TRANSACTIONAL | 차기 연도 예산 이월      |
| BUD_ADMIN     | 예산 관리 | BUD    | MASTER_DATA   | 예산 마스터 데이터 관리  |
| BUD_AUDIT     | 예산 감사 | BUD    | AUDITING      | 예산 감사 추적 조회      |

### 예산 권한 액션 매핑

각 권한 객체별 액션:

- CREATE, READ, UPDATE, DELETE (기본 CRUD)
- APPROVE, REJECT (승인 관련)
- EXECUTE (실행)
- EXPORT, PRINT (출력)
- ANALYZE (분석)

## UI Annotations 설계

### 1. 역할 관리 UI (ZC_EAAUTHROLE.ddlx)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '역할',
    typeNamePlural: '역할 목록',
    title: { type: #STANDARD, value: 'RoleNameKo' }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'RoleCode', direction: #ASC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}
annotate view ZC_EAAUTHROLE with
{
  @UI.facet: [
    {
      id: 'BasicInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'SecuritySettings',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'SecuritySettings',
      label: '보안 설정',
      position: 20
    },
    {
      id: 'AdminInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'AdminInfo',
      label: '관리 정보',
      position: 30
    }
  ]

  @UI.hidden: true
  RoleId;

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '역할 코드'
  RoleCode;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }]
  }
  @EndUserText.label: '역할명'
  RoleNameKo;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }],
    identification: [{ position: 50 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '역할 타입'
  RoleTypeCodeId;

  @UI: {
    lineItem: [{ position: 40, importance: #MEDIUM }],
    identification: [{ position: 60 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: 'SOD 그룹'
  SodGroupCodeId;

  @UI: {
    lineItem: [{ position: 50, importance: #HIGH }],
    identification: [{ position: 100 }],
    selectionField: [{ position: 40 }]
  }
  @EndUserText.label: '활성화'
  IsActive;
}
```

### 2. 사용자 역할 할당 UI (ZC_EAAUTHUSERROLE.ddlx)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '사용자 역할 할당',
    typeNamePlural: '사용자 역할 할당 목록',
    title: { type: #STANDARD, value: 'EmployeeName' },
    description: { value: 'RoleName' }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'AssignedDate', direction: #DESC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}
annotate view ZC_EAAUTHUSERROLE with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    },
    {
      id: 'SODWarning',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'SODWarning',
      label: 'SOD 검증 결과',
      position: 20
    },
    {
      id: 'ScopeInfo',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      targetElement: '_Scopes',
      label: '범위 제약',
      position: 30
    },
    {
      id: 'ApprovalInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ApprovalInfo',
      label: '승인 정보',
      position: 40
    }
  ]

  @UI.hidden: true
  AssignmentId;

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '직원'
  EmployeeId;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '역할'
  RoleId;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }]
  }
  @EndUserText.label: '할당 날짜'
  AssignedDate;

  @UI: {
    lineItem: [{ position: 40, importance: #HIGH }],
    identification: [{ position: 60 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: '승인 상태'
  ApprovalStatus;

  @UI: {
    lineItem: [{ position: 50, importance: #HIGH, criticality: 'SODCriticality' }],
    fieldGroup: [{ qualifier: 'SODWarning', position: 10, criticality: 'SODCriticality' }]
  }
  @EndUserText.label: 'SOD 검증'
  SODConflictMessage;

  @UI.hidden: true
  SODCriticality;
}
```

## Service 설계

### Service Definition (ZUI_EAAUTH_O4)

```cds
@EndUserText.label: '권한 관리 서비스'
define service ZUI_EAAUTH_O4 {
  expose ZC_EAAUTHROLE as Role;
  expose ZC_EAAUTHPERMOBJECT as PermissionObject;
  expose ZC_EAAUTHPERMACTION as PermissionAction;
  expose ZC_EAAUTHUSERROLE as UserRole;
  expose ZC_EAAUTHUSERSCOPE as UserScope;
  expose ZC_EAAUTHROLEPERM as RolePermission;
  expose ZC_EAAUTHSODMATRIX as SODMatrix;
  expose ZC_EAAUTHAUDITLOG as AuditLog;

  // Value Help Views
  expose ZC_EAAUTHROLE_VH as RoleVH;
  expose ZC_EAAUTHPERMOBJECT_VH as PermObjectVH;
  expose ZC_EAAUTHPERMACTION_VH as PermActionVH;

  // 공통코드
  expose ZC_EACODE as Code;
  expose ZC_EACODE_VH as CodeVH;

  // 조직 모듈 (참조)
  expose ZC_ORGEMPLOYEE_VH as EmployeeVH;
  expose ZC_ORGCOMPANY_VH as CompanyVH;
  expose ZC_ORGDEPARTMENT_VH as DepartmentVH;
}
```

### Service Binding

- 이름: ZUI_EAAUTH_04
- 타입: OData V4 - UI
- Service Definition: ZUI_EAAUTH_O4

## 성능 최적화

### 데이터베이스 인덱스

1. **ZEA_AUTH_USER_ROLE**

   ```sql
   CREATE INDEX zea_auth_user_role~idx1 ON zea_auth_user_role
     ( employee_id, approval_status, status );
   CREATE INDEX zea_auth_user_role~idx2 ON zea_auth_user_role
     ( role_id, status );
   CREATE INDEX zea_auth_user_role~idx3 ON zea_auth_user_role
     ( valid_from, valid_to, status );
   ```

2. **ZEA_AUTH_USER_SCOPE**

   ```sql
   CREATE INDEX zea_auth_user_scope~idx1 ON zea_auth_user_scope
     ( assignment_id, scope_type, is_active );
   CREATE INDEX zea_auth_user_scope~idx2 ON zea_auth_user_scope
     ( company_id, is_active );
   CREATE INDEX zea_auth_user_scope~idx3 ON zea_auth_user_scope
     ( department_id, is_active );
   ```

3. **ZEA_AUTH_ROLE_PERM**

   ```sql
   CREATE INDEX zea_auth_role_perm~idx1 ON zea_auth_role_perm
     ( role_id, is_active );
   CREATE INDEX zea_auth_role_perm~idx2 ON zea_auth_role_perm
     ( object_id, action_id, is_active );
   ```

4. **ZEA_AUTH_SOD_MATRIX**

   ```sql
   CREATE INDEX zea_auth_sod_matrix~idx1 ON zea_auth_sod_matrix
     ( role1_id, is_active );
   CREATE INDEX zea_auth_sod_matrix~idx2 ON zea_auth_sod_matrix
     ( role2_id, is_active );
   ```

5. **ZEA_AUTH_AUDIT_LOG**
   ```sql
   CREATE INDEX zea_auth_audit_log~idx1 ON zea_auth_audit_log
     ( changed_by, created_at DESC );
   CREATE INDEX zea_auth_audit_log~idx2 ON zea_auth_audit_log
     ( change_type_code_id, created_at DESC );
   CREATE INDEX zea_auth_audit_log~idx3 ON zea_auth_audit_log
     ( target_type_code_id, target_id );
   ```

## 보안 설계 (DCL)

### ZI_EAAUTHUSERROLE DCL

```abap
@EndUserText.label: '사용자 역할 할당 접근 제어'
@MappingRole: true
define role ZI_EAAUTHUSERROLE {
  grant select on ZI_EAAUTHUSERROLE
    where ( EmployeeId = aspect pfcg_auth( ZEA_AUTH, ACTVT = '03', AUTH_ROLE = 'ALL' ) )
       or ( EmployeeId = $session.user_employee_id );
}
```

## 개선사항 요약

본 설계 문서는 다음 개선사항을 통합하였습니다:

### 데이터베이스 레벨

1. **user_id → employee_id**: CHAR(12) → UUID, 조직 모듈 완전 통합
2. **ZEA_AUTH_USER_SCOPE 신규 테이블**: 범위 제약 구조화
3. **외래키 강화**: 조직 모듈 엔티티 참조 (Employee, Company, Department)

### CDS View 레벨

4. **Value Help Views 추가**: 역할, 권한 객체, 작업 검색 지원
5. **조직 정보 노출**: 직원명, 회사명, 부서명 자동 표시
6. **Composition 추가**: UserRole → UserScope 부모-자식 관계

### Behavior 레벨

7. **Early Numbering**: UUID 자동 생성 전략 명시
8. **Side Effects**: 실시간 UI 업데이트 (SOD 검증, 승인/반려)
9. **조직 모듈 검증**: 직원 존재, 활성 상태, 퇴사자 차단
10. **범위 제약 검증**: scope_type별 필수 필드 체크

### 통합 레벨

11. **예산 모듈 통합**: 권한 체크 API 클래스, 10개 권한 객체
12. **Value Help 통합**: 조직 모듈 Value Help 재사용

---

작성일: 2025-01-22 (최종 수정: 2025-10-23)
작성자: Kiro AI Assistant
버전: 2.0 (개선사항 통합)
