# Implementation Plan

## 개요

이 구현 계획은 SAP RAP 조직모듈의 요구사항과 설계를 바탕으로 단계별 개발 태스크를 정의합니다. 각 태스크는 SAP RAP 표준 아키텍처를 따르며, ADT(ABAP Development Tools)를 사용한 개발 프로세스를 기반으로 합니다.

## 구현 태스크

-[ ] 0/ 사전작업

- [ ] 0.1.1 ZEA_DMO_ORG 패키지 생성 (Org Domin & DataElement Manage Module)

  - Package Type: Development
  - Description: 조직모듈 도메인 및 데이터 엘리먼트 관리 패키지
  - Superpackage: ZEA_DMO

  - [ ] 0.1.2 ZEA_ORG 패키지 생성 (Org Manage Module)
  - Package Type: Development
  - Description: 조직모듈 관리 패키지
  - Superpackage: ZEACCOUNTING

- [ ] 1. 도메인 및 데이터 엘리먼트 생성 (Package : ZEA_DMO_ORG)

  - 조직 관련 도메인 정의
  - 데이터 엘리먼트 생성 (한글 레이블 포함)
  - _요구사항: 11.5_

- [ ] 1.1 조직 관련 도메인 생성

  - ZE_COMPANY_CODE (회사 코드, CHAR 10)
  - ZE_COMPANY_NAME (회사명, CHAR 100)
  - ZE_BUSINESS_NUMBER (사업자등록번호, CHAR 12)
  - ZE_DEPT_CODE (부서 코드, CHAR 20)
  - ZE_DEPT_NAME (부서명, CHAR 100)
  - ZE_DEPT_LEVEL (부서 레벨, INT1, 1-10)
  - ZE_DEPT_PATH (부서 경로, CHAR 500)
  - ZE_EMPLOYEE_CODE (직원 코드, CHAR 20)
  - ZE_PERSON_NAME (인명, CHAR 50)
  - ZE_EMAIL (이메일, CHAR 100)
  - ZE_PHONE (전화번호, CHAR 20)
  - ZE_POSITION_CODE (직급 코드, CHAR 20)
  - ZE_JOB_TITLE (직책, CHAR 50)
  - ZE_DATE (날짜, DATS)
  - ZE_ADDRESS (주소, CHAR 200)
  - ZE_ENTITY_TYPE (엔티티 타입, CHAR 10, 고정값: COMPANY/DEPT/EMPLOYEE)
  - ZE_CHANGE_TYPE (변경 유형, CHAR 10, 고정값: CREATE/UPDATE/DELETE)
  - ZE_FIELD_NAME (필드명, CHAR 30)
  - ZE_FIELD_VALUE (필드값, CHAR 500)
  - _요구사항: 11.5_

- [ ] 1.2 데이터 엘리먼트 생성

  - 모든 도메인에 대응하는 데이터 엘리먼트 생성
  - 필드 레이블 한글로 정의 (SCRTEXT_S/M/L)
  - 검색 도움말 연결 (필요 시)
  - _요구사항: 11.5_

- [ ] 2. 데이터베이스 테이블 생성 (Package : ZEA_ORG)

  - 조직 관련 테이블 생성
  - Draft 테이블 생성
  - Foreign Key 설정
  - _요구사항: 1.1, 2.1, 3.1, 4.1, 6.1_

- [ ] 2.1 회사 테이블 생성

  - ZEA_ORG_COMPANY (Active 테이블)
  - ZEA_ORG_COMPANY_D (Draft 테이블)
  - Unique Key: company_code
  - 관리 필드 포함 (created_by, created_at, last_changed_by, last_changed_at, local_last_changed_at)
  - _요구사항: 1.1, 1.2_

- [ ] 2.2 부서 테이블 생성

  - ZEA_ORG_DEPARTMENT (Active 테이블)
  - ZEA_ORG_DEPARTMENT_D (Draft 테이블)
  - Foreign Key: company_id → zea_org_company
  - Foreign Key: parent_id → zea_org_department (자기 참조)
  - Unique Key: company_id + dept_code
  - _요구사항: 2.1, 2.2_

- [ ] 2.3 직원 테이블 생성

  - ZEA_ORG_EMPLOYEE (Active 테이블)
  - ZEA_ORG_EMPLOYEE_D (Draft 테이블)
  - Unique Key: employee_code
  - Unique Key: email
  - _요구사항: 3.1, 3.2, 3.3_

- [ ] 2.4 직원 부서 소속 테이블 생성

  - ZEA_ORG_EMP_DEPT (Active 테이블)
  - Foreign Key: employee_id → zea_org_employee
  - Foreign Key: department_id → zea_org_department
  - _요구사항: 4.1, 4.2, 4.3_

- [ ] 2.5 조직 변경 이력 테이블 생성

  - ZEA_ORG_HISTORY (Append Only 테이블)
  - dataMaintenance: #NOT_ALLOWED 설정
  - _요구사항: 6.1, 6.2, 6.3, 6.4_

- [ ] 3. Interface View 생성

  - 데이터베이스 테이블과 1:1 매핑
  - Semantics 어노테이션 정의
  - _요구사항: 11.1_

- [ ] 3.1 회사 Interface View 생성

  - ZI_ORGCOMPANY
  - 필드명 변환 (snake_case → PascalCase)
  - @Semantics 어노테이션 (createdBy, createdAt, lastChangedBy, lastChangedAt)
  - _요구사항: 11.1_

- [ ] 3.2 부서 Interface View 생성

  - ZI_ORGDEPARTMENT
  - 필드명 변환
  - @Semantics 어노테이션
  - _요구사항: 11.1_

- [ ] 3.3 직원 Interface View 생성

  - ZI_ORGEMPLOYEE
  - 필드명 변환
  - @Semantics 어노테이션
  - _요구사항: 11.1_

- [ ] 3.4 직원 부서 소속 Interface View 생성

  - ZI_ORGEMPDEPT
  - 필드명 변환
  - @Semantics 어노테이션
  - _요구사항: 11.1_

- [ ] 4. Root View 및 Behavior Definition 생성 (ADT Generate)

  - ADT Generate ABAP Repository Objects 실행
  - Root View, Consumption View, Behavior Definition 자동 생성
  - _요구사항: 11.1, 11.2, 11.6_

- [ ] 4.1 회사 RAP 객체 생성

  - ADT Generate 실행 (ZEA_ORG_COMPANY 테이블 선택)
  - 자동 생성 파일:
    - ZR_ORGCOMPANY (Root View)
    - ZC_ORGCOMPANY (Consumption View)
    - ZR_ORGCOMPANY.bdef (Behavior Definition) - `early numbering` 추가
    - ZC_ORGCOMPANY.bdef (Projection Behavior)
    - ZBP_R_ORGCOMPANY (Behavior Implementation)
    - ZBP_C_ORGCOMPANY (Projection Behavior Implementation)
    - ZC_ORGCOMPANY.ddlx (Metadata Extension)
    - ZUI_ORGCOMPANY_O4 (Service Definition)
    - ZUI_ORGCOMPANY_O4 (Service Binding)
  - _요구사항: 11.1, 11.2, 11.6_

- [ ] 4.2 부서 RAP 객체 생성

  - ADT Generate 실행 (ZEA_ORG_DEPARTMENT 테이블 선택)
  - 자동 생성 파일 (회사와 동일 패턴)
  - _요구사항: 11.1, 11.2_

- [ ] 4.3 직원 RAP 객체 생성

  - ADT Generate 실행 (ZEA_ORG_EMPLOYEE 테이블 선택)
  - 자동 생성 파일 (회사와 동일 패턴)
  - _요구사항: 11.1, 11.2_

- [ ] 4.4 직원 부서 소속 RAP 객체 생성

  - ADT Generate 실행 (ZEA_ORG_EMP_DEPT 테이블 선택)
  - 자동 생성 파일 (회사와 동일 패턴)
  - _요구사항: 11.1, 11.2_

- [ ] 5. Root View 수정 (Interface View 참조)

  - ADT 자동 생성된 Root View를 Interface View 참조로 수정
  - Association 정의
  - Composition 정의
  - _요구사항: 11.1_

- [ ] 5.1 회사 Root View 수정

  - ZR_ORGCOMPANY를 ZI_ORGCOMPANY 참조로 변경
  - Composition [0..*] of ZR_ORGDEPARTMENT as \_Departments 추가
  - _요구사항: 11.1_

- [ ] 5.2 부서 Root View 수정

  - ZR_ORGDEPARTMENT를 ZI_ORGDEPARTMENT 참조로 변경
  - Association to parent ZR_ORGCOMPANY as \_Company 추가
  - Association [0..1] to ZR_ORGDEPARTMENT as \_ParentDept 추가
  - Association [0..*] to ZR_ORGDEPARTMENT as \_ChildDepts 추가
  - Association [0..1] to ZR_ORGEMPLOYEE as \_Manager 추가
  - Composition [0..*] of ZR_ORGEMPDEPT as \_Assignments 추가
  - _요구사항: 11.1, 2.2_

- [ ] 5.3 직원 Root View 수정

  - ZR_ORGEMPLOYEE를 ZI_ORGEMPLOYEE 참조로 변경
  - Composition [0..*] of ZR_ORGEMPDEPT as \_Assignments 추가
  - _요구사항: 11.1_

- [ ] 5.4 직원 부서 소속 Root View 수정

  - ZR_ORGEMPDEPT를 ZI_ORGEMPDEPT 참조로 변경
  - Association to parent ZR_ORGEMPLOYEE as \_Employee 추가
  - Association [1..1] to ZR_ORGDEPARTMENT as \_Department 추가
  - _요구사항: 11.1_

- [ ] 6. Consumption View 수정

  - @Search 어노테이션 추가
  - "redirected to" 구문으로 연관관계 리디렉션
  - _요구사항: 11.1_

- [ ] 6.1 회사 Consumption View 수정

  - @Search.searchable: true 추가
  - CompanyCode, CompanyName에 @Search.defaultSearchElement 추가
  - \_Departments : redirected to composition child ZC_ORGDEPARTMENT
  - _요구사항: 11.1_

- [ ] 6.2 부서 Consumption View 수정

  - @Search.searchable: true 추가
  - DeptCode, DeptName에 @Search.defaultSearchElement 추가
  - 모든 Association을 redirected to로 변경
  - _요구사항: 11.1_

- [ ] 6.3 직원 Consumption View 수정

  - @Search.searchable: true 추가
  - EmployeeCode, EmployeeName, Email에 @Search.defaultSearchElement 추가
  - \_Assignments : redirected to composition child ZC_ORGEMPDEPT
  - _요구사항: 11.1_

- [ ] 6.4 직원 부서 소속 Consumption View 수정

  - 모든 Association을 redirected to로 변경
  - _요구사항: 11.1_

- [ ] 7. Behavior Definition 수정

  - Validation, Determination, Action 추가
  - Field 속성 정의 (readonly, mandatory)
  - Draft 기능 설정
  - _요구사항: 11.2, 11.3_

- [ ] 7.1 회사 Behavior Definition 수정

  - `early numbering` 키워드 추가
  - Field (readonly): CompanyId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt
  - Field (mandatory): CompanyCode, CompanyName, IsActive
  - Validation: validateCompanyCode, validateBusinessNumber, checkDepartmentsBeforeDelete
  - Determination: setDefaultValues (timing: `on save`), logChanges
  - Action: activate, deactivate
  - Draft 기능 활성화
  - Association \_Departments { create; with draft; }
  - _요구사항: 1.1, 1.2, 1.3, 11.2, 11.6_

- [ ] 7.2 부서 Behavior Definition 수정

  - Field (readonly): DepartmentId, CompanyId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt
  - Field (mandatory): DeptCode, DeptName, DeptLevel, IsActive
  - Validation: validateDeptCode, validateParentDept, validateDeptLevel, checkCircularReference, checkChildrenBeforeDelete
  - Determination: setDefaultValues, calculateDeptLevel, updateDeptPath, logChanges
  - Action: moveDepartment, activate, deactivate
  - Side Effects: `action moveDepartment affects entity Department`, `field ParentId affects field DeptLevel, field DeptPath`
  - Lock dependent by \_Company
  - Authorization dependent by \_Company
  - _요구사항: 2.1, 2.2, 2.3, 2.4, 2.5, 11.2, 13.1, 13.2_

- [ ] 7.3 직원 Behavior Definition 수정

  - `early numbering` 키워드 추가
  - Field (readonly): EmployeeId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt
  - Field (mandatory): EmployeeName, Email, HireDate, IsActive
  - Validation: validateEmployeeCode, validateEmail, validateResignDate
  - Determination: setDefaultValues (timing: `on save`), logChanges
  - Action: activate, deactivate
  - Draft 기능 활성화
  - Association \_Assignments { create; with draft; }
  - _요구사항: 3.1, 3.2, 3.3, 3.4, 3.5, 11.2, 11.6_

- [ ] 7.4 직원 부서 소속 Behavior Definition 수정

  - Field (readonly): AssignmentId, EmployeeId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt
  - Field (mandatory): DepartmentId, StartDate, IsActive
  - Validation: validatePrimaryAssignment, validatePeriod, checkPeriodOverlap
  - Determination: setDefaultValues, managePrimaryAssignment
  - Side Effects: `field IsPrimary affects entity Assignment`
  - Lock dependent by \_Employee
  - Authorization dependent by \_Employee
  - _요구사항: 4.1, 4.2, 4.3, 4.4, 4.5, 11.2, 13.3, 13.4_

- [ ] 8. Behavior Implementation 구현 (회사)

  - Validation 로직 구현
  - Determination 로직 구현
  - Action 로직 구현
  - _요구사항: 1.1, 1.2, 1.3, 11.3, 11.4_

- [ ] 8.1 회사 Validation 구현

  - validateCompanyCode: 회사 코드 중복 검증
  - validateBusinessNumber: 사업자등록번호 형식 검증 (XXX-XX-XXXXX)
  - checkDepartmentsBeforeDelete: 하위 부서 존재 시 삭제 방지
  - 에러 메시지 한글로 작성
  - failed와 reported 테이블 모두에 에러 보고
  - _요구사항: 1.1, 1.3, 1.4, 11.4_

- [ ] 8.2 회사 Determination 구현

  - setDefaultValues: UUID 생성, IsActive 기본값 'Y' 설정
  - logChanges: 변경 이력을 ZEA_ORG_HISTORY에 기록
  - IN LOCAL MODE 사용
  - _요구사항: 1.2, 1.5, 11.3_

- [ ] 8.3 회사 Action 구현

  - activate: IsActive를 'Y'로 변경
  - deactivate: IsActive를 'N'으로 변경
  - _요구사항: 1.1_

- [ ] 9. Behavior Implementation 구현 (부서)

  - Validation 로직 구현
  - Determination 로직 구현
  - Action 로직 구현
  - _요구사항: 2.1, 2.2, 2.3, 2.4, 2.5, 11.3, 11.4_

- [ ] 9.1 부서 Validation 구현

  - validateDeptCode: 부서 코드 중복 검증 (회사 내)
  - validateParentDept: 상위 부서 유효성 검증
  - validateDeptLevel: 최대 10레벨 검증
  - checkCircularReference: 순환 참조 방지 (재귀 알고리즘)
  - checkChildrenBeforeDelete: 하위 부서 존재 시 삭제 방지
  - 에러 메시지 한글로 작성
  - _요구사항: 2.1, 2.2, 2.3, 2.5, 11.4_

- [ ] 9.2 부서 Determination 구현

  - setDefaultValues: UUID 생성, IsActive 기본값 'Y' 설정
  - calculateDeptLevel: 부서 레벨 자동 계산 (상위 부서 레벨 + 1)
  - updateDeptPath: 부서 경로 자동 업데이트 (상위 경로 + 현재 코드)
  - logChanges: 변경 이력 기록
  - IN LOCAL MODE 사용
  - _요구사항: 2.2, 2.4, 11.3_

- [ ] 9.3 부서 Action 구현

  - moveDepartment: 부서 이동 (순환 참조 검증, 하위 부서 경로 업데이트)
  - activate: IsActive를 'Y'로 변경
  - deactivate: IsActive를 'N'으로 변경
  - _요구사항: 2.2, 2.4, 9.1, 9.2, 9.3, 9.4_

- [ ] 10. Behavior Implementation 구현 (직원)

  - Validation 로직 구현
  - Determination 로직 구현
  - Action 로직 구현
  - _요구사항: 3.1, 3.2, 3.3, 3.4, 3.5, 11.3, 11.4_

- [ ] 10.1 직원 Validation 구현

  - validateEmployeeCode: 직원 코드 중복 검증
  - validateEmail: 이메일 형식 및 중복 검증
  - validateResignDate: 퇴사일이 입사일 이후인지 검증
  - 에러 메시지 한글로 작성
  - _요구사항: 3.1, 3.2, 3.3, 3.4, 3.5, 11.4_

- [ ] 10.2 직원 Determination 구현

  - setDefaultValues: UUID 생성, IsActive 기본값 'Y' 설정
  - logChanges: 변경 이력 기록
  - IN LOCAL MODE 사용
  - _요구사항: 3.4, 11.3_

- [ ] 10.3 직원 Action 구현

  - activate: IsActive를 'Y'로 변경
  - deactivate: IsActive를 'N'으로 변경 (논리 삭제)
  - _요구사항: 3.5_

- [ ] 11. Behavior Implementation 구현 (직원 부서 소속)

  - Validation 로직 구현
  - Determination 로직 구현
  - _요구사항: 4.1, 4.2, 4.3, 4.4, 4.5, 11.3, 11.4_

- [ ] 11.1 직원 부서 소속 Validation 구현

  - validatePrimaryAssignment: 최소 하나의 주 소속 보장
  - validatePeriod: 종료일이 시작일 이후인지 검증
  - checkPeriodOverlap: 소속 기간 중복 방지
  - 에러 메시지 한글로 작성
  - _요구사항: 4.1, 4.3, 4.5, 11.4_

- [ ] 11.2 직원 부서 소속 Determination 구현

  - setDefaultValues: UUID 생성, IsActive 기본값 'Y' 설정
  - managePrimaryAssignment: 주 소속 변경 시 기존 주 소속 자동 해제
  - IN LOCAL MODE 사용
  - _요구사항: 4.2, 11.3_

- [ ] 12. Metadata Extension 개선

  - 한글 레이블 추가
  - UI 어노테이션 정의
  - Facet 구성
  - _요구사항: 8.1, 8.2, 8.3, 8.4, 11.5_

- [ ] 12.1 회사 Metadata Extension 개선

  - @Metadata.layer: #CORE
  - headerInfo 정의 (typeName: '회사', title: CompanyName)
  - Facet: GeneralInfo (기본 정보), Departments (부서 목록)
  - LineItem: CompanyCode, CompanyName, CompanyNameEn, IsActive
  - Identification: 모든 필드
  - SelectionField: CompanyCode, CompanyName, IsActive
  - 모든 필드에 한글 레이블 추가
  - _요구사항: 8.1, 8.2, 11.5_

- [ ] 12.2 부서 Metadata Extension 개선

  - headerInfo 정의 (typeName: '부서', title: DeptName)
  - Facet: GeneralInfo (기본 정보), Hierarchy (계층 정보), Assignments (소속 직원)
  - LineItem: DeptCode, DeptName, DeptLevel, DeptPath, ManagerId, IsActive
  - Tree Table 지원을 위한 어노테이션
  - 모든 필드에 한글 레이블 추가
  - _요구사항: 8.3, 11.5_

- [ ] 12.3 직원 Metadata Extension 개선

  - headerInfo 정의 (typeName: '직원', title: EmployeeName)
  - Facet: GeneralInfo (기본 정보), Assignments (부서 소속)
  - LineItem: EmployeeCode, EmployeeName, Email, Phone, HireDate, PositionCode, IsActive
  - 모든 필드에 한글 레이블 추가
  - _요구사항: 8.4, 11.5_

- [ ] 12.4 직원 부서 소속 Metadata Extension 개선

  - headerInfo 정의 (typeName: '부서 소속')
  - LineItem: DepartmentId, IsPrimary, StartDate, EndDate, IsActive
  - 모든 필드에 한글 레이블 추가
  - _요구사항: 11.5_

- [ ] 13. Service Definition 및 Binding 생성

  - 통합 서비스 정의
  - OData V4 Service Binding
  - _요구사항: 8.1, 8.2, 8.3, 8.4_

- [ ] 13.1 통합 Service Definition 생성

  - ZUI_ORG_O4 서비스 정의
  - expose ZC_ORGCOMPANY as Company
  - expose ZC_ORGDEPARTMENT as Department
  - expose ZC_ORGEMPLOYEE as Employee
  - expose ZC_ORGEMPDEPT as EmployeeDepartment
  - _요구사항: 8.1, 8.2, 8.3, 8.4_

- [ ] 13.2 Service Binding 생성

  - ZUI_ORG_O4 서비스 바인딩 (OData V4 - UI)
  - Publish 실행
  - Fiori Elements Preview 테스트
  - _요구사항: 8.1, 8.2, 8.3, 8.4_

- [ ] 14. Value Help 구현

  - 회사 선택 Value Help
  - 부서 선택 Value Help (계층 구조)
  - 직원 선택 Value Help
  - _요구사항: 7.1, 7.2, 7.3, 7.4, 12.1, 12.2, 12.3, 12.4, 12.5, 12.6_

- [ ] 14.1 회사 Value Help 구현

  - ZI_ORGCOMPANY_VH (Value Help View) 생성
  - @ObjectModel.resultSet.sizeCategory: #XS
  - @Search.searchable: true
  - @Search.defaultSearchElement: CompanyCode, CompanyName, CompanyNameEn
  - @Search.fuzzinessThreshold: 0.8 (Fuzzy Search 지원)
  - @ObjectModel.text.element: CompanyName을 CompanyId의 텍스트로 설정
  - IsActive = 'Y' 필터링
  - 데이터베이스 인덱스 생성 (is_active, company_code, company_name)
  - 성능 테스트 (100개 회사 < 500ms)
  - _요구사항: 7.1, 12.1, 12.4, 12.6_

- [ ] 14.2 부서 Value Help 구현

  - ZI_ORGDEPARTMENT_VH (Value Help View) 생성
  - 계층 구조 표시 (DeptPath 활용 - "본사/기획팀/전략팀" 형식)
  - @Search.defaultSearchElement: DeptCode, DeptName, DeptNameEn, DeptPath
  - @Search.fuzzinessThreshold: 0.8 (Fuzzy Search 지원)
  - @Consumption.filter.mandatory: CompanyId (회사별 필터링)
  - @ObjectModel.text.element: DeptName을 DepartmentId의 텍스트로 설정
  - DeptLevel 표시 (계층 레벨 확인)
  - IsActive = 'Y' 필터링
  - Association to ZI_ORGCOMPANY_VH 추가
  - 데이터베이스 인덱스 생성 (is_active, company_id, dept_path, dept_code)
  - 성능 테스트 (10,000개 부서 < 1초)
  - _요구사항: 7.2, 7.4, 12.2, 12.4, 12.5, 12.6_

- [ ] 14.3 직원 Value Help 구현

  - ZI_ORGEMPLOYEE_VH (Value Help View) 생성
  - @Search.defaultSearchElement: EmployeeCode, EmployeeName, EmployeeNameEn, Email
  - @Search.fuzzinessThreshold: 0.8 (Fuzzy Search 지원)
  - @ObjectModel.text.element: EmployeeName을 EmployeeId의 텍스트로 설정
  - 현재 주 소속 부서 정보 포함 (PrimaryDepartmentId, PrimaryDeptName, PrimaryDeptPath)
  - Association to ZI_ORGEMPDEPT (주 소속 조회)
  - Association to ZI_ORGDEPARTMENT_VH (부서 정보 표시)
  - PositionCode, JobTitle 정보 포함
  - IsActive = 'Y' 필터링
  - 부서별 필터링 지원 (선택 사항)
  - 데이터베이스 인덱스 생성 (is_active, employee_code, employee_name, email)
  - 성능 테스트 (100,000명 < 2초)
  - _요구사항: 7.3, 12.3, 12.4, 12.6_

- [ ] 14.4 Consumption View에 Value Help 어노테이션 적용

  - ZC_ORGDEPARTMENT.CompanyId에 ZI_ORGCOMPANY_VH 적용
  - ZC_ORGDEPARTMENT.ParentId에 ZI_ORGDEPARTMENT_VH 적용 (회사별 필터링)
  - ZC_ORGDEPARTMENT.ManagerId에 ZI_ORGEMPLOYEE_VH 적용
  - ZC_ORGEMPDEPT.DepartmentId에 ZI_ORGDEPARTMENT_VH 적용
  - ZC_ORGEMPDEPT.EmployeeId에 ZI_ORGEMPLOYEE_VH 적용
  - @Consumption.valueHelpDefinition 사용
  - additionalBinding으로 필터링 조건 설정
  - presentationVariant로 정렬 순서 설정
  - _요구사항: 12.1, 12.2, 12.3_

- [ ] 15. 조직 범위 기반 접근 제어 구현

  - Access Control (DCLS) 정의
  - 조직 범위 제한 로직
  - _요구사항: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ] 15.1 회사 Access Control 구현

  - ZR_ORGCOMPANY.dcls
  - 사용자별 접근 가능 회사 제한
  - 권한 테이블 참조 (ZEA_ORG_USER_SCOPE)
  - _요구사항: 5.1, 5.5_

- [ ] 15.2 부서 Access Control 구현

  - ZR_ORGDEPARTMENT.dcls
  - 상위 부서 권한 시 하위 부서 접근 허용
  - 계층적 권한 상속 로직
  - _요구사항: 5.1, 5.2_

- [ ] 15.3 직원 Access Control 구현

  - ZR_ORGEMPLOYEE.dcls
  - 소속 부서 기반 접근 제어
  - _요구사항: 5.1_

- [ ] 16. 조직 통계 View 구현

  - 회사별 부서 수, 직원 수 집계
  - 부서별 하위 부서 수, 직원 수 집계
  - _요구사항: 10.1, 10.2, 10.3_

- [ ] 16.1 회사 통계 View 구현

  - ZI_ORGCOMPANY_STAT (통계 View)
  - 소속 부서 수 (COUNT)
  - 소속 직원 수 (COUNT via JOIN)
  - IsActive = 'Y' 필터링
  - _요구사항: 10.1, 10.3_

- [ ] 16.2 부서 통계 View 구현

  - ZI_ORGDEPARTMENT_STAT (통계 View)
  - 하위 부서 수 (COUNT)
  - 소속 직원 수 (COUNT via JOIN)
  - IsActive = 'Y' 필터링
  - _요구사항: 10.2, 10.3_

- [ ] 16.3 Root View에 통계 Association 추가

  - ZR_ORGCOMPANY에 \_Statistics Association 추가
  - ZR_ORGDEPARTMENT에 \_Statistics Association 추가
  - Consumption View에 redirected to 추가
  - _요구사항: 10.1, 10.2_

- [ ] 17. ABAP Unit Test 작성

  - Behavior Implementation 단위 테스트
  - 핵심 로직 검증
  - _요구사항: 모든 요구사항_

- [ ] 17.1 회사 Unit Test 작성

  - 회사 생성 테스트 (정상 케이스)
  - UUID 자동 생성 테스트 (early numbering)
  - 회사 코드 중복 검증 테스트
  - 사업자등록번호 형식 검증 테스트
  - 하위 부서 존재 시 삭제 방지 테스트
  - _요구사항: 1.1, 1.3, 1.4, 11.6_

- [ ] 17.2 부서 Unit Test 작성

  - 부서 생성 테스트 (정상 케이스)
  - 부서 코드 중복 검증 테스트
  - 순환 참조 방지 테스트
  - 최대 10레벨 검증 테스트
  - 부서 레벨 자동 계산 테스트
  - 부서 경로 자동 업데이트 테스트
  - Side Effects 테스트 (ParentId 변경 시 DeptLevel, DeptPath 자동 업데이트)
  - _요구사항: 2.1, 2.2, 2.3, 2.4, 13.1, 13.2_

- [ ] 17.3 직원 Unit Test 작성

  - 직원 생성 테스트 (정상 케이스)
  - UUID 자동 생성 테스트 (early numbering)
  - 직원 코드 중복 검증 테스트
  - 이메일 형식 검증 테스트
  - 이메일 중복 검증 테스트
  - 퇴사일 검증 테스트
  - _요구사항: 3.1, 3.2, 3.3, 3.4, 3.5, 11.6_

- [ ] 17.4 직원 부서 소속 Unit Test 작성

  - 소속 생성 테스트 (정상 케이스)
  - 주 소속 관리 테스트
  - 소속 기간 중복 방지 테스트
  - 기간 검증 테스트
  - Side Effects 테스트 (IsPrimary 변경 시 다른 소속 자동 해제)
  - _요구사항: 4.1, 4.2, 4.3, 4.5, 13.3, 13.4_

- [ ] 17.5 Value Help Unit Test 작성

  - 회사 Value Help 검색 테스트 (코드, 이름, Fuzzy Search)
  - 부서 Value Help 검색 테스트 (계층 구조 표시, 회사별 필터링)
  - 직원 Value Help 검색 테스트 (현재 소속 부서 정보 표시)
  - 활성/비활성 필터링 테스트
  - 성능 테스트 (응답 시간 측정)
  - _요구사항: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6_

- [ ] 18. Fiori Elements UI 테스트

  - List Report 테스트
  - Object Page 테스트
  - Draft 기능 테스트
  - Value Help 테스트
  - Side Effects 테스트
  - _요구사항: 8.1, 8.2, 8.3, 8.4, 8.5, 12.1, 12.2, 12.3, 13.1, 13.2, 13.3, 13.4_

- [ ] 18.1 회사 관리 UI 테스트

  - List Report: 회사 목록 조회, 필터링, 검색
  - Object Page: 회사 상세 정보, 하위 부서 목록
  - Create: 회사 생성, 필수 필드 검증
  - Edit: 회사 수정, Draft 저장, Activate
  - Delete: 회사 삭제, 하위 부서 존재 시 오류
  - Value Help: 회사 선택 시 Value Help 팝업 정상 작동 확인
  - _요구사항: 8.1, 8.2, 12.1_

- [ ] 18.2 부서 관리 UI 테스트

  - List Report: 부서 목록 조회 (Tree Table), 필터링, 검색
  - Object Page: 부서 상세 정보, 하위 부서, 소속 직원
  - Create: 부서 생성, 상위 부서 선택 (Value Help)
  - Edit: 부서 수정, 부서 이동
  - Delete: 부서 삭제, 하위 부서 존재 시 오류
  - Value Help: 회사, 상위 부서, 부서장 선택 시 Value Help 정상 작동 확인
  - Value Help: 부서 계층 구조 (DeptPath) 표시 확인
  - Side Effects: 상위 부서 변경 시 DeptLevel, DeptPath 즉시 반영 확인
  - Side Effects: 부서 이동 Action 실행 시 하위 부서 즉시 반영 확인
  - _요구사항: 8.3, 12.2, 13.1, 13.2_

- [ ] 18.3 직원 관리 UI 테스트

  - List Report: 직원 목록 조회, 필터링, 검색
  - Object Page: 직원 상세 정보, 부서 소속 이력
  - Create: 직원 생성, 필수 필드 검증
  - Edit: 직원 수정, 부서 소속 추가/변경
  - Delete: 직원 삭제 (논리 삭제)
  - Value Help: 직원 선택 시 Value Help 정상 작동 확인
  - Value Help: 현재 소속 부서 정보 표시 확인
  - Side Effects: 주 소속 변경 시 기존 주 소속 즉시 해제 확인
  - _요구사항: 8.4, 12.3, 13.3, 13.4_

- [ ] 19. 통합 테스트

  - 전체 워크플로우 시나리오 테스트
  - 데이터 정합성 검증
  - _요구사항: 모든 요구사항_

- [ ] 19.1 조직 생성 워크플로우 테스트

  - 회사 생성 → 부서 생성 (계층 구조) → 직원 생성 → 부서 소속 배정
  - 각 단계별 데이터 정합성 검증
  - _요구사항: 1.1, 2.1, 3.1, 4.1_

- [ ] 19.2 부서 이동 워크플로우 테스트

  - 부서 이동 → 하위 부서 경로 자동 업데이트 → 레벨 재계산
  - 순환 참조 방지 검증
  - _요구사항: 2.2, 2.4, 9.1, 9.2, 9.3_

- [ ] 19.3 직원 부서 이동 워크플로우 테스트

  - 직원 부서 이동 → 주 소속 변경 → 기존 주 소속 자동 해제
  - 소속 이력 보존 검증
  - _요구사항: 4.2, 4.4_

- [ ] 20. 문서화 및 배포 준비
  - 개발 가이드 작성
  - 사용자 매뉴얼 작성
  - 배포 체크리스트 작성
  - _요구사항: 모든 요구사항_

## 구현 우선순위

### Phase 1: 기반 인프라 (1-2주)

- 태스크 1-3: 도메인, 데이터 엘리먼트, 데이터베이스 테이블
- 기본적인 데이터 구조 구축

### Phase 2: CDS View 및 RAP 객체 생성 (1-2주)

- 태스크 4-6: Interface View, Root View, Consumption View
- ADT Generate 활용 및 수정
- Early Numbering 전략 명시

### Phase 3: Behavior 구현 (2-3주)

- 태스크 7-11: Behavior Definition 및 Implementation
- 핵심 비즈니스 로직 구현
- Side Effects 구현 (부서 이동, 주 소속 변경)

### Phase 4: UI 및 부가 기능 (2-3주)

- 태스크 12-13: Metadata Extension, Service
- 태스크 14: Value Help 구현 (회사, 부서, 직원)
  - Value Help View 생성
  - Fuzzy Search 지원
  - 계층 구조 표시 (부서)
  - 현재 소속 부서 정보 표시 (직원)
  - 데이터베이스 인덱스 최적화
  - 성능 테스트
- 태스크 15-16: Access Control, 통계
- 사용자 인터페이스 및 고급 기능

### Phase 5: 테스트 및 검증 (1-2주)

- 태스크 17: Unit Test (Behavior, Value Help, Side Effects)
- 태스크 18: UI Test (Value Help, Side Effects 포함)
- 태스크 19: 통합 테스트
- 품질 보증 및 버그 수정

### Phase 6: 문서화 및 배포 (1주)

- 태스크 20: 문서화 및 배포 준비
- 프로덕션 배포 준비 완료

## 개선사항 통합 요약

이 태스크 목록은 기본 요구사항과 다음 개선사항을 통합했습니다:

### 1. Value Help 개선 (High Priority)

- 전용 Value Help View 생성 (ZI_ORGCOMPANY_VH, ZI_ORGDEPARTMENT_VH, ZI_ORGEMPLOYEE_VH)
- Fuzzy Search 지원 (@Search.fuzzinessThreshold: 0.8)
- 계층 구조 표시 (부서 DeptPath)
- 현재 소속 부서 정보 표시 (직원)
- 데이터베이스 인덱스 최적화
- 성능 목표: 회사 500ms, 부서 1초, 직원 2초

### 2. Early Numbering 명시 (Medium Priority)

- Root Entity (회사, 직원)에 `early numbering` 키워드 추가
- Determination timing을 `on save`로 명시
- RAP Best Practice 준수

### 3. Side Effects 구현 (Medium Priority)

- 부서 이동 시 하위 부서 자동 업데이트 (UI 즉시 반영)
- 주 소속 변경 시 기존 주 소속 자동 해제 (UI 즉시 반영)
- 사용자 경험 개선

### 4. 테스트 강화

- Value Help 단위 테스트 추가
- Side Effects 단위 테스트 추가
- UI 테스트에 Value Help 및 Side Effects 검증 추가
- 성능 테스트 추가

---

## History Pattern Implementation

### Current Status

The Organization module already has **ZEA_ORG_HISTORY** table defined (Task 2.5). However, the current implementation plan uses Determination methods for logging changes, which is not the recommended RAP pattern.

### Recommended Approach: Saver Class Pattern

**Reference**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

**Current Plan** (Task 8.2):
```abap
logChanges: 변경 이력을 ZEA_ORG_HISTORY에 기록  " ❌ Not recommended
```

**Recommended Pattern**:
- Use **Saver Class** with `save_modified` method
- Automatically captures CREATE/UPDATE/DELETE operations
- More robust and consistent with RAP best practices

### Implementation Tasks

- [ ] 21. Refactor History Implementation to Saver Class Pattern

  - Replace Determination-based history logging with Saver Class
  - Implement separate history tables for each entity
  - Track organizational changes comprehensively
  - _Requirements: 6.1, 6.2, 6.3, 6.4_
  - _Reference: C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap:441_

#### 21.1 History Table Restructuring

**Current Design**:
- Single table `ZEA_ORG_HISTORY` for all entities

**Recommended Design**:
- Separate history tables per entity for better query performance and data management

- [ ] 21.1.1 Create ZEA_ORG_COMPANY_HIST table

  - Include all fields from ZEA_ORG_COMPANY
  - Add history_uuid (PK), change_type ('C'/'U'/'D'/'A')
  - Add created_at, created_by for audit trail
  - Reference: `common-module-rap/tasks-reorganized.md` - History 테이블 구조 템플릿

- [ ] 21.1.2 Create ZEA_ORG_DEPARTMENT_HIST table

  - Include all fields from ZEA_ORG_DEPARTMENT
  - Add history fields
  - Track hierarchy changes (parent_id, dept_level, dept_path)

- [ ] 21.1.3 Create ZEA_ORG_EMPLOYEE_HIST table

  - Include all fields from ZEA_ORG_EMPLOYEE
  - Add history fields
  - Track employment status changes

- [ ] 21.1.4 Create ZEA_ORG_EMP_DEPT_HIST table
  - Include all fields from ZEA_ORG_EMP_DEPT
  - Add history fields
  - Track department assignment changes

#### 21.2 Saver Class Implementation

- [ ] 21.2.1 Implement Company Saver Class

  - Create lsc_zr_orgcompany class inheriting from cl_abap_behavior_saver
  - Implement save_modified method for CREATE/UPDATE/DELETE
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:441`

- [ ] 21.2.2 Implement Department Saver Class

  - Create lsc_zr_orgdepartment class
  - Track hierarchy changes in history
  - Log dept_level and dept_path changes

- [ ] 21.2.3 Implement Employee Saver Class

  - Create lsc_zr_orgemployee class
  - Track employment status changes

- [ ] 21.2.4 Implement Employee-Department Assignment Saver Class
  - Create lsc_zr_orgempdept class
  - Track is_primary changes for main department assignments

#### 21.3 Action History Implementation

- [ ] 21.3.1 Track Department Move Action

  - Implement log_action_history helper method
  - Track MoveDepartment action with change_type = 'A'
  - Log source and target parent departments
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:405`

- [ ] 21.3.2 Track Employee Assignment Actions
  - Track AssignToDepartment action
  - Track RemoveFromDepartment action
  - Log is_primary changes

### Special Considerations for Organization Module

**Hierarchy Change Tracking**:

For Department entity, track hierarchical structure changes:

```abap
METHOD save_modified.
  " ... standard CREATE/UPDATE/DELETE logic ...

  " Special handling for hierarchy changes
  IF update-zrorgdepartment IS NOT INITIAL.
    READ ENTITIES OF zr_orgdepartment IN LOCAL MODE
      ENTITY zrorgdepartment
        ALL FIELDS
        WITH CORRESPONDING #( update-zrorgdepartment )
      RESULT DATA(lt_departments).

    " Check for parent_id changes
    LOOP AT lt_departments INTO DATA(ls_dept).
      " Query old value from database
      SELECT SINGLE parent_id, dept_level, dept_path
        FROM zea_org_department
        WHERE department_id = @ls_dept-departmentid
        INTO @DATA(ls_old).

      IF ls_old-parent_id <> ls_dept-parentid.
        " Log hierarchy change with special flag
        APPEND VALUE #(
          history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
          department_id   = ls_dept-departmentid
          change_type     = 'U'
          hierarchy_change = abap_true  " Special flag
          old_parent_id   = ls_old-parent_id
          new_parent_id   = ls_dept-parentid
          " ... all other fields ...
        ) TO lt_history.
      ENDIF.
    ENDLOOP.
  ENDIF.
ENDMETHOD.
```

**Primary Department Assignment Tracking**:

For Employee-Department assignment, track primary assignment changes:

```abap
" Track when is_primary changes from true to false
IF ls_old-is_primary = 'Y' AND ls_new-is_primary = 'N'.
  " Log primary assignment change
ENDIF.
```

### Business-Specific Action Tracking

**Department Actions**:
- MOVEDEPARTMENT - Moving a department to a new parent

**Employee Actions**:
- ASSIGNTODEPARTMENT - Assigning employee to department
- REMOVEFROMDEPARTMENT - Removing employee from department
- SETPRIMARYDEPARTMENT - Setting primary department assignment

### Migration Consideration

If ZEA_ORG_HISTORY table already contains data:

- [ ] 21.4 History Data Migration (if needed)
  - Analyze existing ZEA_ORG_HISTORY data
  - Create migration script to distribute data to entity-specific history tables
  - Validate migrated data integrity
  - Keep ZEA_ORG_HISTORY as archive if needed

### Testing Requirements

- [ ] 21.5 Test History Implementation
  - Test CREATE operations for all entities
  - Test UPDATE operations including hierarchy changes
  - Test DELETE operations preserve data before deletion
  - Test department move action logging
  - Test employee assignment action logging
  - Test is_primary flag change tracking
  - Verify hierarchy change tracking (parent_id, dept_level, dept_path)
  - Validate timestamps and user tracking

---
