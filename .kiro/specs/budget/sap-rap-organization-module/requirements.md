# Requirements Document

## Introduction

SAP RAP 조직모듈은 예산관리시스템의 핵심 기반 모듈로, 회사-부서-직원의 3계층 조직 구조를 관리합니다. SAP RAP (RESTFUL ABAP Programming) 아키텍처를 기반으로 CDS View, Behavior Definition, Service Definition을 통해 구현되며, 계층적 조직 구조, 권한 기반 접근 제어, 조직 변경 이력 관리 등의 기능을 제공합니다. 모든 조직 변경 사항은 감사 로그로 7년간 보존되며, Fiori Elements UI를 통해 직관적인 조직 관리 환경을 제공합니다.

## Glossary

- **SAP_RAP_System**: SAP RAP 아키텍처 기반 조직 관리 시스템
- **Organization_Entity**: 회사, 부서, 직원 정보를 관리하는 RAP 엔티티
- **Hierarchy_Service**: 부서 계층 구조를 관리하는 내부 서비스
- **Authorization_Service**: 조직 범위 기반 권한을 관리하는 서비스
- **Audit_Log**: 조직 변경 이력을 기록하는 감사 로그
- **Value_Help**: 조직 선택을 위한 검색 도움말 서비스

## Requirements

### Requirement 1: 회사 정보 관리

**User Story:** As a 조직 관리자, I want 회사 정보를 생성, 수정, 삭제할 수 있기를, so that 조직 구조의 최상위 단위를 관리할 수 있다.

#### Acceptance Criteria

1. WHEN 회사를 생성하면, THE SAP_RAP_System SHALL 회사 코드의 유일성을 검증하고 중복 시 `COMPANY_CODE_DUPLICATE` 오류를 반환해야 한다
2. WHEN 회사 정보를 수정하면, THE SAP_RAP_System SHALL 변경 이력을 `ZEA_ORG_HISTORY`에 자동으로 기록해야 한다
3. WHEN 하위 부서가 존재하는 회사 삭제를 시도하면, THE SAP_RAP_System SHALL 삭제를 거부하고 `COMPANY_HAS_DEPARTMENTS` 오류를 반환해야 한다
4. WHEN 사업자등록번호를 입력하면, THE SAP_RAP_System SHALL XXX-XX-XXXXX 형식을 검증해야 한다
5. WHEN 회사를 생성할 때, THE SAP_RAP_System SHALL UUID를 자동으로 생성하고 생성자 정보를 기록해야 한다

### Requirement 2: 부서 계층 구조 관리

**User Story:** As a 조직 관리자, I want 부서 계층 구조를 관리할 수 있기를, so that 최대 10레벨까지의 조직 구조를 표현할 수 있다.

#### Acceptance Criteria

1. WHEN 부서를 생성하면, THE SAP_RAP_System SHALL 회사 내에서 부서 코드의 유일성을 검증해야 한다
2. WHEN 부서의 상위 부서를 설정하면, THE SAP_RAP_System SHALL 순환 참조를 방지하고 순환 발견 시 `CIRCULAR_REFERENCE` 오류를 반환해야 한다
3. WHEN 부서 계층이 10레벨을 초과하면, THE SAP_RAP_System SHALL 생성을 거부하고 `MAX_LEVEL_EXCEEDED` 오류를 반환해야 한다
4. WHEN 부서를 이동하면, THE SAP_RAP_System SHALL 부서 경로(dept_path)를 자동으로 업데이트해야 한다
5. WHEN 하위 부서가 있는 부서를 삭제하려 하면, THE SAP_RAP_System SHALL 삭제를 거부하고 `DEPARTMENT_HAS_CHILDREN` 오류를 반환해야 한다

### Requirement 3: 직원 정보 관리

**User Story:** As a HR 관리자, I want 직원 정보를 관리할 수 있기를, so that 조직 구성원의 기본 정보를 유지할 수 있다.

#### Acceptance Criteria

1. WHEN 직원을 생성하면, THE SAP_RAP_System SHALL 직원 코드의 유일성을 검증해야 한다
2. WHEN 직원 이메일을 입력하면, THE SAP_RAP_System SHALL 이메일 형식을 검증하고 중복을 확인해야 한다
3. WHEN 퇴사일을 입력하면, THE SAP_RAP_System SHALL 입사일보다 이후 날짜인지 검증해야 한다
4. WHEN 직원 정보를 수정하면, THE SAP_RAP_System SHALL 변경 이력을 자동으로 기록해야 한다
5. WHEN 직원을 삭제하면, THE SAP_RAP_System SHALL 논리 삭제(is_active = 'N')를 수행해야 한다

### Requirement 4: 부서 소속 관리

**User Story:** As a 조직 관리자, I want 직원의 부서 소속을 관리할 수 있기를, so that 직원의 소속 이력을 추적할 수 있다.

#### Acceptance Criteria

1. WHEN 직원을 부서에 배정하면, THE SAP_RAP_System SHALL 최소 하나의 주 소속 부서를 보장해야 한다
2. WHEN 직원이 새로운 주 소속 부서로 이동하면, THE SAP_RAP_System SHALL 기존 주 소속을 자동으로 해제해야 한다
3. WHEN 부서 소속 기간이 중복되면, THE SAP_RAP_System SHALL 배정을 거부하고 `PERIOD_OVERLAP` 오류를 반환해야 한다
4. WHEN 직원이 부서를 이동하면, THE SAP_RAP_System SHALL 완전한 소속 이력을 보존해야 한다
5. WHEN 소속 종료일을 설정하면, THE SAP_RAP_System SHALL 시작일보다 이후 날짜인지 검증해야 한다

### Requirement 5: 조직 범위 기반 접근 제어

**User Story:** As a 시스템 관리자, I want 사용자별로 접근 가능한 조직 범위를 제한할 수 있기를, so that 보안을 강화할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 조직 정보에 접근하면, THE SAP_RAP_System SHALL 할당된 조직 범위 내에서만 접근을 허용해야 한다
2. WHEN 상위 부서 권한이 있으면, THE SAP_RAP_System SHALL 하위 부서에 대한 접근도 허용해야 한다
3. WHEN 임시 권한이 만료되면, THE SAP_RAP_System SHALL 자동으로 접근을 차단해야 한다
4. WHEN 권한이 변경되면, THE SAP_RAP_System SHALL 변경 이력을 감사 로그에 기록해야 한다
5. WHEN 권한이 없는 리소스에 접근하면, THE SAP_RAP_System SHALL 명확한 오류 메시지를 반환해야 한다

### Requirement 6: 조직 변경 이력 관리

**User Story:** As a 감사 담당자, I want 모든 조직 변경 사항이 기록되기를, so that 규정 준수와 문제 추적이 가능하다.

#### Acceptance Criteria

1. WHEN 회사, 부서, 직원 정보가 변경되면, THE SAP_RAP_System SHALL `ZEA_ORG_HISTORY`에 불변 기록으로 저장해야 한다
2. WHEN Audit_Log를 저장할 때, THE SAP_RAP_System SHALL 변경 유형, 실행자, 타임스탬프, 변경 전/후 값을 포함해야 한다
3. WHEN Audit_Log를 조회할 때, THE SAP_RAP_System SHALL 수정이나 삭제가 불가능해야 한다
4. WHEN 조직 데이터를 보관할 때, THE SAP_RAP_System SHALL 7년 이상 보존 정책을 적용해야 한다

### Requirement 7: Value Help 제공

**User Story:** As a 사용자, I want 조직 선택 시 검색 도움말을 사용할 수 있기를, so that 쉽게 조직을 찾고 선택할 수 있다.

#### Acceptance Criteria

1. WHEN 회사 선택 필드를 클릭하면, THE SAP_RAP_System SHALL 활성 회사 목록을 Value Help로 제공해야 한다
2. WHEN 부서 선택 필드를 클릭하면, THE SAP_RAP_System SHALL 계층 구조를 포함한 부서 목록을 제공해야 한다
3. WHEN Value Help에서 검색하면, THE SAP_RAP_System SHALL 코드, 이름으로 검색할 수 있어야 한다
4. WHEN 부서 Value Help를 사용할 때, THE SAP_RAP_System SHALL 사용자의 조직 범위 내 부서만 표시해야 한다

### Requirement 8: Fiori UI 조직 관리

**User Story:** As a 조직 관리자, I want Fiori UI에서 조직을 관리할 수 있기를, so that 직관적인 인터페이스로 작업할 수 있다.

#### Acceptance Criteria

1. WHEN 회사 목록 화면에 접근하면, THE SAP_RAP_System SHALL List Report 형태로 회사 목록을 표시해야 한다
2. WHEN 회사를 선택하면, THE SAP_RAP_System SHALL Object Page에서 상세 정보와 하위 부서를 표시해야 한다
3. WHEN 부서 목록 화면에 접근하면, THE SAP_RAP_System SHALL 계층 구조를 Tree Table로 표시해야 한다
4. WHEN 직원 목록 화면에 접근하면, THE SAP_RAP_System SHALL 부서별 필터링이 가능해야 한다
5. WHEN 조직 정보를 수정하면, THE SAP_RAP_System SHALL Draft 기능을 통해 임시 저장이 가능해야 한다

### Requirement 9: 부서 이동 및 재구성

**User Story:** As a 조직 관리자, I want 부서를 다른 상위 부서로 이동할 수 있기를, so that 조직 구조를 유연하게 변경할 수 있다.

#### Acceptance Criteria

1. WHEN 부서를 이동하면, THE SAP_RAP_System SHALL 순환 참조를 방지해야 한다
2. WHEN 부서를 이동하면, THE SAP_RAP_System SHALL 하위 부서들의 경로와 레벨을 자동으로 업데이트해야 한다
3. WHEN 부서 이동으로 최대 레벨을 초과하면, THE SAP_RAP_System SHALL 이동을 거부해야 한다
4. WHEN 부서를 이동하면, THE SAP_RAP_System SHALL 이동 이력을 기록해야 한다

### Requirement 10: 조직 통계 및 집계

**User Story:** As a 조직 관리자, I want 조직 통계를 조회할 수 있기를, so that 조직 현황을 파악할 수 있다.

#### Acceptance Criteria

1. WHEN 회사 정보를 조회하면, THE SAP_RAP_System SHALL 소속 부서 수와 직원 수를 표시해야 한다
2. WHEN 부서 정보를 조회하면, THE SAP_RAP_System SHALL 하위 부서 수와 소속 직원 수를 표시해야 한다
3. WHEN 조직 통계를 계산할 때, THE SAP_RAP_System SHALL 활성 상태의 데이터만 집계해야 한다

### Requirement 11: RAP 아키텍처 준수

**User Story:** As a 개발자, I want SAP RAP 표준 아키텍처를 준수하기를, so that 유지보수성과 확장성을 보장할 수 있다.

#### Acceptance Criteria

1. THE SAP*RAP_System SHALL Interface View (ZI*\_), Root View (ZR\_\_), Consumption View (ZC\_\*) 3계층 구조를 따라야 한다
2. THE SAP_RAP_System SHALL Behavior Definition에서 Validation은 `on save`, Determination은 `on modify` 타이밍을 사용해야 한다
3. THE SAP_RAP_System SHALL 모든 EML 작업에 `IN LOCAL MODE`를 사용해야 한다
4. THE SAP_RAP_System SHALL 에러 메시지를 한글로 작성하고 `failed`와 `reported` 테이블 모두에 에러를 보고해야 한다
5. THE SAP_RAP_System SHALL 모든 사용자 대면 필드에 한글 레이블을 추가해야 한다
6. THE SAP_RAP_System SHALL Root Entity에 `early numbering` 전략을 명시해야 한다

### Requirement 12: Value Help 제공 개선

**User Story:** As a 사용자, I want 전용 Value Help View를 통해 데이터를 선택할 수 있기를, so that 정확하고 빠르게 데이터를 입력할 수 있다.

#### Acceptance Criteria

1. WHEN 회사 선택 필드를 클릭하면, THE SAP_RAP_System SHALL 전용 Value Help View (ZI_ORGCOMPANY_VH)를 제공해야 한다
2. WHEN 부서 선택 필드를 클릭하면, THE SAP_RAP_System SHALL 계층 구조가 표시되는 Value Help View (ZI_ORGDEPARTMENT_VH)를 제공해야 한다
3. WHEN 직원 선택 필드를 클릭하면, THE SAP_RAP_System SHALL 현재 소속 부서 정보가 포함된 Value Help View (ZI_ORGEMPLOYEE_VH)를 제공해야 한다
4. WHEN Value Help에서 검색하면, THE SAP_RAP_System SHALL Fuzzy Search를 지원해야 한다
5. WHEN Value Help를 조회하면, THE SAP_RAP_System SHALL 사용자의 조직 범위 권한 내 데이터만 표시해야 한다
6. WHEN Value Help 응답 시간을 측정하면, THE SAP_RAP_System SHALL 회사 500ms, 부서 1초, 직원 2초 이내여야 한다

### Requirement 13: UI 실시간 반영 (Side Effects)

**User Story:** As a 사용자, I want 데이터 변경 시 관련 필드가 자동으로 새로고침되기를, so that 변경 결과를 즉시 확인할 수 있다.

#### Acceptance Criteria

1. WHEN 부서의 상위 부서를 변경하면, THE SAP_RAP_System SHALL 부서 레벨과 경로를 UI에 즉시 반영해야 한다
2. WHEN 부서 이동 Action을 실행하면, THE SAP_RAP_System SHALL 하위 부서들의 레벨과 경로를 UI에 즉시 반영해야 한다
3. WHEN 직원의 주 소속을 변경하면, THE SAP_RAP_System SHALL 기존 주 소속 해제를 UI에 즉시 반영해야 한다
4. WHEN Side Effects가 작동하면, THE SAP_RAP_System SHALL 사용자가 새로고침 없이 변경사항을 확인할 수 있어야 한다

## Non-Functional Requirements

### Performance

- 조직 정보 조회 응답 시간: 200ms 이내
- 계층 구조 조회 (1000개 부서): 200ms 이내
- 직원 목록 조회 (10000명): 300ms 이내
- 부서 이동 처리 시간: 2초 이내

### Reliability

- 조직 데이터 정합성: 99.99% 이상
- 순환 참조 방지: 100%
- 계층 레벨 제한 준수: 100%

### Security

- SAP 표준 인증: 사용자 권한 기반 접근 제어
- 조직 범위 제한: RLS(Row Level Security) 적용
- 변경 이력: 불변 로그로 7년 보존
- 민감 정보: 권한에 따른 마스킹 처리

### Compliance

- 데이터 보존: 조직 정보 및 이력 7년 이상
- 감사 로그: Append Only, 수정 불가
- 개인정보 보호: GDPR 준수
- 백업: SAP 표준 백업 정책 준수

### Scalability

- 동시 사용자: 500명
- 최대 회사 수: 100개
- 최대 부서 수: 10,000개
- 최대 직원 수: 100,000명
- 계층 구조 깊이: 최대 10레벨

## Technical Constraints

- SAP RAP (RESTFUL ABAP Programming) 아키텍처 사용
- CDS View 3계층 구조 (Interface, Root, Consumption)
- Behavior Definition 및 Implementation 활용
- Service Definition 및 Binding (OData V4)
- Fiori Elements 기반 UI 구현
- Managed Draft 지원
- ABAP Unit Test 기반 테스트 구현
- 한글 레이블 및 메시지 사용
