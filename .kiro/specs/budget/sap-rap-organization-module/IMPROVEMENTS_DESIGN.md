# 조직 모듈 개선사항 상세 설계

## 문서 정보
- **작성일**: 2025-10-23
- **작성자**: AI Agent (Claude Code)
- **기반 문서**: `IMPROVEMENTS.md`
- **버전**: v1.0

---

## 1. Value Help View 상세 설계

### 1.1 ZI_ORGCOMPANY_VH (회사 Value Help)

#### 목적
사용자가 회사를 선택할 때 사용하는 Value Help View로, 활성 회사만 표시하고 코드/이름으로 검색 가능

#### CDS View 정의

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

#### 주요 특징
- **검색 필드**: CompanyCode, CompanyName, CompanyNameEn
- **검색 우선순위**: CompanyCode (HIGH) > CompanyName (MEDIUM) > CompanyNameEn (LOW)
- **필터**: 활성 회사만 표시 (IsActive = 'Y')
- **Text Element**: CompanyName을 CompanyId의 텍스트로 사용

#### 사용처
1. 부서 생성 시 회사 선택 (ZC_ORGDEPARTMENT.CompanyId)
2. 직원 조회 시 회사 필터링
3. 예산 편성 시 회사 선택 (Budget Module 통합)

#### Consumption View에서 사용 예시

```abap
annotate view ZC_ORGDEPARTMENT with
{
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGCOMPANY_VH',
        element: 'CompanyId'
      },
      presentationVariant: [
        {
          sortOrder: [
            { by: 'CompanyCode', direction: #ASC }
          ],
          visualizations: [
            { type: #AS_LINEITEM }
          ]
        }
      ]
    }
  ]
  @EndUserText.label: '회사'
  CompanyId;
}
```

---

### 1.2 ZI_ORGDEPARTMENT_VH (부서 Value Help - 계층 구조 지원)

#### 목적
부서 선택 시 계층 구조를 시각적으로 표현하여 사용자가 조직 구조를 이해하기 쉽게 함

#### CDS View 정의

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

#### 계층 구조 표현 로직

DeptPath 필드를 활용하여 계층 구조를 표시:
- 예: "본사/기획팀/전략팀"
- Value Help 팝업에서 DeptPath를 표시하여 사용자가 부서의 위치를 쉽게 파악

#### 주요 특징
- **검색 필드**: DeptCode, DeptName, DeptNameEn, DeptPath
- **필수 필터**: CompanyId (회사별 부서 표시)
- **정렬**: DeptPath (계층 순서) → SortOrder (동일 레벨 내 순서)
- **계층 표시**: DeptLevel을 활용하여 들여쓰기 가능 (UI Customization 필요)

#### 사용처
1. 부서 생성 시 상위 부서 선택 (ZC_ORGDEPARTMENT.ParentId)
2. 부서 이동 Action 파라미터 (moveDepartment)
3. 직원 소속 배정 시 부서 선택 (ZC_ORGEMPDEPT.DepartmentId)
4. 예산 편성 시 부서 선택 (Budget Module 통합)

#### Consumption View에서 사용 예시

```abap
annotate view ZC_ORGDEPARTMENT with
{
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGDEPARTMENT_VH',
        element: 'DepartmentId'
      },
      additionalBinding: [
        { localElement: 'CompanyId', element: 'CompanyId', usage: #FILTER }
      ],
      presentationVariant: [
        {
          sortOrder: [
            { by: 'DeptPath', direction: #ASC },
            { by: 'SortOrder', direction: #ASC }
          ],
          visualizations: [
            { type: #AS_LINEITEM }
          ]
        }
      ]
    }
  ]
  @EndUserText.label: '상위 부서'
  ParentId;
}
```

#### Value Help UI 구성

Value Help 팝업에 표시될 컬럼:
1. **부서 코드** (DeptCode) - 20% 너비
2. **부서명** (DeptName) - 30% 너비
3. **부서 경로** (DeptPath) - 40% 너비 ← 계층 구조 표시
4. **부서 레벨** (DeptLevel) - 10% 너비

---

### 1.3 ZI_ORGEMPLOYEE_VH (직원 Value Help)

#### 목적
직원 선택 시 직원 정보와 현재 소속 부서를 함께 표시하여 정확한 직원 식별 가능

#### CDS View 정의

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

#### 주요 특징
- **검색 필드**: EmployeeCode, EmployeeName, EmployeeNameEn, Email
- **추가 정보**: 직급(PositionCode), 직책(JobTitle), 현재 주 소속 부서
- **필터**: 활성 직원만 표시 (IsActive = 'Y')
- **부서별 필터링**: 선택 사항으로 특정 부서의 직원만 표시 가능

#### 사용처
1. 부서장 지정 시 직원 선택 (ZC_ORGDEPARTMENT.ManagerId)
2. 직원 부서 소속 배정 시 직원 선택 (ZC_ORGEMPDEPT.EmployeeId)
3. 예산 승인 워크플로우에서 승인자 선택 (Budget Approval Module 통합)

#### Consumption View에서 사용 예시

```abap
annotate view ZC_ORGDEPARTMENT with
{
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGEMPLOYEE_VH',
        element: 'EmployeeId'
      },
      additionalBinding: [
        { localElement: 'CompanyId', element: 'PrimaryDepartment.CompanyId', usage: #FILTER }
      ],
      presentationVariant: [
        {
          sortOrder: [
            { by: 'EmployeeCode', direction: #ASC }
          ],
          visualizations: [
            { type: #AS_LINEITEM }
          ]
        }
      ]
    }
  ]
  @EndUserText.label: '부서장'
  ManagerId;
}
```

#### Value Help UI 구성

Value Help 팝업에 표시될 컬럼:
1. **직원 코드** (EmployeeCode) - 15% 너비
2. **직원명** (EmployeeName) - 20% 너비
3. **이메일** (Email) - 25% 너비
4. **현재 부서** (PrimaryDeptName) - 20% 너비
5. **직급** (PositionCode) - 10% 너비
6. **직책** (JobTitle) - 10% 너비

---

## 2. Behavior Definition 개선사항

### 2.1 Early Numbering 명시

#### ZR_ORGCOMPANY Behavior 수정

```abap
managed implementation in class zbp_r_orgcompany unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGCOMPANY alias Company
persistent table zea_org_company
draft table zea_org_company_d
early numbering  // ← 추가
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
  determination setDefaultValues on save { create; }  // ← timing 명시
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

#### ZR_ORGEMPLOYEE Behavior 수정

```abap
managed implementation in class zbp_r_orgemployee unique;
strict ( 2 );
with draft;

define behavior for ZR_ORGEMPLOYEE alias Employee
persistent table zea_org_employee
draft table zea_org_employee_d
early numbering  // ← 추가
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
  determination setDefaultValues on save { create; }  // ← timing 명시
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

---

### 2.2 Side Effects 구현

#### ZR_ORGDEPARTMENT Behavior에 Side Effects 추가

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

  // ← Side Effects 추가
  side effects
  {
    // 부서 이동 Action 실행 시 모든 부서 Entity 새로고침 (하위 부서들의 DeptLevel, DeptPath 업데이트 반영)
    action moveDepartment affects entity Department;

    // ParentId 변경 시 DeptLevel, DeptPath 자동 새로고침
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

#### ZR_ORGEMPDEPT Behavior에 Side Effects 추가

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

  // ← Side Effects 추가
  side effects
  {
    // IsPrimary 변경 시 동일 직원의 모든 소속 레코드 새로고침
    // (managePrimaryAssignment Determination에서 기존 주 소속을 해제하므로 UI 반영 필요)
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

---

## 3. Metadata Extension 개선사항

### 3.1 ZC_ORGDEPARTMENT Metadata Extension에 Tree Table UI Annotations 추가

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '부서',
    typeNamePlural: '부서 목록',
    title: { type: #STANDARD, value: 'DeptName' },
    description: { value: 'DeptPath' }
  },

  // Tree Table을 위한 Presentation Variant
  presentationVariant: [{
    sortOrder: [
      { by: 'DeptPath', direction: #ASC },
      { by: 'SortOrder', direction: #ASC }
    ],
    visualizations: [{ type: #AS_LINEITEM }]
  }]
}
annotate view ZC_ORGDEPARTMENT with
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
      id: 'ChildDepartments',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '하위 부서',
      position: 20,
      targetElement: '_ChildDepts'
    },
    {
      id: 'Employees',
      purpose: #STANDARD,
      type: #LINEITEM_REFERENCE,
      label: '소속 직원',
      position: 30,
      targetElement: '_Assignments'
    }
  ]

  @UI.hidden: true
  DepartmentId;

  @UI.hidden: true
  CompanyId;

  @UI: {
    lineItem: [
      {
        position: 10,
        importance: #HIGH,
        label: '부서 코드'
      }
    ],
    identification: [
      {
        position: 10,
        label: '부서 코드'
      }
    ],
    selectionField: [{ position: 10 }]
  }
  @EndUserText.label: '부서 코드'
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGDEPARTMENT_VH',
        element: 'DeptCode'
      }
    }
  ]
  DeptCode;

  @UI: {
    lineItem: [
      {
        position: 20,
        importance: #HIGH,
        label: '부서명'
      }
    ],
    identification: [
      {
        position: 20,
        label: '부서명'
      }
    ],
    selectionField: [{ position: 20 }]
  }
  @EndUserText.label: '부서명'
  DeptName;

  @UI: {
    lineItem: [
      {
        position: 25,
        importance: #MEDIUM,
        label: '영문명'
      }
    ],
    identification: [
      {
        position: 30,
        label: '영문명'
      }
    ]
  }
  @EndUserText.label: '영문명'
  DeptNameEn;

  @UI: {
    lineItem: [
      {
        position: 30,
        importance: #MEDIUM,
        label: '상위 부서'
      }
    ],
    identification: [
      {
        position: 40,
        label: '상위 부서'
      }
    ]
  }
  @EndUserText.label: '상위 부서'
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGDEPARTMENT_VH',
        element: 'DepartmentId'
      },
      additionalBinding: [
        { localElement: 'CompanyId', element: 'CompanyId', usage: #FILTER }
      ]
    }
  ]
  ParentId;

  @UI: {
    lineItem: [
      {
        position: 35,
        importance: #LOW,
        label: '부서 레벨'
      }
    ],
    identification: [
      {
        position: 45,
        label: '부서 레벨'
      }
    ]
  }
  @EndUserText.label: '부서 레벨'
  DeptLevel;

  @UI: {
    lineItem: [
      {
        position: 40,
        importance: #LOW,
        label: '부서 경로'
      }
    ],
    identification: [
      {
        position: 50,
        label: '부서 경로'
      }
    ]
  }
  @EndUserText.label: '부서 경로'
  DeptPath;

  @UI: {
    lineItem: [
      {
        position: 45,
        importance: #LOW,
        label: '정렬 순서'
      }
    ],
    identification: [
      {
        position: 55,
        label: '정렬 순서'
      }
    ]
  }
  @EndUserText.label: '정렬 순서'
  SortOrder;

  @UI: {
    lineItem: [
      {
        position: 50,
        importance: #MEDIUM,
        label: '부서장'
      }
    ],
    identification: [
      {
        position: 60,
        label: '부서장'
      }
    ]
  }
  @EndUserText.label: '부서장'
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_ORGEMPLOYEE_VH',
        element: 'EmployeeId'
      },
      additionalBinding: [
        { localElement: 'CompanyId', element: 'PrimaryDepartment.CompanyId', usage: #FILTER }
      ]
    }
  ]
  ManagerId;

  @UI: {
    lineItem: [
      {
        position: 60,
        importance: #HIGH,
        label: '사용 여부'
      }
    ],
    identification: [
      {
        position: 70,
        label: '사용 여부'
      }
    ],
    selectionField: [{ position: 30 }]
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

---

## 4. 성능 최적화

### 4.1 데이터베이스 인덱스

#### ZEA_ORG_COMPANY 인덱스

```sql
-- Value Help 검색 성능 최적화
CREATE INDEX ZEA_ORG_COMPANY~001 ON ZEA_ORG_COMPANY (
  is_active,
  company_code,
  company_name
);
```

#### ZEA_ORG_DEPARTMENT 인덱스

```sql
-- Value Help 검색 성능 최적화
CREATE INDEX ZEA_ORG_DEPARTMENT~001 ON ZEA_ORG_DEPARTMENT (
  is_active,
  company_id,
  dept_path,
  dept_code
);

-- 계층 구조 조회 성능 최적화
CREATE INDEX ZEA_ORG_DEPARTMENT~002 ON ZEA_ORG_DEPARTMENT (
  company_id,
  parent_id,
  is_active
);

-- Tree Table 정렬 성능 최적화
CREATE INDEX ZEA_ORG_DEPARTMENT~003 ON ZEA_ORG_DEPARTMENT (
  company_id,
  dept_path,
  sort_order,
  is_active
);
```

#### ZEA_ORG_EMPLOYEE 인덱스

```sql
-- Value Help 검색 성능 최적화
CREATE INDEX ZEA_ORG_EMPLOYEE~001 ON ZEA_ORG_EMPLOYEE (
  is_active,
  employee_code,
  employee_name,
  email
);
```

#### ZEA_ORG_EMP_DEPT 인덱스

```sql
-- 주 소속 부서 조회 성능 최적화
CREATE INDEX ZEA_ORG_EMP_DEPT~001 ON ZEA_ORG_EMP_DEPT (
  employee_id,
  is_primary,
  is_active
);

-- 부서별 직원 목록 조회 성능 최적화
CREATE INDEX ZEA_ORG_EMP_DEPT~002 ON ZEA_ORG_EMP_DEPT (
  department_id,
  is_active,
  is_primary
);
```

---

## 5. 보안 고려사항

### 5.1 Value Help View 접근 제어 (DCL)

#### ZI_ORGCOMPANY_VH DCL

```abap
@EndUserText.label: 'Company ValueHelp - Authorization'
@MappingRole: true
define role ZI_ORGCOMPANY_VH {
  grant select on ZI_ORGCOMPANY_VH
    where
      // 사용자의 회사 범위 권한 확인
      ( CompanyId = aspect pfcg_auth(
          ZEA_ORG_AUTH,
          BUKRS,
          ACTVT = '03'
        ) )
      or ( inheriting conditions from entity ZR_ORGCOMPANY );
}
```

#### ZI_ORGDEPARTMENT_VH DCL

```abap
@EndUserText.label: 'Department ValueHelp - Authorization'
@MappingRole: true
define role ZI_ORGDEPARTMENT_VH {
  grant select on ZI_ORGDEPARTMENT_VH
    where
      // 사용자의 조직 범위 권한 확인 (계층 권한 상속 지원)
      ( DeptPath like concat( aspect pfcg_auth(
          ZEA_ORG_AUTH,
          ORGEH,
          ACTVT = '03'
        ), '%' ) )
      or ( inheriting conditions from entity ZR_ORGDEPARTMENT );
}
```

#### ZI_ORGEMPLOYEE_VH DCL

```abap
@EndUserText.label: 'Employee ValueHelp - Authorization'
@MappingRole: true
define role ZI_ORGEMPLOYEE_VH {
  grant select on ZI_ORGEMPLOYEE_VH
    where
      // 사용자의 조직 범위 내 직원만 조회 가능
      ( PrimaryDepartment.DeptPath like concat( aspect pfcg_auth(
          ZEA_ORG_AUTH,
          ORGEH,
          ACTVT = '03'
        ), '%' ) )
      or ( inheriting conditions from entity ZR_ORGEMPLOYEE );
}
```

---

## 6. 구현 우선순위 및 예상 공수

| 순번 | 작업 내용 | 우선순위 | 예상 공수 | 의존성 |
|------|----------|----------|----------|--------|
| 1 | ZI_ORGCOMPANY_VH CDS View 생성 | High | 0.5일 | 없음 |
| 2 | ZI_ORGDEPARTMENT_VH CDS View 생성 | High | 1일 | DeptPath 필드 활용 |
| 3 | ZI_ORGEMPLOYEE_VH CDS View 생성 | High | 1일 | ZI_ORGEMPDEPT 연계 |
| 4 | ZC_ORGCOMPANY Metadata Extension 업데이트 | High | 0.5일 | #1 완료 후 |
| 5 | ZC_ORGDEPARTMENT Metadata Extension 업데이트 | High | 1일 | #2 완료 후 |
| 6 | ZC_ORGEMPLOYEE Metadata Extension 업데이트 | High | 0.5일 | #3 완료 후 |
| 7 | ZR_ORGCOMPANY Behavior Definition (early numbering) | Medium | 0.25일 | 없음 |
| 8 | ZR_ORGEMPLOYEE Behavior Definition (early numbering) | Medium | 0.25일 | 없음 |
| 9 | ZR_ORGDEPARTMENT Behavior Definition (side effects) | Medium | 0.5일 | moveDepartment Action 구현 |
| 10 | ZR_ORGEMPDEPT Behavior Definition (side effects) | Medium | 0.5일 | managePrimaryAssignment Determination 구현 |
| 11 | 데이터베이스 인덱스 생성 | High | 0.5일 | 없음 |
| 12 | Value Help DCL 정의 | Low | 1일 | #1, #2, #3 완료 후 |
| 13 | Unit Test 작성 | Medium | 1일 | 전체 구현 완료 후 |
| 14 | 통합 테스트 및 QA | Low | 1일 | 전체 구현 완료 후 |

**총 예상 공수**: **9.5일** (약 2주)

---

## 7. 검증 기준

### 7.1 기능 검증

- [ ] 회사 ValueHelp에서 회사 코드/이름으로 검색 가능
- [ ] 부서 ValueHelp에서 계층 구조(DeptPath)가 표시됨
- [ ] 직원 ValueHelp에서 현재 소속 부서 정보가 표시됨
- [ ] 부서 이동 후 하위 부서의 DeptLevel, DeptPath가 UI에 즉시 반영됨
- [ ] 주 소속 변경 후 기존 주 소속이 UI에 즉시 해제됨

### 7.2 성능 검증

- [ ] 회사 ValueHelp 응답 시간 < 500ms (100개 회사 기준)
- [ ] 부서 ValueHelp 응답 시간 < 1초 (10,000개 부서 기준)
- [ ] 직원 ValueHelp 응답 시간 < 2초 (100,000명 기준)
- [ ] Tree Table 초기 로딩 시간 < 2초 (10,000개 부서 기준)

### 7.3 보안 검증

- [ ] 사용자 권한 범위 밖의 회사는 ValueHelp에 표시 안 됨
- [ ] 사용자 권한 범위 밖의 부서는 ValueHelp에 표시 안 됨
- [ ] 계층 권한 상속이 정상 작동 (상위 부서 권한 → 하위 부서 접근 가능)

---

## 8. 다음 단계

1. ✅ 상세 설계 문서 작성 완료 (본 문서)
2. ⏭️ 구현 계획 문서 작성 (`IMPROVEMENTS_TASKS.md`)
3. ⏭️ Phase 1 구현: ValueHelp Views 3개 생성
4. ⏭️ Phase 2 구현: Behavior Definition 개선
5. ⏭️ Phase 3 구현: Metadata Extension 업데이트
6. ⏭️ 테스트 및 QA
