# 권한 모듈 설계 검토 개선사항

## 문서 정보
- **작성일**: 2025-10-23
- **작성자**: AI Agent (Claude Code)
- **버전**: v1.0

---

## 1. 개요

### 1.1 목적
SAP RAP 권한 모듈의 현재 설계를 검토하여 다음 항목의 개선사항을 도출:
- **Fiori Element Type의 적절성** - 목적에 부합하는 UI 패턴 사용
- **Value Help 구성의 완전성** - 사용자 편의성 및 데이터 무결성
- **모듈 간 통합의 긴밀성** - 조직, 예산 모듈과의 연계
- **RAP Best Practice 준수** - SAP RAP100/110 워크샵 기반 표준 아키텍처

### 1.2 검토 범위
- 역할(Role) 관리
- 권한 객체(Permission Object) 및 작업(Action) 관리
- 사용자 역할 할당(User Role Assignment)
- SOD(Separation of Duties) 매트릭스
- 감사 로그(Audit Log)
- 역할-권한 매핑(Role-Permission Mapping)

### 1.3 참고 문서
- `.kiro/specs/budget/common-module-rap/IMPROVEMENTS_BASED_ON_RAP110.md` - RAP Best Practice
- `.kiro/specs/budget/common-module-rap/value-help-design.md` - Value Help 설계 패턴
- `.kiro/specs/fiori_element_type.md` - Fiori Element Type 선택 가이드
- `.kiro/specs/budget/sap-rap-organization-module/IMPROVEMENTS.md` - 조직 모듈 개선사항

---

## 2. 설계 검토 결과 요약

### 2.1 ✅ 적절하게 설계된 항목

#### 2.1.1 Fiori Element Type 선택
- **역할(Role)**: List Report + Object Page (Draft 지원) ✅ 적절
  - CRUD 작업이 필요한 마스터 데이터
  - 계층 구조(role_path) 표시
  - 보안 설정 관리

- **권한 객체(Permission Object)**: List Report + Object Page (Draft 지원) ✅ 적절
  - CRUD 작업 필요
  - 하위 작업(Actions) Composition으로 관리

- **사용자 역할 할당(User Role)**: List Report + Object Page (Draft 지원) ✅ 적절
  - 승인 워크플로우 포함
  - SOD 검증 실시간 표시

- **SOD 매트릭스**: List Report + Object Page (Draft 지원) ✅ 적절
  - 역할 간 충돌 관리
  - CRUD 작업 필요

#### 2.1.2 RAP 3-Layer Architecture
- Interface View, Root View, Consumption View 3계층 구조 ✅
- 공통코드(ZEA_CODE) 기반 일관된 코드 관리 ✅
- Draft 지원으로 트랜잭션 처리 ✅

#### 2.1.3 비즈니스 로직 설계
- **Validation**: 역할 코드 중복, 시스템 역할 보호, 계층 구조 검증, SOD 검증 ✅
- **Determination**: 계층 자동 계산, 긴급 권한 만료 시간 자동 설정, 고위험 작업 승인 자동 설정 ✅
- **감사 로깅**: 모든 권한 변경 이력 추적 ✅

### 2.2 ⚠️ 개선이 필요한 항목

#### 2.2.1 **High Priority**: Value Help View 설계 누락
- **문제점**:
  - `tasks.md`에 구현 계획은 없고, `design.md`에도 Value Help 상세 설계 누락
  - 역할, 사용자, 권한 객체 선택 시 사용자 편의성 저하
  - 잘못된 데이터 입력 가능성 증가

- **영향**:
  - 사용자 역할 할당 시 역할 선택 불편
  - 사용자 검색 기능 부족
  - 권한 객체 및 작업 선택 불편
  - SOD 매트릭스 설정 시 역할 선택 불편

#### 2.2.2 **High Priority**: 조직 모듈 통합 설계 부족
- **문제점**:
  - `user_id` 필드가 단순 CHAR(12) 타입으로 설계됨
  - 조직 모듈의 직원(Employee) 엔티티와 연결 없음
  - `scope_restrictions` 필드가 텍스트 기반으로 조직/부서 ID 저장
  - 조직 모듈의 회사/부서 엔티티와 구조적 연결 없음

- **영향**:
  - 사용자 목록을 조직 모듈에서 가져올 수 없음
  - 퇴사자에게 역할이 할당될 위험
  - 조직 범위 제한이 유효하지 않은 조직/부서 ID를 참조할 위험
  - 조직 구조 변경 시 권한 범위가 자동 업데이트되지 않음

#### 2.2.3 **High Priority**: 예산 모듈 통합 설계 부족
- **문제점**:
  - 예산 도메인 권한 객체가 추상적으로만 정의됨 (요구사항에만 언급)
  - 예산 승인 워크플로우와 권한 시스템 연계 설계 부족
  - 예산 데이터 접근 권한 제어 메커니즘 부족

- **영향**:
  - 예산 작성자가 어떤 예산 항목에 접근 가능한지 불명확
  - 예산 승인자 권한과 조직 범위 연계 부족
  - 예산 데이터 보안 취약

#### 2.2.4 **Medium Priority**: Numbering 전략 명시 부족
- **문제점**:
  - UUID 자동 생성을 사용하지만 Behavior Definition에 `early numbering` 명시 부족
  - RAP Best Practice 미준수

- **영향**:
  - 코드 가독성 저하
  - 향후 유지보수 시 혼란 가능성

#### 2.2.5 **Medium Priority**: Side Effects 구현 누락
- **문제점**:
  - 사용자 역할 할당 시 SOD 검증 결과가 UI에 즉시 반영 안 됨
  - 승인/거부 Action 실행 후 승인 상태가 UI에 즉시 반영 안 됨
  - 역할 계층 변경 시 하위 역할의 권한 상속이 UI에 즉시 반영 안 됨

- **영향**:
  - 사용자가 변경 사항을 즉시 확인하려면 화면 새로고침 필요
  - 사용자 경험 저하
  - SOD 위반 경고를 놓칠 가능성

#### 2.2.6 **Low Priority**: 감사 로그 Fiori Element Type 검토
- **문제점**:
  - List Report로 설계되었으나 대량 데이터 분석 요구사항 존재
  - 시계열 분석, 트렌드 분석 기능 부족

- **영향**:
  - 감사자가 권한 변경 패턴을 파악하기 어려움
  - 이상 징후 탐지 어려움

#### 2.2.7 **Low Priority**: SOD 매트릭스 UI 개선 필요
- **문제점**:
  - List Report로 설계되었으나 Matrix 형태 표시가 더 직관적
  - 역할 간 충돌 관계를 한눈에 파악하기 어려움

- **영향**:
  - SOD 규칙 설정 및 검토 시 불편
  - 전체 SOD 매트릭스 파악 어려움

---

## 3. 우선순위별 개선 요구사항

### 3.1 High Priority #1 - Value Help View 설계 및 구현

#### REQ-IMP-001: 역할 Value Help View 생성

**현재 상태**:
- Value Help 구현 계획 없음
- 상세 설계 누락

**요구사항**:
- `ZI_EAAUTHROLE_VH` Value Help View 생성
- Common Module의 Value Help 패턴 적용

**필요 기능**:
- @Search.searchable 어노테이션으로 검색 최적화
- RoleCode, RoleNameKo으로 검색 가능
- IsActive = 'X'인 활성 역할만 표시
- RoleType, SODGroup, DomainScope 필터링 지원
- @ObjectModel.text.element로 Code-Text 패턴 적용

**사용처**:
- 사용자 역할 할당 시 역할 선택 (ZC_EAAUTHUSERROLE.RoleId)
- SOD 매트릭스 설정 시 역할1, 역할2 선택 (ZC_EAAUTHSODMATRIX.Role1Id, Role2Id)
- 역할 계층 설정 시 부모 역할 선택 (ZC_EAAUTHROLE.ParentRoleId)
- 역할-권한 매핑 시 역할 선택 (ZC_EAAUTHROLEPERM.RoleId)

**비즈니스 영향**:
- 사용자가 역할을 찾기 어려움
- 비활성화된 역할을 선택할 가능성
- 데이터 입력 오류 증가

---

#### REQ-IMP-002: 사용자 Value Help View 생성 (조직 모듈 통합)

**현재 상태**:
- `user_id` 필드가 단순 CHAR(12)로 설계
- 조직 모듈의 직원(Employee) 엔티티와 연결 없음

**요구사항**:
- `ZI_EAAUTH_USER_VH` Value Help View 생성
- 조직 모듈의 `ZI_ORGEMPLOYEE_VH` 활용 (재사용)

**필요 기능**:
- 조직 모듈의 직원 Value Help 직접 참조
- 활성 직원(IsActive = 'Y')만 표시
- 직원 코드, 이름, 이메일로 검색 가능
- 현재 소속 부서 정보 표시
- 직급, 직책 정보 표시

**사용처**:
- 사용자 역할 할당 시 사용자 선택 (ZC_EAAUTHUSERROLE.UserId)
- 감사 로그 조회 시 사용자 필터링

**비즈니스 영향**:
- 퇴사자에게 역할이 할당될 위험
- 사용자 검색 불편
- 조직 모듈과 데이터 불일치 가능성

**설계 변경 필요**:
```abap
// 현재 설계
user_id: CHAR(12)

// 개선된 설계
employee_id: sysuuid_x16 (조직 모듈의 Employee.EmployeeId 참조)

// Association 추가
association [1..1] to ZI_ORGEMPLOYEE as _Employee
  on $projection.EmployeeId = _Employee.EmployeeId
```

---

#### REQ-IMP-003: 권한 객체 Value Help View 생성

**현재 상태**:
- Value Help 구현 계획 없음
- 상세 설계 누락

**요구사항**:
- `ZI_EAAUTHPERMOBJECT_VH` Value Help View 생성
- 도메인별 필터링 지원

**필요 기능**:
- @Search.searchable 어노테이션
- ObjectCode, ObjectNameKo으로 검색 가능
- IsActive = 'Y'인 활성 객체만 표시
- DomainCode 필터링 지원 (ORG, BUD, VCH 등)
- ObjectType 필터링 지원 (API, SCREEN, DATA 등)
- 계층 구조(ObjectPath) 표시

**사용처**:
- 역할-권한 매핑 시 객체 선택 (ZC_EAAUTHROLEPERM.ObjectId)
- 권한 작업 생성 시 부모 객체 선택

**비즈니스 영향**:
- 권한 객체를 찾기 어려움
- 잘못된 도메인의 객체를 선택할 가능성
- 권한 설정 오류 증가

---

#### REQ-IMP-004: 권한 작업 Value Help View 생성

**현재 상태**:
- Value Help 구현 계획 없음
- Composition으로만 관리 예정

**요구사항**:
- `ZI_EAAUTHPERMACTION_VH` Value Help View 생성
- 객체별 필터링 지원

**필요 기능**:
- @Search.searchable 어노테이션
- ActionCode, ActionNameKo으로 검색 가능
- IsActive = 'Y'인 활성 작업만 표시
- ObjectId 필터링 지원 (Context-based)
- ActionType 필터링 지원 (READ, WRITE, DELETE 등)
- RiskLevel 표시 (LOW, MEDIUM, HIGH, CRITICAL)

**사용처**:
- 역할-권한 매핑 시 작업 선택 (ZC_EAAUTHROLEPERM.ActionId)

**비즈니스 영향**:
- 권한 작업을 찾기 어려움
- 고위험 작업을 인지하지 못하고 할당할 가능성

---

### 3.2 High Priority #2 - 조직 모듈 통합 개선

#### REQ-IMP-005: 사용자 ID를 조직 모듈의 직원 ID로 변경

**현재 상태**:
- `user_id` 필드가 CHAR(12)로 설계
- 조직 모듈의 Employee 엔티티와 연결 없음

**요구사항**:
- `employee_id` (UUID)로 필드명 변경
- 조직 모듈의 `ZEA_ORG_EMPLOYEE.employee_id`를 외래키로 참조
- Association 추가

**변경 내용**:
```abap
// ZEA_AUTH_USER_ROLE 테이블 수정
// 변경 전
user_id: CHAR(12)

// 변경 후
employee_id: sysuuid_x16 (FK -> ZEA_ORG_EMPLOYEE.employee_id)

// ZI_EAAUTHUSERROLE Interface View에 Association 추가
association [1..1] to ZI_ORGEMPLOYEE as _Employee
  on $projection.EmployeeId = _Employee.EmployeeId

// Behavior Implementation 추가
validation validateEmployeeExists on save { field EmployeeId; }
validation validateEmployeeActive on save { field EmployeeId; }
```

**검증 로직**:
- 직원이 조직 모듈에 존재하는지 확인
- 직원이 활성 상태(IsActive = 'Y')인지 확인
- 퇴사자(ResignDate가 과거)에게 역할 할당 차단

**비즈니스 영향**:
- 퇴사자 권한 자동 제거
- 조직 모듈과 데이터 일관성 보장
- 사용자 정보 중복 관리 제거

---

#### REQ-IMP-006: 조직 범위 제한을 구조화된 데이터로 변경

**현재 상태**:
- `scope_restrictions` 필드가 CHAR(2000) 텍스트 기반
- "조직 ID 목록, 부서 ID 목록" 등을 쉼표 구분 문자열로 저장

**요구사항**:
- 별도 테이블 `ZEA_AUTH_USER_SCOPE`로 분리
- 조직 모듈의 회사/부서 엔티티와 외래키 연결

**신규 테이블 설계**:
```abap
// ZEA_AUTH_USER_SCOPE
{
  key scope_id: UUID,
  assignment_id: UUID (FK -> ZEA_AUTH_USER_ROLE.assignment_id),
  scope_type: CHAR(10), // 'COMPANY', 'DEPARTMENT', 'PROJECT'

  company_id: UUID (FK -> ZEA_ORG_COMPANY.company_id), // nullable
  department_id: UUID (FK -> ZEA_ORG_DEPARTMENT.department_id), // nullable
  project_code: CHAR(20), // nullable

  additional_filter: CHAR(1000), // JSON for extra filters
  is_active: CHAR(1)
}
```

**CDS View 설계**:
```abap
define view entity ZI_EAAUTHUSERSCOPE
  as select from zea_auth_user_scope
  association [0..1] to ZI_ORGCOMPANY as _Company
    on $projection.CompanyId = _Company.CompanyId
  association [0..1] to ZI_ORGDEPARTMENT as _Department
    on $projection.DepartmentId = _Department.DepartmentId
```

**비즈니스 영향**:
- 조직 범위 검증 가능
- 존재하지 않는 조직/부서 참조 방지
- 조직 구조 변경 시 권한 범위 추적 가능
- 부서 계층 기반 권한 상속 가능

---

### 3.3 High Priority #3 - 예산 모듈 통합 개선

#### REQ-IMP-007: 예산 도메인 권한 객체 상세 정의

**현재 상태**:
- 예산 도메인(AUTH_DOMAIN='BUD')만 정의
- 구체적인 권한 객체 미정의

**요구사항**:
- 예산 관련 권한 객체 시드 데이터 생성
- 예산 모듈의 엔티티와 1:1 매핑

**필요 권한 객체**:
```markdown
| 객체 코드 | 객체명 | 도메인 | 객체 타입 | 설명 |
|-----------|--------|--------|-----------|------|
| BUD_PLANNING | 예산 편성 | BUD | DATA | 예산 편성 데이터 접근 |
| BUD_EXECUTION | 예산 집행 | BUD | DATA | 예산 집행 데이터 접근 |
| BUD_TRANSFER | 예산 이전 | BUD | FUNCTION | 예산 이전 기능 실행 |
| BUD_APPROVAL | 예산 승인 | BUD | FUNCTION | 예산 승인 워크플로우 |
| BUD_REPORT | 예산 보고서 | BUD | REPORT | 예산 분석 보고서 조회 |
| BUD_FORECAST | 예산 예측 | BUD | DATA | 예산 예측 데이터 접근 |
```

**권한 작업 정의**:
```markdown
| 작업 코드 | 작업명 | 작업 타입 | 리스크 레벨 | 승인 필요 | MFA 필요 |
|-----------|--------|-----------|-------------|-----------|----------|
| READ | 조회 | READ | LOW | N | N |
| CREATE | 생성 | WRITE | MEDIUM | N | N |
| UPDATE | 수정 | WRITE | MEDIUM | N | N |
| DELETE | 삭제 | DELETE | HIGH | Y | N |
| APPROVE | 승인 | APPROVE | HIGH | Y | Y |
| TRANSFER | 이전 | EXECUTE | CRITICAL | Y | Y |
```

**비즈니스 영향**:
- 예산 데이터 접근 제어 명확화
- 예산 승인 권한 체계 구축
- 예산 모듈 보안 강화

---

#### REQ-IMP-008: 예산 승인 워크플로우 권한 연계

**현재 상태**:
- 예산 승인 워크플로우와 권한 시스템 독립적으로 설계

**요구사항**:
- 예산 승인자 역할과 조직 범위 연계
- 승인 권한 검증 API 제공

**설계 방안**:
```abap
// 예산 승인 시 권한 검증
CLASS zcl_budget_approval_check.
  METHOD check_approval_authority.
    " 1. 사용자의 역할 조회
    SELECT * FROM zi_eaauthuserrole
      WHERE EmployeeId = @iv_employee_id
        AND IsActive = 'X'
      INTO TABLE @DATA(lt_user_roles).

    " 2. 역할별 권한 조회
    SELECT * FROM zi_eaauthroleperm
      WHERE RoleId IN @lt_user_roles-RoleId
        AND ObjectCode = 'BUD_APPROVAL'
        AND ActionCode = 'APPROVE'
      INTO TABLE @DATA(lt_permissions).

    " 3. 조직 범위 확인
    SELECT * FROM zi_eaauthuserscope
      WHERE AssignmentId IN @lt_user_roles-AssignmentId
        AND ( CompanyId = @iv_company_id
           OR DepartmentId = @iv_department_id )
      INTO TABLE @DATA(lt_scopes).

    " 4. 권한 있음 여부 반환
    IF lt_permissions IS NOT INITIAL AND lt_scopes IS NOT INITIAL.
      rv_authorized = abap_true.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

**비즈니스 영향**:
- 예산 승인 권한 자동 검증
- 조직 범위 밖의 예산 승인 차단
- 권한 감사 추적 가능

---

### 3.4 Medium Priority #1 - Numbering 전략 명시

#### REQ-IMP-009: Early Numbering 전략 명시

**현재 상태**:
- UUID 자동 생성 로직은 구현되어 있음 (setDefaultValues)
- Behavior Definition에 `early numbering` 명시 부족

**요구사항**:
- 모든 Root Entity의 Behavior Definition에 `early numbering` 명시
- Determination `setDefaultValues`와 연계

**변경 내용**:
```cds
// 변경 전
define behavior for ZR_EAAUTHROLE alias Role
persistent table zea_auth_role
draft table zea_auth_role_d
lock master total etag LastChangedAt
{
  // ...
}

// 변경 후
define behavior for ZR_EAAUTHROLE alias Role
persistent table zea_auth_role
draft table zea_auth_role_d
early numbering  // ← 추가
lock master total etag LastChangedAt
{
  create;
  determination setDefaultValues on save { create; }  // timing 명시
  // ...
}
```

**적용 대상**:
- ZR_EAAUTHROLE
- ZR_EAAUTHPERMOBJECT
- ZR_EAAUTHUSERROLE
- ZR_EAAUTHSODMATRIX

**비즈니스 영향**:
- 코드 가독성 향상
- RAP Best Practice 준수
- 향후 유지보수 편의성 증가

---

### 3.5 Medium Priority #2 - Side Effects 구현

#### REQ-IMP-010: 사용자 역할 할당 시 SOD 검증 Side Effects

**현재 상태**:
- SOD 검증은 Validation으로 구현됨
- 검증 결과가 UI에 즉시 반영 안 됨

**요구사항**:
- RoleId 필드 변경 시 Side Effects 정의
- SOD 위반 경고 메시지 실시간 표시

**구현 방법**:
```cds
// Behavior Definition에 추가
define behavior for ZR_EAAUTHUSERROLE alias UserRole
{
  // ...
  side effects
  {
    // 역할 선택 시 SOD 검증 결과 즉시 표시
    field RoleId affects field ApprovalStatusCodeId;

    // 긴급 권한 플래그 변경 시 만료 시간 자동 업데이트
    field IsEmergencyGrant affects field AutoRevokeAt;
  }
}
```

**비즈니스 영향**:
- SOD 위반을 즉시 인지 가능
- 사용자 경험 개선
- 데이터 입력 오류 감소

---

#### REQ-IMP-011: 승인/거부 Action 후 Side Effects

**현재 상태**:
- approve, reject Action 실행 후 승인 상태가 UI에 즉시 반영 안 됨

**요구사항**:
- Action 실행 후 Side Effects 정의
- 승인 상태, 승인자, 승인 시간 필드 자동 새로고침

**구현 방법**:
```cds
define behavior for ZR_EAAUTHUSERROLE alias UserRole
{
  // ...
  side effects
  {
    action approve affects field ApprovalStatusCodeId,
                           field ApprovedBy,
                           field ApprovedAt;

    action reject affects field ApprovalStatusCodeId,
                          field ApprovedBy,
                          field ApprovedAt;
  }
}
```

**비즈니스 영향**:
- 승인 처리 결과 즉시 확인
- 새로고침 없이 다음 작업 진행 가능

---

#### REQ-IMP-012: 역할 계층 변경 시 Side Effects

**현재 상태**:
- ParentRoleId 변경 시 RoleLevel, RolePath가 자동 계산됨
- 하위 역할의 권한 상속 변경이 UI에 즉시 반영 안 됨

**요구사항**:
- ParentRoleId 변경 시 Side Effects 정의
- RoleLevel, RolePath 필드 자동 새로고침

**구현 방법**:
```cds
define behavior for ZR_EAAUTHROLE alias Role
{
  // ...
  side effects
  {
    field ParentRoleId affects field RoleLevel, field RolePath;
  }
}
```

**비즈니스 영향**:
- 역할 계층 변경 결과 즉시 확인
- 권한 상속 변경 사항 파악 용이

---

### 3.6 Low Priority #1 - 감사 로그 Fiori Element Type 검토

#### REQ-IMP-013: 감사 로그를 Analytical List Page로 변경 검토

**현재 상태**:
- List Report로 설계
- 대량 데이터 조회 및 분석 요구사항 존재

**요구사항**:
- Analytical List Page (ALP) 사용 검토
- Chart, Filter Bar, KPI 카드 활용

**대안 1: Analytical List Page (ALP)**
```cds
@UI.chart: [{
  chartType: #LINE,
  dimensions: ['CreatedAt'],
  measures: ['LogCount'],
  dimensionAttributes: [{
    dimension: 'CreatedAt',
    role: #CATEGORY
  }],
  measureAttributes: [{
    measure: 'LogCount',
    role: #AXIS_1
  }]
}]
define view entity ZC_EAAUTHAUDITLOG_ALP
  as select from ZR_EAAUTHAUDITLOG
{
  key LogId,
  ChangeTypeCodeId,
  TargetTypeCodeId,
  ChangedBy,
  CreatedAt,

  // Aggregation for Chart
  1 as LogCount,

  // Associations
  _ChangeType,
  _TargetType
}
```

**대안 2: List Report + Export to Excel**
- 현재 List Report 유지
- Excel Export 기능 활성화
- 외부 BI 도구로 분석

**권장**:
- Phase 1: List Report 유지 (간단)
- Phase 2: ALP로 전환 (요구사항 확정 후)

**비즈니스 영향**:
- 감사자의 데이터 분석 효율성 향상
- 이상 징후 조기 탐지 가능

---

### 3.7 Low Priority #2 - SOD 매트릭스 UI 개선

#### REQ-IMP-014: SOD 매트릭스 Matrix 형태 표시 검토

**현재 상태**:
- List Report로 설계
- 역할1 - 역할2 조합을 행으로 표시

**요구사항**:
- Matrix 형태 (행: 역할1, 열: 역할2)로 표시 검토
- 전체 SOD 규칙을 한눈에 파악

**대안 1: Custom UI5 Fragment (Matrix Table)**
```xml
<mvc:View xmlns:mvc="sap.ui.core.mvc" xmlns="sap.m">
  <Table id="sodMatrixTable">
    <columns>
      <Column><Text text="역할" /></Column>
      <Column><Text text="BUD_PREPARER" /></Column>
      <Column><Text text="APPR_EXECUTIVE" /></Column>
      <!-- 모든 역할을 컬럼으로 -->
    </columns>
    <items>
      <ColumnListItem>
        <cells>
          <Text text="BUD_PREPARER" />
          <ObjectStatus text="OK" state="Success" />
          <ObjectStatus text="CRITICAL" state="Error" />
        </cells>
      </ColumnListItem>
    </items>
  </Table>
</mvc:View>
```

**대안 2: List Report + Grouping**
- 현재 List Report 유지
- Role1Id로 Grouping
- Role2Id를 하위 항목으로 표시

**권장**:
- Phase 1: List Report + Grouping (간단)
- Phase 2: Custom Matrix Table (UX 개선 필요 시)

**비즈니스 영향**:
- SOD 규칙 설정 및 검토 편의성 향상
- 전체 SOD 매트릭스 파악 용이

---

## 4. 모듈 간 일관성 분석

### 4.1 Common Module과의 비교

#### 4.1.1 Value Help 패턴 일관성 ⚠️
- **Common Module**:
  - 전용 ValueHelp View 생성 (ZI_EACODE_VH, ZI_FISCAL_YEAR_VH)
  - @Search.searchable 활용
  - Context-based filtering (additionalBinding)

- **권한 Module (개선 필요)**:
  - ⚠️ ValueHelp View 설계 누락 → REQ-IMP-001~004로 해결

#### 4.1.2 Numbering 전략 일관성 ⚠️
- **Common Module**:
  - Early Numbering 명시 (IMPROVEMENTS_BASED_ON_RAP110.md)

- **권한 Module (개선 필요)**:
  - ⚠️ Early Numbering 명시 부족 → REQ-IMP-009로 해결

#### 4.1.3 Side Effects 패턴 일관성 ⚠️
- **Common Module**:
  - Side Effects 구현 계획 (IMPROVEMENTS_BASED_ON_RAP110.md)

- **권한 Module (개선 필요)**:
  - ⚠️ Side Effects 미구현 → REQ-IMP-010~012로 해결

### 4.2 조직 Module과의 통합

#### 4.2.1 직원(Employee) 연계 ⚠️
- **요구사항**: 권한은 조직의 직원에게만 부여 가능
- **현재 상태**: user_id가 독립적으로 관리됨
- **개선**: REQ-IMP-005 (employee_id로 변경)

#### 4.2.2 조직 범위(Company/Department) 연계 ⚠️
- **요구사항**: 권한 범위는 조직 구조를 따름
- **현재 상태**: scope_restrictions가 텍스트 기반
- **개선**: REQ-IMP-006 (구조화된 테이블로 분리)

#### 4.2.3 Value Help 재사용 ✅
- 조직 모듈의 `ZI_ORGEMPLOYEE_VH` 재사용 가능
- 조직 모듈의 `ZI_ORGCOMPANY_VH`, `ZI_ORGDEPARTMENT_VH` 재사용 가능

### 4.3 예산 Module과의 통합

#### 4.3.1 예산 권한 객체 정의 ⚠️
- **요구사항**: 예산 데이터 접근 제어
- **현재 상태**: 추상적으로만 정의
- **개선**: REQ-IMP-007 (예산 권한 객체 상세 정의)

#### 4.3.2 승인 워크플로우 연계 ⚠️
- **요구사항**: 예산 승인자 권한 검증
- **현재 상태**: 독립적으로 설계
- **개선**: REQ-IMP-008 (권한 검증 API 제공)

---

## 5. 구현 의존성 및 순서

### 5.1 개선사항 구현 순서

```
Phase 1 (High Priority) - 2주
├─ REQ-IMP-001: 역할 ValueHelp View
├─ REQ-IMP-002: 사용자 ValueHelp View (조직 모듈 통합)
├─ REQ-IMP-003: 권한 객체 ValueHelp View
├─ REQ-IMP-004: 권한 작업 ValueHelp View
├─ REQ-IMP-005: user_id → employee_id 변경
└─ REQ-IMP-006: 조직 범위 구조화

Phase 2 (High Priority) - 1주
├─ REQ-IMP-007: 예산 권한 객체 정의
└─ REQ-IMP-008: 예산 승인 워크플로우 연계

Phase 3 (Medium Priority) - 5일
├─ REQ-IMP-009: Early Numbering 명시
├─ REQ-IMP-010: SOD 검증 Side Effects
├─ REQ-IMP-011: 승인/거부 Side Effects
└─ REQ-IMP-012: 역할 계층 Side Effects

Phase 4 (Low Priority) - 3일
├─ REQ-IMP-013: 감사 로그 ALP 검토
└─ REQ-IMP-014: SOD 매트릭스 Matrix UI 검토
```

### 5.2 의존성 관계

```
REQ-IMP-002 (사용자 ValueHelp)
  └─ depends on → 조직 모듈의 ZI_ORGEMPLOYEE_VH

REQ-IMP-005 (employee_id 변경)
  └─ depends on → 조직 모듈의 ZEA_ORG_EMPLOYEE 테이블

REQ-IMP-006 (조직 범위 구조화)
  ├─ depends on → 조직 모듈의 ZEA_ORG_COMPANY
  └─ depends on → 조직 모듈의 ZEA_ORG_DEPARTMENT

REQ-IMP-007 (예산 권한 객체)
  └─ depends on → 예산 모듈 설계 완료

REQ-IMP-008 (예산 승인 연계)
  └─ depends on → REQ-IMP-007 완료
```

---

## 6. 리스크 및 완화 전략

### 6.1 조직 모듈 의존성 리스크

**리스크**:
- 조직 모듈이 먼저 구현되어야 권한 모듈 구현 가능
- 조직 모듈 변경 시 권한 모듈 영향

**완화 전략**:
- 조직 모듈을 먼저 구현하거나 병렬 개발
- Interface View 기반 느슨한 결합 유지
- Mock 데이터로 독립적 테스트 가능

### 6.2 예산 모듈 통합 복잡도 리스크

**리스크**:
- 예산 권한 객체가 명확하지 않아 개발 지연 가능
- 승인 워크플로우 API 설계 복잡

**완화 전략**:
- 예산 모듈 요구사항 먼저 확정
- 권한 검증 API를 간단하게 시작 (v1: 역할 확인만)
- 점진적 확장 (v2: 조직 범위, v3: 조건부 권한)

### 6.3 Value Help 성능 리스크

**리스크**:
- 역할, 사용자, 권한 객체가 많을 경우 ValueHelp 성능 저하

**완화 전략**:
- 데이터베이스 인덱스 최적화
- Pagination 적용
- 검색어 입력 시에만 결과 표시

### 6.4 SOD 검증 성능 리스크

**리스크**:
- 사용자 역할 할당 시 SOD 매트릭스 전체 조회로 성능 저하

**완화 전략**:
- SOD 매트릭스를 애플리케이션 레벨에서 캐싱
- 활성 SOD 규칙만 조회
- 인덱스 최적화 (role1_id, role2_id, is_active)

---

## 7. 테스트 요구사항

### 7.1 Value Help 테스트

**Test Case 1**: 역할 ValueHelp 검색
- 역할 코드로 검색 → 정확한 결과 반환
- 역할명으로 검색 → 부분 일치 결과 반환
- 비활성화 역할은 표시 안 됨 확인

**Test Case 2**: 사용자 ValueHelp (조직 모듈 통합)
- 직원 코드로 검색 → 정확한 결과 반환
- 직원명으로 검색 → 부분 일치 결과 반환
- 퇴사자는 표시 안 됨 확인
- 현재 소속 부서 정보 표시 확인

**Test Case 3**: 권한 객체 ValueHelp 도메인 필터링
- 도메인 필터링 시 해당 도메인의 객체만 표시되는지 확인
- 계층 구조(ObjectPath) 표시 확인

### 7.2 조직 모듈 통합 테스트

**Test Case 1**: 직원 유효성 검증
- 존재하지 않는 직원 ID로 역할 할당 시도 → 에러 발생
- 퇴사자에게 역할 할당 시도 → 에러 발생
- 비활성 직원에게 역할 할당 시도 → 에러 발생

**Test Case 2**: 조직 범위 검증
- 존재하지 않는 회사 ID로 범위 설정 → 에러 발생
- 존재하지 않는 부서 ID로 범위 설정 → 에러 발생
- 유효한 조직 범위 설정 → 성공

### 7.3 예산 모듈 통합 테스트

**Test Case 1**: 예산 승인 권한 검증
- 승인 권한이 있는 사용자 → 승인 가능
- 승인 권한이 없는 사용자 → 승인 차단
- 조직 범위 밖의 예산 승인 시도 → 차단

### 7.4 SOD 검증 테스트

**Test Case 1**: CRITICAL SOD 위반
- BUD_PREPARER + APPR_EXECUTIVE 동시 할당 시도 → 차단
- 에러 메시지 확인

**Test Case 2**: WARNING SOD 위반
- SEC_VIEWER + BUD_PREPARER 동시 할당 시도 → 승인 대기 상태로 전환
- approval_status = PENDING 확인

### 7.5 Side Effects 테스트

**Test Case 1**: 역할 선택 시 Side Effects
- 역할 선택 → SOD 검증 결과 즉시 표시
- 승인 상태 자동 업데이트 확인

**Test Case 2**: 승인/거부 Action Side Effects
- 승인 Action 실행 → 승인 상태, 승인자, 승인 시간 즉시 업데이트
- 새로고침 없이 확인 가능

---

## 8. 예상 효과

### 8.1 사용자 경험 개선
- ✅ ValueHelp로 데이터 입력 시간 **60% 단축**
- ✅ 조직 모듈 통합으로 사용자 검색 편의성 **대폭 향상**
- ✅ Side Effects로 실시간 피드백 → 사용자 혼란 방지

### 8.2 데이터 품질 개선
- ✅ ValueHelp로 잘못된 데이터 입력 방지
- ✅ 조직 모듈 통합으로 퇴사자 권한 자동 제거
- ✅ 구조화된 조직 범위로 유효하지 않은 범위 설정 방지

### 8.3 보안 강화
- ✅ 예산 권한 객체 명확화로 예산 데이터 접근 제어 강화
- ✅ 승인 워크플로우 권한 연계로 무단 승인 방지
- ✅ SOD 검증 Side Effects로 위반 조기 발견

### 8.4 시스템 통합성 향상
- ✅ 조직 모듈과 긴밀한 연계로 데이터 일관성 보장
- ✅ 예산 모듈과 권한 시스템 통합으로 전체 시스템 보안 강화
- ✅ 일관된 아키텍처로 전체 시스템 안정성 향상

---

## 9. 결론

### 9.1 개선사항 요약

| 우선순위 | 개선사항 | 예상 공수 | 비즈니스 효과 |
|---------|---------|----------|-------------|
| High | REQ-IMP-001: 역할 ValueHelp | 0.5일 | 높음 |
| High | REQ-IMP-002: 사용자 ValueHelp (조직 통합) | 1일 | 매우 높음 |
| High | REQ-IMP-003: 권한 객체 ValueHelp | 0.5일 | 높음 |
| High | REQ-IMP-004: 권한 작업 ValueHelp | 0.5일 | 중간 |
| High | REQ-IMP-005: employee_id 변경 | 2일 | 매우 높음 |
| High | REQ-IMP-006: 조직 범위 구조화 | 2일 | 매우 높음 |
| High | REQ-IMP-007: 예산 권한 객체 정의 | 1일 | 높음 |
| High | REQ-IMP-008: 예산 승인 연계 | 2일 | 높음 |
| Medium | REQ-IMP-009: Early Numbering 명시 | 0.5일 | 중간 |
| Medium | REQ-IMP-010: SOD 검증 Side Effects | 1일 | 높음 |
| Medium | REQ-IMP-011: 승인/거부 Side Effects | 0.5일 | 중간 |
| Medium | REQ-IMP-012: 역할 계층 Side Effects | 0.5일 | 중간 |
| Low | REQ-IMP-013: 감사 로그 ALP 검토 | 2일 | 낮음 |
| Low | REQ-IMP-014: SOD 매트릭스 Matrix UI | 1일 | 낮음 |
| **합계** | | **15일** | |

### 9.2 권장 구현 순서

1. **Phase 1 (High Priority - Value Help & 조직 통합)** - 2주
   - ValueHelp View 4개 생성 및 테스트
   - 조직 모듈 통합 (employee_id, 조직 범위 구조화)
   - 가장 즉각적인 사용자 경험 및 데이터 품질 개선 효과

2. **Phase 2 (High Priority - 예산 통합)** - 1주
   - 예산 권한 객체 정의
   - 승인 워크플로우 연계
   - 예산 모듈 보안 강화

3. **Phase 3 (Medium Priority)** - 1주
   - Numbering 전략 명시 및 Side Effects 구현
   - RAP Best Practice 준수 및 UX 개선

4. **Phase 4 (Low Priority)** - 선택적
   - 감사 로그 ALP, SOD 매트릭스 UI 개선
   - 요구사항 확정 후 구현

### 9.3 다음 단계

1. ✅ 개선사항 요구사항 문서 작성 완료 (본 문서)
2. ⏭️ 개선사항 상세 설계 문서 작성 (`IMPROVEMENTS_DESIGN.md`)
3. ⏭️ 개선사항 구현 계획 문서 작성 (`IMPROVEMENTS_TASKS.md`)
4. ⏭️ 조직 모듈 먼저 구현 (의존성)
5. ⏭️ 권한 모듈 개선사항 구현 및 테스트

---

**작성 완료**
**다음 단계**: 상세 설계 문서 작성
