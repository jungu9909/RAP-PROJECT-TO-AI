# 조직 모듈 설계 검토 개선사항

## 1. 개요

### 1.1 목적
SAP RAP 조직모듈의 현재 설계를 검토하여 다음 항목의 개선사항을 도출:
- **Fiori Element Type의 적절성** - 목적에 부합하는 UI 패턴 사용
- **Value Help 구성의 완전성** - 사용자 편의성 및 데이터 무결성
- **RAP Best Practice 준수** - SAP RAP100/110 워크샵 기반 표준 아키텍처
- **다른 모듈과의 일관성** - 예산 시스템 내 다른 모듈들과의 패턴 통일

### 1.2 검토 범위
- 회사(Company) 엔티티
- 부서(Department) 엔티티 - 계층 구조 특성
- 직원(Employee) 엔티티
- 직원 부서 소속(EmployeeDepartment) 엔티티

### 1.3 참고 문서
- `.kiro\specs\budget\common-module-rap\IMPROVEMENTS_BASED_ON_RAP110.md` - RAP Best Practice
- `.kiro\specs\budget\common-module-rap\value-help-design.md` - Value Help 설계 패턴
- `.kiro\specs\fiori_element_type.md` - Fiori Element Type 선택 가이드

---

## 2. 설계 검토 결과 요약

### 2.1 ✅ 적절하게 설계된 항목

#### 2.1.1 Fiori Element Type 선택
- **회사(Company)**: List Report + Object Page (Draft 지원) ✅ 적절
  - CRUD 작업이 필요한 마스터 데이터
  - 하위 부서 목록을 Object Page에서 표시

- **부서(Department)**: List Report (Tree Table) + Object Page ✅ 적절
  - 계층 구조를 Tree Table로 표시
  - 최대 10레벨 계층 지원

- **직원(Employee)**: List Report + Object Page (Draft 지원) ✅ 적절
  - CRUD 작업이 필요한 마스터 데이터
  - 부서 소속 이력을 Object Page에서 관리

#### 2.1.2 RAP 3-Layer Architecture
- Interface View, Root View, Consumption View 3계층 구조 ✅
- Interface View에서 Association/Composition 금지 원칙 준수 ✅
- Root View에서 Association/Composition 정의 ✅

#### 2.1.3 비즈니스 로직 설계
- Validation 로직 (중복 검증, 형식 검증, 순환 참조 방지 등) ✅
- Determination 로직 (UUID 생성, 레벨 계산, 경로 업데이트 등) ✅
- 변경 이력 추적 (ZEA_ORG_HISTORY) ✅

### 2.2 ⚠️ 개선이 필요한 항목

#### 2.2.1 **High Priority**: Value Help View 설계 누락
- **문제점**:
  - `tasks.md` 14.1~14.3에 Value Help 구현 계획은 있으나 `design.md`에 상세 설계 누락
  - 회사, 부서, 직원 선택 시 사용자 편의성 저하
  - 잘못된 데이터 입력 가능성 증가

- **영향**:
  - 부서 생성 시 회사 선택 불편
  - 부서 이동 시 상위 부서 선택 불편
  - 부서 소속 배정 시 부서/직원 선택 불편
  - 부서장 지정 시 직원 선택 불편

#### 2.2.2 **Medium Priority**: Numbering 전략 명시 부족
- **문제점**:
  - UUID 자동 생성을 사용하지만 Behavior Definition에 `early numbering` 명시 부족
  - RAP Best Practice 미준수

- **영향**:
  - 코드 가독성 저하
  - 향후 유지보수 시 혼란 가능성

#### 2.2.3 **Medium Priority**: Side Effects 구현 누락
- **문제점**:
  - 부서 이동 시 하위 부서 경로/레벨이 자동 업데이트되지만 UI에 즉시 반영 안 됨
  - 주 소속 변경 시 기존 주 소속이 자동 해제되지만 UI에 즉시 반영 안 됨

- **영향**:
  - 사용자가 변경 사항을 즉시 확인하려면 화면 새로고침 필요
  - 사용자 경험 저하

#### 2.2.4 **Low Priority**: Tree Table UI Annotations 상세 설계 부족
- **문제점**:
  - `requirements.md` 8.3에 Tree Table 요구사항은 있으나 `design.md`에 상세 UI Annotations 설계 부족
  - `@UI.presentationVariant`, `@UI.lineItem`의 Tree 관련 설정 누락

- **영향**:
  - 개발 단계에서 Tree Table 구현 시행착오 가능성

---

## 3. 우선순위별 개선 요구사항

### 3.1 High Priority - Value Help View 설계 및 구현

#### REQ-IMP-001: 회사 ValueHelp View 생성

**현재 상태**:
- Value Help 구현 계획만 있음 (tasks.md 14.1)
- 상세 설계 누락

**요구사항**:
- `ZI_ORGCOMPANY_VH` ValueHelp View 생성
- Common Module의 Value Help 패턴 적용

**필요 기능**:
- @Search.searchable 어노테이션으로 검색 최적화
- CompanyCode, CompanyName으로 검색 가능
- IsActive = 'Y'인 활성 회사만 표시
- @ObjectModel.text.element로 Code-Text 패턴 적용

**사용처**:
- 부서 생성 시 회사 선택
- 직원 조회 시 회사 필터링

**비즈니스 영향**:
- 사용자가 회사를 찾기 어려움
- 비활성화된 회사를 선택할 가능성
- 데이터 입력 오류 증가

---

#### REQ-IMP-002: 부서 ValueHelp View 생성 (계층 구조 지원)

**현재 상태**:
- Value Help 구현 계획만 있음 (tasks.md 14.2)
- 계층 구조 표시 방법 상세 설계 누락

**요구사항**:
- `ZI_ORGDEPARTMENT_VH` ValueHelp View 생성
- 계층 구조를 사용자가 이해하기 쉽게 표시

**필요 기능**:
- @Search.searchable 어노테이션
- DeptCode, DeptName으로 검색 가능
- **DeptPath를 활용하여 계층 구조 표시** (예: "본사/기획팀/전략팀")
- DeptLevel을 활용하여 들여쓰기 표현
- IsActive = 'Y'인 활성 부서만 표시
- 회사별 필터링 지원 (additionalBinding)
- @ObjectModel.text.element로 Code-Text 패턴 적용

**사용처**:
- 부서 생성 시 상위 부서 선택
- 부서장 지정 시 부서 선택
- 직원 소속 배정 시 부서 선택
- 예산 편성 시 부서 선택 (Budget Module과 통합)

**비즈니스 영향**:
- 사용자가 계층 구조를 파악하기 어려움
- 잘못된 상위 부서 선택 가능성
- 부서 이동 시 의도하지 않은 계층 구조 생성 위험

---

#### REQ-IMP-003: 직원 ValueHelp View 생성

**현재 상태**:
- Value Help 구현 계획만 있음 (tasks.md 14.3)
- 상세 설계 누락

**요구사항**:
- `ZI_ORGEMPLOYEE_VH` ValueHelp View 생성
- 직원 검색 편의성 최대화

**필요 기능**:
- @Search.searchable 어노테이션
- EmployeeCode, EmployeeName, Email로 검색 가능
- IsActive = 'Y'인 활성 직원만 표시
- 부서별 필터링 지원 (현재 주 소속 부서 기준)
- 직급(PositionCode), 직책(JobTitle) 정보 포함
- @ObjectModel.text.element로 Code-Text 패턴 적용

**사용처**:
- 부서장 지정 시 직원 선택
- 직원 부서 소속 배정 시 직원 선택
- 예산 승인 워크플로우에서 승인자 선택 (Budget Approval Module과 통합)

**비즈니스 영향**:
- 사용자가 직원을 찾기 어려움
- 퇴사자를 선택할 가능성
- 부서장 지정 시 잘못된 직원 선택 위험

---

### 3.2 Medium Priority #1 - Numbering 전략 명시

#### REQ-IMP-004: Early Numbering 전략 명시

**현재 상태**:
- UUID 자동 생성 로직은 구현되어 있음 (design.md의 setDefaultValues)
- Behavior Definition에 `early numbering` 명시 부족

**요구사항**:
- 모든 Root Entity의 Behavior Definition에 `early numbering` 명시
- Determination `setDefaultValues`와 연계

**변경 내용**:
```cds
// 변경 전
define behavior for ZR_ORGCOMPANY alias Company
persistent table zea_org_company
draft table zea_org_company_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  // ...
}

// 변경 후
define behavior for ZR_ORGCOMPANY alias Company
persistent table zea_org_company
draft table zea_org_company_d
early numbering  // ← 추가
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  // ...
  determination setDefaultValues on save { create; }  // timing을 "on save"로 명시
  // ...
}
```

**적용 대상**:
- ZR_ORGCOMPANY
- ZR_ORGEMPLOYEE
- (ZR_ORGDEPARTMENT, ZR_ORGEMPDEPT는 dependent entity이므로 parent에서 numbering 처리)

**비즈니스 영향**:
- 코드 가독성 향상
- RAP Best Practice 준수
- 향후 유지보수 편의성 증가

---

### 3.3 Medium Priority #2 - Side Effects 구현

#### REQ-IMP-005: 부서 이동 시 Side Effects 구현

**현재 상태**:
- 부서 이동 시 하위 부서의 DeptLevel, DeptPath가 자동 업데이트됨 (design.md의 updateDeptPath)
- 하지만 UI에 즉시 반영되지 않음 (사용자가 새로고침 필요)

**요구사항**:
- 부서 이동 Action 실행 시 Side Effects 정의
- 하위 부서들의 DeptLevel, DeptPath 필드 자동 새로고침

**구현 방법**:
```cds
// Behavior Definition에 추가
define behavior for ZR_ORGDEPARTMENT alias Department
{
  // ...
  side effects
  {
    action moveDepartment affects entity Department;  // 하위 부서 전체 새로고침

    field ParentId affects field DeptLevel, field DeptPath;  // 상위 부서 변경 시 레벨, 경로 자동 업데이트
  }
}
```

**비즈니스 영향**:
- 사용자 경험 개선
- 실시간 데이터 반영으로 혼란 방지

---

#### REQ-IMP-006: 주 소속 변경 시 Side Effects 구현

**현재 상태**:
- 주 소속 변경 시 기존 주 소속이 자동 해제됨 (design.md의 managePrimaryAssignment)
- 하지만 UI에 즉시 반영되지 않음

**요구사항**:
- IsPrimary 필드 변경 시 Side Effects 정의
- 동일 직원의 다른 소속 레코드의 IsPrimary 필드 자동 새로고침

**구현 방법**:
```cds
// Behavior Definition에 추가
define behavior for ZR_ORGEMPDEPT alias Assignment
{
  // ...
  side effects
  {
    field IsPrimary affects entity Assignment;  // 동일 직원의 모든 소속 레코드 새로고침
  }
}
```

**비즈니스 영향**:
- 사용자가 변경 결과를 즉시 확인 가능
- 데이터 정합성 시각적 확인 용이

---

### 3.4 Low Priority - Tree Table UI Annotations 상세 설계

#### REQ-IMP-007: 부서 Tree Table UI Annotations 보완

**현재 상태**:
- requirements.md 8.3에 Tree Table 요구사항만 있음
- design.md에 상세 UI Annotations 설계 부족

**요구사항**:
- 부서 Metadata Extension에 Tree Table 전용 Annotations 추가
- 계층 구조를 시각적으로 명확하게 표현

**필요 Annotations**:
```cds
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '부서',
    typeNamePlural: '부서 목록',
    title: { type: #STANDARD, value: 'DeptName' }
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
  @UI: {
    lineItem: [
      {
        position: 10,
        importance: #HIGH,
        label: '부서 코드'
      }
    ],
    selectionField: [{ position: 10 }]
  }
  DeptCode;

  @UI: {
    lineItem: [
      {
        position: 20,
        importance: #HIGH,
        label: '부서명'
      }
    ],
    selectionField: [{ position: 20 }]
  }
  DeptName;

  @UI: {
    lineItem: [
      {
        position: 30,
        importance: #MEDIUM,
        label: '부서 레벨'
      }
    ]
  }
  DeptLevel;

  // Tree 구조 표시를 위한 Path
  @UI: {
    lineItem: [
      {
        position: 40,
        importance: #LOW,
        label: '부서 경로'
      }
    ]
  }
  DeptPath;

  @UI: {
    lineItem: [
      {
        position: 50,
        importance: #MEDIUM,
        label: '부서장',
        value: '_Manager.EmployeeName'  // Association을 통한 Text 표시
      }
    ]
  }
  ManagerId;

  @UI: {
    lineItem: [
      {
        position: 60,
        importance: #HIGH,
        label: '사용 여부'
      }
    ],
    selectionField: [{ position: 30 }]
  }
  IsActive;
}
```

**추가 고려사항**:
- Fiori Elements는 기본적으로 Tree Table을 직접 지원하지 않음
- 대안 1: DeptPath를 표시하여 계층 구조를 텍스트로 표현 (예: "본사/기획팀/전략팀")
- 대안 2: Custom UI5 Fragment를 사용하여 Tree Table 구현
- 대안 3: Analytical List Page의 Hierarchy 기능 활용 (하지만 읽기 전용)

**비즈니스 영향**:
- 개발 단계에서 구현 방향 명확화
- Tree Table UI/UX 개선

---

## 4. 모듈간 일관성 분석

### 4.1 Common Module과의 비교

#### 4.1.1 Value Help 패턴 일관성 ✅
- **Common Module**:
  - 전용 ValueHelp View 생성 (ZI_EACODE_VH, ZI_EACODE_BY_GROUP_VH, ZI_FISCAL_YEAR_VH)
  - @Search.searchable 활용
  - Context-based filtering (additionalBinding)

- **조직 Module (개선 필요)**:
  - ⚠️ ValueHelp View 설계 누락 → REQ-IMP-001, 002, 003으로 해결

#### 4.1.2 Numbering 전략 일관성 ⚠️
- **Common Module**:
  - Early Numbering 명시 (IMPROVEMENTS_BASED_ON_RAP110.md)

- **조직 Module (개선 필요)**:
  - ⚠️ Early Numbering 명시 부족 → REQ-IMP-004로 해결

#### 4.1.3 Side Effects 패턴 일관성 ⚠️
- **Common Module**:
  - Side Effects 구현 계획 (IMPROVEMENTS_BASED_ON_RAP110.md)

- **조직 Module (개선 필요)**:
  - ⚠️ Side Effects 미구현 → REQ-IMP-005, 006으로 해결

### 4.2 Budget Module과의 통합 고려사항

#### 4.2.1 부서 ValueHelp 통합
- Budget Planning에서 부서 선택 시 조직 모듈의 `ZI_ORGDEPARTMENT_VH` 사용
- 계층 구조를 Budget Module에서도 동일하게 표시
- 예산 편성 권한과 조직 범위 권한 연계

#### 4.2.2 직원 ValueHelp 통합
- Budget Approval에서 승인자 선택 시 조직 모듈의 `ZI_ORGEMPLOYEE_VH` 사용
- 직급/직책 정보를 활용하여 승인 권한 검증

---

## 5. 구현 의존성 및 순서

### 5.1 개선사항 구현 순서

```
Phase 1 (High Priority) - 1주
├─ REQ-IMP-001: 회사 ValueHelp View
├─ REQ-IMP-002: 부서 ValueHelp View (계층 구조)
└─ REQ-IMP-003: 직원 ValueHelp View

Phase 2 (Medium Priority) - 3일
├─ REQ-IMP-004: Early Numbering 명시
├─ REQ-IMP-005: 부서 이동 Side Effects
└─ REQ-IMP-006: 주 소속 Side Effects

Phase 3 (Low Priority) - 2일
└─ REQ-IMP-007: Tree Table UI Annotations
```

### 5.2 의존성 관계

```
REQ-IMP-002 (부서 ValueHelp)
  ├─ depends on → DeptPath 필드 (이미 설계됨)
  └─ depends on → DeptLevel 필드 (이미 설계됨)

REQ-IMP-003 (직원 ValueHelp)
  └─ depends on → ZI_ORGEMPDEPT (부서 소속 정보)

REQ-IMP-005 (부서 이동 Side Effects)
  └─ depends on → moveDepartment Action 구현

REQ-IMP-006 (주 소속 Side Effects)
  └─ depends on → managePrimaryAssignment Determination 구현
```

---

## 6. 보안 고려사항

### 6.1 ValueHelp View 접근 제어

**요구사항**:
- ValueHelp View는 사용자의 조직 범위 권한에 따라 필터링 필요
- DCL (Data Control Language) 적용

**구현 방법**:
```cds
// ZI_ORGDEPARTMENT_VH에 대한 DCL
@EndUserText.label: 'Department ValueHelp - Authorization'
@MappingRole: true
define role ZI_ORGDEPARTMENT_VH {
  grant select on ZI_ORGDEPARTMENT_VH
    where
      // 사용자의 조직 범위 내 부서만 조회 가능
      ( CompanyId = aspect pfcg_auth(
          ZEA_ORG_AUTH,
          BUKRS,
          ACTVT = '03'
        ) )
      or ( inheriting conditions from entity ZR_ORGDEPARTMENT );
}
```

### 6.2 계층 구조 권한 상속

**요구사항**:
- 상위 부서 권한이 있으면 하위 부서에도 접근 가능
- DeptPath를 활용한 권한 필터링

**구현 방법**:
- 사용자 권한 테이블(ZEA_ORG_USER_SCOPE)에서 권한 있는 부서의 DeptPath 조회
- ValueHelp View에서 `DeptPath LIKE '<권한부서Path>%'` 조건 적용

---

## 7. 성능 고려사항

### 7.1 ValueHelp View 성능 최적화

**요구사항**:
- 대용량 데이터 (회사 100개, 부서 10,000개, 직원 100,000명) 환경에서도 빠른 응답
- 검색 필드에 데이터베이스 인덱스 필요

**권장 인덱스**:
```sql
-- 회사 ValueHelp 인덱스
CREATE INDEX ZI_COMPANY_VH_01 ON ZEA_ORG_COMPANY (
  IS_ACTIVE,
  COMPANY_CODE,
  COMPANY_NAME
);

-- 부서 ValueHelp 인덱스
CREATE INDEX ZI_DEPT_VH_01 ON ZEA_ORG_DEPARTMENT (
  IS_ACTIVE,
  COMPANY_ID,
  DEPT_PATH,  -- 계층 구조 검색
  DEPT_CODE
);

-- 직원 ValueHelp 인덱스
CREATE INDEX ZI_EMP_VH_01 ON ZEA_ORG_EMPLOYEE (
  IS_ACTIVE,
  EMPLOYEE_CODE,
  EMPLOYEE_NAME,
  EMAIL
);
```

### 7.2 Tree Table 성능

**요구사항**:
- 부서 계층이 10레벨, 10,000개 부서일 때도 Tree Table이 빠르게 로딩되어야 함
- DeptPath 정렬 및 필터링 최적화

**성능 목표**:
- Tree Table 초기 로딩: 2초 이내
- 노드 확장/축소: 500ms 이내

---

## 8. 테스트 요구사항

### 8.1 ValueHelp 테스트

**Test Case 1**: 회사 ValueHelp 검색
- 회사 코드로 검색 → 정확한 결과 반환
- 회사명으로 검색 → 부분 일치 결과 반환
- 비활성화 회사는 표시 안 됨 확인

**Test Case 2**: 부서 ValueHelp 계층 구조 표시
- DeptPath가 "본사/기획팀/전략팀" 형식으로 표시되는지 확인
- 회사 필터링 시 해당 회사의 부서만 표시되는지 확인
- 레벨별 들여쓰기 확인 (UI)

**Test Case 3**: 직원 ValueHelp 부서별 필터링
- 특정 부서의 직원만 표시되는지 확인
- 직급, 직책 정보가 표시되는지 확인
- 퇴사자는 표시 안 됨 확인

### 8.2 Side Effects 테스트

**Test Case 1**: 부서 이동 후 UI 자동 새로고침
- 부서를 다른 상위 부서로 이동
- 하위 부서의 DeptLevel, DeptPath가 UI에 즉시 반영되는지 확인
- 새로고침 없이 확인 가능한지 검증

**Test Case 2**: 주 소속 변경 후 UI 자동 새로고침
- 직원의 주 소속 부서 변경
- 기존 주 소속의 IsPrimary가 UI에서 즉시 해제되는지 확인

### 8.3 성능 테스트

**Test Case 1**: ValueHelp 응답 시간
- 10,000개 부서 데이터 환경에서 부서 ValueHelp 호출
- 응답 시간 측정 (목표: 1초 이내)

**Test Case 2**: Tree Table 로딩 시간
- 10,000개 부서, 10레벨 계층 환경에서 Tree Table 로딩
- 초기 로딩 시간 측정 (목표: 2초 이내)

### 8.4 권한 테스트

**Test Case 1**: 조직 범위 제한
- 특정 회사 권한만 있는 사용자로 로그인
- 부서 ValueHelp에서 해당 회사의 부서만 표시되는지 확인

**Test Case 2**: 계층 권한 상속
- 상위 부서 권한이 있는 사용자로 로그인
- 하위 부서 ValueHelp에 접근 가능한지 확인

---

## 9. 예상 효과

### 9.1 사용자 경험 개선
- ✅ ValueHelp로 데이터 입력 시간 **50% 단축**
- ✅ 계층 구조 시각화로 부서 이해도 향상
- ✅ Side Effects로 실시간 데이터 반영 → 사용자 혼란 방지

### 9.2 데이터 품질 개선
- ✅ ValueHelp로 잘못된 데이터 입력 방지
- ✅ 활성/비활성 필터링으로 유효한 데이터만 선택 가능
- ✅ 계층 구조 검증으로 순환 참조 사전 방지

### 9.3 개발 생산성 향상
- ✅ RAP Best Practice 준수로 코드 가독성 향상
- ✅ 다른 모듈과의 패턴 통일로 학습 곡선 감소
- ✅ 명확한 Numbering 전략으로 유지보수 편의성 증가

### 9.4 타 모듈과의 통합 용이성
- ✅ Budget Module에서 부서/직원 ValueHelp 재사용 가능
- ✅ Authority Module과 조직 범위 권한 연계 가능
- ✅ 일관된 아키텍처로 전체 시스템 안정성 향상

---

## 10. 리스크 및 완화 전략

### 10.1 Tree Table 구현 리스크

**리스크**:
- Fiori Elements가 Tree Table을 기본 지원하지 않아 구현 복잡도 증가

**완화 전략**:
- 1차: DeptPath를 활용한 텍스트 기반 계층 표시 (간단, 빠름)
- 2차: Custom UI5 Fragment로 Tree Table 구현 (복잡, 시간 소요)
- 3차: Analytical List Page의 Hierarchy 기능 활용 검토

### 10.2 대용량 데이터 성능 리스크

**리스크**:
- 부서 10,000개, 직원 100,000명 환경에서 ValueHelp 성능 저하 가능성

**완화 전략**:
- 데이터베이스 인덱스 최적화
- Pagination 적용
- 검색어 입력 시에만 결과 표시 (초기 로딩 방지)

### 10.3 계층 권한 상속 복잡도 리스크

**리스크**:
- DeptPath 기반 권한 필터링 로직이 복잡하여 성능 저하 가능성

**완화 전략**:
- 권한 테이블에 DeptPath 저장 (역정규화)
- 부서 이동 시 권한 테이블도 함께 업데이트
- 정기적인 권한 동기화 배치 작업

---

## 11. 결론

### 11.1 개선사항 요약

| 우선순위 | 개선사항 | 예상 공수 | 비즈니스 효과 |
|---------|---------|----------|-------------|
| High | REQ-IMP-001: 회사 ValueHelp | 1일 | 높음 |
| High | REQ-IMP-002: 부서 ValueHelp (계층 구조) | 2일 | 매우 높음 |
| High | REQ-IMP-003: 직원 ValueHelp | 1일 | 높음 |
| Medium | REQ-IMP-004: Early Numbering 명시 | 0.5일 | 중간 |
| Medium | REQ-IMP-005: 부서 이동 Side Effects | 1일 | 중간 |
| Medium | REQ-IMP-006: 주 소속 Side Effects | 0.5일 | 중간 |
| Low | REQ-IMP-007: Tree Table UI Annotations | 1일 | 낮음 |
| **합계** | | **7일** | |

### 11.2 권장 구현 순서

1. **Phase 1 (High Priority)** - 1주
   - ValueHelp View 3개 생성 및 테스트
   - 가장 즉각적인 사용자 경험 개선 효과

2. **Phase 2 (Medium Priority)** - 3일
   - Numbering 전략 명시 및 Side Effects 구현
   - RAP Best Practice 준수 및 UX 개선

3. **Phase 3 (Low Priority)** - 2일
   - Tree Table UI Annotations 보완
   - 선택적 구현 (시간 여유 시)

### 11.3 다음 단계

1. ✅ 개선사항 요구사항 문서 작성 완료 (본 문서)
2. ⏭️ 개선사항 상세 설계 문서 작성 (`IMPROVEMENTS_DESIGN.md`)
3. ⏭️ 개선사항 구현 계획 문서 작성 (`IMPROVEMENTS_TASKS.md`)
4. ⏭️ 개선사항 구현 및 테스트
