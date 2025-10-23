# Design Document

## Overview

본 문서는 SAP RAP 조직모듈의 상세 설계를 정의합니다. 회사-부서-직원의 3계층 조직 구조를 SAP RAP 아키텍처로 구현하며, CDS View 3계층 구조, Behavior Definition, Fiori Elements UI를 활용합니다. 계층적 조직 관리, 권한 기반 접근 제어, 변경 이력 추적 등의 기능을 제공합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Fiori Elements UI                        │
│  (List Report, Object Page, Tree Table)                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   OData V4 Service                          │
│  (Service Definition + Service Binding)                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                RAP Business Object Layer                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Consumption  │  │ Consumption  │  │ Consumption  │     │
│  │ View (ZC_*)  │  │ View (ZC_*)  │  │ View (ZC_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Root View    │  │ Root View    │  │ Root View    │     │
│  │ (ZR_*)       │  │ (ZR_*)       │  │ (ZR_*)       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Interface    │  │ Interface    │  │ Interface    │     │
│  │ View (ZI_*)  │  │ View (ZI_*)  │  │ View (ZI_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  Database Tables (ZEA_*)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Active Table │  │ Active Table │  │ Active Table │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Draft Table  │  │ Draft Table  │  │ Draft Table  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### RAP 3-Layer Architecture

#### 1. Interface View (ZI\_\*) - 데이터 계층

- 데이터베이스 테이블과 1:1 매핑
- 필드명 변환 (snake_case → PascalCase)
- Semantics 어노테이션 정의
- Association/Composition 정의 금지

#### 2. Root View (ZR\_\*) - 비즈니스 로직 계층

- Interface View 참조 (테이블 직접 참조 금지)
- Association 정의 (부모-자식, 참조 관계)
- Composition 정의 (부모-자식 강한 결합)
- Value Help 정의
- Behavior Definition 연결

#### 3. Consumption View (ZC\_\*) - 프레젠테이션 계층

- Root View Projection
- UI 노출용 필드 선택
- @Search 어노테이션
- "redirected to" 구문으로 연관관계 리디렉션

## Database Tables

### 1. ZEA_ORG_COMPANY (회사)

회사 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명               |
| --------------------- | ----------------------------- | --- | ---- | ------------------ |
| client                | abap.clnt                     | X   | X    | 클라이언트         |
| company_id            | sysuuid_x16                   | X   | X    | 회사 ID (UUID)     |
| company_code          | ze_company_code               |     | X    | 회사 코드 (10자리) |
| company_name          | ze_company_name               |     | X    | 회사명 (한글)      |
| company_name_en       | ze_company_name               |     |      | 회사명 (영문)      |
| business_number       | ze_business_number            |     |      | 사업자등록번호     |
| ceo_name              | ze_person_name                |     |      | 대표자명           |
| address               | ze_address                    |     |      | 주소               |
| phone                 | ze_phone                      |     |      | 전화번호           |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)    |
| created_by            | abp_creation_user             |     | X    | 생성자             |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시           |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자        |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시      |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시 |

#### DDL 정의

```abap
@EndUserText.label : '회사'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_company {

  key client              : abap.clnt not null;
  key company_id          : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'COMPANY_CODE_UNIQUE'
  company_code            : ze_company_code not null;
  company_name            : ze_company_name not null;
  company_name_en         : ze_company_name;
  business_number         : ze_business_number;
  ceo_name                : ze_person_name;
  address                 : ze_address;
  phone                   : ze_phone;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 2. ZEA_ORG_COMPANY_D (회사 Draft)

```abap
@EndUserText.label : '회사 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_company_d {

  key client              : abap.clnt not null;
  key company_id          : sysuuid_x16 not null;
  company_code            : ze_company_code;
  company_name            : ze_company_name;
  company_name_en         : ze_company_name;
  business_number         : ze_business_number;
  ceo_name                : ze_person_name;
  address                 : ze_address;
  phone                   : ze_phone;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 3. ZEA_ORG_DEPARTMENT (부서)

부서 마스터 테이블 (계층 구조 지원)

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명               |
| --------------------- | ----------------------------- | --- | ---- | ------------------ |
| client                | abap.clnt                     | X   | X    | 클라이언트         |
| department_id         | sysuuid_x16                   | X   | X    | 부서 ID (UUID)     |
| company_id            | sysuuid_x16                   |     | X    | 회사 ID (FK)       |
| dept_code             | ze_dept_code                  |     | X    | 부서 코드 (20자리) |
| dept_name             | ze_dept_name                  |     | X    | 부서명 (한글)      |
| dept_name_en          | ze_dept_name                  |     |      | 부서명 (영문)      |
| parent_id             | sysuuid_x16                   |     |      | 상위 부서 ID (FK)  |
| dept_level            | ze_dept_level                 |     | X    | 부서 레벨 (1-10)   |
| dept_path             | ze_dept_path                  |     |      | 부서 경로          |
| sort_order            | ze_disp_ord                   |     |      | 정렬 순서          |
| manager_id            | sysuuid_x16                   |     |      | 부서장 ID (FK)     |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)    |
| created_by            | abp_creation_user             |     | X    | 생성자             |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시           |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자        |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시      |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시 |

#### DDL 정의

```abap
@EndUserText.label : '부서'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_department {

  key client              : abap.clnt not null;
  key department_id       : sysuuid_x16 not null;
  @AbapCatalog.foreignKey.screenCheck : false
  company_id              : sysuuid_x16 not null
    with foreign key [0..*,1] zea_org_company
      where client = zea_org_department.client
        and company_id = zea_org_company.company_id;
  dept_code               : ze_dept_code not null;
  dept_name               : ze_dept_name not null;
  dept_name_en            : ze_dept_name;
  @AbapCatalog.foreignKey.screenCheck : false
  parent_id               : sysuuid_x16
    with foreign key [0..*,0..1] zea_org_department
      where client = zea_org_department.client
        and department_id = zea_org_department.parent_id;
  dept_level              : ze_dept_level not null;
  dept_path               : ze_dept_path;
  sort_order              : ze_disp_ord;
  manager_id              : sysuuid_x16;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 4. ZEA_ORG_DEPARTMENT_D (부서 Draft)

```abap
@EndUserText.label : '부서 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_department_d {

  key client              : abap.clnt not null;
  key department_id       : sysuuid_x16 not null;
  company_id              : sysuuid_x16;
  dept_code               : ze_dept_code;
  dept_name               : ze_dept_name;
  dept_name_en            : ze_dept_name;
  parent_id               : sysuuid_x16;
  dept_level              : ze_dept_level;
  dept_path               : ze_dept_path;
  sort_order              : ze_disp_ord;
  manager_id              : sysuuid_x16;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 5. ZEA_ORG_EMPLOYEE (직원)

직원 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명               |
| --------------------- | ----------------------------- | --- | ---- | ------------------ |
| client                | abap.clnt                     | X   | X    | 클라이언트         |
| employee_id           | sysuuid_x16                   | X   | X    | 직원 ID (UUID)     |
| employee_code         | ze_employee_code              |     |      | 직원 코드          |
| employee_name         | ze_person_name                |     | X    | 직원명 (한글)      |
| employee_name_en      | ze_person_name                |     |      | 직원명 (영문)      |
| email                 | ze_email                      |     | X    | 이메일             |
| phone                 | ze_phone                      |     |      | 전화번호           |
| hire_date             | ze_date                       |     | X    | 입사일             |
| resign_date           | ze_date                       |     |      | 퇴사일             |
| position_code         | ze_position_code              |     |      | 직급 코드          |
| job_title             | ze_job_title                  |     |      | 직책               |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)    |
| created_by            | abp_creation_user             |     | X    | 생성자             |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시           |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자        |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시      |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시 |

#### DDL 정의

```abap
@EndUserText.label : '직원'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_employee {

  key client              : abap.clnt not null;
  key employee_id         : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'EMPLOYEE_CODE_UNIQUE'
  employee_code           : ze_employee_code;
  employee_name           : ze_person_name not null;
  employee_name_en        : ze_person_name;
  @AbapCatalog.uniqueKey : 'EMAIL_UNIQUE'
  email                   : ze_email not null;
  phone                   : ze_phone;
  hire_date               : ze_date not null;
  resign_date             : ze_date;
  position_code           : ze_position_code;
  job_title               : ze_job_title;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 6. ZEA_ORG_EMPLOYEE_D (직원 Draft)

```abap
@EndUserText.label : '직원 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_employee_d {

  key client              : abap.clnt not null;
  key employee_id         : sysuuid_x16 not null;
  employee_code           : ze_employee_code;
  employee_name           : ze_person_name;
  employee_name_en        : ze_person_name;
  email                   : ze_email;
  phone                   : ze_phone;
  hire_date               : ze_date;
  resign_date             : ze_date;
  position_code           : ze_position_code;
  job_title               : ze_job_title;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 7. ZEA_ORG_EMP_DEPT (직원 부서 소속)

직원의 부서 소속 이력 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                  |
| --------------------- | ----------------------------- | --- | ---- | --------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트            |
| assignment_id         | sysuuid_x16                   | X   | X    | 소속 ID (UUID)        |
| employee_id           | sysuuid_x16                   |     | X    | 직원 ID (FK)          |
| department_id         | sysuuid_x16                   |     | X    | 부서 ID (FK)          |
| is_primary            | ze_flag                       |     |      | 주 소속 여부 (X/공백) |
| start_date            | ze_date                       |     | X    | 시작일                |
| end_date              | ze_date                       |     |      | 종료일                |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)       |
| created_by            | abp_creation_user             |     | X    | 생성자                |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시              |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자           |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시         |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시    |

#### DDL 정의

```abap
@EndUserText.label : '직원 부서 소속'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_org_emp_dept {

  key client              : abap.clnt not null;
  key assignment_id       : sysuuid_x16 not null;
  @AbapCatalog.foreignKey.screenCheck : false
  employee_id             : sysuuid_x16 not null
    with foreign key [0..*,1] zea_org_employee
      where client = zea_org_emp_dept.client
        and employee_id = zea_org_employee.employee_id;
  @AbapCatalog.foreignKey.screenCheck : false
  department_id           : sysuuid_x16 not null
    with foreign key [0..*,1] zea_org_department
      where client = zea_org_emp_dept.client
        and department_id = zea_org_department.department_id;
  is_primary              : ze_flag;
  start_date              : ze_date not null;
  end_date                : ze_date;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 8. ZEA_ORG_HISTORY (조직 변경 이력)

조직 변경 이력 테이블 (Append Only)

#### 필드 정의

| 필드명      | 데이터 엘리먼트     | 키  | 필수 | 설명                                |
| ----------- | ------------------- | --- | ---- | ----------------------------------- |
| client      | abap.clnt           | X   | X    | 클라이언트                          |
| history_id  | sysuuid_x16         | X   | X    | 이력 ID (UUID)                      |
| entity_type | ze_entity_type      |     | X    | 엔티티 타입 (COMPANY/DEPT/EMPLOYEE) |
| entity_id   | sysuuid_x16         |     | X    | 엔티티 ID                           |
| change_type | ze_change_type      |     | X    | 변경 유형 (CREATE/UPDATE/DELETE)    |
| field_name  | ze_field_name       |     |      | 변경 필드명                         |
| old_value   | ze_field_value      |     |      | 변경 전 값                          |
| new_value   | ze_field_value      |     |      | 변경 후 값                          |
| changed_by  | abp_creation_user   |     | X    | 변경자                              |
| changed_at  | abp_creation_tstmpl |     | X    | 변경일시                            |

#### DDL 정의

```abap
@EndUserText.label : '조직 변경 이력'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #NOT_ALLOWED
define table zea_org_history {

  key client         : abap.clnt not null;
  key history_id     : sysuuid_x16 not null;
  entity_type        : ze_entity_type not null;
  entity_id          : sysuuid_x16 not null;
  change_type        : ze_change_type not null;
  field_name         : ze_field_name;
  old_value          : ze_field_value;
  new_value          : ze_field_value;
  changed_by         : abp_creation_user not null;
  changed_at         : abp_creation_tstmpl not null;

}
```

## CDS Views

### 1. 회사 (Company)

#### ZI_ORGCOMPANY (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회사 - 인터페이스 뷰'
define view entity ZI_ORGCOMPANY
  as select from zea_org_company
{
  key company_id            as CompanyId,
      company_code          as CompanyCode,
      company_name          as CompanyName,
      company_name_en       as CompanyNameEn,
      business_number       as BusinessNumber,
      ceo_name              as CeoName,
      address               as Address,
      phone                 as Phone,
      is_active             as IsActive,

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_ORGCOMPANY (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회사 - 루트 뷰'
@Metadata.allowExtensions: true
define root view entity ZR_ORGCOMPANY
  as select from ZI_ORGCOMPANY
  composition [0..*] of ZR_ORGDEPARTMENT as _Departments
{
  key CompanyId,
      CompanyCode,
      CompanyName,
      CompanyNameEn,
      BusinessNumber,
      CeoName,
      Address,
      Phone,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Departments
}
```

#### ZC_ORGCOMPANY (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회사 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_ORGCOMPANY
  provider contract transactional_query
  as projection on ZR_ORGCOMPANY
{
  key CompanyId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CompanyCode,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CompanyName,
      CompanyNameEn,
      BusinessNumber,
      CeoName,
      Address,
      Phone,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Departments : redirected to composition child ZC_ORGDEPARTMENT
}
```

### 2. 부서 (Department)

#### ZI_ORGDEPARTMENT (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '부서 - 인터페이스 뷰'
define view entity ZI_ORGDEPARTMENT
  as select from zea_org_department
{
  key department_id         as DepartmentId,
      company_id            as CompanyId,
      dept_code             as DeptCode,
      dept_name             as DeptName,
      dept_name_en          as DeptNameEn,
      parent_id             as ParentId,
      dept_level            as DeptLevel,
      dept_path             as DeptPath,
      sort_order            as SortOrder,
      manager_id            as ManagerId,
      is_active             as IsActive,

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_ORGDEPARTMENT (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '부서 - 루트 뷰'
@Metadata.allowExtensions: true
define view entity ZR_ORGDEPARTMENT
  as select from ZI_ORGDEPARTMENT
  association to parent ZR_ORGCOMPANY as _Company
    on $projection.CompanyId = _Company.CompanyId
  association [0..1] to ZR_ORGDEPARTMENT as _ParentDept
    on $projection.ParentId = _ParentDept.DepartmentId
  association [0..*] to ZR_ORGDEPARTMENT as _ChildDepts
    on $projection.DepartmentId = _ChildDepts.ParentId
  association [0..1] to ZR_ORGEMPLOYEE as _Manager
    on $projection.ManagerId = _Manager.EmployeeId
  composition [0..*] of ZR_ORGEMPDEPT as _Assignments
{
  key DepartmentId,
      CompanyId,
      DeptCode,
      DeptName,
      DeptNameEn,
      ParentId,
      DeptLevel,
      DeptPath,
      SortOrder,
      ManagerId,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Company,
      _ParentDept,
      _ChildDepts,
      _Manager,
      _Assignments
}
```

#### ZC_ORGDEPARTMENT (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '부서 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define view entity ZC_ORGDEPARTMENT
  as projection on ZR_ORGDEPARTMENT
{
  key DepartmentId,
      CompanyId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      DeptCode,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      DeptName,
      DeptNameEn,
      ParentId,
      DeptLevel,
      DeptPath,
      SortOrder,
      ManagerId,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Company : redirected to parent ZC_ORGCOMPANY,
      _ParentDept : redirected to ZC_ORGDEPARTMENT,
      _ChildDepts : redirected to ZC_ORGDEPARTMENT,
      _Manager : redirected to ZC_ORGEMPLOYEE,
      _Assignments : redirected to composition child ZC_ORGEMPDEPT
}
```

### 3. 직원 (Employee)

#### ZI_ORGEMPLOYEE (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 - 인터페이스 뷰'
define view entity ZI_ORGEMPLOYEE
  as select from zea_org_employee
{
  key employee_id           as EmployeeId,
      employee_code         as EmployeeCode,
      employee_name         as EmployeeName,
      employee_name_en      as EmployeeNameEn,
      email                 as Email,
      phone                 as Phone,
      hire_date             as HireDate,
      resign_date           as ResignDate,
      position_code         as PositionCode,
      job_title             as JobTitle,
      is_active             as IsActive,

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_ORGEMPLOYEE (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 - 루트 뷰'
@Metadata.allowExtensions: true
define root view entity ZR_ORGEMPLOYEE
  as select from ZI_ORGEMPLOYEE
  composition [0..*] of ZR_ORGEMPDEPT as _Assignments
{
  key EmployeeId,
      EmployeeCode,
      EmployeeName,
      EmployeeNameEn,
      Email,
      Phone,
      HireDate,
      ResignDate,
      PositionCode,
      JobTitle,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Assignments
}
```

#### ZC_ORGEMPLOYEE (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_ORGEMPLOYEE
  provider contract transactional_query
  as projection on ZR_ORGEMPLOYEE
{
  key EmployeeId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      EmployeeCode,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      EmployeeName,
      EmployeeNameEn,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      Email,
      Phone,
      HireDate,
      ResignDate,
      PositionCode,
      JobTitle,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Assignments : redirected to composition child ZC_ORGEMPDEPT
}
```

### 4. 직원 부서 소속 (Employee Department Assignment)

#### ZI_ORGEMPDEPT (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 부서 소속 - 인터페이스 뷰'
define view entity ZI_ORGEMPDEPT
  as select from zea_org_emp_dept
{
  key assignment_id         as AssignmentId,
      employee_id           as EmployeeId,
      department_id         as DepartmentId,
      is_primary            as IsPrimary,
      start_date            as StartDate,
      end_date              as EndDate,
      is_active             as IsActive,

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_ORGEMPDEPT (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 부서 소속 - 루트 뷰'
@Metadata.allowExtensions: true
define view entity ZR_ORGEMPDEPT
  as select from ZI_ORGEMPDEPT
  association to parent ZR_ORGEMPLOYEE as _Employee
    on $projection.EmployeeId = _Employee.EmployeeId
  association [1..1] to ZR_ORGDEPARTMENT as _Department
    on $projection.DepartmentId = _Department.DepartmentId
{
  key AssignmentId,
      EmployeeId,
      DepartmentId,
      IsPrimary,
      StartDate,
      EndDate,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Employee,
      _Department
}
```

#### ZC_ORGEMPDEPT (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 부서 소속 - 소비 뷰'
@Metadata.allowExtensions: true
define view entity ZC_ORGEMPDEPT
  as projection on ZR_ORGEMPDEPT
{
  key AssignmentId,
      EmployeeId,
      DepartmentId,
      IsPrimary,
      StartDate,
      EndDate,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Associations
      _Employee : redirected to parent ZC_ORGEMPLOYEE,
      _Department : redirected to ZC_ORGDEPARTMENT
}
```

## Behavior Definitions

### 1. ZR_ORGCOMPANY (회사 Behavior)

```abap
managed implementation in class zbp_r_orgcompany unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGCOMPANY alias Company
persistent table zea_org_company
draft table zea_org_company_d
early numbering
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) CompanyId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) CompanyCode, CompanyName, IsActive;

  // Validations
  validation validateCompanyCode on save { field CompanyCode; }
  validation validateBusinessNumber on save { field BusinessNumber; }
  validation checkDepartmentsBeforeDelete on save { delete; }

  // Determinations
  determination setDefaultValues on save { create; }
  determination logChanges on save { update; }

  // Actions
  action ( features : instance ) activate result [1] $self;
  action ( features : instance ) deactivate result [1] $self;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  association _Departments { create; with draft; }

  mapping for zea_org_company
  {
    CompanyId = company_id;
    CompanyCode = company_code;
    CompanyName = company_name;
    CompanyNameEn = company_name_en;
    BusinessNumber = business_number;
    CeoName = ceo_name;
    Address = address;
    Phone = phone;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 2. ZR_ORGDEPARTMENT (부서 Behavior)

```abap
managed implementation in class zbp_r_orgdepartment unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGDEPARTMENT alias Department
persistent table zea_org_department
draft table zea_org_department_d
lock dependent by _Company
authorization dependent by _Company
etag master LocalLastChangedAt
{
  update;
  delete;

  field ( readonly ) DepartmentId, CompanyId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) DeptCode, DeptName, DeptLevel, IsActive;

  // Validations
  validation validateDeptCode on save { field DeptCode; }
  validation validateParentDept on save { field ParentId; }
  validation validateDeptLevel on save { field DeptLevel; }
  validation checkCircularReference on save { field ParentId; }
  validation checkChildrenBeforeDelete on save { delete; }

  // Determinations
  determination setDefaultValues on modify { create; }
  determination calculateDeptLevel on modify { field ParentId; }
  determination updateDeptPath on modify { field ParentId, DeptCode; }
  determination logChanges on save { update; }

  // Actions
  action ( features : instance ) moveDepartment parameter ZA_MOVE_DEPT result [1] $self;
  action ( features : instance ) activate result [1] $self;
  action ( features : instance ) deactivate result [1] $self;

  // Side Effects
  side effects
  {
    action moveDepartment affects entity Department;
    field ParentId affects field DeptLevel, field DeptPath;
  }

  association _Company { with draft; }
  association _Assignments { create; with draft; }

  mapping for zea_org_department
  {
    DepartmentId = department_id;
    CompanyId = company_id;
    DeptCode = dept_code;
    DeptName = dept_name;
    DeptNameEn = dept_name_en;
    ParentId = parent_id;
    DeptLevel = dept_level;
    DeptPath = dept_path;
    SortOrder = sort_order;
    ManagerId = manager_id;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 3. ZR_ORGEMPLOYEE (직원 Behavior)

```abap
managed implementation in class zbp_r_orgemployee unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGEMPLOYEE alias Employee
persistent table zea_org_employee
draft table zea_org_employee_d
early numbering
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) EmployeeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) EmployeeName, Email, HireDate, IsActive;

  // Validations
  validation validateEmployeeCode on save { field EmployeeCode; }
  validation validateEmail on save { field Email; }
  validation validateResignDate on save { field ResignDate; }

  // Determinations
  determination setDefaultValues on save { create; }
  determination logChanges on save { update; }

  // Actions
  action ( features : instance ) activate result [1] $self;
  action ( features : instance ) deactivate result [1] $self;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  association _Assignments { create; with draft; }

  mapping for zea_org_employee
  {
    EmployeeId = employee_id;
    EmployeeCode = employee_code;
    EmployeeName = employee_name;
    EmployeeNameEn = employee_name_en;
    Email = email;
    Phone = phone;
    HireDate = hire_date;
    ResignDate = resign_date;
    PositionCode = position_code;
    JobTitle = job_title;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### 4. ZR_ORGEMPDEPT (직원 부서 소속 Behavior)

```abap
managed implementation in class zbp_r_orgempdept unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGEMPDEPT alias Assignment
persistent table zea_org_emp_dept
draft table zea_org_emp_dept_d
lock dependent by _Employee
authorization dependent by _Employee
etag master LocalLastChangedAt
{
  update;
  delete;

  field ( readonly ) AssignmentId, EmployeeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) DepartmentId, StartDate, IsActive;

  // Validations
  validation validatePrimaryAssignment on save { field IsPrimary; }
  validation validatePeriod on save { field StartDate, EndDate; }
  validation checkPeriodOverlap on save { field StartDate, EndDate; }

  // Determinations
  determination setDefaultValues on modify { create; }
  determination managePrimaryAssignment on modify { field IsPrimary; }

  // Side Effects
  side effects
  {
    field IsPrimary affects entity Assignment;
  }

  association _Employee { with draft; }

  mapping for zea_org_emp_dept
  {
    AssignmentId = assignment_id;
    EmployeeId = employee_id;
    DepartmentId = department_id;
    IsPrimary = is_primary;
    StartDate = start_date;
    EndDate = end_date;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

## Behavior Implementation 핵심 로직

### 1. 회사 Behavior Implementation (ZBP_R_ORGCOMPANY)

```abap
CLASS lhc_company DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateCompanyCode FOR VALIDATE ON SAVE
      IMPORTING keys FOR Company~validateCompanyCode.

    METHODS validateBusinessNumber FOR VALIDATE ON SAVE
      IMPORTING keys FOR Company~validateBusinessNumber.

    METHODS checkDepartmentsBeforeDelete FOR VALIDATE ON SAVE
      IMPORTING keys FOR Company~checkDepartmentsBeforeDelete.

    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Company~setDefaultValues.

    METHODS logChanges FOR DETERMINE ON SAVE
      IMPORTING keys FOR Company~logChanges.

    METHODS activate FOR MODIFY
      IMPORTING keys FOR ACTION Company~activate RESULT result.

    METHODS deactivate FOR MODIFY
      IMPORTING keys FOR ACTION Company~deactivate RESULT result.
ENDCLASS.

CLASS lhc_company IMPLEMENTATION.
  METHOD validateCompanyCode.
    " 회사 코드 중복 검증
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        FIELDS ( CompanyCode )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_companies).

    LOOP AT lt_companies INTO DATA(ls_company).
      SELECT SINGLE @abap_true FROM zea_org_company
        WHERE company_code = @ls_company-CompanyCode
          AND company_id <> @ls_company-CompanyId
        INTO @DATA(lv_exists).

      IF lv_exists = abap_true.
        APPEND VALUE #( %tky = ls_company-%tky ) TO failed-company.
        APPEND VALUE #(
          %tky = ls_company-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |회사 코드 { ls_company-CompanyCode }는 이미 존재합니다|
          )
          %element-companycode = if_abap_behv=>mk-on
        ) TO reported-company.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateBusinessNumber.
    " 사업자등록번호 형식 검증 (XXX-XX-XXXXX)
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        FIELDS ( BusinessNumber )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_companies).

    LOOP AT lt_companies INTO DATA(ls_company) WHERE BusinessNumber IS NOT INITIAL.
      IF ls_company-BusinessNumber CN '0123456789-'.
        APPEND VALUE #( %tky = ls_company-%tky ) TO failed-company.
        APPEND VALUE #(
          %tky = ls_company-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '사업자등록번호 형식이 올바르지 않습니다 (XXX-XX-XXXXX)'
          )
          %element-businessnumber = if_abap_behv=>mk-on
        ) TO reported-company.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD checkDepartmentsBeforeDelete.
    " 하위 부서 존재 시 삭제 방지
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        FIELDS ( CompanyId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_companies).

    LOOP AT lt_companies INTO DATA(ls_company).
      SELECT SINGLE @abap_true FROM zea_org_department
        WHERE company_id = @ls_company-CompanyId
          AND is_active = 'Y'
        INTO @DATA(lv_has_depts).

      IF lv_has_depts = abap_true.
        APPEND VALUE #( %tky = ls_company-%tky ) TO failed-company.
        APPEND VALUE #(
          %tky = ls_company-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '하위 부서가 존재하여 삭제할 수 없습니다'
          )
        ) TO reported-company.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD setDefaultValues.
    " UUID 생성 및 기본값 설정
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        FIELDS ( CompanyId IsActive )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_companies).

    MODIFY ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        UPDATE FIELDS ( CompanyId IsActive )
        WITH VALUE #( FOR ls_company IN lt_companies (
          %tky = ls_company-%tky
          CompanyId = COND #( WHEN ls_company-CompanyId IS INITIAL
                              THEN cl_system_uuid=>create_uuid_x16_static( )
                              ELSE ls_company-CompanyId )
          IsActive = COND #( WHEN ls_company-IsActive IS INITIAL
                             THEN 'Y'
                             ELSE ls_company-IsActive )
        ) ).
  ENDMETHOD.

  METHOD logChanges.
    " 변경 이력 기록
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Company
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_companies).

    " 변경 이력을 ZEA_ORG_HISTORY에 기록
    " (구현 생략 - 실제로는 변경 전/후 값을 비교하여 기록)
  ENDMETHOD.
ENDCLASS.
```

### 2. 부서 Behavior Implementation (ZBP_R_ORGDEPARTMENT)

```abap
CLASS lhc_department DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateDeptCode FOR VALIDATE ON SAVE
      IMPORTING keys FOR Department~validateDeptCode.

    METHODS validateParentDept FOR VALIDATE ON SAVE
      IMPORTING keys FOR Department~validateParentDept.

    METHODS validateDeptLevel FOR VALIDATE ON SAVE
      IMPORTING keys FOR Department~validateDeptLevel.

    METHODS checkCircularReference FOR VALIDATE ON SAVE
      IMPORTING keys FOR Department~checkCircularReference.

    METHODS checkChildrenBeforeDelete FOR VALIDATE ON SAVE
      IMPORTING keys FOR Department~checkChildrenBeforeDelete.

    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Department~setDefaultValues.

    METHODS calculateDeptLevel FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Department~calculateDeptLevel.

    METHODS updateDeptPath FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Department~updateDeptPath.

    METHODS logChanges FOR DETERMINE ON SAVE
      IMPORTING keys FOR Department~logChanges.

    METHODS moveDepartment FOR MODIFY
      IMPORTING keys FOR ACTION Department~moveDepartment RESULT result.

    METHODS activate FOR MODIFY
      IMPORTING keys FOR ACTION Department~activate RESULT result.

    METHODS deactivate FOR MODIFY
      IMPORTING keys FOR ACTION Department~deactivate RESULT result.
ENDCLASS.

CLASS lhc_department IMPLEMENTATION.
  METHOD validateDeptCode.
    " 부서 코드 중복 검증 (회사 내)
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( CompanyId DeptCode )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept).
      SELECT SINGLE @abap_true FROM zea_org_department
        WHERE company_id = @ls_dept-CompanyId
          AND dept_code = @ls_dept-DeptCode
          AND department_id <> @ls_dept-DepartmentId
        INTO @DATA(lv_exists).

      IF lv_exists = abap_true.
        APPEND VALUE #( %tky = ls_dept-%tky ) TO failed-department.
        APPEND VALUE #(
          %tky = ls_dept-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |부서 코드 { ls_dept-DeptCode }는 이미 존재합니다|
          )
          %element-deptcode = if_abap_behv=>mk-on
        ) TO reported-department.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD checkCircularReference.
    " 순환 참조 방지
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( DepartmentId ParentId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept) WHERE ParentId IS NOT INITIAL.
      DATA(lv_current_id) = ls_dept-ParentId.
      DATA(lv_depth) = 0.

      WHILE lv_current_id IS NOT INITIAL AND lv_depth < 20.
        IF lv_current_id = ls_dept-DepartmentId.
          " 순환 참조 발견
          APPEND VALUE #( %tky = ls_dept-%tky ) TO failed-department.
          APPEND VALUE #(
            %tky = ls_dept-%tky
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text = '순환 참조가 발생합니다'
            )
            %element-parentid = if_abap_behv=>mk-on
          ) TO reported-department.
          EXIT.
        ENDIF.

        SELECT SINGLE parent_id FROM zea_org_department
          WHERE department_id = @lv_current_id
          INTO @lv_current_id.

        lv_depth = lv_depth + 1.
      ENDWHILE.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateDeptLevel.
    " 최대 10레벨 검증
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( DeptLevel )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept) WHERE DeptLevel > 10.
      APPEND VALUE #( %tky = ls_dept-%tky ) TO failed-department.
      APPEND VALUE #(
        %tky = ls_dept-%tky
        %msg = new_message_with_text(
          severity = if_abap_behv_message=>severity-error
          text = '부서 계층은 최대 10레벨까지 가능합니다'
        )
        %element-deptlevel = if_abap_behv=>mk-on
      ) TO reported-department.
    ENDLOOP.
  ENDMETHOD.

  METHOD calculateDeptLevel.
    " 부서 레벨 자동 계산
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( DepartmentId ParentId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept).
      DATA(lv_level) = 1.

      IF ls_dept-ParentId IS NOT INITIAL.
        SELECT SINGLE dept_level FROM zea_org_department
          WHERE department_id = @ls_dept-ParentId
          INTO @DATA(lv_parent_level).

        lv_level = lv_parent_level + 1.
      ENDIF.

      MODIFY ENTITIES OF zr_orgcompany IN LOCAL MODE
        ENTITY Department
          UPDATE FIELDS ( DeptLevel )
          WITH VALUE #( ( %tky = ls_dept-%tky
                          DeptLevel = lv_level ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD updateDeptPath.
    " 부서 경로 자동 업데이트
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( DepartmentId ParentId DeptCode )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept).
      DATA(lv_path) = |/{ ls_dept-DeptCode }|.

      IF ls_dept-ParentId IS NOT INITIAL.
        SELECT SINGLE dept_path FROM zea_org_department
          WHERE department_id = @ls_dept-ParentId
          INTO @DATA(lv_parent_path).

        lv_path = |{ lv_parent_path }/{ ls_dept-DeptCode }|.
      ENDIF.

      MODIFY ENTITIES OF zr_orgcompany IN LOCAL MODE
        ENTITY Department
          UPDATE FIELDS ( DeptPath )
          WITH VALUE #( ( %tky = ls_dept-%tky
                          DeptPath = lv_path ) ).
    ENDLOOP.
  ENDMETHOD.

  METHOD checkChildrenBeforeDelete.
    " 하위 부서 존재 시 삭제 방지
    READ ENTITIES OF zr_orgcompany IN LOCAL MODE
      ENTITY Department
        FIELDS ( DepartmentId )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_departments).

    LOOP AT lt_departments INTO DATA(ls_dept).
      SELECT SINGLE @abap_true FROM zea_org_department
        WHERE parent_id = @ls_dept-DepartmentId
          AND is_active = 'Y'
        INTO @DATA(lv_has_children).

      IF lv_has_children = abap_true.
        APPEND VALUE #( %tky = ls_dept-%tky ) TO failed-department.
        APPEND VALUE #(
          %tky = ls_dept-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '하위 부서가 존재하여 삭제할 수 없습니다'
          )
        ) TO reported-department.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

### 3. 직원 Behavior Implementation (ZBP_R_ORGEMPLOYEE)

```abap
CLASS lhc_employee DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validateEmployeeCode FOR VALIDATE ON SAVE
      IMPORTING keys FOR Employee~validateEmployeeCode.

    METHODS validateEmail FOR VALIDATE ON SAVE
      IMPORTING keys FOR Employee~validateEmail.

    METHODS validateResignDate FOR VALIDATE ON SAVE
      IMPORTING keys FOR Employee~validateResignDate.

    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Employee~setDefaultValues.

    METHODS logChanges FOR DETERMINE ON SAVE
      IMPORTING keys FOR Employee~logChanges.

    METHODS activate FOR MODIFY
      IMPORTING keys FOR ACTION Employee~activate RESULT result.

    METHODS deactivate FOR MODIFY
      IMPORTING keys FOR ACTION Employee~deactivate RESULT result.
ENDCLASS.

CLASS lhc_employee IMPLEMENTATION.
  METHOD validateEmployeeCode.
    " 직원 코드 중복 검증
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Employee
        FIELDS ( EmployeeCode )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_employees).

    LOOP AT lt_employees INTO DATA(ls_employee) WHERE EmployeeCode IS NOT INITIAL.
      SELECT SINGLE @abap_true FROM zea_org_employee
        WHERE employee_code = @ls_employee-EmployeeCode
          AND employee_id <> @ls_employee-EmployeeId
        INTO @DATA(lv_exists).

      IF lv_exists = abap_true.
        APPEND VALUE #( %tky = ls_employee-%tky ) TO failed-employee.
        APPEND VALUE #(
          %tky = ls_employee-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |직원 코드 { ls_employee-EmployeeCode }는 이미 존재합니다|
          )
          %element-employeecode = if_abap_behv=>mk-on
        ) TO reported-employee.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateEmail.
    " 이메일 형식 및 중복 검증
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Employee
        FIELDS ( Email )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_employees).

    LOOP AT lt_employees INTO DATA(ls_employee).
      " 이메일 형식 검증
      IF ls_employee-Email CN '@.'.
        " 간단한 형식 검증
      ELSE.
        APPEND VALUE #( %tky = ls_employee-%tky ) TO failed-employee.
        APPEND VALUE #(
          %tky = ls_employee-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '이메일 형식이 올바르지 않습니다'
          )
          %element-email = if_abap_behv=>mk-on
        ) TO reported-employee.
        CONTINUE.
      ENDIF.

      " 이메일 중복 검증
      SELECT SINGLE @abap_true FROM zea_org_employee
        WHERE email = @ls_employee-Email
          AND employee_id <> @ls_employee-EmployeeId
        INTO @DATA(lv_exists).

      IF lv_exists = abap_true.
        APPEND VALUE #( %tky = ls_employee-%tky ) TO failed-employee.
        APPEND VALUE #(
          %tky = ls_employee-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = |이메일 { ls_employee-Email }은 이미 사용 중입니다|
          )
          %element-email = if_abap_behv=>mk-on
        ) TO reported-employee.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD validateResignDate.
    " 퇴사일 검증 (입사일 이후)
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Employee
        FIELDS ( HireDate ResignDate )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_employees).

    LOOP AT lt_employees INTO DATA(ls_employee) WHERE ResignDate IS NOT INITIAL.
      IF ls_employee-ResignDate <= ls_employee-HireDate.
        APPEND VALUE #( %tky = ls_employee-%tky ) TO failed-employee.
        APPEND VALUE #(
          %tky = ls_employee-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '퇴사일은 입사일 이후여야 합니다'
          )
          %element-resigndate = if_abap_behv=>mk-on
        ) TO reported-employee.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD setDefaultValues.
    " UUID 생성 및 기본값 설정
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Employee
        FIELDS ( EmployeeId IsActive )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_employees).

    MODIFY ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Employee
        UPDATE FIELDS ( EmployeeId IsActive )
        WITH VALUE #( FOR ls_employee IN lt_employees (
          %tky = ls_employee-%tky
          EmployeeId = COND #( WHEN ls_employee-EmployeeId IS INITIAL
                               THEN cl_system_uuid=>create_uuid_x16_static( )
                               ELSE ls_employee-EmployeeId )
          IsActive = COND #( WHEN ls_employee-IsActive IS INITIAL
                             THEN 'Y'
                             ELSE ls_employee-IsActive )
        ) ).
  ENDMETHOD.
ENDCLASS.
```

### 4. 직원 부서 소속 Behavior Implementation (ZBP_R_ORGEMPDEPT)

```abap
CLASS lhc_assignment DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS validatePrimaryAssignment FOR VALIDATE ON SAVE
      IMPORTING keys FOR Assignment~validatePrimaryAssignment.

    METHODS validatePeriod FOR VALIDATE ON SAVE
      IMPORTING keys FOR Assignment~validatePeriod.

    METHODS checkPeriodOverlap FOR VALIDATE ON SAVE
      IMPORTING keys FOR Assignment~checkPeriodOverlap.

    METHODS setDefaultValues FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Assignment~setDefaultValues.

    METHODS managePrimaryAssignment FOR DETERMINE ON MODIFY
      IMPORTING keys FOR Assignment~managePrimaryAssignment.
ENDCLASS.

CLASS lhc_assignment IMPLEMENTATION.
  METHOD validatePrimaryAssignment.
    " 최소 하나의 주 소속 보장
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Assignment
        FIELDS ( EmployeeId IsPrimary )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_assignments).

    DATA lt_employees TYPE STANDARD TABLE OF sysuuid_x16.
    lt_employees = VALUE #( FOR ls_assign IN lt_assignments ( ls_assign-EmployeeId ) ).
    SORT lt_employees.
    DELETE ADJACENT DUPLICATES FROM lt_employees.

    LOOP AT lt_employees INTO DATA(lv_employee_id).
      SELECT COUNT(*) FROM zea_org_emp_dept
        WHERE employee_id = @lv_employee_id
          AND is_primary = 'X'
          AND is_active = 'Y'
        INTO @DATA(lv_primary_count).

      IF lv_primary_count = 0.
        " 주 소속이 없는 경우 경고
        LOOP AT lt_assignments INTO DATA(ls_assign) WHERE EmployeeId = lv_employee_id.
          APPEND VALUE #(
            %tky = ls_assign-%tky
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-warning
              text = '최소 하나의 주 소속 부서가 필요합니다'
            )
            %element-isprimary = if_abap_behv=>mk-on
          ) TO reported-assignment.
        ENDLOOP.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD validatePeriod.
    " 기간 검증 (종료일 >= 시작일)
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Assignment
        FIELDS ( StartDate EndDate )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_assignments).

    LOOP AT lt_assignments INTO DATA(ls_assign) WHERE EndDate IS NOT INITIAL.
      IF ls_assign-EndDate < ls_assign-StartDate.
        APPEND VALUE #( %tky = ls_assign-%tky ) TO failed-assignment.
        APPEND VALUE #(
          %tky = ls_assign-%tky
          %msg = new_message_with_text(
            severity = if_abap_behv_message=>severity-error
            text = '종료일은 시작일 이후여야 합니다'
          )
          %element-enddate = if_abap_behv=>mk-on
        ) TO reported-assignment.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD checkPeriodOverlap.
    " 기간 중복 검증
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Assignment
        FIELDS ( EmployeeId DepartmentId StartDate EndDate )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_assignments).

    LOOP AT lt_assignments INTO DATA(ls_assign).
      SELECT * FROM zea_org_emp_dept
        WHERE employee_id = @ls_assign-EmployeeId
          AND department_id = @ls_assign-DepartmentId
          AND assignment_id <> @ls_assign-AssignmentId
          AND is_active = 'Y'
        INTO TABLE @DATA(lt_existing).

      LOOP AT lt_existing INTO DATA(ls_existing).
        DATA(lv_overlap) = abap_false.

        " 기간 중복 체크 로직
        IF ls_assign-EndDate IS INITIAL.
          " 신규 소속이 종료일 없음
          IF ls_existing-end_date IS INITIAL OR
             ls_existing-end_date >= ls_assign-StartDate.
            lv_overlap = abap_true.
          ENDIF.
        ELSE.
          " 신규 소속이 종료일 있음
          IF ls_existing-end_date IS INITIAL.
            IF ls_existing-start_date <= ls_assign-EndDate.
              lv_overlap = abap_true.
            ENDIF.
          ELSE.
            IF NOT ( ls_assign-EndDate < ls_existing-start_date OR
                     ls_assign-StartDate > ls_existing-end_date ).
              lv_overlap = abap_true.
            ENDIF.
          ENDIF.
        ENDIF.

        IF lv_overlap = abap_true.
          APPEND VALUE #( %tky = ls_assign-%tky ) TO failed-assignment.
          APPEND VALUE #(
            %tky = ls_assign-%tky
            %msg = new_message_with_text(
              severity = if_abap_behv_message=>severity-error
              text = '소속 기간이 중복됩니다'
            )
            %element-startdate = if_abap_behv=>mk-on
            %element-enddate = if_abap_behv=>mk-on
          ) TO reported-assignment.
          EXIT.
        ENDIF.
      ENDLOOP.
    ENDLOOP.
  ENDMETHOD.

  METHOD managePrimaryAssignment.
    " 주 소속 관리 (하나만 유지)
    READ ENTITIES OF zr_orgemployee IN LOCAL MODE
      ENTITY Assignment
        FIELDS ( EmployeeId IsPrimary )
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_assignments).

    LOOP AT lt_assignments INTO DATA(ls_assign) WHERE IsPrimary = 'X'.
      " 기존 주 소속 해제
      UPDATE zea_org_emp_dept
        SET is_primary = ''
        WHERE employee_id = @ls_assign-EmployeeId
          AND assignment_id <> @ls_assign-AssignmentId
          AND is_primary = 'X'
          AND is_active = 'Y'.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

## Value Help Views

### 1. ZI_ORGCOMPANY_VH (회사 Value Help)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회사 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_ORGCOMPANY_VH
  as select from ZI_ORGCOMPANY
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['CompanyName']
  key CompanyId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      CompanyCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      CompanyName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #LOW
      CompanyNameEn,

      BusinessNumber,
      CeoName,
      IsActive
}
where
  IsActive = 'Y'
```

### 2. ZI_ORGDEPARTMENT_VH (부서 Value Help - 계층 구조 지원)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '부서 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #M
define view entity ZI_ORGDEPARTMENT_VH
  as select from ZI_ORGDEPARTMENT
  association [0..1] to ZI_ORGCOMPANY_VH as _Company
    on $projection.CompanyId = _Company.CompanyId
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['DeptName']
  key DepartmentId,

      @Consumption.filter.mandatory: true
      @ObjectModel.foreignKey.association: '_Company'
      CompanyId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      DeptCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      DeptName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #LOW
      DeptNameEn,

      ParentId,

      @UI.hidden: false
      DeptLevel,

      @UI.hidden: false
      @EndUserText.label: '부서 경로'
      DeptPath,

      ManagerId,
      SortOrder,
      IsActive,

      // Associations
      _Company
}
where
  IsActive = 'Y'
```

### 3. ZI_ORGEMPLOYEE_VH (직원 Value Help)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '직원 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #M
define view entity ZI_ORGEMPLOYEE_VH
  as select from ZI_ORGEMPLOYEE as Employee
  association [0..1] to ZI_ORGEMPDEPT as _PrimaryAssignment
    on  Employee.EmployeeId = _PrimaryAssignment.EmployeeId
    and _PrimaryAssignment.IsPrimary = 'X'
    and _PrimaryAssignment.IsActive = 'Y'
  association [0..1] to ZI_ORGDEPARTMENT_VH as _PrimaryDepartment
    on _PrimaryAssignment.DepartmentId = _PrimaryDepartment.DepartmentId
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @ObjectModel.text.element: ['EmployeeName']
  key Employee.EmployeeId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      Employee.EmployeeCode,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      Employee.EmployeeName,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #LOW
      Employee.EmployeeNameEn,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      Employee.Email,

      Employee.Phone,
      Employee.HireDate,
      Employee.PositionCode,
      Employee.JobTitle,
      Employee.IsActive,

      // 현재 주 소속 부서 정보
      _PrimaryDepartment.DepartmentId  as PrimaryDepartmentId,
      _PrimaryDepartment.DeptCode      as PrimaryDeptCode,
      _PrimaryDepartment.DeptName      as PrimaryDeptName,
      _PrimaryDepartment.DeptPath      as PrimaryDeptPath,

      // Associations
      _PrimaryAssignment,
      _PrimaryDepartment
}
where
  Employee.IsActive = 'Y'
```

## Service Definition

```abap
@EndUserText.label: '조직 관리 서비스'
define service ZUI_ORG_O4 {
  expose ZC_ORGCOMPANY as Company;
  expose ZC_ORGDEPARTMENT as Department;
  expose ZC_ORGEMPLOYEE as Employee;
  expose ZC_ORGEMPDEPT as EmployeeDepartment;
}
```

## Metadata Extensions

### 1. ZC_ORGCOMPANY.ddlx (회사 UI 어노테이션)

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '회사',
    typeNamePlural: '회사 목록',
    title: { type: #STANDARD, value: 'CompanyName' }
  }
}
annotate view ZC_ORGCOMPANY with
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
      id: 'Departments',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '부서 목록',
      position: 20,
      targetElement: '_Departments'
    }
  ]

  @UI.hidden: true
  CompanyId;

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH, label: '회사 코드' } ],
    identification: [ { position: 10, label: '회사 코드' } ],
    selectionField: [ { position: 10 } ]
  }
  @EndUserText.label: '회사 코드'
  CompanyCode;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH, label: '회사명' } ],
    identification: [ { position: 20, label: '회사명' } ],
    selectionField: [ { position: 20 } ]
  }
  @EndUserText.label: '회사명'
  CompanyName;

  @UI: {
    lineItem: [ { position: 30, label: '영문명' } ],
    identification: [ { position: 30, label: '영문명' } ]
  }
  @EndUserText.label: '영문명'
  CompanyNameEn;

  @UI: {
    identification: [ { position: 40, label: '사업자등록번호' } ]
  }
  @EndUserText.label: '사업자등록번호'
  BusinessNumber;

  @UI: {
    identification: [ { position: 50, label: '대표자명' } ]
  }
  @EndUserText.label: '대표자명'
  CeoName;

  @UI: {
    identification: [ { position: 60, label: '주소' } ]
  }
  @EndUserText.label: '주소'
  Address;

  @UI: {
    identification: [ { position: 70, label: '전화번호' } ]
  }
  @EndUserText.label: '전화번호'
  Phone;

  @UI: {
    lineItem: [ { position: 40, importance: #HIGH, label: '사용 여부' } ],
    identification: [ { position: 80, label: '사용 여부' } ],
    selectionField: [ { position: 30 } ]
  }
  @EndUserText.label: '사용 여부'
  IsActive;

  @UI.hidden: true
  CreatedBy;

  @UI.hidden: true
  CreatedAt;

  @UI.hidden: true
  LastChangedBy;

  @UI.hidden: true
  LastChangedAt;

  @UI.hidden: true
  LocalLastChangedAt;
}
```

이 설계 문서는 SAP RAP 조직모듈의 전체적인 아키텍처와 구현 방향을 제시하며, 웹 프로그램 조직 스펙을 SAP RAP 환경에 맞게 변환했습니다.
