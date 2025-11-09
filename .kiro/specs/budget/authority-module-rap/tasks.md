# 권한 모듈 구현 작업 목록 (SAP RAP) - 통합 버전

## 문서 정보

- **작성일**: 2025-01-22 (최종 수정: 2025-10-23)
- **버전**: 2.0 (개선사항 통합)
- **총 예상 기간**: 20일 (4주)
- **기반 문서**: requirements.md v2.0, design.md v2.0

## 개요

본 문서는 SAP RAP 기반 권한 모듈의 구현 작업을 단계별로 정의합니다.

각 작업은 SAP RAP 개발 순서에 따라 점진적으로 기능을 구축하며, 조직 모듈 및 예산 모듈과의 통합을 포함합니다.

## 작업 순서 원칙

1. **의존성 우선**: 조직 모듈 완료 후 권한 모듈 시작
2. **기반 먼저**: 도메인/데이터 엘리먼트 → 테이블 → CDS Views → Behaviors
3. **Value Help 조기 구현**: 사용자 편의성 향상
4. **통합 단계별**: 조직 통합 → 예산 통합
5. **테스트 병행**: 각 단계마다 검증

## 작업 목록

### Phase 1: 기반 구조 생성 (3일)

- [ ] 1. 패키지 생성

  - ZEA_DMO_AUTH 패키지 생성 (상위: ZEA_DMO)
  - ZEA_AUTH 패키지 생성 (상위: ZEACCOUNTING)
  - _요구사항: 모든 요구사항_

- [ ] 2. 도메인 생성 (ZEA_DMO_AUTH 패키지)
- [ ] 2.1 역할 관련 도메인 생성

  - ZE_AUTH_ROLE_CODE (CHAR 20)
  - ZE_AUTH_ROLE_NAME (CHAR 100)
  - ZE_AUTH_ROLE_DESC (CHAR 255)
  - ZE_AUTH_ROLE_LEVEL (INT1)
  - ZE_AUTH_ROLE_PATH (CHAR 500)
  - ZE_AUTH_SESSION_HOURS (INT2)
  - ZE_AUTH_RESTRICTIONS (CHAR 1000)
  - _요구사항: 1.1, 1.2, 1.5_

- [ ] 2.2 권한 객체 관련 도메인 생성

  - ZE_AUTH_OBJECT_CODE (CHAR 50)
  - ZE_AUTH_OBJECT_NAME (CHAR 100)
  - ZE_AUTH_OBJECT_DESC (CHAR 255)
  - ZE_AUTH_OBJECT_LEVEL (INT1)
  - ZE_AUTH_OBJECT_PATH (CHAR 500)
  - ZE_AUTH_MODULE_NAME (CHAR 20)
  - _요구사항: 2.1, 2.2_

- [ ] 2.3 권한 작업 관련 도메인 생성

  - ZE_AUTH_ACTION_CODE (CHAR 20)
  - ZE_AUTH_ACTION_NAME (CHAR 50)
  - ZE_AUTH_ACTION_DESC (CHAR 255)
  - ZE_AUTH_RATE_LIMIT (INT4)
  - ZE_AUTH_MAX_RECORDS (INT4)
  - _요구사항: 2.3_

- [ ] 2.4 사용자 역할 할당 관련 도메인 생성

  - ~~ZE_AUTH_USER_ID (CHAR 12)~~ - 삭제 (조직 모듈 UUID 사용)
  - ZE_AUTH_REASON (CHAR 255)
  - ~~ZE_AUTH_SCOPE_RESTR (CHAR 2000)~~ - 삭제 (별도 테이블로 분리)
  - ZE_AUTH_ASSIGNMENT_TYPE (CHAR 10)
  - ZE_AUTH_ASSIGNMENT_STATUS (CHAR 10)
  - ZE_AUTH_SCOPE_TYPE (CHAR 20)
  - _요구사항: 3.1, 3.2_

- [ ] 2.5 SOD 및 감사 관련 도메인 생성

  - ZE_AUTH_PERM_COND (CHAR 2000)
  - ZE_AUTH_VIOLATION (CHAR 255)
  - ZE_AUTH_JUSTIFICATION (CHAR 500)
  - ZE_AUTH_DURATION (INT4)
  - ZE_AUTH_LOG_DATA (CHAR 5000)
  - _요구사항: 4.1, 5.2, 6.1_

- [ ] 3. 데이터 엘리먼트 생성 (ZEA_DMO_AUTH 패키지)
- [ ] 3.1 역할 관련 데이터 엘리먼트 생성

  - ZE_AUTH_ROLE_CODE
  - ZE_AUTH_ROLE_NAME_KO
  - ZE_AUTH_ROLE_NAME_EN
  - ZE_AUTH_ROLE_DESC
  - ZE_AUTH_ROLE_LEVEL
  - ZE_AUTH_ROLE_PATH
  - ZE_AUTH_SESSION_HOURS
  - ZE_AUTH_IP_RESTR
  - ZE_AUTH_TIME_RESTR
  - _요구사항: 1.1, 1.2, 1.5_

- [ ] 3.2 권한 객체 관련 데이터 엘리먼트 생성

  - ZE_AUTH_OBJECT_CODE
  - ZE_AUTH_OBJECT_NAME_KO
  - ZE_AUTH_OBJECT_NAME_EN
  - ZE_AUTH_OBJECT_DESC
  - ZE_AUTH_OBJECT_LEVEL
  - ZE_AUTH_OBJECT_PATH
  - ZE_AUTH_MODULE_NAME
  - _요구사항: 2.1, 2.2_

- [ ] 3.3 권한 작업 관련 데이터 엘리먼트 생성

  - ZE_AUTH_ACTION_CODE
  - ZE_AUTH_ACTION_NAME_KO
  - ZE_AUTH_ACTION_NAME_EN
  - ZE_AUTH_ACTION_DESC
  - ZE_AUTH_RATE_LIMIT
  - ZE_AUTH_MAX_RECORDS
  - _요구사항: 2.3_

- [ ] 3.4 사용자 역할 할당 관련 데이터 엘리먼트 생성

  - ZE_AUTH_ASSIGN_REASON
  - ZE_AUTH_ASSIGNMENT_TYPE
  - ZE_AUTH_ASSIGNMENT_STATUS
  - ZE_AUTH_SCOPE_TYPE
  - _요구사항: 3.1, 3.2_

- [ ] 3.5 SOD 및 감사 관련 데이터 엘리먼트 생성
  - ZE_AUTH_PERM_COND
  - ZE_AUTH_VIOLATION
  - ZE_AUTH_JUSTIFICATION
  - ZE_AUTH_DURATION
  - ZE_AUTH_OLD_DATA
  - ZE_AUTH_NEW_DATA
  - ZE_AUTH_CHANGE_REASON
  - ZE_AUTH_APPROVAL_REASON
  - _요구사항: 4.1, 5.2, 6.1_

### Phase 2: 데이터베이스 테이블 생성 (3일)

- [ ] 4. 데이터베이스 테이블 생성 (ZEA_AUTH 패키지)
- [ ] 4.1 ZEA_AUTH_ROLE 테이블 생성

  - DDL 파일 생성 (zea_auth_role.tabl.xml)
  - Draft 테이블 생성 (zea_auth_role_d.tabl.xml)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 유니크 제약조건 설정 (role_code)
  - _요구사항: 1.1, 1.2, 1.3, 1.4, 1.5_

- [ ] 4.2 ZEA_AUTH_PERM_OBJECT 테이블 생성

  - DDL 파일 생성 (zea_auth_perm_object.tabl.xml)
  - Draft 테이블 생성 (zea_auth_perm_object_d.tabl.xml)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 유니크 제약조건 설정 (object_code)
  - _요구사항: 2.1, 2.2_

- [ ] 4.3 ZEA_AUTH_PERM_ACTION 테이블 생성

  - DDL 파일 생성 (zea_auth_perm_action.tabl.xml)
  - Draft 테이블 생성 (zea_auth_perm_action_d.tabl.xml)
  - 외래키 제약조건 설정 (object_id, 공통코드 참조)
  - 유니크 제약조건 설정 (object_id, action_code)
  - _요구사항: 2.3, 2.4_

- [ ] 4.4 ZEA_AUTH_USER_ROLE 테이블 생성 - **주요 변경**

  - DDL 파일 생성 (zea_auth_user_role.tabl.xml)
  - Draft 테이블 생성 (zea_auth_user_role_d.tabl.xml)
  - **employee_id (UUID) 필드 사용** (user_id 대신)
  - **외래키: employee_id → ZEA_ORG_EMPLOYEE.employee_id**
  - **외래키: assigned_by → ZEA_ORG_EMPLOYEE.employee_id**
  - **외래키: approved_by → ZEA_ORG_EMPLOYEE.employee_id**
  - 외래키: role_id → ZEA_AUTH_ROLE.role_id
  - 유니크 제약조건 설정 (employee_id, role_id, valid_from)
  - **scope_restrictions 필드 제거** (별도 테이블로 분리)
  - _요구사항: 3.1, 3.2, 3.3, 3.4, 3.5_
  - **의존성: 조직 모듈 ZEA_ORG_EMPLOYEE 테이블 완료 필요**

- [ ] 4.5 ZEA_AUTH_USER_SCOPE 테이블 생성 - **신규 테이블**

  - DDL 파일 생성 (zea_auth_user_scope.tabl.xml)
  - Draft 테이블 생성 (zea_auth_user_scope_d.tabl.xml)
  - 외래키: assignment_id → ZEA_AUTH_USER_ROLE.assignment_id (CASCADE DELETE)
  - **외래키: company_id → ZEA_ORG_COMPANY.company_id**
  - **외래키: department_id → ZEA_ORG_DEPARTMENT.department_id**
  - scope_type, company_id, department_id, project_code 등 필드
  - _요구사항: 3.2_
  - **의존성: 조직 모듈 ZEA_ORG_COMPANY, ZEA_ORG_DEPARTMENT 테이블 완료 필요**

- [ ] 4.6 ZEA_AUTH_ROLE_PERM 테이블 생성

  - DDL 파일 생성 (zea_auth_role_perm.tabl.xml)
  - 외래키 제약조건 설정 (role_id, object_id, action_id)
  - 유니크 제약조건 설정 (role_id, object_id, action_id)
  - _요구사항: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ] 4.7 ZEA_AUTH_SOD_MATRIX 테이블 생성

  - DDL 파일 생성 (zea_auth_sod_matrix.tabl.xml)
  - Draft 테이블 생성 (zea_auth_sod_matrix_d.tabl.xml)
  - 외래키 제약조건 설정 (role1_id, role2_id, 공통코드 참조)
  - 유니크 제약조건 설정 (role1_id, role2_id)
  - 체크 제약조건 설정 (role1_id != role2_id)
  - _요구사항: 4.1, 4.2, 4.3, 4.5_

- [ ] 4.8 ZEA_AUTH_AUDIT_LOG 테이블 생성
  - DDL 파일 생성 (zea_auth_audit_log.tabl.xml)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 읽기 전용 설정
  - _요구사항: 6.1, 6.2, 6.3_

### Phase 3: 공통코드 시드 데이터 생성 (1일)

- [ ] 5. 공통코드 시드 데이터 생성
- [ ] 5.1 AUTH_ROLE_TYPE 코드 그룹 생성

  - SYSTEM (시스템 역할)
  - BUSINESS (업무 역할)
  - _요구사항: 1.1_

- [ ] 5.2 AUTH_SOD_GROUP 코드 그룹 생성

  - VIEWER, PREPARER, CONTROLLER, APPROVER
  - ACCOUNTANT, ADMIN, AUDITOR
  - _요구사항: 1.1, 4.1_

- [ ] 5.3 AUTH_DOMAIN 코드 그룹 생성

  - ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT
  - _요구사항: 1.1, 2.1_

- [ ] 5.4 AUTH_ORG_SCOPE 코드 그룹 생성

  - GLOBAL, COMPANY, DEPARTMENT, PROJECT, SELF
  - _요구사항: 1.1_

- [ ] 5.5 AUTH_OBJECT_TYPE 코드 그룹 생성

  - API, SCREEN, DATA, FUNCTION, REPORT, TRANSACTIONAL, APPROVAL, REPORTING, MASTER_DATA, AUDITING
  - _요구사항: 2.1_

- [ ] 5.6 AUTH_SECURITY_CLASS 코드 그룹 생성

  - PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
  - _요구사항: 2.1_

- [ ] 5.7 AUTH_PII_LEVEL 코드 그룹 생성

  - NONE, LOW, MEDIUM, HIGH
  - _요구사항: 2.1_

- [ ] 5.8 AUTH_ACTION_TYPE 코드 그룹 생성

  - READ, WRITE, DELETE, APPROVE, EXECUTE, ADMIN, REJECT, EXPORT, PRINT, ANALYZE
  - _요구사항: 2.3_

- [ ] 5.9 AUTH_RISK_LEVEL 코드 그룹 생성

  - LOW, MEDIUM, HIGH, CRITICAL
  - _요구사항: 2.3_

- [ ] 5.10 AUTH_AUDIT_LEVEL 코드 그룹 생성

  - NONE, BASIC, DETAILED, FULL
  - _요구사항: 2.3_

- [ ] 5.11 AUTH_APPROVAL_STATUS 코드 그룹 생성

  - PENDING, APPROVED, REJECTED, EXPIRED
  - _요구사항: 3.5_

- [ ] 5.12 AUTH_SOD_TYPE 코드 그룹 생성

  - CRITICAL, WARNING, INFORMATIONAL
  - _요구사항: 4.1_

- [ ] 5.13 AUTH_CHANGE_TYPE 코드 그룹 생성

  - ROLE_ASSIGN, ROLE_REVOKE, ROLE_UPDATE
  - PERMISSION_GRANT, SOD_OVERRIDE
  - _요구사항: 6.1_

- [ ] 5.14 AUTH_TARGET_TYPE 코드 그룹 생성

  - USER, ROLE, PERMISSION, SOD_RULE, SYSTEM_CONFIG
  - _요구사항: 6.1_

- [ ] 5.15 AUTH_SCOPE_TYPE 코드 그룹 생성 - **신규**

  - COMPANY, DEPARTMENT, PROJECT, COST_CENTER, BUDGET_TYPE
  - _요구사항: 3.2_

- [ ] 5.16 AUTH_ASSIGNMENT_TYPE 코드 그룹 생성 - **신규**

  - PERMANENT, TEMPORARY, EMERGENCY
  - _요구사항: 3.1_

- [ ] 5.17 AUTH_ASSIGNMENT_STATUS 코드 그룹 생성 - **신규**
  - ACTIVE, INACTIVE, SUSPENDED, EXPIRED
  - _요구사항: 3.1_

### Phase 4: CDS Views 생성 - 역할 관리 (2일)

- [ ] 6. 역할 관리 CDS Views 생성
- [ ] 6.1 ZI_EAAUTHROLE (Interface View) 생성

  - zea_auth_role 테이블 참조
  - Associations 정의 (공통코드, 부모 역할)
  - 관리 필드 포함
  - _요구사항: 1.1_

- [ ] 6.2 ZI_EAAUTHROLE_VH (Value Help View) 생성 - **신규**

  - ZI_EAAUTHROLE 참조
  - @Search.searchable 어노테이션 추가
  - WHERE is_active = 'X' 필터링
  - RoleCode, RoleNameKo, RoleDesc 검색 가능
  - _요구사항: 9.1_

- [ ] 6.3 ZR_EAAUTHROLE (Root View) 생성

  - ZI_EAAUTHROLE 참조
  - transactional_query 계약
  - Access Control 설정
  - _요구사항: 1.1_

- [ ] 6.4 ZC_EAAUTHROLE (Consumption View) 생성

  - ZR_EAAUTHROLE 프로젝션
  - Redirected Associations
  - Metadata Extensions 허용
  - _요구사항: 1.1_

- [ ] 6.5 ZC_EAAUTHROLE_VH (Consumption Value Help) 생성 - **신규**
  - ZI_EAAUTHROLE_VH 프로젝션
  - 한글 레이블 추가
  - _요구사항: 9.1_

### Phase 5: CDS Views 생성 - 권한 객체 관리 (2일)

- [ ] 7. 권한 객체 관리 CDS Views 생성
- [ ] 7.1 ZI_EAAUTHPERMOBJECT (Interface View) 생성

  - zea_auth_perm_object 테이블 참조
  - Associations 정의 (공통코드, 부모 객체, 작업)
  - 관리 필드 포함
  - _요구사항: 2.1_

- [ ] 7.2 ZI_EAAUTHPERMOBJECT_VH (Value Help View) 생성 - **신규**

  - ZI_EAAUTHPERMOBJECT 참조
  - @Search.searchable 어노테이션
  - WHERE is_active = 'Y' 필터링
  - ObjectCode, ObjectNameKo, Description 검색 가능
  - 도메인별 필터링 지원
  - _요구사항: 9.3_

- [ ] 7.3 ZI_EAAUTHPERMACTION (Interface View) 생성

  - zea_auth_perm_action 테이블 참조
  - Associations 정의 (공통코드, 부모 객체)
  - 관리 필드 포함
  - _요구사항: 2.3_

- [ ] 7.4 ZI_EAAUTHPERMACTION_VH (Value Help View) 생성 - **신규**

  - ZI_EAAUTHPERMACTION 참조
  - @Search.searchable 어노테이션
  - WHERE is_active = 'Y' 필터링
  - ActionCode, ActionNameKo 검색 가능
  - _요구사항: 9.3_

- [ ] 7.5 ZR_EAAUTHPERMOBJECT (Root View) 생성

  - ZI_EAAUTHPERMOBJECT 참조
  - Composition 정의 (\_Actions)
  - _요구사항: 2.1_

- [ ] 7.6 ZR_EAAUTHPERMACTION (Root View) 생성

  - ZI_EAAUTHPERMACTION 참조
  - 부모 객체 Association
  - _요구사항: 2.3_

- [ ] 7.7 ZC_EAAUTHPERMOBJECT (Consumption View) 생성

  - ZR_EAAUTHPERMOBJECT 프로젝션
  - Redirected Associations
  - Value Help 정의
  - _요구사항: 2.1_

- [ ] 7.8 ZC_EAAUTHPERMACTION (Consumption View) 생성

  - ZR_EAAUTHPERMACTION 프로젝션
  - Redirected Associations
  - _요구사항: 2.3_

- [ ] 7.9 ZC_EAAUTHPERMOBJECT_VH, ZC_EAAUTHPERMACTION_VH (Consumption VH) 생성 - **신규**
  - 한글 레이블 추가
  - _요구사항: 9.3_

### Phase 6: CDS Views 생성 - 사용자 역할 할당 (조직 모듈 통합) (3일)

- [ ] 8. 사용자 역할 할당 CDS Views 생성 - **주요 변경**
- [ ] 8.1 ZI_EAAUTHUSERROLE (Interface View) 생성

  - zea_auth_user_role 테이블 참조
  - **Associations 추가: \_Employee, \_AssignedBy, \_ApprovedBy (조직 모듈)**
  - Associations: \_Role, \_AssignmentType, \_Status, \_ApprovalStatus
  - **Associations 추가: \_Scopes (범위 제약)**
  - 관리 필드 포함
  - _요구사항: 3.1_
  - **의존성: 조직 모듈 ZI_ORGEMPLOYEE 완료 필요**

- [ ] 8.2 ZI_EAAUTHUSERSCOPE (Interface View) 생성 - **신규**

  - zea_auth_user_scope 테이블 참조
  - Associations: \_Assignment, \_Company, \_Department, \_ScopeType
  - _요구사항: 3.2_
  - **의존성: 조직 모듈 ZI_ORGCOMPANY, ZI_ORGDEPARTMENT 완료 필요**

- [ ] 8.3 ZR_EAAUTHUSERROLE (Root View) 생성

  - ZI_EAAUTHUSERROLE 참조
  - **조직 정보 필드 노출**: EmployeeCode, EmployeeName, CompanyName, DepartmentName 등
  - **Composition 추가**: \_Scopes
  - IsCurrentlyValid 계산 필드 추가
  - _요구사항: 3.1_

- [ ] 8.4 ZR_EAAUTHUSERSCOPE (Root View) 생성 - **신규**

  - ZI_EAAUTHUSERSCOPE 참조
  - 조직 정보 필드 노출: CompanyName, DepartmentName
  - _요구사항: 3.2_

- [ ] 8.5 ZC_EAAUTHUSERROLE (Consumption View) 생성

  - ZR_EAAUTHUSERROLE 프로젝션
  - **Value Help 정의: EmployeeId → ZC_ORGEMPLOYEE_VH (조직 모듈)**
  - **Value Help 정의: RoleId → ZC_EAAUTHROLE_VH**
  - Redirected Associations
  - _요구사항: 3.1_
  - **의존성: 조직 모듈 ZC_ORGEMPLOYEE_VH 완료 필요**

- [ ] 8.6 ZC_EAAUTHUSERSCOPE (Consumption View) 생성 - **신규**
  - ZR_EAAUTHUSERSCOPE 프로젝션
  - **Value Help 정의: CompanyId → ZC_ORGCOMPANY_VH**
  - **Value Help 정의: DepartmentId → ZC_ORGDEPARTMENT_VH**
  - Value Help 정의: ScopeType → ZC_EACODE_VH
  - _요구사항: 3.2_
  - **의존성: 조직 모듈 Value Help Views 완료 필요**

### Phase 7: CDS Views 생성 - 기타 엔티티 (2일)

- [ ] 9. 역할-권한 매핑 CDS Views 생성
- [ ] 9.1 ZI_EAAUTHROLEPERM (Interface View) 생성

  - zea_auth_role_perm 테이블 참조
  - Associations 정의 (역할, 객체, 작업)
  - _요구사항: 5.1_

- [ ] 9.2 ZR_EAAUTHROLEPERM (Root View) 생성

  - ZI_EAAUTHROLEPERM 참조
  - _요구사항: 5.1_

- [ ] 9.3 ZC_EAAUTHROLEPERM (Consumption View) 생성

  - ZR_EAAUTHROLEPERM 프로젝션
  - Value Help 정의
  - _요구사항: 5.1_

- [ ] 10. SOD 매트릭스 CDS Views 생성
- [ ] 10.1 ZI_EAAUTHSODMATRIX (Interface View) 생성

  - zea_auth_sod_matrix 테이블 참조
  - Associations 정의 (역할1, 역할2, 공통코드)
  - _요구사항: 4.1_

- [ ] 10.2 ZR_EAAUTHSODMATRIX (Root View) 생성

  - ZI_EAAUTHSODMATRIX 참조
  - _요구사항: 4.1_

- [ ] 10.3 ZC_EAAUTHSODMATRIX (Consumption View) 생성

  - ZR_EAAUTHSODMATRIX 프로젝션
  - _요구사항: 4.1_

- [ ] 11. 감사 로그 CDS Views 생성
- [ ] 11.1 ZI_EAAUTHAUDITLOG (Interface View) 생성

  - zea_auth_audit_log 테이블 참조
  - Associations 정의 (공통코드)
  - 읽기 전용
  - _요구사항: 6.1_

- [ ] 11.2 ZR_EAAUTHAUDITLOG (Root View) 생성

  - ZI_EAAUTHAUDITLOG 참조
  - 읽기 전용
  - _요구사항: 6.1_

- [ ] 11.3 ZC_EAAUTHAUDITLOG (Consumption View) 생성
  - ZR_EAAUTHAUDITLOG 프로젝션
  - _요구사항: 6.1_

### Phase 8: Behavior 구현 - 역할 관리 (2일)

- [ ] 12. 역할 관리 Behavior 구현
- [ ] 12.1 ZR_EAAUTHROLE Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - **Early Numbering 명시**
  - CRUD 작업 정의
  - **Side Effects 정의**: ParentRoleId → RoleLevel, RolePath
  - Validation 정의
  - Determination 정의
  - Mapping 정의
  - _요구사항: 1.2, 1.3, 1.4_

- [ ] 12.2 ZBP_R_EAAUTHROLE Behavior Implementation 생성

  - **earlynumbering_create 구현**: UUID 자동 생성
  - validateRoleCode 구현 (중복 검증)
  - validateSystemRole 구현 (시스템 역할 보호)
  - validateHierarchy 구현 (계층 검증, 순환 참조 방지)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - calculateHierarchy 구현 (role_level, role_path 자동 계산)
  - setDefaultValues 구현 (기본값 설정)
  - _요구사항: 1.2, 1.3, 1.4_

- [ ] 12.3 ZC_EAAUTHROLE Behavior Definition 생성
  - ZR_EAAUTHROLE 프로젝션
  - use draft 설정
  - _요구사항: 1.1_

### Phase 9: Behavior 구현 - 권한 객체 관리 (2일)

- [ ] 13. 권한 객체 관리 Behavior 구현
- [ ] 13.1 ZR_EAAUTHPERMOBJECT Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - **Early Numbering 명시**
  - CRUD 작업 정의
  - Composition (\_Actions) 정의
  - Validation 정의
  - Determination 정의
  - _요구사항: 2.1, 2.2, 2.5_

- [ ] 13.2 ZR_EAAUTHPERMACTION Behavior Definition 생성

  - Lock dependent by \_PermObject
  - Authorization dependent by \_PermObject
  - **Early Numbering 명시**
  - Update, Delete 작업 정의
  - Validation 정의
  - Determination 정의
  - _요구사항: 2.3, 2.4_

- [ ] 13.3 ZBP_R_EAAUTHPERMOBJECT Behavior Implementation 생성

  - **earlynumbering_create 구현**
  - validateObjectCode 구현 (중복 검증)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - calculateObjectPath 구현 (object_path 자동 계산)
  - setDefaultValues 구현 (기본값 설정)
  - _요구사항: 2.1, 2.2_

- [ ] 13.4 ZBP_R_EAAUTHPERMACTION Behavior Implementation 생성

  - **earlynumbering_create 구현**
  - validateActionCode 구현 (중복 검증)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - setApprovalRequired 구현 (고위험 작업 자동 설정)
  - setDefaultValues 구현 (기본값 설정)
  - _요구사항: 2.3, 2.4_

- [ ] 13.5 ZC_EAAUTHPERMOBJECT Behavior Definition 생성

  - ZR_EAAUTHPERMOBJECT 프로젝션
  - use draft 설정
  - _요구사항: 2.1_

- [ ] 13.6 ZC_EAAUTHPERMACTION Behavior Definition 생성
  - ZR_EAAUTHPERMACTION 프로젝션
  - _요구사항: 2.3_

### Phase 10: Behavior 구현 - 사용자 역할 할당 (조직 모듈 통합) (3일)

- [ ] 14. 사용자 역할 할당 Behavior 구현 - **주요 변경**
- [ ] 14.1 ZR_EAAUTHUSERROLE Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - **Early Numbering 명시**
  - CRUD 작업 정의
  - **Composition (\_Scopes) 정의**
  - Action 정의 (approve, reject)
  - **Side Effects 정의**:
    - RoleId → SODConflictMessage, SODCriticality
    - EmployeeId → EmployeeName, CompanyName, DepartmentName
    - approve/reject → entity UserRole
  - Validation 정의
  - Determination 정의
  - _요구사항: 3.1, 3.5, 4.1, 4.2, 4.3, 4.4_

- [ ] 14.2 ZR_EAAUTHUSERSCOPE Behavior Definition 생성 - **신규**

  - Lock dependent by \_Assignment
  - Authorization dependent by \_Assignment
  - **Early Numbering 명시**
  - Update, Delete 작업 정의
  - Validation 정의
  - Determination 정의
  - _요구사항: 3.2_

- [ ] 14.3 ZBP_R_EAAUTHUSERROLE Behavior Implementation 생성

  - **earlynumbering_create 구현**
  - **validateEmployeeExists 구현**: 조직 모듈에서 직원 존재 확인
  - **validateEmployeeActive 구현**: 직원 활성 상태 확인, 퇴사자 차단
  - validateSOD 구현 (CRITICAL SOD 위반 차단)
  - validateMaxRoles 구현 (최대 역할 수 검증)
  - validateDateRange 구현 (유효 기간 검증)
  - **setAssignedInfo 구현**: assigned_by, assigned_date 자동 설정
  - **checkEmployeeStatus 구현**: 직원 상태 확인
  - checkSODWarning 구현 (WARNING SOD 위반 시 승인 필요 설정)
  - **approve 구현**: 승인 Action, 권한 체크 후 승인 처리
  - **reject 구현**: 반려 Action, 권한 체크 후 반려 처리
  - _요구사항: 3.1, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4_
  - **의존성: 조직 모듈 ZI_ORGEMPLOYEE 완료 필요**

- [ ] 14.4 ZBP_R_EAAUTHUSERSCOPE Behavior Implementation 생성 - **신규**

  - **earlynumbering_create 구현**
  - **validateScopeReferences 구현**: scope_type별 필수 필드 검증
    - COMPANY: company_id 필수, 조직 모듈에서 존재 확인
    - DEPARTMENT: department_id 필수, 조직 모듈에서 존재 확인
  - validateScopeType 구현
  - setDefaultValues 구현
  - _요구사항: 3.2_
  - **의존성: 조직 모듈 ZI_ORGCOMPANY, ZI_ORGDEPARTMENT 완료 필요**

- [ ] 14.5 ZC_EAAUTHUSERROLE Behavior Definition 생성

  - ZR_EAAUTHUSERROLE 프로젝션
  - use draft 설정
  - _요구사항: 3.1_

- [ ] 14.6 ZC_EAAUTHUSERSCOPE Behavior Definition 생성 - **신규**
  - ZR_EAAUTHUSERSCOPE 프로젝션
  - _요구사항: 3.2_

### Phase 11: Behavior 구현 - 기타 엔티티 (2일)

- [ ] 15. SOD 매트릭스 Behavior 구현
- [ ] 15.1 ZR_EAAUTHSODMATRIX Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - **Early Numbering 명시**
  - CRUD 작업 정의
  - Validation 정의
  - _요구사항: 4.1, 4.6_

- [ ] 15.2 ZBP_R_EAAUTHSODMATRIX Behavior Implementation 생성

  - **earlynumbering_create 구현**
  - validateRolePair 구현 (역할 쌍 중복 검증, 자기 참조 방지)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - setDefaultValues 구현 (기본값 설정)
  - _요구사항: 4.1_

- [ ] 15.3 ZC_EAAUTHSODMATRIX Behavior Definition 생성

  - ZR_EAAUTHSODMATRIX 프로젝션
  - use draft 설정
  - _요구사항: 4.1_

- [ ] 16. 역할-권한 매핑 Behavior 구현
- [ ] 16.1 ZR_EAAUTHROLEPERM Behavior Definition 생성

  - Managed Scenario
  - **Early Numbering 명시**
  - CRUD 작업 정의
  - Validation 정의
  - _요구사항: 5.1, 5.5_

- [ ] 16.2 ZBP_R_EAAUTHROLEPERM Behavior Implementation 생성

  - **earlynumbering_create 구현**
  - validateUniqueness 구현 (역할-객체-작업 조합 유일성 검증)
  - validateInheritedPermission 구현 (상속된 권한 수정 방지)
  - setDefaultValues 구현 (기본값 설정)
  - _요구사항: 5.1, 5.5_

- [ ] 16.3 ZC_EAAUTHROLEPERM Behavior Definition 생성
  - ZR_EAAUTHROLEPERM 프로젝션
  - _요구사항: 5.1_

### Phase 12: 예산 모듈 통합 (3일)

- [ ] 17. 예산 도메인 권한 객체 시드 데이터 생성
- [ ] 17.1 예산 권한 객체 데이터 생성

  - BUD_PLANNING (예산 편성)
  - BUD_EXECUTION (예산 집행)
  - BUD_TRANSFER (예산 이체)
  - BUD_APPROVAL (예산 승인)
  - BUD_REPORT (예산 보고)
  - BUD_FORECAST (예산 예측)
  - BUD_CLOSE (예산 마감)
  - BUD_ROLLOVER (예산 이월)
  - BUD_ADMIN (예산 관리)
  - BUD_AUDIT (예산 감사)
  - _요구사항: 6.1_

- [ ] 17.2 예산 권한 액션 데이터 생성

  - 각 권한 객체별 액션 매핑
  - CREATE, READ, UPDATE, DELETE, APPROVE, REJECT, EXECUTE, EXPORT, PRINT, ANALYZE
  - _요구사항: 6.2_

- [ ] 17.3 표준 역할별 예산 권한 매핑 데이터 생성

  - System Administrator: BUD_ADMIN (ALL)
  - Finance Manager: 모든 예산 권한
  - Budget Manager: BUD_PLANNING, BUD_TRANSFER, BUD_REPORT, BUD_FORECAST
  - Department Manager: BUD_PLANNING, BUD_EXECUTION (부서 범위)
  - Project Manager: BUD_EXECUTION (프로젝트 범위)
  - Budget Analyst: BUD_PLANNING (READ), BUD_REPORT, BUD_FORECAST
  - Read-only User: 조회 권한만
  - Auditor: BUD_AUDIT, 모든 예산 권한 (READ)
  - _요구사항: 6.5_

- [ ] 18. 권한 체크 API 클래스 생성
- [ ] 18.1 ZCL_AUTH_BUDGET_CHECK 클래스 생성

  - 클래스 정의 (Public, Final)
  - Type 정의 (ty_auth_result, ty_auth_results)
  - 메소드 시그니처 정의
  - _요구사항: 6.3_

- [ ] 18.2 check_budget_approval_authority 메소드 구현

  - 입력: employee_id, budget_type, company_id, department_id, project_code, amount
  - 출력: is_authorized, auth_details
  - 로직: 역할 조회 → BUD_APPROVAL 권한 체크 → 범위 체크 → 감사 로그
  - _요구사항: 6.4_

- [ ] 18.3 check_budget_permission 메소드 구현

  - 입력: employee_id, perm_object_code, perm_action_code
  - 출력: is_authorized, auth_details
  - 로직: 권한 객체 + 액션 체크
  - _요구사항: 6.3_

- [ ] 18.4 check_sod_violation 메소드 구현

  - 입력: employee_id, new_role_id
  - 출력: has_conflict, conflicts
  - 로직: SOD Matrix 조회 및 충돌 감지
  - _요구사항: 6.3_

- [ ] 18.5 check_scope_access 메소드 구현

  - 입력: employee_id, scope_type, scope_value
  - 출력: has_access, scope_details
  - 로직: 범위 기반 권한 체크
  - _요구사항: 6.3_

- [ ] 18.6 Private 메소드 구현

  - get_active_user_roles
  - get_role_permissions
  - get_user_scopes
  - log_auth_check
  - _요구사항: 6.3_

- [ ] 18.7 Unit Test 작성
  - 승인 권한 있는 경우 테스트
  - 승인 권한 없는 경우 테스트
  - SOD 충돌 감지 테스트
  - _요구사항: 6.3_

### Phase 13: UI Annotations 생성 (2일)

- [ ] 19. UI Annotations 생성
- [ ] 19.1 ZC_EAAUTHROLE Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, 보안 설정, 관리 정보)
  - LineItem, Identification, SelectionField 정의
  - FieldGroup 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.1_

- [ ] 19.2 ZC_EAAUTHPERMOBJECT Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, 작업 목록, 관리 정보)
  - LineItem, Identification, SelectionField 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.3_

- [ ] 19.3 ZC_EAAUTHPERMACTION Metadata Extension 생성

  - LineItem 정의
  - Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.3_

- [ ] 19.4 ZC_EAAUTHUSERROLE Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, SOD 검증 결과, 범위 제약, 승인 정보)
  - LineItem, Identification, SelectionField 정의
  - FieldGroup 정의
  - Value Help 정의
  - **SOD 검증 결과 필드 추가** (SODConflictMessage, SODCriticality)
  - 한글 레이블 적용
  - _요구사항: 9.2_

- [ ] 19.5 ZC_EAAUTHUSERSCOPE Metadata Extension 생성 - **신규**

  - LineItem 정의
  - Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.2_

- [ ] 19.6 ZC_EAAUTHSODMATRIX Metadata Extension 생성

  - Header Info 정의
  - Facets 정의
  - LineItem, Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.2_

- [ ] 19.7 ZC_EAAUTHROLEPERM Metadata Extension 생성

  - Header Info 정의
  - Facets 정의
  - LineItem, Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - _요구사항: 9.1_

- [ ] 19.8 ZC_EAAUTHAUDITLOG Metadata Extension 생성
  - Header Info 정의
  - Facets 정의
  - LineItem, Identification, SelectionField 정의
  - 한글 레이블 적용
  - _요구사항: 9.4_

### Phase 14: Service Definition 및 Binding 생성 (1일)

- [ ] 20. Service Definition 및 Binding 생성
- [ ] 20.1 ZUI_EAAUTH_O4 Service Definition 생성

  - ZC_EAAUTHROLE 노출
  - ZC_EAAUTHPERMOBJECT 노출
  - ZC_EAAUTHPERMACTION 노출
  - ZC_EAAUTHUSERROLE 노출
  - **ZC_EAAUTHUSERSCOPE 노출** (신규)
  - ZC_EAAUTHROLEPERM 노출
  - ZC_EAAUTHSODMATRIX 노출
  - ZC_EAAUTHAUDITLOG 노출
  - **Value Help Views 노출** (신규):
    - ZC_EAAUTHROLE_VH
    - ZC_EAAUTHPERMOBJECT_VH
    - ZC_EAAUTHPERMACTION_VH
  - ZC_EACODE 노출 (공통코드)
  - **조직 모듈 Value Help 노출** (참조):
    - ZC_ORGEMPLOYEE_VH
    - ZC_ORGCOMPANY_VH
    - ZC_ORGDEPARTMENT_VH
  - _요구사항: 모든 요구사항_

- [ ] 20.2 ZUI_EAAUTH_04 Service Binding 생성
  - OData V4 - UI 타입
  - ZUI_EAAUTH_O4 Service Definition 참조
  - Publish 및 활성화
  - _요구사항: 모든 요구사항_

### Phase 15: 시드 데이터 생성 (2일)

- [ ] 21. 13개 표준 역할 시드 데이터 생성
- [ ] 21.1 시스템 역할 생성

  - SEC_ADMIN (보안 관리자)
  - SEC_VIEWER (보안 조회자)
  - AUDITOR (감사자)
  - _요구사항: 1.1_

- [ ] 21.2 예산 역할 생성

  - BUD_PREPARER (예산 작성자)
  - BUD_CONTROLLER (예산 통제자)
  - _요구사항: 1.1_

- [ ] 21.3 승인 역할 생성

  - APPR_LINE_MANAGER (라인 관리자)
  - APPR_EXECUTIVE (임원)
  - _요구사항: 1.1_

- [ ] 21.4 조직 역할 생성

  - ORG_ADMIN (조직 관리자)
  - ORG_EDITOR (조직 편집자)
  - ORG_VIEWER (조직 조회자)
  - _요구사항: 1.1_

- [ ] 21.5 회계 역할 생성

  - VCH_ACCOUNTANT (회계 담당자)
  - CRD_ADMIN (카드 관리자)
  - _요구사항: 1.1_

- [ ] 21.6 프로젝트 역할 생성

  - PM_PROJECT (프로젝트 관리자)
  - _요구사항: 1.1_

- [ ] 22. SOD 매트릭스 시드 데이터 생성
- [ ] 22.1 CRITICAL SOD 규칙 생성

  - BUD_PREPARER ↔ APPR_EXECUTIVE
  - VCH_ACCOUNTANT ↔ SEC_ADMIN
  - 기타 CRITICAL 규칙
  - _요구사항: 4.1, 4.2_

- [ ] 22.2 WARNING SOD 규칙 생성

  - SEC_VIEWER ↔ BUD_PREPARER
  - 기타 WARNING 규칙
  - _요구사항: 4.1, 4.3_

- [ ] 23. 권한 정책 시드 데이터 생성 (ZEA_SETTING 활용)
- [ ] 23.1 기본 정책 생성
  - MAX_ROLES_PER_USER: 2
  - SOD_VALIDATION_ENABLED: true
  - AUDIT_LOG_RETENTION_DAYS: 2555
  - EMERGENCY_ACCESS_MAX_HOURS: 4
  - MFA_REQUIRED_FOR_ADMIN: true
  - _요구사항: 8.1_

### Phase 16: 성능 최적화 및 보안 (2일)

- [ ] 24. 데이터베이스 인덱스 생성
- [ ] 24.1 ZEA_AUTH_USER_ROLE 인덱스 생성

  - idx1: (employee_id, approval_status, status)
  - idx2: (role_id, status)
  - idx3: (valid_from, valid_to, status)
  - _요구사항: 10.1_

- [ ] 24.2 ZEA_AUTH_USER_SCOPE 인덱스 생성 - **신규**

  - idx1: (assignment_id, scope_type, is_active)
  - idx2: (company_id, is_active)
  - idx3: (department_id, is_active)
  - _요구사항: 10.1_

- [ ] 24.3 ZEA_AUTH_ROLE_PERM 인덱스 생성

  - idx1: (role_id, is_active)
  - idx2: (object_id, action_id, is_active)
  - _요구사항: 10.1_

- [ ] 24.4 ZEA_AUTH_SOD_MATRIX 인덱스 생성

  - idx1: (role1_id, is_active)
  - idx2: (role2_id, is_active)
  - _요구사항: 10.1_

- [ ] 24.5 ZEA_AUTH_AUDIT_LOG 인덱스 생성

  - idx1: (changed_by, created_at DESC)
  - idx2: (change_type_code_id, created_at DESC)
  - idx3: (target_type_code_id, target_id)
  - _요구사항: 10.2_

- [ ] 25. DCL (Data Control Language) 정의
- [ ] 25.1 ZI_EAAUTHUSERROLE DCL 작성

  - System Administrator: 전체 접근
  - HR Manager: 전체 접근
  - Department Manager: 본인 부서 직원만
  - 본인 것만 조회
  - _요구사항: 11.4_

- [ ] 25.2 ZI_EAAUTHROLE DCL 작성
  - Admin/HR: 전체
  - 일반 사용자: 활성화된 역할만
  - _요구사항: 11.4_

### Phase 17: 에러 메시지 및 문서화 (1일)

- [ ] 26. 에러 메시지 클래스 생성
- [ ] 26.1 ZEA_AUTH 메시지 클래스 생성

  - 001: 역할 코드가 이미 존재합니다
  - 002: 시스템 역할은 수정할 수 없습니다
  - 003: 역할 계층은 최대 5단계까지 가능합니다
  - 004: 순환 참조가 발생합니다
  - 005: 유효하지 않은 코드입니다
  - 006: 직무 분리 원칙 위반
  - 007: 사용자당 최대 역할 수 초과
  - 008: 존재하지 않는 역할입니다
  - 009: 객체 코드가 이미 존재합니다
  - 010: 작업 코드가 이미 존재합니다
  - **011: 직원이 조직 모듈에 존재하지 않습니다** (신규)
  - **012: 퇴사자에게 역할을 할당할 수 없습니다** (신규)
  - **013: 범위 제약 필수 필드가 누락되었습니다** (신규)
  - **014: 조직 정보가 유효하지 않습니다** (신규)
  - _요구사항: 모든 요구사항_

- [ ] 27. 문서화
- [ ] 27.1 README.md 작성

  - 패키지 구조 설명
  - 설치 가이드
  - 사용 가이드
  - **조직 모듈 의존성 설명** (신규)
  - **예산 모듈 통합 가이드** (신규)
  - _요구사항: 모든 요구사항_

- [ ] 27.2 API 문서 작성
  - Service Definition 설명
  - Entity 설명
  - Action 설명
  - **권한 체크 API 사용 가이드** (신규)
  - _요구사항: 모든 요구사항_

### Phase 18: 테스트 및 검증 (2일)

- [ ] 28. 통합 테스트
- [ ] 28.1 역할 할당 흐름 테스트

  - 직원 검색 (조직 모듈 연동)
  - 역할 선택 (Value Help)
  - SOD 검증 (충돌 발생 시 경고)
  - 범위 제약 추가 (회사, 부서)
  - Draft 저장 및 Activate
  - 승인 워크플로우
  - 활성화 확인
  - _요구사항: 3.1, 4.1, 9.2_

- [ ] 28.2 예산 승인 권한 체크 테스트

  - 예산 편성안 생성
  - 승인 요청
  - 권한 있는 사용자로 승인 (성공)
  - 권한 없는 사용자로 승인 (실패)
  - _요구사항: 6.4_

- [ ] 28.3 범위 제약 테스트

  - 부서 관리자에게 본인 부서만 범위 할당
  - 타 부서 예산 접근 시도 (차단 확인)
  - 본인 부서 예산 접근 (허용 확인)
  - _요구사항: 3.2_

- [ ] 28.4 감사 로그 확인

  - 권한 체크 로그 기록 확인
  - 승인/반려 로그 확인
  - _요구사항: 6.1_

- [ ] 29. ABAP Unit Test 작성
- [ ] 29.1 ZCL_AUTH_BUDGET_CHECK Unit Test

  - check_budget_approval_authority 테스트
  - check_sod_violation 테스트
  - check_scope_access 테스트
  - _요구사항: 6.3_

- [ ] 29.2 Behavior Validation Unit Test

  - validateSOD 테스트
  - validateEmployeeExists 테스트
  - validateScopeReferences 테스트
  - _요구사항: 3.1, 3.2, 4.1_

- [ ] 30. 성능 테스트
- [ ] 30.1 권한 체크 성능 측정

  - 1000명 직원 대상 권한 조회 성능
  - 복잡한 범위 제약 조회 성능
  - 인덱스 효과 확인
  - _요구사항: 10.1_

- [ ] 30.2 Value Help 성능 측정
  - 10,000건 이상 데이터에서 검색 성능
  - @Search 어노테이션 효과 확인
  - _요구사항: 10.4_

## 의존성 매트릭스

| Phase        | 작업                             | 외부 의존성                                                                      |
| ------------ | -------------------------------- | -------------------------------------------------------------------------------- |
| Phase 1-3    | 기반 구조, 테이블, 공통코드      | 없음                                                                             |
| Phase 4-5    | CDS Views (역할, 권한 객체)      | 없음                                                                             |
| **Phase 6**  | **CDS Views (사용자 역할 할당)** | **조직 모듈: ZI_ORGEMPLOYEE, ZI_ORGCOMPANY, ZI_ORGDEPARTMENT, Value Help Views** |
| Phase 7      | CDS Views (기타)                 | 없음                                                                             |
| Phase 8-9    | Behavior (역할, 권한 객체)       | 없음                                                                             |
| **Phase 10** | **Behavior (사용자 역할 할당)**  | **조직 모듈: 직원 존재 확인, 활성 상태 확인**                                    |
| Phase 11     | Behavior (기타)                  | 없음                                                                             |
| **Phase 12** | **예산 모듈 통합**               | **예산 모듈: 요구사항 확정**                                                     |
| Phase 13-18  | UI, Service, 테스트              | 없음                                                                             |

## 개선사항 요약

본 작업 목록은 다음 개선사항을 통합하였습니다:

### High Priority 개선사항

1. **Value Help Views 구현** (Phase 4-5): 역할, 권한 객체, 작업 검색 지원
2. **조직 모듈 통합** (Phase 6, 10): employee_id UUID, 범위 제약 구조화
3. **예산 모듈 통합** (Phase 12): 권한 체크 API, 10개 권한 객체

### Medium Priority 개선사항

4. **Early Numbering** (Phase 8-11): UUID 자동 생성 전략 명시
5. **Side Effects** (Phase 10): SOD 검증, 승인/반려 자동 새로고침

### 추가 개선사항

6. **성능 최적화** (Phase 16): 데이터베이스 인덱스 5개 테이블
7. **보안 강화** (Phase 16): DCL 정의
8. **통합 테스트** (Phase 18): 조직/예산 모듈 연동 검증

---

## History Pattern Implementation

### Overview

The Authority module requires comprehensive history tracking for all authorization changes, role assignments, and security audits. This is critical for compliance and security investigations.

**Reference**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

### Entities Requiring History Tables

1. **ZEA_AUTH_ROLE** → **ZEA_AUTH_ROLE_HIST**
2. **ZEA_AUTH_OBJECT** → **ZEA_AUTH_OBJECT_HIST**
3. **ZEA_AUTH_ACTION** → **ZEA_AUTH_ACTION_HIST**
4. **ZEA_AUTH_USER_ROLE** → **ZEA_AUTH_USER_ROLE_HIST**
5. **ZEA_AUTH_SCOPE_RESTR** → **ZEA_AUTH_SCOPE_RESTR_HIST**
6. **ZEA_AUTH_SOD_RULE** → **ZEA_AUTH_SOD_RULE_HIST**
7. **ZEA_AUTH_SOD_VIOLATION** → **ZEA_AUTH_SOD_VIOLATION_HIST** (optional, already a log table)
8. **ZEA_AUTH_AUDIT_LOG** → No history needed (already an audit log)

### Implementation Tasks

- [ ] 19. Implement History Pattern for Authority Module

  - Create history tables for all authority entities
  - Implement Saver Class with save_modified method
  - Track security-critical changes with detailed audit trail
  - _Requirements: Security audit and compliance requirements_
  - _Reference: C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap_

#### 19.1 Role History

- [ ] 19.1.1 Create ZEA_AUTH_ROLE_HIST table

  - Include all fields from ZEA_AUTH_ROLE
  - Add history_uuid (PK), change_type ('C'/'U'/'D'/'A')
  - Add created_at, created_by for audit trail
  - Track role hierarchy changes (parent_role_id)
  - Reference: `common-module-rap/tasks-reorganized.md` - History 테이블 구조 템플릿

- [ ] 19.1.2 Implement Role Saver Class
  - Create lsc_zr_auth_role class inheriting from cl_abap_behavior_saver
  - Implement save_modified method for CREATE/UPDATE/DELETE
  - Track is_active status changes
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:441`

#### 19.2 Authorization Object History

- [ ] 19.2.1 Create ZEA_AUTH_OBJECT_HIST table

  - Include all fields from ZEA_AUTH_OBJECT
  - Add history fields
  - Track object hierarchy changes

- [ ] 19.2.2 Implement Object Saver Class
  - Create lsc_zr_auth_object class
  - Implement save_modified method

#### 19.3 Action History

- [ ] 19.3.1 Create ZEA_AUTH_ACTION_HIST table

  - Include all fields from ZEA_AUTH_ACTION
  - Add history fields

- [ ] 19.3.2 Implement Action Saver Class
  - Create lsc_zr_auth_action class
  - Implement save_modified method

#### 19.4 User Role Assignment History (Critical for Security)

- [ ] 19.4.1 Create ZEA_AUTH_USER_ROLE_HIST table

  - Include all fields from ZEA_AUTH_USER_ROLE
  - Add history fields
  - **Security Critical**: Track all role assignments/removals
  - Track assignment_type, assignment_status changes
  - Track validity period changes

- [ ] 19.4.2 Implement User Role Assignment Saver Class

  - Create lsc_zr_auth_user_role class
  - Implement save_modified method
  - **Special logging** for security-critical assignments

- [ ] 19.4.3 Implement Assignment Action History
  - Implement log_action_history helper method
  - Track ASSIGN, REVOKE, SUSPEND, REACTIVATE actions
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:405`

#### 19.5 Scope Restriction History

- [ ] 19.5.1 Create ZEA_AUTH_SCOPE_RESTR_HIST table

  - Include all fields from ZEA_AUTH_SCOPE_RESTR
  - Add history fields
  - Track scope_type and scope_value changes

- [ ] 19.5.2 Implement Scope Restriction Saver Class
  - Create lsc_zr_auth_scope_restr class
  - Implement save_modified method

#### 19.6 SOD Rule History

- [ ] 19.6.1 Create ZEA_AUTH_SOD_RULE_HIST table

  - Include all fields from ZEA_AUTH_SOD_RULE
  - Add history fields
  - Track conflicting_role changes

- [ ] 19.6.2 Implement SOD Rule Saver Class
  - Create lsc_zr_auth_sod_rule class
  - Implement save_modified method

### Special Considerations for Authority Module

**Security-Critical Change Tracking**:

User role assignments require enhanced logging with security context:

```abap
METHOD save_modified.
  " Enhanced logging for role assignments
  IF create-zrauthUserRole IS NOT INITIAL.
    READ ENTITIES OF zr_auth_user_role IN LOCAL MODE
      ENTITY zrauthUserRole
        ALL FIELDS
        WITH CORRESPONDING #( create-zrauthUserRole )
      RESULT DATA(lt_assignments).

    LOOP AT lt_assignments INTO DATA(ls_assignment).
      " Standard history record
      APPEND VALUE #(
        history_uuid      = cl_system_uuid=>create_uuid_x16_static( )
        user_role_id      = ls_assignment-userroleid
        change_type       = 'C'
        employee_id       = ls_assignment-employeeid
        role_id           = ls_assignment-roleid
        assignment_type   = ls_assignment-assignmenttype
        assignment_status = ls_assignment-assignmentstatus
        valid_from        = ls_assignment-validfrom
        valid_to          = ls_assignment-validto
        created_at        = lv_timestamp
        created_by        = sy-uname

        " Security context
        assigned_by       = sy-uname
        assignment_reason = ls_assignment-assignmentreason
        ip_address        = cl_abap_context_info=>get_user_ip_address( )
        terminal_id       = cl_abap_context_info=>get_user_terminal_id( )
      ) TO lt_history.

      " Also log to audit log for security monitoring
      INSERT zea_auth_audit_log FROM VALUE #(
        audit_uuid   = cl_system_uuid=>create_uuid_x16_static( )
        event_type   = 'ROLE_ASSIGNED'
        severity     = 'INFO'
        employee_id  = ls_assignment-employeeid
        role_code    = ls_assignment-roleid
        performed_by = sy-uname
        event_time   = utclong_current( )
        details      = |Role assigned: { ls_assignment-roleid }|
      ).
    ENDLOOP.
  ENDIF.
ENDMETHOD.
```

**SOD Violation Tracking**:

When SOD violations are detected, log the violation attempt:

```abap
METHOD check_sod_violation.
  " ... SOD check logic ...

  IF lv_violation_detected = abap_true.
    " Log violation in history
    INSERT zea_auth_sod_violation_hist FROM VALUE #(
      violation_uuid = cl_system_uuid=>create_uuid_x16_static( )
      employee_id    = iv_employee_id
      role1_id       = lv_role1
      role2_id       = lv_role2
      sod_rule_id    = ls_rule-sodruleid
      detected_at    = utclong_current( )
      detected_by    = sy-uname
      violation_status = 'DETECTED'
      " ...
    ).

    " Also log to audit log
    INSERT zea_auth_audit_log FROM VALUE #(
      event_type = 'SOD_VIOLATION'
      severity   = 'ERROR'
      " ...
    ).
  ENDIF.
ENDMETHOD.
```

### Business-Specific Action Tracking

**Role Actions**:
- ACTIVATE, DEACTIVATE
- INHERIT_FROM_PARENT (hierarchy changes)

**User Role Assignment Actions**:
- ASSIGN - Assign role to user
- REVOKE - Revoke role from user
- SUSPEND - Temporarily suspend role assignment
- REACTIVATE - Reactivate suspended role
- EXTEND_VALIDITY - Extend validity period
- RESTRICT_SCOPE - Add scope restriction

**SOD Actions**:
- DETECT_VIOLATION - SOD violation detected
- APPROVE_EXCEPTION - Approve SOD exception
- REJECT_EXCEPTION - Reject SOD exception

### History Pattern Guidelines

**Reference Document**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

**Key Principles for Authority Module**:

1. **Change Types**:
   - 'C' = Create
   - 'U' = Update
   - 'D' = Delete
   - 'A' = Action (role assignment, SOD approval, etc.)

2. **Security Context**:
   - Always log IP address and terminal ID for security events
   - Track assignment_reason for all role assignments
   - Log both to history table AND audit log for critical changes

3. **Dual Logging**:
   - History tables: Complete data snapshots
   - Audit log (ZEA_AUTH_AUDIT_LOG): Security event summary

### Testing Requirements

- [ ] 19.7 Test History Implementation
  - Test role CREATE/UPDATE/DELETE operations
  - Test user role assignment history tracking
  - Test SOD violation detection and logging
  - Test security context capture (IP, terminal)
  - Test dual logging (history + audit log)
  - Test action history (ASSIGN, REVOKE, SUSPEND, etc.)
  - Verify assignment reason and justification logging
  - Test performance with high-volume assignment changes

---

작성일: 2025-01-22 (최종 수정: 2025-10-23)
작성자: Kiro AI Assistant
버전: 2.1 (History Pattern 추가)
총 예상 기간: 20일 (4주)
