# 단독 개발자 실행 계획: 공통모듈 우선 → 조직 → 권한

## 문서 정보
- **작성일**: 2025-10-23
- **개발 방식**: Solo Developer (1인 개발)
- **현재 상황**: 공통모듈 작업 중
- **총 예상 기간**: 약 3-4주

---

## 목차
1. [실행 전략 (Solo)](#1-실행-전략-solo)
2. [우선순위 기반 실행 순서](#2-우선순위-기반-실행-순서)
3. [Phase별 작업 계획](#3-phase별-작업-계획)
4. [일일 작업 가이드](#4-일일-작업-가이드)
5. [진행 상황 추적](#5-진행-상황-추적)

---

## 1. 실행 전략 (Solo)

### 1.1 Solo 개발의 핵심 원칙

```
❌ 병렬 실행 (불가능)
✅ 의존성 순서 기반 순차 실행
✅ 모듈 단위 완성 후 다음 단계 진행
✅ Critical Path 우선 처리
```

### 1.2 모듈 간 의존성

```
공통모듈 (현재 작업 중)
    ├─ 공통코드 관리
    ├─ Value Help 설계 패턴
    └─ RAP Best Practice
         ↓
조직모듈 (2번째)
    ├─ ZEA_ORG_EMPLOYEE ──────┐
    ├─ ZEA_ORG_COMPANY ───────┼──→ 권한모듈 FK
    ├─ ZEA_ORG_DEPARTMENT ────┤
    └─ ZI_ORGEMPLOYEE_VH ─────┘──→ 권한모듈 Value Help
         ↓
권한모듈 (3번째)
    ├─ employee_id FK 연결
    ├─ 범위 제약 (회사/부서)
    └─ 예산 모듈 권한 체크
```

### 1.3 권장 실행 순서

```
Step 1: 공통모듈 완성 (현재)
  ↓
Step 2: 조직모듈 핵심 기능만 우선 구현
  - 테이블 생성
  - Interface/Root Views
  - Value Help Views (권한 모듈용)
  ↓
Step 3: 권한모듈 구현
  - 조직 연동
  - 예산 통합
  - 고급 기능
  ↓
Step 4: 조직모듈 고급 기능 (선택적)
  - Side Effects
  - Tree Table
  ↓
Step 5: 통합 테스트
```

---

## 2. 우선순위 기반 실행 순서

### 2.1 전체 모듈 우선순위 매트릭스

| 순서 | 모듈 | 작업 범위 | 예상 기간 | 우선순위 | 비고 |
|------|------|----------|----------|----------|------|
| 1 | **공통모듈** | 완성 | 현재 진행 중 | P0 | 기반 작업 |
| 2 | **조직모듈 Core** | 테이블 + CDS + VH | 4일 | P0 | 권한 의존성 |
| 3 | **권한모듈 Core** | 테이블 + CDS + 조직통합 | 8일 | P0 | 핵심 기능 |
| 4 | **권한모듈 Advanced** | 예산통합 + Behavior | 4일 | P1 | 고급 기능 |
| 5 | **조직모듈 Advanced** | Side Effects + Tree Table | 3일 | P2 | 선택적 개선 |
| 6 | **통합 테스트** | E2E 시나리오 | 2일 | P0 | 최종 검증 |

**총 예상 기간**: 21일 (약 4주)

---

## 3. Phase별 작업 계획

### Phase 1: 공통모듈 완성 (현재 작업 중)

**목표**: 조직/권한 모듈의 기반 패턴 확립

#### 체크리스트
- [ ] 공통코드 관리 시스템 (ZI_COMMONCODE)
- [ ] Value Help 설계 패턴 문서화
- [ ] RAP Best Practice 정리 (RAP100, RAP110 기반)
- [ ] Early Numbering 패턴
- [ ] Side Effects 패턴
- [ ] Draft 패턴

**산출물**:
- `.kiro/specs/budget/common-module-rap/` 하위 문서들

**완료 기준**:
- [ ] 공통코드 CDS Views 생성 완료
- [ ] Value Help 설계 가이드 완성
- [ ] 다음 모듈에서 재사용 가능한 패턴 정립

---

### Phase 2: 조직모듈 Core 구현 (4일) - 권한 모듈용 최소 기능

**목표**: 권한 모듈이 필요로 하는 조직 데이터 제공

#### Day 1: 데이터 기반 구축
```
오전 (4h):
- [ ] ORG-1.1: 도메인 생성 (30개)
- [ ] ORG-1.2: 데이터 엘리먼트 생성 (30개)

오후 (4h):
- [ ] ORG-2.1: ZEA_ORG_COMPANY 테이블 생성
  - Active 테이블
  - Draft 테이블
  - FK 설정
```

**산출물**:
- 30개 도메인
- 30개 데이터 엘리먼트
- ZEA_ORG_COMPANY, ZEA_ORG_COMPANY_D

---

#### Day 2: 핵심 테이블 완성
```
오전 (4h):
- [ ] ORG-2.2: ZEA_ORG_DEPARTMENT 테이블 생성
  - Active 테이블
  - Draft 테이블
  - FK: company_id, parent_id (자기참조)

오후 (4h):
- [ ] ORG-2.3: ZEA_ORG_EMPLOYEE 테이블 생성 ⭐⭐⭐
  - Active 테이블
  - Draft 테이블
  - Unique Key: employee_code, email
```

**마일스톤**:
- ✅ ZEA_ORG_EMPLOYEE 완성 → 권한 모듈 FK 준비 완료

---

#### Day 3: Interface & Root Views
```
오전 (4h):
- [ ] ORG-3.1: ZI_ORGCOMPANY Interface View
- [ ] ORG-3.2: ZI_ORGDEPARTMENT Interface View
- [ ] ORG-3.3: ZI_ORGEMPLOYEE Interface View ⭐⭐

오후 (4h):
- [ ] ORG-4.1: ZR_ORGCOMPANY Root View
- [ ] ORG-4.2: ZR_ORGDEPARTMENT Root View
- [ ] ORG-4.3: ZR_ORGEMPLOYEE Root View ⭐⭐
```

**산출물**: 6개 CDS Views

---

#### Day 4: Value Help Views (권한 모듈용)
```
오전 (3h):
- [ ] ORG-VH-1: ZI_ORGCOMPANY_VH 생성
  - Interface View
  - @Search 어노테이션
  - where IsActive = 'Y'

오후 (5h):
- [ ] ORG-VH-2: ZI_ORGDEPARTMENT_VH 생성
  - Interface View
  - @Search 어노테이션
  - CompanyId 필터링

- [ ] ORG-VH-3: ZI_ORGEMPLOYEE_VH 생성 ⭐⭐⭐
  - Interface View
  - @Search 어노테이션 (직원코드, 이름, 이메일)
  - where IsActive = 'Y'
  - 주 소속 부서 정보 포함
```

**마일스톤**:
- ✅ ZI_ORGEMPLOYEE_VH 완성 → 권한 모듈 사용자 VH 가능!

**중요**:
- 조직 모듈의 Behavior Definition, Metadata Extension은 **나중에** 작업
- 지금은 권한 모듈이 필요로 하는 **테이블 + Value Help만** 구현

---

### Phase 3: 권한모듈 Core 구현 (8일)

#### Day 5: 권한 테이블 생성
```
오전 (4h):
- [ ] AUTH-2.1: ZEA_AUTH_ROLE 테이블 생성
- [ ] AUTH-2.2: ZEA_AUTH_PERM_OBJECT 테이블 생성
- [ ] AUTH-2.3: ZEA_AUTH_PERM_ACTION 테이블 생성

오후 (4h):
- [ ] AUTH-2.4: ZEA_AUTH_USER_ROLE 테이블 생성
  - **employee_id (UUID)** 필드 사용 ⭐
  - FK → ZEA_ORG_EMPLOYEE
- [ ] AUTH-2.5: ZEA_AUTH_ROLE_PERM 테이블 생성
```

**산출물**: 5개 권한 테이블

---

#### Day 6: 권한 Interface Views
```
오전 (4h):
- [ ] AUTH-3.1: ZI_AUTHROLE
- [ ] AUTH-3.2: ZI_AUTHPERMOBJECT
- [ ] AUTH-3.3: ZI_AUTHPERMACTION

오후 (4h):
- [ ] AUTH-3.4: ZI_AUTHUSERROLE
  - Association to ZI_ORGEMPLOYEE ⭐
  - 직원 정보 연결
- [ ] AUTH-3.5: ZI_AUTHROLEPERM
```

**산출물**: 5개 Interface Views

---

#### Day 7: 권한 Root Views + 조직 연동
```
오전 (4h):
- [ ] AUTH-4.1: ZR_AUTHROLE
- [ ] AUTH-4.2: ZR_AUTHPERMOBJECT
- [ ] AUTH-4.3: ZR_AUTHPERMACTION

오후 (4h):
- [ ] AUTH-4.4: ZR_AUTHUSERROLE
  - 직원 정보 노출 (EmployeeName, DepartmentName, CompanyName)
  - 조직 모듈 데이터 활용 ⭐
```

**마일스톤**:
- ✅ 권한-조직 연동 완성

---

#### Day 8: Value Help Views (권한 자체)
```
오전 (3h):
- [ ] AUTH-VH-1: ZI_AUTHROLE_VH 생성
  - @Search (RoleName, Description)
  - where IsActive = 'Y'

오후 (5h):
- [ ] AUTH-VH-2: ZI_AUTHPERMOBJECT_VH 생성
  - @Search (ObjectCode, ObjectName)
  - Domain별 필터링

- [ ] AUTH-VH-3: ZI_AUTHPERMACTION_VH 생성
  - @Search (ActionCode, ActionName)
```

**산출물**: 3개 Value Help Views

---

#### Day 9: 사용자 Value Help 조직 연동
```
오전 (2h):
- [ ] AUTH-VH-4: ZC_AUTHUSERROLE에 Value Help 어노테이션 추가
  - EmployeeId → ZC_ORGEMPLOYEE_VH 연결 ⭐⭐⭐
  - additionalBinding (EmployeeName, CompanyId, DepartmentId)

오후 (6h):
- [ ] AUTH-SCOPE-1: ZEA_AUTH_USER_SCOPE 테이블 생성
  - scope_type, company_id, department_id
  - FK → ZEA_ORG_COMPANY ⭐
  - FK → ZEA_ORG_DEPARTMENT ⭐
```

**마일스톤**:
- ✅ 범위 제약 조직 연동 완성

---

#### Day 10: 범위 제약 CDS Views
```
오전 (4h):
- [ ] AUTH-SCOPE-2: ZI_AUTHUSERSCOPE Interface View
  - Association to ZI_ORGCOMPANY
  - Association to ZI_ORGDEPARTMENT

오후 (4h):
- [ ] AUTH-SCOPE-3: ZR_AUTHUSERSCOPE Root View
  - CompanyName, DepartmentName 노출
- [ ] AUTH-SCOPE-4: ZC_AUTHUSERSCOPE Consumption View
- [ ] AUTH-SCOPE-5: ZR_AUTHUSERROLE에 Composition 추가
```

**산출물**: 범위 제약 전체 구조 완성

---

#### Day 11: Metadata Extensions
```
오전 (4h):
- [ ] AUTH-ME-1: ZC_AUTHROLE Metadata Extension
  - @UI.lineItem, @UI.fieldGroup
  - 역할 계층 표시

오후 (4h):
- [ ] AUTH-ME-2: ZC_AUTHUSERROLE Metadata Extension
  - @UI.facet (기본정보, SOD 검증, 범위 제약, 승인정보)
  - 조직 정보 필드 추가
```

**산출물**: UI 어노테이션 완성

---

#### Day 12: 인덱스 + 기본 Behavior
```
오전 (3h):
- [ ] AUTH-IDX: 데이터베이스 인덱스 생성
  - ZEA_AUTH_USER_ROLE (employee_id, approval_status)
  - ZEA_AUTH_USER_SCOPE (assignment_id, company_id, department_id)
  - ZEA_AUTH_ROLE_PERM (role_id, perm_object_id)

오후 (5h):
- [ ] AUTH-BDEF-1: ZR_AUTHROLE Behavior Definition
  - early numbering
  - basic CRUD
- [ ] AUTH-BDEF-2: ZR_AUTHUSERROLE Behavior Definition
  - early numbering
  - basic CRUD
  - Composition to _Scopes
```

**마일스톤**:
- ✅ 권한 모듈 Core 완성

---

### Phase 4: 권한모듈 Advanced 기능 (4일)

#### Day 13: 예산 권한 객체 정의
```
오전 (4h):
- [ ] AUTH-BUDGET-1: 예산 권한 객체 시드 데이터 작성
  - BUD_PLANNING, BUD_EXECUTION, BUD_TRANSFER 등 10개
  - JSON 형식으로 준비

오후 (4h):
- [ ] AUTH-BUDGET-2: 역할별 예산 권한 매핑
  - 13개 표준 역할별 권한 할당
  - ZEA_AUTH_ROLE_PERM 시드 데이터
```

**산출물**: 예산 권한 시드 데이터

---

#### Day 14: 권한 체크 API 구현 (Day 1)
```
오전 (4h):
- [ ] AUTH-API-1: ZCL_AUTH_BUDGET_CHECK 클래스 생성
  - 클래스 정의
  - Type 정의 (ty_auth_result)

오후 (4h):
- [ ] AUTH-API-2: check_budget_approval_authority 메소드 구현
  - 직원의 활성 역할 조회
  - BUD_APPROVAL 권한 체크
  - 범위 매칭 로직
```

**산출물**: 권한 체크 API (Part 1)

---

#### Day 15: 권한 체크 API 구현 (Day 2)
```
오전 (4h):
- [ ] AUTH-API-3: check_budget_permission 메소드 구현
- [ ] AUTH-API-4: check_sod_violation 메소드 구현

오후 (4h):
- [ ] AUTH-API-5: check_scope_access 메소드 구현
- [ ] AUTH-API-6: Unit Test 작성
```

**마일스톤**:
- ✅ 권한 체크 API 완성

---

#### Day 16: Behavior 고급 기능
```
오전 (4h):
- [ ] AUTH-SIDE-1: SOD 검증 Side Effects
  - ZCL_AUTH_SOD_CALCULATOR 클래스 생성
  - Virtual Element 구현
  - field RoleId affects SODConflictMessage

오후 (4h):
- [ ] AUTH-SIDE-2: 승인/반려 Action Side Effects
  - approve Action 구현 (권한 체크 포함)
  - reject Action 구현
  - action approve affects entity UserRole
- [ ] AUTH-SIDE-3: 역할 계층 Side Effects
  - calculateRoleLevel Determination
  - field ParentRoleId affects RoleLevel
```

**산출물**: Side Effects 전체 구현

---

### Phase 5: 조직모듈 Advanced (선택적, 3일)

**중요**: 이 Phase는 **선택적**입니다. 권한 모듈이 우선이라면 나중에 진행 가능.

#### Day 17: 조직 Behavior Definition
```
오전 (4h):
- [ ] ORG-BDEF-1: ZR_ORGCOMPANY Behavior
  - early numbering
  - determinations
  - validations

오후 (4h):
- [ ] ORG-BDEF-2: ZR_ORGDEPARTMENT Behavior
  - early numbering
  - moveDepartment Action
  - 계층 구조 관리
```

---

#### Day 18: 조직 Side Effects
```
오전 (4h):
- [ ] ORG-SIDE-1: 부서 이동 Side Effects
  - action moveDepartment affects entity Department
  - field ParentId affects DeptLevel, DeptPath

오후 (4h):
- [ ] ORG-SIDE-2: 주 소속 변경 Side Effects
  - field IsPrimary affects entity Assignment
```

---

#### Day 19: 조직 UI 개선
```
오전 (3h):
- [ ] ORG-UI-1: Tree Table Annotations
  - DeptPath 표시
  - DeptLevel 표시

오후 (5h):
- [ ] ORG-UI-2: Metadata Extensions 전체 보완
  - ZC_ORGCOMPANY
  - ZC_ORGDEPARTMENT
  - ZC_ORGEMPLOYEE
  - ZC_ORGEMPDEPT
```

---

### Phase 6: 통합 테스트 (2일)

#### Day 20: E2E 시나리오 테스트
```
오전 (4h):
- [ ] TEST-1: 직원 생성 → 역할 할당 플로우
  - 조직 모듈에서 직원 생성
  - 권한 모듈에서 역할 할당
  - Value Help 연동 확인

오후 (4h):
- [ ] TEST-2: 부서 범위 권한 체크
  - 부서 관리자 권한 설정
  - 범위 제약 설정 (본인 부서만)
  - 타 부서 접근 차단 확인
```

---

#### Day 21: 성능 테스트 + 최종 검수
```
오전 (3h):
- [ ] TEST-3: 성능 테스트
  - Value Help 응답 시간
  - 권한 체크 API 성능
  - 대용량 데이터 조회

오후 (5h):
- [ ] TEST-4: 최종 검수
  - 모든 기능 동작 확인
  - 버그 리스트 작성
  - 문서 업데이트
```

**마일스톤**:
- ✅ 전체 프로젝트 완료!

---

## 4. 일일 작업 가이드

### 4.1 하루 작업 루틴

```
08:00 - 09:00  ☕ 당일 작업 계획 검토
               - 어제 완료 항목 체크
               - 오늘 목표 확인
               - 필요한 참고 문서 준비

09:00 - 12:00  💻 오전 작업 (집중 시간)
               - 핵심 작업 우선 처리
               - 복잡한 로직 구현

12:00 - 13:00  🍱 점심 + 휴식

13:00 - 17:00  💻 오후 작업
               - 오전 작업 연계
               - 테스트 작성
               - 문서화

17:00 - 18:00  📝 하루 마무리
               - 작업 완료 항목 체크 (이 파일 업데이트)
               - 내일 작업 계획
               - Git 커밋
```

### 4.2 일일 체크리스트 템플릿

```markdown
## Day __ (2025-10-__)

### 오전 작업
- [ ] Task 1:
- [ ] Task 2:

### 오후 작업
- [ ] Task 3:
- [ ] Task 4:

### 완료 항목
- ✅
- ✅

### 발견한 이슈
- ⚠️

### 내일 작업
- 📌
```

---

## 5. 진행 상황 추적

### 5.1 전체 Progress Bar

```
현재 위치: Phase 1 (공통모듈)

[████░░░░░░░░░░░░░░░░] 20% - Phase 1: 공통모듈 (완료 예정)
[░░░░░░░░░░░░░░░░░░░░]  0% - Phase 2: 조직모듈 Core (4일 예정)
[░░░░░░░░░░░░░░░░░░░░]  0% - Phase 3: 권한모듈 Core (8일 예정)
[░░░░░░░░░░░░░░░░░░░░]  0% - Phase 4: 권한모듈 Advanced (4일 예정)
[░░░░░░░░░░░░░░░░░░░░]  0% - Phase 5: 조직모듈 Advanced (선택, 3일)
[░░░░░░░░░░░░░░░░░░░░]  0% - Phase 6: 통합 테스트 (2일 예정)
```

### 5.2 마일스톤 추적

| 마일스톤 | 목표일 | 상태 | 비고 |
|---------|-------|------|------|
| 공통모듈 완성 | - | 🚧 진행 중 | 현재 작업 |
| ZEA_ORG_EMPLOYEE 완성 | Day 2 | ⏳ 대기 | 권한 FK 의존 |
| ZI_ORGEMPLOYEE_VH 완성 | Day 4 | ⏳ 대기 | 권한 VH 의존 |
| 권한-조직 통합 완성 | Day 10 | ⏳ 대기 | 범위 제약 |
| 권한 체크 API 완성 | Day 15 | ⏳ 대기 | 예산 연동 |
| 전체 프로젝트 완료 | Day 21 | ⏳ 대기 | 최종 목표 |

---

## 6. 현재 상황 점검

### 6.1 공통모듈 현재 상태 확인

**다음 체크리스트를 확인하세요**:

```markdown
## 공통모듈 완료 체크리스트

### 공통코드 관리
- [ ] ZI_COMMONCODE Interface View 생성 완료
- [ ] ZR_COMMONCODE Root View 생성 완료
- [ ] ZC_COMMONCODE Consumption View 생성 완료
- [ ] Behavior Definition 작성 완료
- [ ] 시드 데이터 준비 (권한/조직 관련 공통코드)

### Value Help 패턴 문서화
- [ ] Value Help 설계 가이드 작성 완료
- [ ] @Search 어노테이션 사용법 정리
- [ ] @Consumption.valueHelpDefinition 패턴 정리

### RAP Best Practice 정리
- [ ] Early Numbering 패턴 문서화
- [ ] Side Effects 패턴 문서화
- [ ] Draft 패턴 문서화
- [ ] Validation 패턴 문서화

### 다음 단계 준비
- [ ] 조직 모듈에서 사용할 공통코드 식별
  - AUTH_ROLE_TYPE
  - AUTH_ASSIGNMENT_TYPE
  - AUTH_APPROVAL_STATUS
  - ORG_POSITION_CODE
  - ORG_JOB_LEVEL
  - 등등
```

### 6.2 공통모듈 완료 후 다음 단계

**공통모듈이 완료되면**:
```bash
✅ 1. 공통모듈 문서 최종 검토
✅ 2. Git 커밋 (공통모듈 완성)
✅ 3. 조직모듈 Day 1 작업 시작 (위 계획의 Day 1)
```

---

## 7. 빠른 참조 (Quick Reference)

### 7.1 Critical Path (꼭 지켜야 할 순서)

```
1. 공통모듈 완성 (현재)
   ↓
2. 조직 테이블 생성 (Day 1-2) ⭐ ZEA_ORG_EMPLOYEE
   ↓
3. 조직 CDS Views (Day 3) ⭐ ZI_ORGEMPLOYEE
   ↓
4. 조직 Value Help (Day 4) ⭐ ZI_ORGEMPLOYEE_VH
   ↓
5. 권한 테이블 생성 (Day 5) → employee_id FK 설정
   ↓
6. 권한 CDS Views (Day 6-7) → 조직 연동
   ↓
7. 범위 제약 (Day 9-10) → 조직 FK 설정
   ↓
8. 나머지 작업 (의존성 없음)
```

### 7.2 하루에 하나씩만 기억하기

| Day | 오늘의 핵심 작업 | 완료 기준 |
|-----|----------------|----------|
| Day 1 | 도메인 + 회사 테이블 | ZEA_ORG_COMPANY Activation 성공 |
| Day 2 | 부서 + **직원 테이블** | ZEA_ORG_EMPLOYEE Activation 성공 ⭐ |
| Day 3 | Interface Views | ZI_ORGEMPLOYEE 조회 가능 ⭐ |
| Day 4 | **Value Help Views** | ZI_ORGEMPLOYEE_VH 검색 가능 ⭐⭐⭐ |
| Day 5 | 권한 테이블 | employee_id FK 설정 완료 |
| Day 6-7 | 권한 CDS Views | 조직 정보 조회 가능 |
| Day 8 | 권한 VH | 역할/권한객체 검색 가능 |
| Day 9-10 | 범위 제약 | 회사/부서 FK 설정 완료 |
| Day 11-12 | UI + Behavior | 기본 CRUD 가능 |
| Day 13-16 | 예산 통합 + API | 권한 체크 API 작동 |
| Day 17-19 | 조직 Advanced (선택) | Side Effects 작동 |
| Day 20-21 | 통합 테스트 | E2E 시나리오 통과 |

---

## 8. 추천 작업 흐름

### Option 1: 빠른 완성 우선 (권장)
```
1. 공통모듈 완성 (현재)
2. 조직모듈 Core (Day 1-4)
3. 권한모듈 Core (Day 5-12)
4. 권한모듈 Advanced (Day 13-16)
5. 통합 테스트 (Day 20-21)
6. (나중에) 조직모듈 Advanced (Day 17-19)
```
**이유**: 권한 모듈이 핵심이므로 조직 고급 기능은 나중에 해도 됨

### Option 2: 모듈별 완성
```
1. 공통모듈 완성 (현재)
2. 조직모듈 전체 완성 (Day 1-4 + Day 17-19)
3. 권한모듈 전체 완성 (Day 5-16)
4. 통합 테스트 (Day 20-21)
```
**이유**: 각 모듈을 완전히 끝내고 다음 모듈로 이동

### Option 3: 최소 기능만 (MVP)
```
1. 공통모듈 완성 (현재)
2. 조직모듈 Core만 (Day 1-4)
3. 권한모듈 Core만 (Day 5-12)
4. 통합 테스트 (Day 20-21)
5. (나중에) Advanced 기능들
```
**이유**: 빠르게 동작하는 시스템 구축 후 점진적 개선

---

## 9. 다음 단계 (지금 당장)

### 공통모듈 완료 확인
```bash
# 1. 현재 공통모듈 상태 점검
- 어떤 작업이 남았는지 확인
- 얼마나 더 필요한지 예상

# 2. 공통모듈 완료 후 즉시
- 이 파일 (SOLO_EXECUTION_PLAN.md) 다시 열기
- Day 1 작업 시작
```

### 조직모듈 Day 1 준비사항
```bash
# 필요한 도구 확인
- [ ] ADT (ABAP Development Tools) 설정
- [ ] 개발 시스템 접속 확인
- [ ] Git 설정 확인

# 참고 문서 준비
- [ ] .kiro/specs/budget/sap-rap-organization-module/design.md
- [ ] .kiro/specs/budget/common-module-rap/value-help-design.md
- [ ] .kiro/steering/sap-rap-core.md
```

---

## 10. 도움말

### 막혔을 때
```
1. 해당 Phase의 참고 문서 확인
2. 공통모듈에서 정리한 패턴 참고
3. SAP RAP 공식 문서 확인
4. 이슈를 note.md에 기록 후 나중에 해결
```

### 작업 속도 조절
```
- 피곤하면: 테스트 작업이나 문서화 작업으로 전환
- 집중력 높을 때: 복잡한 로직 구현 (Behavior, API)
- 단순 반복 작업: 오디오북이나 음악 들으며 진행
```

### Git 커밋 가이드
```bash
# 하루 단위 커밋
git add .
git commit -m "[조직모듈] Day 1: 도메인 및 회사 테이블 생성 완료"

# 마일스톤 커밋
git add .
git commit -m "[조직모듈] ZEA_ORG_EMPLOYEE 테이블 완성 - 권한 모듈 연동 준비 완료"
```

---

**문서 작성 완료**

**현재 상태**: 공통모듈 작업 중
**다음 단계**: 공통모듈 완료 후 → 조직모듈 Day 1 (도메인 + 회사 테이블)
**예상 완료**: 약 3-4주 후

**화이팅! 🚀**
