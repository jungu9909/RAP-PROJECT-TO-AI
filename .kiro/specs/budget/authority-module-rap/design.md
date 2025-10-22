# 권한 모듈 설계 문서 (SAP RAP)

## 개요

본 문서는 SAP BTP ABAP Environment 기반 권한 모듈의 설계를 정의합니다.

공통코드(ZEA_CODE) 기반 일관된 코드 관리와 SAP RAP 3계층 아키텍처를 활용하여 체계적인 RBAC, SOD, 감사 기능을 구현합니다.

### 설계 원칙

1. 공통코드 중앙 관리: 모든 코드성 필드는 ZEA_CODE 테이블 참조
2. SAP RAP 3계층 아키텍처: Interface View -> Root View -> Consumption View
3. Draft 지원: 트랜잭션 처리가 필요한 엔티티는 Draft 테이블 생성
4. 외래키 제약조건: 데이터 무결성 보장
5. 한글 레이블: 모든 사용자 대면 필드는 한글 레이블 사용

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
    |
    v
Root View (ZR_EAAUTH*) - 트랜잭셔널 동작 레이어
    - Interface View 참조
    - Compositions (부모-자식)
    - 비즈니스 로직 오케스트레이션
    |
    v
Consumption View (ZC_EAAUTH*) - UI 프로젝션
    - UI 전용 필드
    - 리다이렉트된 연관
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
      ├── behaviors/              # Behavior Definitions & Implementations
      ├── services/               # Service Definitions & Bindings
      └── metadata/               # Metadata Extensions (UI Annotations)
```

### 패키지 생성 순서

1. ZEA_DMO_AUTH (하위 패키지)

   - 상위 패키지: ZEA_DMO
   - 설명: 권한 모듈 도메인 객체
   - 포함: 도메인, 데이터 엘리먼트

2. ZEA_AUTH (메인 패키지)
   - 상위 패키지: ZEACCOUNTING
   - 설명: 권한 모듈
   - 포함: 테이블, CDS Views, Behaviors, Services

## 데이터베이스 설계

### 테이블 명명 규칙

- Active 테이블: ZEA*AUTH*\* (예: ZEA_AUTH_ROLE, ZEA_AUTH_USER_ROLE)
- Draft 테이블: ZEA*AUTH*\*\_D (예: ZEA_AUTH_ROLE_D)
- 필드명: snake_case 사용
- 공통코드 참조: \*\_code_id (예: role_type_code_id)
- 플래그: is\_\* (예: is_active, is_system_role)

### 테이블 목록

#### 1. ZEA_AUTH_ROLE (역할)

목적: 시스템 역할 마스터 데이터 관리

주요 필드:

- role_id (PK): 역할 ID (UUID)
- role_code: 역할 코드 (유니크)
- role_name_ko: 역할명 (한글)
- role_name_en: 역할명 (영문)
- role_desc: 역할 설명
- role_type_code_id: 역할 타입 코드 (공통코드 참조: AUTH_ROLE_TYPE)
- sod_group_code_id: SOD 그룹 코드 (공통코드 참조: AUTH_SOD_GROUP)
- domain_scope_code_id: 도메인 범위 코드 (공통코드 참조: AUTH_DOMAIN)
- org_scope_code_id: 조직 범위 코드 (공통코드 참조: AUTH_ORG_SCOPE)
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

외래키:

- role_type_code_id -> ZEA_CODE.code_id
- sod_group_code_id -> ZEA_CODE.code_id
- domain_scope_code_id -> ZEA_CODE.code_id
- org_scope_code_id -> ZEA_CODE.code_id
- parent_role_id -> ZEA_AUTH_ROLE.role_id

유니크 제약조건:

- role_code (유니크)

#### 2. ZEA_AUTH_PERM_OBJECT (권한 객체)

목적: 권한 객체 마스터 데이터 관리

주요 필드:

- object_id (PK): 객체 ID (UUID)
- object_code: 객체 코드 (유니크)
- object_name_ko: 객체명 (한글)
- object_name_en: 객체명 (영문)
- object_desc: 객체 설명
- domain_code_id: 도메인 코드 (공통코드 참조: AUTH_DOMAIN)
- object_type_code_id: 객체 타입 코드 (공통코드 참조: AUTH_OBJECT_TYPE)
- module_name: 모듈명
- security_class_code_id: 보안 분류 코드 (공통코드 참조: AUTH_SECURITY_CLASS)
- pii_level_code_id: PII 레벨 코드 (공통코드 참조: AUTH_PII_LEVEL)
- parent_object_id: 부모 객체 ID (자기 참조)
- object_level: 객체 레벨
- object_path: 객체 경로
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_PERM_OBJECT_D)

외래키:

- domain_code_id -> ZEA_CODE.code_id
- object_type_code_id -> ZEA_CODE.code_id
- security_class_code_id -> ZEA_CODE.code_id
- pii_level_code_id -> ZEA_CODE.code_id
- parent_object_id -> ZEA_AUTH_PERM_OBJECT.object_id

유니크 제약조건:

- object_code (유니크)

#### 3. ZEA_AUTH_PERM_ACTION (권한 작업)

목적: 권한 객체에 대한 작업 정의

주요 필드:

- action_id (PK): 작업 ID (UUID)
- object_id (FK): 객체 ID
- action_code: 작업 코드
- action_name_ko: 작업명 (한글)
- action_name_en: 작업명 (영문)
- action_desc: 작업 설명
- action_type_code_id: 작업 타입 코드 (공통코드 참조: AUTH_ACTION_TYPE)
- risk_level_code_id: 리스크 레벨 코드 (공통코드 참조: AUTH_RISK_LEVEL)
- rate_limit_per_hour: 레이트 리미트
- requires_approval: 승인 필요 여부
- requires_mfa: MFA 필요 여부
- audit_level_code_id: 감사 레벨 코드 (공통코드 참조: AUTH_AUDIT_LEVEL)
- is_active: 활성화 여부

Draft 지원: 아니오 (부모 객체의 Composition)

외래키:

- object_id -> ZEA_AUTH_PERM_OBJECT.object_id (CASCADE DELETE)
- action_type_code_id -> ZEA_CODE.code_id
- risk_level_code_id -> ZEA_CODE.code_id
- audit_level_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (object_id, action_code) 복합 유니크

#### 4. ZEA_AUTH_USER_ROLE (사용자 역할 할당)

목적: 사용자에게 역할 할당

주요 필드:

- assignment_id (PK): 할당 ID (UUID)
- user_id: 사용자 ID
- role_id (FK): 역할 ID
- granted_by: 할당자
- granted_at: 할당 시간
- assignment_reason: 할당 사유
- expires_at: 만료 시간
- scope_restrictions: 조직 범위 제한
- is_active: 활성화 여부
- is_emergency_grant: 긴급 권한 여부
- auto_revoke_at: 자동 해제 시간
- approval_status_code_id: 승인 상태 코드 (공통코드 참조: AUTH_APPROVAL_STATUS)
- approved_by: 승인자
- approved_at: 승인 시간

Draft 지원: 예 (ZEA_AUTH_USER_ROLE_D)

외래키:

- role_id -> ZEA_AUTH_ROLE.role_id
- approval_status_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (user_id, role_id) 복합 유니크

#### 5. ZEA_AUTH_ROLE_PERM (역할-권한 매핑)

목적: 역할에 권한 할당

주요 필드:

- mapping_id (PK): 매핑 ID (UUID)
- role_id (FK): 역할 ID
- object_id (FK): 객체 ID
- action_id (FK): 작업 ID
- permission_conditions: 권한 조건
- rate_limit_override: 레이트 리미트 오버라이드
- max_records_per_query: 대량 조회 제한
- inherited_from_parent: 상속 여부
- can_delegate: 위임 허용 여부
- is_active: 활성화 여부

Draft 지원: 아니오 (부모 역할의 Composition)

외래키:

- role_id -> ZEA_AUTH_ROLE.role_id (CASCADE DELETE)
- object_id -> ZEA_AUTH_PERM_OBJECT.object_id (CASCADE DELETE)
- action_id -> ZEA_AUTH_PERM_ACTION.action_id (CASCADE DELETE)

유니크 제약조건:

- (role_id, object_id, action_id) 복합 유니크

#### 6. ZEA_AUTH_SOD_MATRIX (SOD 매트릭스)

목적: 역할 간 직무 분리 규칙 정의

주요 필드:

- sod_rule_id (PK): SOD 규칙 ID (UUID)
- role1_id (FK): 역할1 ID
- role2_id (FK): 역할2 ID
- sod_type_code_id: SOD 타입 코드 (공통코드 참조: AUTH_SOD_TYPE)
- violation_reason: 위반 사유
- business_justification: 업무 정당성
- auto_block: 자동 차단 여부
- require_approval: 승인 필요 여부
- max_override_duration: 최대 허용 기간
- emergency_override: 긴급 허용 여부
- is_active: 활성화 여부

Draft 지원: 예 (ZEA_AUTH_SOD_MATRIX_D)

외래키:

- role1_id -> ZEA_AUTH_ROLE.role_id
- role2_id -> ZEA_AUTH_ROLE.role_id
- sod_type_code_id -> ZEA_CODE.code_id

유니크 제약조건:

- (role1_id, role2_id) 복합 유니크

체크 제약조건:

- role1_id != role2_id (자기 참조 방지)

#### 7. ZEA_AUTH_AUDIT_LOG (감사 로그)

목적: 권한 변경 이력 추적

주요 필드:

- log_id (PK): 로그 ID (UUID)
- change_type_code_id: 변경 타입 코드 (공통코드 참조: AUTH_CHANGE_TYPE)
- target_type_code_id: 대상 타입 코드 (공통코드 참조: AUTH_TARGET_TYPE)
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

외래키:

- change_type_code_id -> ZEA_CODE.code_id
- target_type_code_id -> ZEA_CODE.code_id

특이사항:

- 읽기 전용 테이블
- 파티셔닝 고려 (연도별)

## CDS View 설계

### 명명 규칙

- Interface View: ZI_EAAUTH\* (예: ZI_EAAUTHROLE, ZI_EAAUTHPERMOBJECT)
- Root View: ZR_EAAUTH\* (예: ZR_EAAUTHROLE, ZR_EAAUTHPERMOBJECT)
- Consumption View: ZC_EAAUTH\* (예: ZC_EAAUTHROLE, ZC_EAAUTHPERMOBJECT)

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

### 2. 권한 객체 관리 CDS Views

#### ZI_EAAUTHPERMOBJECT (Interface View)

```cds
@EndUserText.label: '권한 객체 - Interface'
define view entity ZI_EAAUTHPERMOBJECT
  as select from zea_auth_perm_object
  association [0..1] to ZI_EACODE as _Domain on $projection.DomainCodeId = _Domain.CodeId
  association [0..1] to ZI_EACODE as _ObjectType on $projection.ObjectTypeCodeId = _ObjectType.CodeId
  association [0..1] to ZI_EACODE as _SecurityClass on $projection.SecurityClassCodeId = _SecurityClass.CodeId
  association [0..1] to ZI_EACODE as _PiiLevel on $projection.PiiLevelCodeId = _PiiLevel.CodeId
  association [0..1] to ZI_EAAUTHPERMOBJECT as _ParentObject on $projection.ParentObjectId = _ParentObject.ObjectId
  association [0..*] to ZI_EAAUTHPERMACTION as _Actions on $projection.ObjectId = _Actions.ObjectId
{
  key object_id as ObjectId,
  object_code as ObjectCode,
  object_name_ko as ObjectNameKo,
  object_name_en as ObjectNameEn,
  object_desc as ObjectDesc,
  domain_code_id as DomainCodeId,
  object_type_code_id as ObjectTypeCodeId,
  module_name as ModuleName,
  security_class_code_id as SecurityClassCodeId,
  pii_level_code_id as PiiLevelCodeId,
  parent_object_id as ParentObjectId,
  object_level as ObjectLevel,
  object_path as ObjectPath,
  is_active as IsActive,

  // Associations
  _Domain,
  _ObjectType,
  _SecurityClass,
  _PiiLevel,
  _ParentObject,
  _Actions,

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

### 3. 사용자 역할 할당 CDS Views

#### ZI_EAAUTHUSERROLE (Interface View)

```cds
@EndUserText.label: '사용자 역할 할당 - Interface'
define view entity ZI_EAAUTHUSERROLE
  as select from zea_auth_user_role
  association [1..1] to ZI_EAAUTHROLE as _Role on $projection.RoleId = _Role.RoleId
  association [0..1] to ZI_EACODE as _ApprovalStatus on $projection.ApprovalStatusCodeId = _ApprovalStatus.CodeId
{
  key assignment_id as AssignmentId,
  user_id as UserId,
  role_id as RoleId,
  granted_by as GrantedBy,
  granted_at as GrantedAt,
  assignment_reason as AssignmentReason,
  expires_at as ExpiresAt,
  scope_restrictions as ScopeRestrictions,
  is_active as IsActive,
  is_emergency_grant as IsEmergencyGrant,
  auto_revoke_at as AutoRevokeAt,
  approval_status_code_id as ApprovalStatusCodeId,
  approved_by as ApprovedBy,
  approved_at as ApprovedAt,

  // Associations
  _Role,
  _ApprovalStatus,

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

## Behavior 설계

### 1. 역할 관리 Behavior (ZR_EAAUTHROLE)

```cds
managed implementation in class zbp_r_eaauthrole unique;
strict ( 2 );
with draft;

define behavior for ZR_EAAUTHROLE alias Role
persistent table zea_auth_role
draft table zea_auth_role_d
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

  validation validateRoleCode on save { field RoleCode; }
  validation validateSystemRole on save { update; }
  validation validateHierarchy on save { field ParentRoleId; }
  validation validateCodeReferences on save { field RoleTypeCodeId, SodGroupCodeId, DomainScopeCodeId, OrgScopeCodeId; }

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

#### Behavior Implementation (ZBP_R_EAAUTHROLE)

주요 메서드:

1. validateRoleCode

   - 역할 코드 중복 검증
   - 에러 메시지: "역할 코드가 이미 존재합니다"

2. validateSystemRole

   - 시스템 역할 수정 방지
   - 에러 메시지: "시스템 역할은 수정할 수 없습니다"

3. validateHierarchy

   - 최대 5단계 계층 검증
   - 순환 참조 방지
   - 에러 메시지: "역할 계층은 최대 5단계까지 가능합니다", "순환 참조가 발생합니다"

4. validateCodeReferences

   - 공통코드 존재 확인
   - 에러 메시지: "유효하지 않은 코드입니다"

5. calculateHierarchy

   - role_level 자동 계산
   - role_path 자동 생성 (예: "ADMIN/ORG_ADMIN")

6. setDefaultValues
   - is_active = true
   - role_level = 1 (부모 없는 경우)
   - max_session_hours = 8

### 2. 권한 객체 관리 Behavior (ZR_EAAUTHPERMOBJECT)

```cds
managed implementation in class zbp_r_eaauthpermobject unique;
strict ( 2 );
with draft;

define behavior for ZR_EAAUTHPERMOBJECT alias PermObject
persistent table zea_auth_perm_object
draft table zea_auth_perm_object_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    ObjectId,
    ObjectLevel,
    ObjectPath,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  field ( mandatory )
    ObjectCode,
    ObjectNameKo,
    DomainCodeId,
    ObjectTypeCodeId;

  create;
  update;
  delete;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  association _Actions { create; with draft; }

  validation validateObjectCode on save { field ObjectCode; }
  validation validateCodeReferences on save { field DomainCodeId, ObjectTypeCodeId, SecurityClassCodeId, PiiLevelCodeId; }

  determination calculateObjectPath on modify { field ParentObjectId; }
  determination setDefaultValues on modify { create; }

  mapping for zea_auth_perm_object
  {
    ObjectId = object_id;
    ObjectCode = object_code;
    ObjectNameKo = object_name_ko;
    ObjectNameEn = object_name_en;
    ObjectDesc = object_desc;
    DomainCodeId = domain_code_id;
    ObjectTypeCodeId = object_type_code_id;
    ModuleName = module_name;
    SecurityClassCodeId = security_class_code_id;
    PiiLevelCodeId = pii_level_code_id;
    ParentObjectId = parent_object_id;
    ObjectLevel = object_level;
    ObjectPath = object_path;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}

define behavior for ZR_EAAUTHPERMACTION alias PermAction
persistent table zea_auth_perm_action
draft table zea_auth_perm_action_d
etag master LocalLastChangedAt
lock dependent by _PermObject
authorization dependent by _PermObject
{
  field ( readonly )
    ActionId,
    ObjectId;

  field ( mandatory )
    ActionCode,
    ActionNameKo,
    ActionTypeCodeId,
    RiskLevelCodeId;

  update;
  delete;

  association _PermObject { with draft; }

  validation validateActionCode on save { field ActionCode; }
  validation validateCodeReferences on save { field ActionTypeCodeId, RiskLevelCodeId, AuditLevelCodeId; }

  determination setApprovalRequired on modify { field RiskLevelCodeId; }
  determination setDefaultValues on modify { create; }

  mapping for zea_auth_perm_action
  {
    ActionId = action_id;
    ObjectId = object_id;
    ActionCode = action_code;
    ActionNameKo = action_name_ko;
    ActionNameEn = action_name_en;
    ActionDesc = action_desc;
    ActionTypeCodeId = action_type_code_id;
    RiskLevelCodeId = risk_level_code_id;
    RateLimitPerHour = rate_limit_per_hour;
    RequiresApproval = requires_approval;
    RequiresMfa = requires_mfa;
    AuditLevelCodeId = audit_level_code_id;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### Behavior Implementation (ZBP_R_EAAUTHPERMACTION)

주요 메서드:

1. setApprovalRequired
   - risk_level이 HIGH 또는 CRITICAL이면 requires_approval = true 자동 설정
   - 공통코드 조회하여 판단

### 3. 사용자 역할 할당 Behavior (ZR_EAAUTHUSERROLE)

```cds
managed implementation in class zbp_r_eaauthuserrole unique;
strict ( 2 );
with draft;

define behavior for ZR_EAAUTHUSERROLE alias UserRole
persistent table zea_auth_user_role
draft table zea_auth_user_role_d
etag master LocalLastChangedAt
lock master total etag LastChangedAt
authorization master ( global )
{
  field ( readonly )
    AssignmentId,
    GrantedBy,
    GrantedAt,
    ApprovedBy,
    ApprovedAt,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,
    LocalLastChangedAt;

  field ( mandatory )
    UserId,
    RoleId,
    AssignmentReason;

  create;
  update;
  delete;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  action approve result [1] $self;
  action reject result [1] $self;

  validation validateSOD on save { create; field RoleId; }
  validation validateMaxRoles on save { create; }
  validation validateRoleExists on save { field RoleId; }

  determination setGrantedInfo on modify { create; }
  determination setEmergencyExpiry on modify { field IsEmergencyGrant; }
  determination checkSODWarning on modify { create; field RoleId; }

  mapping for zea_auth_user_role
  {
    AssignmentId = assignment_id;
    UserId = user_id;
    RoleId = role_id;
    GrantedBy = granted_by;
    GrantedAt = granted_at;
    AssignmentReason = assignment_reason;
    ExpiresAt = expires_at;
    ScopeRestrictions = scope_restrictions;
    IsActive = is_active;
    IsEmergencyGrant = is_emergency_grant;
    AutoRevokeAt = auto_revoke_at;
    ApprovalStatusCodeId = approval_status_code_id;
    ApprovedBy = approved_by;
    ApprovedAt = approved_at;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

#### Behavior Implementation (ZBP_R_EAAUTHUSERROLE)

주요 메서드:

1. validateSOD

   - SOD 매트릭스 조회
   - CRITICAL 위반 시 에러 발생
   - 에러 메시지: "직무 분리 원칙 위반: [역할1]과 [역할2]는 동시에 보유할 수 없습니다"

2. validateMaxRoles

   - ZEA_SETTING에서 MAX_ROLES_PER_USER 조회
   - 현재 사용자의 활성 역할 수 확인
   - 초과 시 에러 발생
   - 에러 메시지: "사용자당 최대 [N]개의 역할만 보유할 수 있습니다"

3. validateRoleExists

   - 역할 존재 확인
   - 에러 메시지: "존재하지 않는 역할입니다"

4. setGrantedInfo

   - granted_by = sy-uname
   - granted_at = sy-datum + sy-uzeit

5. setEmergencyExpiry

   - is_emergency_grant = true이면
   - ZEA_SETTING에서 EMERGENCY_ACCESS_MAX_HOURS 조회
   - auto_revoke_at = granted_at + N시간

6. checkSODWarning

   - SOD 매트릭스 조회
   - WARNING 위반 시 approval_status = PENDING 설정

7. approve (Action)

   - approval_status = APPROVED
   - approved_by = sy-uname
   - approved_at = sy-datum + sy-uzeit
   - 감사 로그 기록

8. reject (Action)
   - approval_status = REJECTED
   - approved_by = sy-uname
   - approved_at = sy-datum + sy-uzeit
   - 감사 로그 기록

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
    identification: [{ position: 30 }]
  }
  @EndUserText.label: '역할명 (영문)'
  RoleNameEn;

  @UI: {
    identification: [{ position: 40 }]
  }
  @EndUserText.label: '설명'
  RoleDesc;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }],
    identification: [{ position: 50 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '역할 타입'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' },
    additionalBinding: [{ localElement: 'RoleTypeCodeId', element: 'CodeId', usage: #FILTER_AND_RESULT }]
  }]
  RoleTypeCodeId;

  @UI: {
    lineItem: [{ position: 40, importance: #MEDIUM }],
    identification: [{ position: 60 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: 'SOD 그룹'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' },
    additionalBinding: [{ localElement: 'SodGroupCodeId', element: 'CodeId', usage: #FILTER_AND_RESULT }]
  }]
  SodGroupCodeId;

  @UI: {
    identification: [{ position: 70 }]
  }
  @EndUserText.label: '도메인 범위'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' }
  }]
  DomainScopeCodeId;

  @UI: {
    identification: [{ position: 80 }]
  }
  @EndUserText.label: '조직 범위'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' }
  }]
  OrgScopeCodeId;

  @UI: {
    identification: [{ position: 90 }]
  }
  @EndUserText.label: '부모 역할'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZC_EAAUTHROLE', element: 'RoleId' }
  }]
  ParentRoleId;

  @UI: {
    lineItem: [{ position: 50, importance: #LOW }]
  }
  @EndUserText.label: '역할 레벨'
  RoleLevel;

  @UI: {
    fieldGroup: [{ qualifier: 'SecuritySettings', position: 10 }]
  }
  @EndUserText.label: '최대 세션 시간'
  MaxSessionHours;

  @UI: {
    fieldGroup: [{ qualifier: 'SecuritySettings', position: 20 }]
  }
  @EndUserText.label: 'MFA 필수'
  RequireMfa;

  @UI: {
    fieldGroup: [{ qualifier: 'SecuritySettings', position: 30 }]
  }
  @EndUserText.label: 'IP 제한'
  IpRestrictions;

  @UI: {
    fieldGroup: [{ qualifier: 'SecuritySettings', position: 40 }]
  }
  @EndUserText.label: '시간 제한'
  TimeRestrictions;

  @UI: {
    lineItem: [{ position: 60, importance: #HIGH }],
    identification: [{ position: 100 }],
    selectionField: [{ position: 40 }]
  }
  @EndUserText.label: '활성화'
  IsActive;

  @UI: {
    fieldGroup: [{ qualifier: 'AdminInfo', position: 10 }]
  }
  @EndUserText.label: '생성자'
  CreatedBy;

  @UI: {
    fieldGroup: [{ qualifier: 'AdminInfo', position: 20 }]
  }
  @EndUserText.label: '생성일시'
  CreatedAt;

  @UI: {
    fieldGroup: [{ qualifier: 'AdminInfo', position: 30 }]
  }
  @EndUserText.label: '변경자'
  LastChangedBy;

  @UI: {
    fieldGroup: [{ qualifier: 'AdminInfo', position: 40 }]
  }
  @EndUserText.label: '변경일시'
  LastChangedAt;
}
```

### 2. 사용자 역할 할당 UI (ZC_EAAUTHUSERROLE.ddlx)

```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '사용자 역할 할당',
    typeNamePlural: '사용자 역할 할당 목록',
    title: { type: #STANDARD, value: 'UserId' }
  },
  presentationVariant: [{
    sortOrder: [{ by: 'GrantedAt', direction: #DESC }],
    visualizations: [{type: #AS_LINEITEM}]
  }]
}
annotate view ZC_EAAUTHUSERROLE with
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
      id: 'ScopeRestrictions',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ScopeRestrictions',
      label: '범위 제한',
      position: 20
    },
    {
      id: 'ApprovalInfo',
      purpose: #STANDARD,
      type: #FIELDGROUP_REFERENCE,
      targetQualifier: 'ApprovalInfo',
      label: '승인 정보',
      position: 30
    }
  ]

  @UI.hidden: true
  AssignmentId;

  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '사용자 ID'
  UserId;

  @UI: {
    lineItem: [{ position: 20, importance: #HIGH }],
    identification: [{ position: 20 }],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '역할'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZC_EAAUTHROLE', element: 'RoleId' }
  }]
  RoleId;

  @UI: {
    identification: [{ position: 30 }]
  }
  @EndUserText.label: '할당 사유'
  AssignmentReason;

  @UI: {
    lineItem: [{ position: 30, importance: #MEDIUM }]
  }
  @EndUserText.label: '할당 시간'
  GrantedAt;

  @UI: {
    identification: [{ position: 40 }]
  }
  @EndUserText.label: '만료 시간'
  ExpiresAt;

  @UI: {
    fieldGroup: [{ qualifier: 'ScopeRestrictions', position: 10 }]
  }
  @EndUserText.label: '범위 제한'
  ScopeRestrictions;

  @UI: {
    lineItem: [{ position: 40, importance: #HIGH }],
    identification: [{ position: 50 }]
  }
  @EndUserText.label: '긴급 권한'
  IsEmergencyGrant;

  @UI: {
    lineItem: [{ position: 50, importance: #HIGH }],
    identification: [{ position: 60 }],
    selectionField: [{ position: 30 }]
  }
  @EndUserText.label: '승인 상태'
  @Consumption.valueHelpDefinition: [{
    entity: { name: 'ZI_EACODE', element: 'CodeId' }
  }]
  ApprovalStatusCodeId;

  @UI: {
    fieldGroup: [{ qualifier: 'ApprovalInfo', position: 10 }]
  }
  @EndUserText.label: '승인자'
  ApprovedBy;

  @UI: {
    fieldGroup: [{ qualifier: 'ApprovalInfo', position: 20 }]
  }
  @EndUserText.label: '승인 시간'
  ApprovedAt;

  @UI: {
    lineItem: [{ position: 60, importance: #HIGH }],
    identification: [{ position: 70 }],
    selectionField: [{ position: 40 }]
  }
  @EndUserText.label: '활성화'
  IsActive;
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
  expose ZC_EAAUTHROLEPERM as RolePermission;
  expose ZC_EAAUTHSODMATRIX as SODMatrix;
  expose ZC_EAAUTHAUDITLOG as AuditLog;
  expose ZC_EACODE as Code;
}
```

### Service Binding

- 이름: ZUI_EAAUTH_04
- 타입: OData V4 - UI
- Service Definition: ZUI_EAAUTH_O4

## 에러 처리

### 에러 메시지 클래스

메시지 클래스: ZEA_AUTH

주요 메시지:

| 메시지 번호 | 메시지 텍스트                                            | 타입 |
| ----------- | -------------------------------------------------------- | ---- |
| 001         | 역할 코드가 이미 존재합니다                              | E    |
| 002         | 시스템 역할은 수정할 수 없습니다                         | E    |
| 003         | 역할 계층은 최대 5단계까지 가능합니다                    | E    |
| 004         | 순환 참조가 발생합니다                                   | E    |
| 005         | 유효하지 않은 코드입니다                                 | E    |
| 006         | 직무 분리 원칙 위반: &1과 &2는 동시에 보유할 수 없습니다 | E    |
| 007         | 사용자당 최대 &1개의 역할만 보유할 수 있습니다           | E    |
| 008         | 존재하지 않는 역할입니다                                 | E    |
| 009         | 객체 코드가 이미 존재합니다                              | E    |
| 010         | 작업 코드가 이미 존재합니다                              | E    |

### 에러 보고 패턴

```abap
" Validation 에러 보고
APPEND VALUE #( %tky = <entity>-%tky ) TO failed-role.
APPEND VALUE #(
  %tky = <entity>-%tky
  %msg = new_message_with_text(
    severity = if_abap_behv_message=>severity-error
    text = '한글 에러 메시지'
  )
  %element-role_code = if_abap_behv=>mk-on
) TO reported-role.
```

## 성능 최적화

### 인덱스 전략

1. ZEA_AUTH_ROLE

   - role_code (유니크 인덱스)
   - (role_type_code_id, is_active) 복합 인덱스
   - (sod_group_code_id, is_active) 복합 인덱스

2. ZEA_AUTH_USER_ROLE

   - (user_id, is_active) 복합 인덱스
   - (role_id, is_active) 복합 인덱스
   - expires_at (인덱스)

3. ZEA_AUTH_AUDIT_LOG
   - (change_type_code_id, created_at) 복합 인덱스
   - (target_type_code_id, target_id) 복합 인덱스
   - created_at (인덱스)

### 캐싱 전략

- 공통코드는 애플리케이션 레벨에서 캐싱
- 역할 정보는 세션 레벨에서 캐싱
- SOD 매트릭스는 애플리케이션 레벨에서 캐싱

## 보안 설계

### Authorization Object

- ZEA_AUTH: 권한 모듈 접근 제어
  - ACTVT: 활동 (01=생성, 02=변경, 03=표시, 06=삭제)
  - AUTH_ROLE: 역할 코드
  - AUTH_DOMAIN: 도메인

### Access Control

모든 CDS View에 Access Control 적용:

```cds
@AccessControl.authorizationCheck: #CHECK
@MappingRole: true
define role ZEA_AUTH_ROLE {
  grant select on ZC_EAAUTHROLE
    where ( IsActive = 'X' );
}
```

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.0.0

## 도메인 및 데이터 엘리먼트 설계

### 생성 패턴

도메인과 데이터 엘리먼트는 abapGit XML 형식으로 생성합니다.

#### 도메인 XML 패턴 (\*.doma.xml)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DOMA" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD01V>
    <DOMNAME>ZE_AUTH_ROLE_CODE</DOMNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DATATYPE>CHAR</DATATYPE>
    <LENG>000020</LENG>
    <OUTPUTLEN>000020</OUTPUTLEN>
    <DDTEXT>역할 코드</DDTEXT>
    <DOMMASTER>E</DOMMASTER>
   </DD01V>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 데이터 엘리먼트 XML 패턴 (\*.dtel.xml)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DTEL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD04V>
    <ROLLNAME>ZE_AUTH_ROLE_CODE</ROLLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMNAME>ZE_AUTH_ROLE_CODE</DOMNAME>
    <HEADLEN>55</HEADLEN>
    <SCRLEN1>10</SCRLEN1>
    <SCRLEN2>20</SCRLEN2>
    <SCRLEN3>40</SCRLEN3>
    <DDTEXT>역할 코드</DDTEXT>
    <REPTEXT>역할 코드</REPTEXT>
    <SCRTEXT_S>역할코드</SCRTEXT_S>
    <SCRTEXT_M>역할 코드</SCRTEXT_M>
    <SCRTEXT_L>역할 코드</SCRTEXT_L>
    <DTELMASTER>E</DTELMASTER>
    <REFKIND>D</REFKIND>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DD04V>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 도메인 정의

| 도메인명              | 데이터 타입 | 길이 | 설명                   |
| --------------------- | ----------- | ---- | ---------------------- |
| ZE_AUTH_ROLE_CODE     | CHAR        | 20   | 역할 코드              |
| ZE_AUTH_ROLE_NAME     | CHAR        | 100  | 역할명                 |
| ZE_AUTH_ROLE_DESC     | CHAR        | 255  | 역할 설명              |
| ZE_AUTH_ROLE_LEVEL    | INT1        | -    | 역할 레벨 (1-5)        |
| ZE_AUTH_ROLE_PATH     | CHAR        | 500  | 역할 경로              |
| ZE_AUTH_SESSION_HOURS | INT2        | -    | 세션 시간 (시간)       |
| ZE_AUTH_RESTRICTIONS  | CHAR        | 1000 | 제한 사항 (JSON)       |
| ZE_AUTH_OBJECT_CODE   | CHAR        | 50   | 객체 코드              |
| ZE_AUTH_OBJECT_NAME   | CHAR        | 100  | 객체명                 |
| ZE_AUTH_OBJECT_DESC   | CHAR        | 255  | 객체 설명              |
| ZE_AUTH_OBJECT_LEVEL  | INT1        | -    | 객체 레벨              |
| ZE_AUTH_OBJECT_PATH   | CHAR        | 500  | 객체 경로              |
| ZE_AUTH_MODULE_NAME   | CHAR        | 20   | 모듈명                 |
| ZE_AUTH_ACTION_CODE   | CHAR        | 20   | 작업 코드              |
| ZE_AUTH_ACTION_NAME   | CHAR        | 50   | 작업명                 |
| ZE_AUTH_ACTION_DESC   | CHAR        | 255  | 작업 설명              |
| ZE_AUTH_RATE_LIMIT    | INT4        | -    | 레이트 리미트 (시간당) |
| ZE_AUTH_MAX_RECORDS   | INT4        | -    | 최대 레코드 수         |
| ZE_AUTH_USER_ID       | CHAR        | 12   | 사용자 ID              |
| ZE_AUTH_REASON        | CHAR        | 255  | 사유                   |
| ZE_AUTH_SCOPE_RESTR   | CHAR        | 2000 | 범위 제한 (JSON)       |
| ZE_AUTH_PERM_COND     | CHAR        | 2000 | 권한 조건 (JSON)       |
| ZE_AUTH_VIOLATION     | CHAR        | 255  | 위반 사유              |
| ZE_AUTH_JUSTIFICATION | CHAR        | 500  | 업무 정당성            |
| ZE_AUTH_DURATION      | INT4        | -    | 기간 (초)              |
| ZE_AUTH_LOG_DATA      | CHAR        | 5000 | 로그 데이터 (JSON)     |

### 데이터 엘리먼트 정의

| 데이터 엘리먼트         | 도메인                | 필드 레이블 (한글) | 필드 레이블 (영문)     |
| ----------------------- | --------------------- | ------------------ | ---------------------- |
| ZE_AUTH_ROLE_CODE       | ZE_AUTH_ROLE_CODE     | 역할 코드          | Role Code              |
| ZE_AUTH_ROLE_NAME_KO    | ZE_AUTH_ROLE_NAME     | 역할명 (한글)      | Role Name (Korean)     |
| ZE_AUTH_ROLE_NAME_EN    | ZE_AUTH_ROLE_NAME     | 역할명 (영문)      | Role Name (English)    |
| ZE_AUTH_ROLE_DESC       | ZE_AUTH_ROLE_DESC     | 역할 설명          | Role Description       |
| ZE_AUTH_ROLE_LEVEL      | ZE_AUTH_ROLE_LEVEL    | 역할 레벨          | Role Level             |
| ZE_AUTH_ROLE_PATH       | ZE_AUTH_ROLE_PATH     | 역할 경로          | Role Path              |
| ZE_AUTH_SESSION_HOURS   | ZE_AUTH_SESSION_HOURS | 최대 세션 시간     | Max Session Hours      |
| ZE_AUTH_IP_RESTR        | ZE_AUTH_RESTRICTIONS  | IP 제한            | IP Restrictions        |
| ZE_AUTH_TIME_RESTR      | ZE_AUTH_RESTRICTIONS  | 시간 제한          | Time Restrictions      |
| ZE_AUTH_OBJECT_CODE     | ZE_AUTH_OBJECT_CODE   | 객체 코드          | Object Code            |
| ZE_AUTH_OBJECT_NAME_KO  | ZE_AUTH_OBJECT_NAME   | 객체명 (한글)      | Object Name (Korean)   |
| ZE_AUTH_OBJECT_NAME_EN  | ZE_AUTH_OBJECT_NAME   | 객체명 (영문)      | Object Name (English)  |
| ZE_AUTH_OBJECT_DESC     | ZE_AUTH_OBJECT_DESC   | 객체 설명          | Object Description     |
| ZE_AUTH_OBJECT_LEVEL    | ZE_AUTH_OBJECT_LEVEL  | 객체 레벨          | Object Level           |
| ZE_AUTH_OBJECT_PATH     | ZE_AUTH_OBJECT_PATH   | 객체 경로          | Object Path            |
| ZE_AUTH_MODULE_NAME     | ZE_AUTH_MODULE_NAME   | 모듈명             | Module Name            |
| ZE_AUTH_ACTION_CODE     | ZE_AUTH_ACTION_CODE   | 작업 코드          | Action Code            |
| ZE_AUTH_ACTION_NAME_KO  | ZE_AUTH_ACTION_NAME   | 작업명 (한글)      | Action Name (Korean)   |
| ZE_AUTH_ACTION_NAME_EN  | ZE_AUTH_ACTION_NAME   | 작업명 (영문)      | Action Name (English)  |
| ZE_AUTH_ACTION_DESC     | ZE_AUTH_ACTION_DESC   | 작업 설명          | Action Description     |
| ZE_AUTH_RATE_LIMIT      | ZE_AUTH_RATE_LIMIT    | 레이트 리미트      | Rate Limit             |
| ZE_AUTH_MAX_RECORDS     | ZE_AUTH_MAX_RECORDS   | 최대 레코드 수     | Max Records            |
| ZE_AUTH_USER_ID         | ZE_AUTH_USER_ID       | 사용자 ID          | User ID                |
| ZE_AUTH_ASSIGN_REASON   | ZE_AUTH_REASON        | 할당 사유          | Assignment Reason      |
| ZE_AUTH_SCOPE_RESTR     | ZE_AUTH_SCOPE_RESTR   | 범위 제한          | Scope Restrictions     |
| ZE_AUTH_PERM_COND       | ZE_AUTH_PERM_COND     | 권한 조건          | Permission Conditions  |
| ZE_AUTH_VIOLATION       | ZE_AUTH_VIOLATION     | 위반 사유          | Violation Reason       |
| ZE_AUTH_JUSTIFICATION   | ZE_AUTH_JUSTIFICATION | 업무 정당성        | Business Justification |
| ZE_AUTH_DURATION        | ZE_AUTH_DURATION      | 기간               | Duration               |
| ZE_AUTH_OLD_DATA        | ZE_AUTH_LOG_DATA      | 변경 전 데이터     | Old Data               |
| ZE_AUTH_NEW_DATA        | ZE_AUTH_LOG_DATA      | 변경 후 데이터     | New Data               |
| ZE_AUTH_CHANGE_REASON   | ZE_AUTH_REASON        | 변경 사유          | Change Reason          |
| ZE_AUTH_APPROVAL_REASON | ZE_AUTH_REASON        | 승인 사유          | Approval Reason        |

### 테이블 필드 매핑

#### ZEA_AUTH_ROLE

| 필드명                | 데이터 엘리먼트               | 키  | Not Null |
| --------------------- | ----------------------------- | --- | -------- |
| client                | mandt                         | X   | X        |
| role_id               | sysuuid_x16                   | X   | X        |
| role_code             | ze_auth_role_code             |     | X        |
| role_name_ko          | ze_auth_role_name_ko          |     | X        |
| role_name_en          | ze_auth_role_name_en          |     |          |
| role_desc             | ze_auth_role_desc             |     |          |
| role_type_code_id     | sysuuid_x16                   |     | X        |
| sod_group_code_id     | sysuuid_x16                   |     | X        |
| domain_scope_code_id  | sysuuid_x16                   |     | X        |
| org_scope_code_id     | sysuuid_x16                   |     | X        |
| parent_role_id        | sysuuid_x16                   |     |          |
| role_level            | ze_auth_role_level            |     | X        |
| role_path             | ze_auth_role_path             |     |          |
| max_session_hours     | ze_auth_session_hours         |     |          |
| require_mfa           | ze_flag                       |     |          |
| ip_restrictions       | ze_auth_ip_restr              |     |          |
| time_restrictions     | ze_auth_time_restr            |     |          |
| is_system_role        | ze_flag                       |     |          |
| is_active             | ze_status                     |     | X        |
| created_by            | abp_creation_user             |     |          |
| created_at            | abp_creation_tstmpl           |     |          |
| last_changed_by       | abp_lastchange_user           |     |          |
| last_changed_at       | abp_lastchange_tstmpl         |     |          |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_PERM_OBJECT

| 필드명                 | 데이터 엘리먼트               | 키  | Not Null |
| ---------------------- | ----------------------------- | --- | -------- |
| client                 | mandt                         | X   | X        |
| object_id              | sysuuid_x16                   | X   | X        |
| object_code            | ze_auth_object_code           |     | X        |
| object_name_ko         | ze_auth_object_name_ko        |     | X        |
| object_name_en         | ze_auth_object_name_en        |     |          |
| object_desc            | ze_auth_object_desc           |     |          |
| domain_code_id         | sysuuid_x16                   |     | X        |
| object_type_code_id    | sysuuid_x16                   |     | X        |
| module_name            | ze_auth_module_name           |     |          |
| security_class_code_id | sysuuid_x16                   |     |          |
| pii_level_code_id      | sysuuid_x16                   |     |          |
| parent_object_id       | sysuuid_x16                   |     |          |
| object_level           | ze_auth_object_level          |     |          |
| object_path            | ze_auth_object_path           |     |          |
| is_active              | ze_status                     |     | X        |
| created_by             | abp_creation_user             |     |          |
| created_at             | abp_creation_tstmpl           |     |          |
| last_changed_by        | abp_lastchange_user           |     |          |
| last_changed_at        | abp_lastchange_tstmpl         |     |          |
| local_last_changed_at  | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_PERM_ACTION

| 필드명                | 데이터 엘리먼트               | 키  | Not Null |
| --------------------- | ----------------------------- | --- | -------- |
| client                | mandt                         | X   | X        |
| action_id             | sysuuid_x16                   | X   | X        |
| object_id             | sysuuid_x16                   |     | X        |
| action_code           | ze_auth_action_code           |     | X        |
| action_name_ko        | ze_auth_action_name_ko        |     | X        |
| action_name_en        | ze_auth_action_name_en        |     |          |
| action_desc           | ze_auth_action_desc           |     |          |
| action_type_code_id   | sysuuid_x16                   |     | X        |
| risk_level_code_id    | sysuuid_x16                   |     | X        |
| rate_limit_per_hour   | ze_auth_rate_limit            |     |          |
| requires_approval     | ze_flag                       |     |          |
| requires_mfa          | ze_flag                       |     |          |
| audit_level_code_id   | sysuuid_x16                   |     |          |
| is_active             | ze_status                     |     | X        |
| created_by            | abp_creation_user             |     |          |
| created_at            | abp_creation_tstmpl           |     |          |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_USER_ROLE

| 필드명                  | 데이터 엘리먼트               | 키  | Not Null |
| ----------------------- | ----------------------------- | --- | -------- |
| client                  | mandt                         | X   | X        |
| assignment_id           | sysuuid_x16                   | X   | X        |
| user_id                 | ze_auth_user_id               |     | X        |
| role_id                 | sysuuid_x16                   |     | X        |
| granted_by              | abp_creation_user             |     |          |
| granted_at              | abp_creation_tstmpl           |     |          |
| assignment_reason       | ze_auth_assign_reason         |     | X        |
| expires_at              | abp_creation_tstmpl           |     |          |
| scope_restrictions      | ze_auth_scope_restr           |     |          |
| is_active               | ze_status                     |     | X        |
| is_emergency_grant      | ze_flag                       |     |          |
| auto_revoke_at          | abp_creation_tstmpl           |     |          |
| approval_status_code_id | sysuuid_x16                   |     |          |
| approved_by             | abp_creation_user             |     |          |
| approved_at             | abp_creation_tstmpl           |     |          |
| created_by              | abp_creation_user             |     |          |
| created_at              | abp_creation_tstmpl           |     |          |
| last_changed_by         | abp_lastchange_user           |     |          |
| last_changed_at         | abp_lastchange_tstmpl         |     |          |
| local_last_changed_at   | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_ROLE_PERM

| 필드명                | 데이터 엘리먼트               | 키  | Not Null |
| --------------------- | ----------------------------- | --- | -------- |
| client                | mandt                         | X   | X        |
| mapping_id            | sysuuid_x16                   | X   | X        |
| role_id               | sysuuid_x16                   |     | X        |
| object_id             | sysuuid_x16                   |     | X        |
| action_id             | sysuuid_x16                   |     | X        |
| permission_conditions | ze_auth_perm_cond             |     |          |
| rate_limit_override   | ze_auth_rate_limit            |     |          |
| max_records_per_query | ze_auth_max_records           |     |          |
| inherited_from_parent | ze_flag                       |     |          |
| can_delegate          | ze_flag                       |     |          |
| is_active             | ze_status                     |     | X        |
| created_by            | abp_creation_user             |     |          |
| created_at            | abp_creation_tstmpl           |     |          |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_SOD_MATRIX

| 필드명                 | 데이터 엘리먼트               | 키  | Not Null |
| ---------------------- | ----------------------------- | --- | -------- |
| client                 | mandt                         | X   | X        |
| sod_rule_id            | sysuuid_x16                   | X   | X        |
| role1_id               | sysuuid_x16                   |     | X        |
| role2_id               | sysuuid_x16                   |     | X        |
| sod_type_code_id       | sysuuid_x16                   |     | X        |
| violation_reason       | ze_auth_violation             |     | X        |
| business_justification | ze_auth_justification         |     |          |
| auto_block             | ze_flag                       |     |          |
| require_approval       | ze_flag                       |     |          |
| max_override_duration  | ze_auth_duration              |     |          |
| emergency_override     | ze_flag                       |     |          |
| is_active              | ze_status                     |     | X        |
| created_by             | abp_creation_user             |     |          |
| created_at             | abp_creation_tstmpl           |     |          |
| last_changed_by        | abp_lastchange_user           |     |          |
| last_changed_at        | abp_lastchange_tstmpl         |     |          |
| local_last_changed_at  | abp_locinst_lastchange_tstmpl |     |          |

#### ZEA_AUTH_AUDIT_LOG

| 필드명                 | 데이터 엘리먼트         | 키  | Not Null |
| ---------------------- | ----------------------- | --- | -------- |
| client                 | mandt                   | X   | X        |
| log_id                 | sysuuid_x16             | X   | X        |
| change_type_code_id    | sysuuid_x16             |     | X        |
| target_type_code_id    | sysuuid_x16             |     | X        |
| target_id              | sysuuid_x16             |     | X        |
| old_data               | ze_auth_old_data        |     |          |
| new_data               | ze_auth_new_data        |     |          |
| changed_by             | abp_creation_user       |     | X        |
| change_reason          | ze_auth_change_reason   |     | X        |
| business_justification | ze_auth_justification   |     |          |
| approved_by            | abp_creation_user       |     |          |
| approved_at            | abp_creation_tstmpl     |     |          |
| approval_reason        | ze_auth_approval_reason |     |          |
| created_at             | abp_creation_tstmpl     |     | X        |

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.1.0 (도메인 및 데이터 엘리먼트 추가)
