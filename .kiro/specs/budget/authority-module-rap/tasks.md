# 권한 모듈 구현 작업 목록 (SAP RAP)

## 개요

본 문서는 SAP RAP 기반 권한 모듈의 구현 작업을 단계별로 정의합니다.

각 작업은 SAP RAP 개발 순서에 따라 점진적으로 기능을 구축합니다.

## 작업 목록

- [ ] 1. 패키지 생성

  - ZEA_DMO_AUTH 패키지 생성 (상위: ZEA_DMO)
  - ZEA_AUTH 패키지 생성 (상위: ZEACCOUNTING)
  - 요구사항: 모든 요구사항

- [ ] 2. 도메인 생성 (ZEA_DMO_AUTH 패키지)
- [ ] 2.1 역할 관련 도메인 생성

  - ZE_AUTH_ROLE_CODE (CHAR 20)
  - ZE_AUTH_ROLE_NAME (CHAR 100)
  - ZE_AUTH_ROLE_DESC (CHAR 255)
  - ZE_AUTH_ROLE_LEVEL (INT1)
  - ZE_AUTH_ROLE_PATH (CHAR 500)
  - ZE_AUTH_SESSION_HOURS (INT2)
  - ZE_AUTH_RESTRICTIONS (CHAR 1000)
  - 요구사항: 1.1, 1.2, 1.5

- [ ] 2.2 권한 객체 관련 도메인 생성

  - ZE_AUTH_OBJECT_CODE (CHAR 50)
  - ZE_AUTH_OBJECT_NAME (CHAR 100)
  - ZE_AUTH_OBJECT_DESC (CHAR 255)
  - ZE_AUTH_OBJECT_LEVEL (INT1)
  - ZE_AUTH_OBJECT_PATH (CHAR 500)
  - ZE_AUTH_MODULE_NAME (CHAR 20)
  - 요구사항: 2.1, 2.2

- [ ] 2.3 권한 작업 관련 도메인 생성

  - ZE_AUTH_ACTION_CODE (CHAR 20)
  - ZE_AUTH_ACTION_NAME (CHAR 50)
  - ZE_AUTH_ACTION_DESC (CHAR 255)
  - ZE_AUTH_RATE_LIMIT (INT4)
  - ZE_AUTH_MAX_RECORDS (INT4)
  - 요구사항: 2.3

- [ ] 2.4 사용자 역할 할당 관련 도메인 생성

  - ZE_AUTH_USER_ID (CHAR 12)
  - ZE_AUTH_REASON (CHAR 255)
  - ZE_AUTH_SCOPE_RESTR (CHAR 2000)
  - 요구사항: 3.1, 3.2

- [ ] 2.5 SOD 및 감사 관련 도메인 생성

  - ZE_AUTH_PERM_COND (CHAR 2000)
  - ZE_AUTH_VIOLATION (CHAR 255)
  - ZE_AUTH_JUSTIFICATION (CHAR 500)
  - ZE_AUTH_DURATION (INT4)
  - ZE_AUTH_LOG_DATA (CHAR 5000)
  - 요구사항: 4.1, 5.2, 6.1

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
  - 요구사항: 1.1, 1.2, 1.5

- [ ] 3.2 권한 객체 관련 데이터 엘리먼트 생성

  - ZE_AUTH_OBJECT_CODE
  - ZE_AUTH_OBJECT_NAME_KO
  - ZE_AUTH_OBJECT_NAME_EN
  - ZE_AUTH_OBJECT_DESC
  - ZE_AUTH_OBJECT_LEVEL
  - ZE_AUTH_OBJECT_PATH
  - ZE_AUTH_MODULE_NAME
  - 요구사항: 2.1, 2.2

- [ ] 3.3 권한 작업 관련 데이터 엘리먼트 생성

  - ZE_AUTH_ACTION_CODE
  - ZE_AUTH_ACTION_NAME_KO
  - ZE_AUTH_ACTION_NAME_EN
  - ZE_AUTH_ACTION_DESC
  - ZE_AUTH_RATE_LIMIT
  - ZE_AUTH_MAX_RECORDS
  - 요구사항: 2.3

- [ ] 3.4 사용자 역할 할당 관련 데이터 엘리먼트 생성

  - ZE_AUTH_USER_ID
  - ZE_AUTH_ASSIGN_REASON
  - ZE_AUTH_SCOPE_RESTR
  - 요구사항: 3.1, 3.2

- [ ] 3.5 SOD 및 감사 관련 데이터 엘리먼트 생성

  - ZE_AUTH_PERM_COND
  - ZE_AUTH_VIOLATION
  - ZE_AUTH_JUSTIFICATION
  - ZE_AUTH_DURATION
  - ZE_AUTH_OLD_DATA
  - ZE_AUTH_NEW_DATA
  - ZE_AUTH_CHANGE_REASON
  - ZE_AUTH_APPROVAL_REASON
  - 요구사항: 4.1, 5.2, 6.1

- [ ] 4. 데이터베이스 테이블 생성 (ZEA_AUTH 패키지)
- [ ] 4.1 ZEA_AUTH_ROLE 테이블 생성

  - DDL 파일 생성 (zea_auth_role.ddls)
  - Draft 테이블 생성 (zea_auth_role_d.ddls)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 유니크 제약조건 설정 (role_code)
  - 요구사항: 1.1, 1.2, 1.3, 1.4, 1.5

- [ ] 4.2 ZEA_AUTH_PERM_OBJECT 테이블 생성

  - DDL 파일 생성 (zea_auth_perm_object.ddls)
  - Draft 테이블 생성 (zea_auth_perm_object_d.ddls)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 유니크 제약조건 설정 (object_code)
  - 요구사항: 2.1, 2.2

- [ ] 4.3 ZEA_AUTH_PERM_ACTION 테이블 생성

  - DDL 파일 생성 (zea_auth_perm_action.ddls)
  - Draft 테이블 생성 (zea_auth_perm_action_d.ddls)
  - 외래키 제약조건 설정 (object_id, 공통코드 참조)
  - 유니크 제약조건 설정 (object_id, action_code)
  - 요구사항: 2.3, 2.4

- [ ] 4.4 ZEA_AUTH_USER_ROLE 테이블 생성

  - DDL 파일 생성 (zea_auth_user_role.ddls)
  - Draft 테이블 생성 (zea_auth_user_role_d.ddls)
  - 외래키 제약조건 설정 (role_id, 공통코드 참조)
  - 유니크 제약조건 설정 (user_id, role_id)
  - 요구사항: 3.1, 3.2, 3.3, 3.4, 3.5

- [ ] 4.5 ZEA_AUTH_ROLE_PERM 테이블 생성

  - DDL 파일 생성 (zea_auth_role_perm.ddls)
  - 외래키 제약조건 설정 (role_id, object_id, action_id)
  - 유니크 제약조건 설정 (role_id, object_id, action_id)
  - 요구사항: 5.1, 5.2, 5.3, 5.4, 5.5

- [ ] 4.6 ZEA_AUTH_SOD_MATRIX 테이블 생성

  - DDL 파일 생성 (zea_auth_sod_matrix.ddls)
  - Draft 테이블 생성 (zea_auth_sod_matrix_d.ddls)
  - 외래키 제약조건 설정 (role1_id, role2_id, 공통코드 참조)
  - 유니크 제약조건 설정 (role1_id, role2_id)
  - 체크 제약조건 설정 (role1_id != role2_id)
  - 요구사항: 4.1, 4.2, 4.3, 4.5

- [ ] 4.7 ZEA_AUTH_AUDIT_LOG 테이블 생성

  - DDL 파일 생성 (zea_auth_audit_log.ddls)
  - 외래키 제약조건 설정 (공통코드 참조)
  - 읽기 전용 설정
  - 요구사항: 6.1, 6.2, 6.3

- [ ] 5. 공통코드 시드 데이터 생성
- [ ] 5.1 AUTH_ROLE_TYPE 코드 그룹 생성

  - SYSTEM (시스템 역할)
  - BUSINESS (업무 역할)
  - 요구사항: 1.1

- [ ] 5.2 AUTH_SOD_GROUP 코드 그룹 생성

  - VIEWER, PREPARER, CONTROLLER, APPROVER
  - ACCOUNTANT, ADMIN, AUDITOR
  - 요구사항: 1.1, 4.1

- [ ] 5.3 AUTH_DOMAIN 코드 그룹 생성

  - ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT
  - 요구사항: 1.1, 2.1

- [ ] 5.4 AUTH_ORG_SCOPE 코드 그룹 생성

  - GLOBAL, COMPANY, DEPARTMENT, PROJECT, SELF
  - 요구사항: 1.1

- [ ] 5.5 AUTH_OBJECT_TYPE 코드 그룹 생성

  - API, SCREEN, DATA, FUNCTION, REPORT
  - 요구사항: 2.1

- [ ] 5.6 AUTH_SECURITY_CLASS 코드 그룹 생성

  - PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
  - 요구사항: 2.1

- [ ] 5.7 AUTH_PII_LEVEL 코드 그룹 생성

  - NONE, LOW, MEDIUM, HIGH
  - 요구사항: 2.1

- [ ] 5.8 AUTH_ACTION_TYPE 코드 그룹 생성

  - READ, WRITE, DELETE, APPROVE, EXECUTE, ADMIN
  - 요구사항: 2.3

- [ ] 5.9 AUTH_RISK_LEVEL 코드 그룹 생성

  - LOW, MEDIUM, HIGH, CRITICAL
  - 요구사항: 2.3

- [ ] 5.10 AUTH_AUDIT_LEVEL 코드 그룹 생성

  - NONE, BASIC, DETAILED, FULL
  - 요구사항: 2.3

- [ ] 5.11 AUTH_APPROVAL_STATUS 코드 그룹 생성

  - PENDING, APPROVED, REJECTED, EXPIRED
  - 요구사항: 3.5

- [ ] 5.12 AUTH_SOD_TYPE 코드 그룹 생성

  - CRITICAL, WARNING, INFORMATIONAL
  - 요구사항: 4.1

- [ ] 5.13 AUTH_CHANGE_TYPE 코드 그룹 생성

  - ROLE_ASSIGN, ROLE_REVOKE, ROLE_UPDATE
  - PERMISSION_GRANT, SOD_OVERRIDE
  - 요구사항: 6.1

- [ ] 5.14 AUTH_TARGET_TYPE 코드 그룹 생성

  - USER, ROLE, PERMISSION, SOD_RULE, SYSTEM_CONFIG
  - 요구사항: 6.1

- [ ] 6. 역할 관리 CDS Views 생성
- [ ] 6.1 ZI_EAAUTHROLE (Interface View) 생성

  - zea_auth_role 테이블 참조
  - Associations 정의 (공통코드, 부모 역할)
  - 관리 필드 포함
  - 요구사항: 1.1

- [ ] 6.2 ZR_EAAUTHROLE (Root View) 생성

  - ZI_EAAUTHROLE 참조
  - transactional_query 계약
  - Access Control 설정
  - 요구사항: 1.1

- [ ] 6.3 ZC_EAAUTHROLE (Consumption View) 생성

  - ZR_EAAUTHROLE 프로젝션
  - Redirected Associations
  - Metadata Extensions 허용
  - 요구사항: 1.1

- [ ] 7. 역할 관리 Behavior 구현
- [ ] 7.1 ZR_EAAUTHROLE Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - CRUD 작업 정의
  - Validation 정의
  - Determination 정의
  - Mapping 정의
  - 요구사항: 1.2, 1.3, 1.4

- [ ] 7.2 ZBP_R_EAAUTHROLE Behavior Implementation 생성

  - validateRoleCode 구현 (중복 검증)
  - validateSystemRole 구현 (시스템 역할 보호)
  - validateHierarchy 구현 (계층 검증, 순환 참조 방지)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - calculateHierarchy 구현 (role_level, role_path 자동 계산)
  - setDefaultValues 구현 (기본값 설정)
  - 요구사항: 1.2, 1.3, 1.4

- [ ] 7.3 ZC_EAAUTHROLE Behavior Definition 생성

  - ZR_EAAUTHROLE 프로젝션
  - use draft 설정
  - 요구사항: 1.1

- [ ] 8. 권한 객체 관리 CDS Views 생성
- [ ] 8.1 ZI_EAAUTHPERMOBJECT (Interface View) 생성

  - zea_auth_perm_object 테이블 참조
  - Associations 정의 (공통코드, 부모 객체, 작업)
  - 관리 필드 포함
  - 요구사항: 2.1

- [ ] 8.2 ZI_EAAUTHPERMACTION (Interface View) 생성

  - zea_auth_perm_action 테이블 참조
  - Associations 정의 (공통코드, 부모 객체)
  - 관리 필드 포함
  - 요구사항: 2.3

- [ ] 8.3 ZR_EAAUTHPERMOBJECT (Root View) 생성

  - ZI_EAAUTHPERMOBJECT 참조
  - Composition 정의 (\_Actions)
  - 요구사항: 2.1

- [ ] 8.4 ZR_EAAUTHPERMACTION (Root View) 생성

  - ZI_EAAUTHPERMACTION 참조
  - 부모 객체 Association
  - 요구사항: 2.3

- [ ] 8.5 ZC_EAAUTHPERMOBJECT (Consumption View) 생성

  - ZR_EAAUTHPERMOBJECT 프로젝션
  - Redirected Associations
  - 요구사항: 2.1

- [ ] 8.6 ZC_EAAUTHPERMACTION (Consumption View) 생성

  - ZR_EAAUTHPERMACTION 프로젝션
  - Redirected Associations
  - 요구사항: 2.3

- [ ] 9. 권한 객체 관리 Behavior 구현
- [ ] 9.1 ZR_EAAUTHPERMOBJECT Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - CRUD 작업 정의
  - Composition (\_Actions) 정의
  - Validation 정의
  - Determination 정의
  - 요구사항: 2.1, 2.2, 2.5

- [ ] 9.2 ZR_EAAUTHPERMACTION Behavior Definition 생성

  - Lock dependent by \_PermObject
  - Authorization dependent by \_PermObject
  - Update, Delete 작업 정의
  - Validation 정의
  - Determination 정의
  - 요구사항: 2.3, 2.4

- [ ] 9.3 ZBP_R_EAAUTHPERMOBJECT Behavior Implementation 생성

  - validateObjectCode 구현 (중복 검증)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - calculateObjectPath 구현 (object_path 자동 계산)
  - setDefaultValues 구현 (기본값 설정)
  - 요구사항: 2.1, 2.2

- [ ] 9.4 ZBP_R_EAAUTHPERMACTION Behavior Implementation 생성

  - validateActionCode 구현 (중복 검증)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - setApprovalRequired 구현 (고위험 작업 자동 설정)
  - setDefaultValues 구현 (기본값 설정)
  - 요구사항: 2.3, 2.4

- [ ] 9.5 ZC_EAAUTHPERMOBJECT Behavior Definition 생성

  - ZR_EAAUTHPERMOBJECT 프로젝션
  - use draft 설정
  - 요구사항: 2.1

- [ ] 9.6 ZC_EAAUTHPERMACTION Behavior Definition 생성

  - ZR_EAAUTHPERMACTION 프로젝션
  - 요구사항: 2.3

- [ ] 10. 사용자 역할 할당 CDS Views 생성
- [ ] 10.1 ZI_EAAUTHUSERROLE (Interface View) 생성

  - zea_auth_user_role 테이블 참조
  - Associations 정의 (역할, 공통코드)
  - 관리 필드 포함
  - 요구사항: 3.1

- [ ] 10.2 ZR_EAAUTHUSERROLE (Root View) 생성

  - ZI_EAAUTHUSERROLE 참조
  - transactional_query 계약
  - 요구사항: 3.1

- [ ] 10.3 ZC_EAAUTHUSERROLE (Consumption View) 생성

  - ZR_EAAUTHUSERROLE 프로젝션
  - Redirected Associations
  - 요구사항: 3.1

- [ ] 11. 사용자 역할 할당 Behavior 구현
- [ ] 11.1 ZR_EAAUTHUSERROLE Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - CRUD 작업 정의
  - Action 정의 (approve, reject)
  - Validation 정의
  - Determination 정의
  - 요구사항: 3.1, 3.5, 4.1, 4.2, 4.3, 4.4

- [ ] 11.2 ZBP_R_EAAUTHUSERROLE Behavior Implementation 생성

  - validateSOD 구현 (CRITICAL SOD 위반 차단)
  - validateMaxRoles 구현 (최대 역할 수 검증)
  - validateRoleExists 구현 (역할 존재 확인)
  - setGrantedInfo 구현 (할당자, 할당 시간 자동 설정)
  - setEmergencyExpiry 구현 (긴급 권한 만료 시간 자동 설정)
  - checkSODWarning 구현 (WARNING SOD 위반 시 승인 필요 설정)
  - approve 구현 (승인 Action)
  - reject 구현 (거부 Action)
  - 요구사항: 3.1, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4

- [ ] 11.3 ZC_EAAUTHUSERROLE Behavior Definition 생성

  - ZR_EAAUTHUSERROLE 프로젝션
  - use draft 설정
  - 요구사항: 3.1

- [ ] 12. SOD 매트릭스 CDS Views 및 Behavior 구현
- [ ] 12.1 ZI_EAAUTHSODMATRIX (Interface View) 생성

  - zea_auth_sod_matrix 테이블 참조
  - Associations 정의 (역할1, 역할2, 공통코드)
  - 요구사항: 4.1

- [ ] 12.2 ZR_EAAUTHSODMATRIX (Root View) 생성

  - ZI_EAAUTHSODMATRIX 참조
  - 요구사항: 4.1

- [ ] 12.3 ZC_EAAUTHSODMATRIX (Consumption View) 생성

  - ZR_EAAUTHSODMATRIX 프로젝션
  - 요구사항: 4.1

- [ ] 12.4 ZR_EAAUTHSODMATRIX Behavior Definition 생성

  - Managed Scenario
  - Draft 지원
  - CRUD 작업 정의
  - Validation 정의
  - 요구사항: 4.1, 4.6

- [ ] 12.5 ZBP_R_EAAUTHSODMATRIX Behavior Implementation 생성

  - validateRolePair 구현 (역할 쌍 중복 검증, 자기 참조 방지)
  - validateCodeReferences 구현 (공통코드 존재 확인)
  - setDefaultValues 구현 (기본값 설정)
  - 요구사항: 4.1

- [ ] 12.6 ZC_EAAUTHSODMATRIX Behavior Definition 생성

  - ZR_EAAUTHSODMATRIX 프로젝션
  - use draft 설정
  - 요구사항: 4.1

- [ ] 13. 역할-권한 매핑 CDS Views 및 Behavior 구현
- [ ] 13.1 ZI_EAAUTHROLEPERM (Interface View) 생성

  - zea_auth_role_perm 테이블 참조
  - Associations 정의 (역할, 객체, 작업)
  - 요구사항: 5.1

- [ ] 13.2 ZR_EAAUTHROLEPERM (Root View) 생성

  - ZI_EAAUTHROLEPERM 참조
  - 요구사항: 5.1

- [ ] 13.3 ZC_EAAUTHROLEPERM (Consumption View) 생성

  - ZR_EAAUTHROLEPERM 프로젝션
  - 요구사항: 5.1

- [ ] 13.4 ZR_EAAUTHROLEPERM Behavior Definition 생성

  - Managed Scenario
  - CRUD 작업 정의
  - Validation 정의
  - 요구사항: 5.1, 5.5

- [ ] 13.5 ZBP_R_EAAUTHROLEPERM Behavior Implementation 생성

  - validateUniqueness 구현 (역할-객체-작업 조합 유일성 검증)
  - validateInheritedPermission 구현 (상속된 권한 수정 방지)
  - setDefaultValues 구현 (기본값 설정)
  - 요구사항: 5.1, 5.5

- [ ] 13.6 ZC_EAAUTHROLEPERM Behavior Definition 생성

  - ZR_EAAUTHROLEPERM 프로젝션
  - 요구사항: 5.1

- [ ] 14. 감사 로그 CDS Views 생성
- [ ] 14.1 ZI_EAAUTHAUDITLOG (Interface View) 생성

  - zea_auth_audit_log 테이블 참조
  - Associations 정의 (공통코드)
  - 읽기 전용
  - 요구사항: 6.1

- [ ] 14.2 ZR_EAAUTHAUDITLOG (Root View) 생성

  - ZI_EAAUTHAUDITLOG 참조
  - 읽기 전용
  - 요구사항: 6.1

- [ ] 14.3 ZC_EAAUTHAUDITLOG (Consumption View) 생성

  - ZR_EAAUTHAUDITLOG 프로젝션
  - 요구사항: 6.1

- [ ] 15. UI Annotations 생성
- [ ] 15.1 ZC_EAAUTHROLE Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, 보안 설정, 관리 정보)
  - LineItem, Identification, SelectionField 정의
  - FieldGroup 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.1

- [ ] 15.2 ZC_EAAUTHPERMOBJECT Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, 작업 목록, 관리 정보)
  - LineItem, Identification, SelectionField 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.3

- [ ] 15.3 ZC_EAAUTHPERMACTION Metadata Extension 생성

  - LineItem 정의
  - Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.3

- [ ] 15.4 ZC_EAAUTHUSERROLE Metadata Extension 생성

  - Header Info 정의
  - Facets 정의 (기본 정보, 범위 제한, 승인 정보)
  - LineItem, Identification, SelectionField 정의
  - FieldGroup 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.2

- [ ] 15.5 ZC_EAAUTHSODMATRIX Metadata Extension 생성

  - Header Info 정의
  - Facets 정의
  - LineItem, Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.2

- [ ] 15.6 ZC_EAAUTHROLEPERM Metadata Extension 생성

  - Header Info 정의
  - Facets 정의
  - LineItem, Identification 정의
  - Value Help 정의
  - 한글 레이블 적용
  - 요구사항: 8.1

- [ ] 15.7 ZC_EAAUTHAUDITLOG Metadata Extension 생성

  - Header Info 정의
  - Facets 정의
  - LineItem, Identification, SelectionField 정의
  - 한글 레이블 적용
  - 요구사항: 8.4

- [ ] 16. Service Definition 및 Binding 생성
- [ ] 16.1 ZUI_EAAUTH_O4 Service Definition 생성

  - ZC_EAAUTHROLE 노출
  - ZC_EAAUTHPERMOBJECT 노출
  - ZC_EAAUTHPERMACTION 노출
  - ZC_EAAUTHUSERROLE 노출
  - ZC_EAAUTHROLEPERM 노출
  - ZC_EAAUTHSODMATRIX 노출
  - ZC_EAAUTHAUDITLOG 노출
  - ZC_EACODE 노출 (공통코드)
  - 요구사항: 모든 요구사항

- [ ] 16.2 ZUI_EAAUTH_04 Service Binding 생성

  - OData V4 - UI 타입
  - ZUI_EAAUTH_O4 Service Definition 참조
  - Publish 및 활성화
  - 요구사항: 모든 요구사항

- [ ] 17. 13개 표준 역할 시드 데이터 생성
- [ ] 17.1 시스템 역할 생성

  - SEC_ADMIN (보안 관리자)
  - SEC_VIEWER (보안 조회자)
  - AUDITOR (감사자)
  - 요구사항: 1.1

- [ ] 17.2 예산 역할 생성

  - BUD_PREPARER (예산 작성자)
  - BUD_CONTROLLER (예산 통제자)
  - 요구사항: 1.1

- [ ] 17.3 승인 역할 생성

  - APPR_LINE_MANAGER (라인 관리자)
  - APPR_EXECUTIVE (임원)
  - 요구사항: 1.1

- [ ] 17.4 조직 역할 생성

  - ORG_ADMIN (조직 관리자)
  - ORG_EDITOR (조직 편집자)
  - ORG_VIEWER (조직 조회자)
  - 요구사항: 1.1

- [ ] 17.5 회계 역할 생성

  - VCH_ACCOUNTANT (회계 담당자)
  - CRD_ADMIN (카드 관리자)
  - 요구사항: 1.1

- [ ] 17.6 프로젝트 역할 생성

  - PM_PROJECT (프로젝트 관리자)
  - 요구사항: 1.1

- [ ] 18. SOD 매트릭스 시드 데이터 생성
- [ ] 18.1 CRITICAL SOD 규칙 생성

  - BUD_PREPARER ↔ APPR_EXECUTIVE
  - VCH_ACCOUNTANT ↔ SEC_ADMIN
  - 기타 CRITICAL 규칙
  - 요구사항: 4.1, 4.2

- [ ] 18.2 WARNING SOD 규칙 생성

  - SEC_VIEWER ↔ BUD_PREPARER
  - 기타 WARNING 규칙
  - 요구사항: 4.1, 4.3

- [ ] 19. 권한 정책 시드 데이터 생성 (ZEA_SETTING 활용)
- [ ] 19.1 기본 정책 생성

  - MAX_ROLES_PER_USER: 2
  - SOD_VALIDATION_ENABLED: true
  - AUDIT_LOG_RETENTION_DAYS: 2555
  - EMERGENCY_ACCESS_MAX_HOURS: 4
  - MFA_REQUIRED_FOR_ADMIN: true
  - 요구사항: 7.1

- [ ] 20. 에러 메시지 클래스 생성
- [ ] 20.1 ZEA_AUTH 메시지 클래스 생성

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
  - 요구사항: 모든 요구사항

- [ ] 21. 문서화
- [ ] 21.1 README.md 작성

  - 패키지 구조 설명
  - 설치 가이드
  - 사용 가이드
  - 요구사항: 모든 요구사항

- [ ] 21.2 API 문서 작성
  - Service Definition 설명
  - Entity 설명
  - Action 설명
  - 요구사항: 모든 요구사항

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.0.0
