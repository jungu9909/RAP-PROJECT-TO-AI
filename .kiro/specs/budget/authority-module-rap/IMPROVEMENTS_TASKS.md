# 권한 모듈 설계 개선 구현 작업 계획

## 문서 정보
- **작성일**: 2025-10-23
- **대상 모듈**: authority-module-rap
- **기반 문서**: IMPROVEMENTS.md, IMPROVEMENTS_DESIGN.md
- **총 예상 기간**: 15일 (3주)

---

## 목차
1. [작업 개요](#1-작업-개요)
2. [Phase 1: Value Help Views 구현](#phase-1-value-help-views-구현-3일)
3. [Phase 2: 조직 모듈 통합](#phase-2-조직-모듈-통합-4일)
4. [Phase 3: 예산 모듈 통합](#phase-3-예산-모듈-통합-3일)
5. [Phase 4: Behavior & UI 개선](#phase-4-behavior--ui-개선-3일)
6. [Phase 5: 테스트 & 검증](#phase-5-테스트--검증-2일)
7. [의존성 매트릭스](#의존성-매트릭스)
8. [위험 관리](#위험-관리)

---

## 1. 작업 개요

### 1.1 전체 작업 구조

```
Phase 1 (3일)          Phase 2 (4일)          Phase 3 (3일)          Phase 4 (3일)          Phase 5 (2일)
┌─────────────┐       ┌─────────────┐       ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│Value Help   │  -->  │Organization │  -->  │Budget       │  -->  │Behavior &   │  -->  │Testing &    │
│Views 구현   │       │Integration  │       │Integration  │       │UI Enhance   │       │QA           │
└─────────────┘       └─────────────┘       └─────────────┘       └─────────────┘       └─────────────┘
  4 Tasks              6 Tasks              5 Tasks              7 Tasks              4 Tasks
```

### 1.2 우선순위별 작업 분류

| 우선순위 | 요구사항 ID | 작업명 | Phase | 예상 소요 |
|---------|------------|--------|-------|----------|
| **High** | REQ-IMP-001 | 역할 Value Help | Phase 1 | 0.5일 |
| **High** | REQ-IMP-002 | 사용자 Value Help (조직 연동) | Phase 2 | 0.5일 |
| **High** | REQ-IMP-003 | 권한 객체 Value Help | Phase 1 | 0.5일 |
| **High** | REQ-IMP-004 | 권한 액션 Value Help | Phase 1 | 0.5일 |
| **High** | REQ-IMP-005 | user_id → employee_id 변경 | Phase 2 | 2일 |
| **High** | REQ-IMP-006 | 범위 제약 구조화 | Phase 2 | 1.5일 |
| **High** | REQ-IMP-007 | 예산 권한 객체 정의 | Phase 3 | 1.5일 |
| **High** | REQ-IMP-008 | 예산 승인 API 구현 | Phase 3 | 1.5일 |
| **Medium** | REQ-IMP-009 | Early Numbering | Phase 4 | 0.5일 |
| **Medium** | REQ-IMP-010 | SOD Side Effects | Phase 4 | 1일 |
| **Medium** | REQ-IMP-011 | Action Side Effects | Phase 4 | 0.5일 |
| **Medium** | REQ-IMP-012 | 역할 계층 Side Effects | Phase 4 | 0.5일 |
| **Low** | REQ-IMP-013 | 감사 로그 ALP | Phase 4 | 0.5일 |
| **Low** | REQ-IMP-014 | SOD Matrix UI 개선 | Phase 4 | 0.5일 |

---

## Phase 1: Value Help Views 구현 (3일)

### Task 1.1: 역할 Value Help 구현 (REQ-IMP-001)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업
1. **ZI_AUTHROLE_VH 생성** (1시간)
   ```bash
   # 파일: src/zi_authrole_vh.ddls.asddls
   ```
   - [ ] Interface View 정의
   - [ ] @Search 어노테이션 추가
   - [ ] WHERE 조건 (활성화, 유효기간)
   - [ ] Association 설정

2. **ZC_AUTHROLE_VH 생성** (30분)
   ```bash
   # 파일: src/zc_authrole_vh.ddls.asddls
   ```
   - [ ] Consumption View 생성
   - [ ] 한국어 라벨 추가

3. **Metadata Extension 생성** (1시간)
   ```bash
   # 파일: src/zc_authrole_vh_me.ddlx.asddlxs
   ```
   - [ ] @UI.lineItem 어노테이션
   - [ ] @UI.presentationVariant (정렬)
   - [ ] Importance 설정

4. **기존 Consumption View에 연동** (30분)
   ```bash
   # 파일: src/zc_authuserrole.ddls.asddls, zc_authroleperm.ddls.asddls
   ```
   - [ ] ZC_AUTHUSERROLE.RoleId에 @Consumption.valueHelpDefinition 추가
   - [ ] ZC_AUTHROLEPERM.RoleId에 Value Help 연결

5. **테스트** (1시간)
   - [ ] Fiori Preview에서 Value Help 동작 확인
   - [ ] 검색 기능 테스트 (역할명, 설명)
   - [ ] 정렬 확인 (역할 레벨 → 역할명)

#### 산출물
- `zi_authrole_vh.ddls.asddls`
- `zc_authrole_vh.ddls.asddls`
- `zc_authrole_vh_me.ddlx.asddlxs`

#### 의존성
- 없음

---

### Task 1.2: 권한 객체 Value Help 구현 (REQ-IMP-003)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업
1. **ZI_AUTHPERMOBJECT_VH 생성** (1시간)
   ```bash
   # 파일: src/zi_authpermobject_vh.ddls.asddls
   ```
   - [ ] Interface View 정의
   - [ ] @Search 어노테이션 (ObjectCode, ObjectName, Description)
   - [ ] WHERE is_active = 'Y'
   - [ ] Domain, ObjectType Text Association

2. **ZC_AUTHPERMOBJECT_VH 생성** (30분)
   ```bash
   # 파일: src/zc_authpermobject_vh.ddls.asddls
   ```
   - [ ] Consumption View 생성
   - [ ] 한국어 라벨

3. **Metadata Extension** (1시간)
   ```bash
   # 파일: src/zc_authpermobject_vh_me.ddlx.asddlxs
   ```
   - [ ] @UI.lineItem
   - [ ] @UI.presentationVariant (도메인 → 객체코드 정렬)

4. **기존 View 연동** (30분)
   - [ ] ZC_AUTHROLEPERM.PermObjectId에 Value Help 추가

5. **테스트** (1시간)
   - [ ] Value Help 동작 확인
   - [ ] 도메인별 필터링 테스트

#### 산출물
- `zi_authpermobject_vh.ddls.asddls`
- `zc_authpermobject_vh.ddls.asddls`
- `zc_authpermobject_vh_me.ddlx.asddlxs`

#### 의존성
- 없음

---

### Task 1.3: 권한 액션 Value Help 구현 (REQ-IMP-004)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업
1. **ZI_AUTHPERMACTION_VH 생성** (1시간)
   - [ ] Interface View
   - [ ] @Search (ActionCode, ActionName)
   - [ ] WHERE is_active = 'Y'

2. **ZC_AUTHPERMACTION_VH 생성** (30분)
   - [ ] Consumption View
   - [ ] 한국어 라벨

3. **Metadata Extension** (1시간)
   - [ ] @UI.lineItem
   - [ ] @UI.presentationVariant (액션 유형 → 액션코드)

4. **기존 View 연동** (30분)
   - [ ] ZC_AUTHROLEPERM에 액션 선택 Value Help 추가 (향후 확장용)

5. **테스트** (1시간)

#### 산출물
- `zi_authpermaction_vh.ddls.asddls`
- `zc_authpermaction_vh.ddls.asddls`
- `zc_authpermaction_vh_me.ddlx.asddlxs`

#### 의존성
- 없음

---

### Task 1.4: 데이터베이스 인덱스 생성 (공통)
**소요 시간**: 1일
**담당자**: Database Specialist
**우선순위**: Medium

#### 세부 작업
1. **권한 체크 성능 인덱스 생성** (3시간)
   ```sql
   -- ZEA_AUTH_USER_ROLE
   CREATE INDEX zea_auth_user_role~idx1 ...

   -- ZEA_AUTH_ROLE_PERM
   CREATE INDEX zea_auth_role_perm~idx1 ...

   -- ZEA_AUTH_PERM_OBJECT
   CREATE INDEX zea_auth_perm_object~idx1 ...
   ```
   - [ ] ZEA_AUTH_USER_ROLE 인덱스 3개
   - [ ] ZEA_AUTH_ROLE_PERM 인덱스 2개
   - [ ] ZEA_AUTH_PERM_OBJECT 인덱스 2개
   - [ ] ZEA_AUTH_SOD_MATRIX 인덱스 2개

2. **인덱스 효과 분석** (2시간)
   - [ ] EXPLAIN PLAN 실행
   - [ ] 성능 비교 (Before/After)

3. **문서화** (1시간)
   - [ ] 인덱스 설계 근거 기록
   - [ ] 유지보수 가이드 작성

#### 산출물
- 인덱스 DDL 스크립트
- 성능 분석 보고서

#### 의존성
- Task 1.1, 1.2, 1.3 완료 후 진행

---

## Phase 2: 조직 모듈 통합 (4일)

### Task 2.1: 사용자 Value Help 조직 연동 (REQ-IMP-002)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업
1. **조직 모듈 ZI_ORGEMPLOYEE_VH 확인** (30분)
   - [ ] 조직 모듈에 ZI_ORGEMPLOYEE_VH 존재 확인
   - [ ] 필드 구조 파악 (EmployeeId, EmployeeName, CompanyId, DepartmentId 등)

2. **ZC_AUTHUSERROLE에 Value Help 추가** (1시간)
   ```cds
   @Consumption.valueHelpDefinition: [{
     entity: { name: 'ZC_ORGEMPLOYEE_VH', element: 'EmployeeId' },
     additionalBinding: [
       { localElement: 'EmployeeName', element: 'EmployeeName' },
       { localElement: 'CompanyId', element: 'CompanyId' },
       { localElement: 'DepartmentId', element: 'DepartmentId' }
     ]
   }]
   EmployeeId,
   ```

3. **테스트** (1.5시간)
   - [ ] Fiori에서 직원 검색 확인
   - [ ] 자동 필드 채우기 확인 (이름, 회사, 부서)
   - [ ] 퇴사자 필터링 확인

#### 산출물
- 수정된 `zc_authuserrole.ddls.asddls`

#### 의존성
- **외부 의존**: 조직 모듈의 ZI_ORGEMPLOYEE_VH 완료 필요

---

### Task 2.2: user_id → employee_id 스키마 변경 (REQ-IMP-005)
**소요 시간**: 2일
**담당자**: Backend Developer + Database Specialist
**우선순위**: High

#### 세부 작업

**Day 1: 테이블 스키마 변경**

1. **ZEA_AUTH_USER_ROLE 테이블 수정** (2시간)
   ```abap
   // user_id: CHAR(12) → employee_id: sysuuid_x16
   ```
   - [ ] 백업 테이블 생성 (`ZEA_AUTH_USER_ROLE_BAK`)
   - [ ] 테이블 구조 변경 DDL 작성
   - [ ] `scope_restrictions` 필드 제거 (Task 2.3에서 분리)

2. **Foreign Key 정의** (2시간)
   ```abap
   // FK: employee_id -> ZEA_ORG_EMPLOYEE
   // FK: assigned_by -> ZEA_ORG_EMPLOYEE
   // FK: approved_by -> ZEA_ORG_EMPLOYEE
   ```
   - [ ] 3개 FK 정의
   - [ ] `ON DELETE RESTRICT`, `ON UPDATE RESTRICT` 설정

3. **데이터 마이그레이션 스크립트 작성** (3시간)
   ```sql
   -- user_id(CHAR12) -> employee_id(UUID) 매핑
   -- 조직 모듈 ZEA_ORG_EMPLOYEE와 조인
   ```
   - [ ] 기존 user_id → EmployeeNumber 매핑 로직
   - [ ] UUID 조회 및 업데이트
   - [ ] 매핑 실패 건 로그 기록

4. **마이그레이션 실행 (개발 환경)** (1시간)
   - [ ] 스크립트 실행
   - [ ] 데이터 정합성 검증
   - [ ] 롤백 테스트

**Day 2: CDS View 수정 및 테스트**

5. **ZI_AUTHUSERROLE 수정** (2시간)
   ```bash
   # 파일: src/zi_authuserrole.ddls.asddls
   ```
   - [ ] user_id → employee_id 필드 변경
   - [ ] Association 추가:
     - `_Employee` (ZI_ORGEMPLOYEE)
     - `_AssignedBy` (ZI_ORGEMPLOYEE)
     - `_ApprovedBy` (ZI_ORGEMPLOYEE)

6. **ZR_AUTHUSERROLE 수정** (2시간)
   ```bash
   # 파일: src/zr_authuserrole.ddls.asddls
   ```
   - [ ] 조직 정보 필드 노출:
     - EmployeeNumber, EmployeeName, Email
     - CompanyId, CompanyName
     - DepartmentId, DepartmentName
     - PositionCode, JobLevel

7. **ZC_AUTHUSERROLE Metadata Extension 수정** (1시간)
   - [ ] 조직 필드 UI 어노테이션 추가
   - [ ] @UI.lineItem, @UI.fieldGroup 업데이트

8. **Behavior Implementation 수정** (2시간)
   ```bash
   # 파일: src/zbp_r_authuserrole.clas.abap
   ```
   - [ ] Validation: `validateEmployeeExists` 추가
   - [ ] Determination: `checkEmployeeStatus` (재직 여부 확인)

9. **통합 테스트** (1시간)
   - [ ] 직원 선택 및 저장 테스트
   - [ ] FK 제약 조건 테스트 (존재하지 않는 employee_id 입력 시 오류)
   - [ ] 퇴사자 선택 시 경고 메시지 확인

#### 산출물
- 수정된 테이블: `zea_auth_user_role`
- 수정된 CDS Views: `zi_authuserrole`, `zr_authuserrole`, `zc_authuserrole`
- 수정된 Behavior: `zbp_r_authuserrole`
- 데이터 마이그레이션 스크립트

#### 의존성
- **외부 의존**: 조직 모듈의 ZEA_ORG_EMPLOYEE 테이블 완료 필요

---

### Task 2.3: 범위 제약 구조화 (REQ-IMP-006)
**소요 시간**: 1.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업

**Day 1: 테이블 및 CDS View 생성**

1. **ZEA_AUTH_USER_SCOPE 테이블 생성** (2시간)
   ```bash
   # 파일: src/zea_auth_user_scope.tabl.xml
   ```
   - [ ] 테이블 정의 (scope_id, assignment_id, scope_type 등)
   - [ ] FK 정의:
     - `assignment_id` → ZEA_AUTH_USER_ROLE
     - `company_id` → ZEA_ORG_COMPANY
     - `department_id` → ZEA_ORG_DEPARTMENT

2. **ZI_AUTHUSERSCOPE Interface View 생성** (1.5시간)
   ```bash
   # 파일: src/zi_authuserscope.ddls.asddls
   ```
   - [ ] Association 설정 (_Assignment, _Company, _Department)
   - [ ] 공통 코드 연결 (_ScopeTypeTxt, _BudgetTypeTxt)

3. **ZR_AUTHUSERSCOPE Root View 생성** (1.5시간)
   ```bash
   # 파일: src/zr_authuserscope.ddls.asddls
   ```
   - [ ] Projection 정의
   - [ ] 조직명 필드 노출 (CompanyName, DepartmentName)

4. **ZC_AUTHUSERSCOPE Consumption View 생성** (1시간)
   ```bash
   # 파일: src/zc_authuserscope.ddls.asddls
   ```
   - [ ] 한국어 라벨
   - [ ] Value Help 연결 (CompanyId, DepartmentId)

**Day 2: Composition 및 Behavior**

5. **ZR_AUTHUSERROLE에 Composition 추가** (1시간)
   ```cds
   composition [0..*] of ZR_AUTHUSERSCOPE as _Scopes
   ```

6. **Behavior Definition 작성** (2시간)
   ```bash
   # 파일: src/zr_authuserscope.bdef.asddls
   ```
   - [ ] lock dependent by _Assignment
   - [ ] authorization dependent by _Assignment
   - [ ] Validation: `validateScopeReferences` (scope_type별 필수 필드 체크)

7. **Behavior Implementation** (2시간)
   ```bash
   # 파일: src/zbp_r_authuserscope.clas.abap
   ```
   - [ ] `validateScopeReferences` 구현:
     - scope_type = 'COMPANY' → company_id 필수
     - scope_type = 'DEPARTMENT' → department_id 필수
   - [ ] `setDefaultValues` 구현

8. **UI Metadata Extension** (1시간)
   ```bash
   # 파일: src/zc_authuserscope_me.ddlx.asddlxs
   ```
   - [ ] @UI.lineItem 어노테이션
   - [ ] @UI.identification (Object Page)

9. **통합 테스트** (1시간)
   - [ ] 사용자 역할 할당 시 범위 추가 테스트
   - [ ] 잘못된 scope_type 입력 시 Validation 확인
   - [ ] FK 제약 조건 테스트

#### 산출물
- `zea_auth_user_scope` 테이블
- `zi_authuserscope`, `zr_authuserscope`, `zc_authuserscope`
- `zr_authuserscope.bdef`, `zbp_r_authuserscope`
- `zc_authuserscope_me.ddlx`

#### 의존성
- Task 2.2 완료 후 진행
- **외부 의존**: ZEA_ORG_COMPANY, ZEA_ORG_DEPARTMENT

---

### Task 2.4: 데이터베이스 인덱스 (조직 통합)
**소요 시간**: 0.5일
**담당자**: Database Specialist
**우선순위**: Medium

#### 세부 작업
1. **ZEA_AUTH_USER_SCOPE 인덱스 생성** (2시간)
   ```sql
   CREATE INDEX zea_auth_user_scope~idx1 ON zea_auth_user_scope ( assignment_id, scope_type, is_active );
   CREATE INDEX zea_auth_user_scope~idx2 ON zea_auth_user_scope ( company_id, is_active );
   CREATE INDEX zea_auth_user_scope~idx3 ON zea_auth_user_scope ( department_id, is_active );
   ```

2. **ZEA_AUTH_USER_ROLE 인덱스 추가** (1시간)
   ```sql
   CREATE INDEX zea_auth_user_role~idx1 ON zea_auth_user_role ( employee_id, approval_status, status );
   ```

3. **성능 테스트** (1시간)
   - [ ] 직원별 역할 조회 성능
   - [ ] 범위 필터링 성능

#### 산출물
- 인덱스 DDL 스크립트

#### 의존성
- Task 2.2, 2.3 완료 후

---

### Task 2.5: DCL (Data Control Language) 정의
**소요 시간**: 0.5일
**담당자**: Security Specialist
**우선순위**: High

#### 세부 작업
1. **ZI_AUTHUSERROLE DCL 작성** (2시간)
   ```bash
   # 파일: src/zi_authuserrole.dcls.asdcls
   ```
   - [ ] System Administrator: 전체 접근
   - [ ] HR Manager: 전체 접근
   - [ ] Department Manager: 본인 부서 직원만
   - [ ] 본인 것만 조회

2. **ZI_AUTHROLE DCL 작성** (1시간)
   ```bash
   # 파일: src/zi_authrole.dcls.asdcls
   ```
   - [ ] Admin/HR: 전체
   - [ ] 일반 사용자: 활성화된 역할만

3. **테스트** (1시간)
   - [ ] 역할별 데이터 접근 권한 확인
   - [ ] 부서 관리자로 타 부서 직원 조회 차단 확인

#### 산출물
- `zi_authuserrole.dcls`
- `zi_authrole.dcls`

#### 의존성
- Task 2.2 완료 후

---

## Phase 3: 예산 모듈 통합 (3일)

### Task 3.1: 예산 도메인 권한 객체 정의 (REQ-IMP-007)
**소요 시간**: 1.5일
**담당자**: Backend Developer + Business Analyst
**우선순위**: High

#### 세부 작업

**Day 1: 시드 데이터 준비**

1. **예산 권한 객체 설계 검토** (2시간)
   - [ ] 업무 담당자와 권한 객체 목록 검증:
     - BUD_PLANNING, BUD_EXECUTION, BUD_TRANSFER
     - BUD_APPROVAL, BUD_REPORT, BUD_FORECAST
     - BUD_CLOSE, BUD_ROLLOVER, BUD_ADMIN, BUD_AUDIT
   - [ ] 각 객체별 필요 액션 확정

2. **ZEA_AUTH_PERM_OBJECT 시드 데이터 작성** (2시간)
   ```bash
   # 파일: data/zea_auth_perm_object_budget.json
   ```
   - [ ] 10개 권한 객체 JSON 데이터 작성
   - [ ] UUID 생성
   - [ ] Domain = 'BUDGET', ObjectType 설정

3. **ZEA_AUTH_PERM_ACTION 액션 매핑 데이터** (2시간)
   ```bash
   # 파일: data/zea_auth_perm_action_budget.json
   ```
   - [ ] 객체별 액션 JSON 작성:
     - BUD_PLANNING: CREATE, READ, UPDATE, DELETE, SUBMIT
     - BUD_EXECUTION: CREATE, READ, UPDATE, DELETE, EXECUTE
     - BUD_APPROVAL: READ, APPROVE, REJECT, DELEGATE
     - 등등

**Day 2: 역할별 권한 매핑**

4. **ZEA_AUTH_ROLE_PERM 매핑 데이터** (3시간)
   ```bash
   # 파일: data/zea_auth_role_perm_budget.json
   ```
   - [ ] 13개 표준 역할별 예산 권한 매핑:
     - ROLE-001 (System Admin): BUD_ADMIN (ALL)
     - ROLE-002 (Finance Manager): 모든 예산 권한
     - ROLE-003 (Budget Manager): 기획/이체/보고
     - ROLE-004 (Department Manager): 부서 범위 편성/집행
     - ROLE-005 (Project Manager): 프로젝트 범위 집행
     - ROLE-006 (Budget Analyst): 조회/분석
     - ROLE-009 (Read-only): 조회만
     - ROLE-010 (Auditor): 감사 로그

5. **데이터 검증 스크립트** (2시간)
   - [ ] JSON 유효성 검증
   - [ ] FK 참조 무결성 확인 (RoleId, PermObjectId 존재 여부)

6. **시드 데이터 로드** (1시간)
   - [ ] 개발 환경에 데이터 임포트
   - [ ] 로드 결과 확인

#### 산출물
- `data/zea_auth_perm_object_budget.json`
- `data/zea_auth_perm_action_budget.json`
- `data/zea_auth_role_perm_budget.json`

#### 의존성
- **외부 의존**: 예산 모듈 요구사항 최종 확정 필요

---

### Task 3.2: 예산 승인 워크플로우 권한 체크 API (REQ-IMP-008)
**소요 시간**: 1.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업

**Day 1: 클래스 설계 및 구현**

1. **ZCL_AUTH_BUDGET_CHECK 클래스 생성** (3시간)
   ```bash
   # 파일: src/zcl_auth_budget_check.clas.abap
   ```
   - [ ] 클래스 정의 (Public, Final)
   - [ ] Type 정의 (ty_auth_result, ty_auth_results)
   - [ ] 메소드 시그니처 정의:
     - check_budget_approval_authority
     - check_budget_permission
     - check_sod_violation
     - check_scope_access

2. **check_budget_approval_authority 구현** (3시간)
   ```abap
   METHOD check_budget_approval_authority.
     " 1. 직원의 활성 역할 조회
     " 2. BUD_APPROVAL 권한 체크
     " 3. 범위 체크 (회사, 부서, 프로젝트)
     " 4. 감사 로그 기록
   ENDMETHOD.
   ```
   - [ ] 역할 조회 로직
   - [ ] 범위 매칭 로직
   - [ ] 결과 반환 구조체 생성

3. **check_budget_permission 구현** (2시간)
   ```abap
   METHOD check_budget_permission.
     " 권한 객체 + 액션 체크
   ENDMETHOD.
   ```

**Day 2: SOD 체크 및 테스트**

4. **check_sod_violation 구현** (2시간)
   ```abap
   METHOD check_sod_violation.
     " SOD Matrix 조회 및 충돌 감지
   ENDMETHOD.
   ```

5. **check_scope_access 구현** (1시간)
   ```abap
   METHOD check_scope_access.
     " 범위 기반 접근 권한 체크
   ENDMETHOD.
   ```

6. **Private 메소드 구현** (2시간)
   ```abap
   get_active_user_roles
   get_role_permissions
   get_user_scopes
   log_auth_check
   ```

7. **Unit Test 작성** (1시간)
   ```bash
   # 파일: src/zcl_auth_budget_check.clas.testclasses.abap
   ```
   - [ ] 승인 권한 있는 경우 테스트
   - [ ] 승인 권한 없는 경우 테스트
   - [ ] SOD 충돌 감지 테스트

#### 산출물
- `zcl_auth_budget_check.clas.abap`
- `zcl_auth_budget_check.clas.testclasses.abap`

#### 의존성
- Task 3.1 완료 후

---

### Task 3.3: 예산 모듈 Behavior에서 API 호출
**소요 시간**: 0.5일
**담당자**: Backend Developer (예산 모듈)
**우선순위**: High

#### 세부 작업

1. **예산 편성 Behavior에 권한 체크 추가** (1.5시간)
   ```bash
   # 파일: 예산 모듈의 zbp_r_budgetplan.clas.abap (예시)
   ```
   ```abap
   METHOD approve.
     DATA(lo_auth_check) = NEW zcl_auth_budget_check( ).

     lo_auth_check->check_budget_approval_authority(
       EXPORTING
         iv_employee_id = lv_current_user
         iv_budget_type = 'PLANNING'
         iv_company_id = ls_budget-CompanyId
         iv_department_id = ls_budget-DepartmentId
       IMPORTING
         ev_is_authorized = lv_is_authorized
     ).

     IF lv_is_authorized = abap_false.
       " 권한 없음 오류
     ENDIF.
   ENDMETHOD.
   ```

2. **예산 집행 Behavior에 권한 체크 추가** (1.5시간)
   ```bash
   # 파일: zbp_r_budgetexecution.clas.abap (예시)
   ```

3. **통합 테스트** (1시간)
   - [ ] 권한 있는 사용자로 승인 테스트
   - [ ] 권한 없는 사용자로 승인 시도 (오류 확인)

#### 산출물
- 수정된 예산 모듈 Behavior 클래스

#### 의존성
- Task 3.2 완료 후
- **외부 의존**: 예산 모듈 Behavior Definition 완료

---

### Task 3.4: 감사 로그 인덱스 (예산 통합)
**소요 시간**: 0.5일
**담당자**: Database Specialist
**우선순위**: Medium

#### 세부 작업
1. **ZEA_AUTH_AUDIT_LOG 인덱스 생성** (2시간)
   ```sql
   CREATE INDEX zea_auth_audit_log~idx1 ON zea_auth_audit_log ( performed_by, performed_at DESC );
   CREATE INDEX zea_auth_audit_log~idx2 ON zea_auth_audit_log ( event_type, performed_at DESC );
   CREATE INDEX zea_auth_audit_log~idx3 ON zea_auth_audit_log ( related_entity_type, related_entity_id );
   ```

2. **파티셔닝 고려** (2시간)
   - [ ] 연도별 파티셔닝 설계 (7년 보관)
   - [ ] 파티셔닝 DDL 작성

#### 산출물
- 감사 로그 인덱스 및 파티셔닝 스크립트

#### 의존성
- Task 3.2 완료 후

---

## Phase 4: Behavior & UI 개선 (3일)

### Task 4.1: Early Numbering 구현 (REQ-IMP-009)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: Medium

#### 세부 작업

1. **ZR_AUTHROLE Behavior에 early numbering 추가** (1시간)
   ```bash
   # 파일: src/zr_authrole.bdef.asddls
   ```
   ```cds
   early numbering
   ```

2. **ZBP_R_AUTHROLE에 earlynumbering_create 구현** (1.5시간)
   ```bash
   # 파일: src/zbp_r_authrole.clas.abap
   ```
   ```abap
   METHODS earlynumbering_create FOR NUMBERING
     IMPORTING entities FOR CREATE role.
   ```
   - [ ] RoleId UUID 생성 로직

3. **ZR_AUTHUSERROLE early numbering** (1시간)
   ```bash
   # 파일: src/zr_authuserrole.bdef.asddls, zbp_r_authuserrole.clas.abap
   ```
   - [ ] AssignmentId UUID 생성

4. **ZR_AUTHUSERSCOPE early numbering** (30분)
   - [ ] ScopeId UUID 생성

5. **테스트** (30분)
   - [ ] Draft 생성 시 UUID 자동 할당 확인
   - [ ] Activate 시 UUID 유지 확인

#### 산출물
- 수정된 Behavior Definitions 및 Implementations

#### 의존성
- Phase 2 완료 후

---

### Task 4.2: SOD 검증 Side Effects (REQ-IMP-010)
**소요 시간**: 1일
**담당자**: Backend Developer
**우선순위**: Medium

#### 세부 작업

**Day 1**

1. **ZR_AUTHUSERROLE에 가상 필드 추가** (1시간)
   ```bash
   # 파일: src/zr_authuserrole.ddls.asddls
   ```
   ```cds
   @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_AUTH_SOD_CALCULATOR'
   cast( '' as abap.string(500) ) as SODConflictMessage,

   @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_AUTH_SOD_CALCULATOR'
   cast( 0 as abap.int1 ) as SODCriticality,
   ```

2. **ZCL_AUTH_SOD_CALCULATOR 클래스 생성** (2시간)
   ```bash
   # 파일: src/zcl_auth_sod_calculator.clas.abap
   ```
   - [ ] `if_sadl_exit_calc_element_read` 인터페이스 구현
   - [ ] `calculate` 메소드에서 ZCL_AUTH_BUDGET_CHECK 호출

3. **ZC_AUTHUSERROLE Metadata에 SOD 필드 추가** (1.5시간)
   ```bash
   # 파일: src/zc_authuserrole_me.ddlx.asddlxs
   ```
   ```abap
   @UI.fieldGroup: [{
     qualifier: 'SODWarning',
     position: 10,
     criticality: 'SODCriticality',
     criticalityRepresentation: #WITH_ICON
   }]
   SODConflictMessage;
   ```
   - [ ] Facet 추가 (SOD 검증 결과 섹션)

4. **Behavior에 Side Effects 추가** (1시간)
   ```bash
   # 파일: src/zr_authuserrole.bdef.asddls
   ```
   ```cds
   side effects {
     field RoleId affects field SODConflictMessage, field SODCriticality;
   }
   ```

5. **validateSOD Validation 구현** (2시간)
   ```bash
   # 파일: src/zbp_r_authuserrole.clas.abap
   ```
   ```abap
   METHOD validateSOD FOR VALIDATE ON SAVE
     IMPORTING keys FOR UserRole~validateSOD.
   ```
   - [ ] CRITICAL: 저장 차단 (오류)
   - [ ] WARNING: 경고만

6. **테스트** (1시간)
   - [ ] 충돌하는 역할 선택 시 즉시 경고 표시 확인
   - [ ] CRITICAL SOD: 저장 차단 확인
   - [ ] WARNING SOD: 저장 가능 확인

#### 산출물
- `zcl_auth_sod_calculator.clas.abap`
- 수정된 `zr_authuserrole.ddls`, `zr_authuserrole.bdef`
- 수정된 `zc_authuserrole_me.ddlx`

#### 의존성
- Task 3.2 (ZCL_AUTH_BUDGET_CHECK) 완료 후

---

### Task 4.3: 승인/반려 Action Side Effects (REQ-IMP-011)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: Medium

#### 세부 작업

1. **Behavior에 Side Effects 추가** (30분)
   ```bash
   # 파일: src/zr_authuserrole.bdef.asddls
   ```
   ```cds
   side effects {
     action approve affects entity UserRole;
     action reject affects entity UserRole;
   }
   ```

2. **approve Action 구현** (1.5시간)
   ```bash
   # 파일: src/zbp_r_authuserrole.clas.abap
   ```
   ```abap
   METHOD approve.
     " 1. 권한 체크 (ZCL_AUTH_BUDGET_CHECK 사용)
     " 2. ApprovalStatus = 'APPROVED', Status = 'ACTIVE' 업데이트
     " 3. ApprovedBy, ApprovedDate 설정
     " 4. 성공 메시지
   ENDMETHOD.
   ```

3. **reject Action 구현** (1시간)
   ```abap
   METHOD reject.
     " 1. 권한 체크
     " 2. ApprovalStatus = 'REJECTED', Status = 'INACTIVE' 업데이트
     " 3. RejectionReason 파라미터 저장
   ENDMETHOD.
   ```

4. **get_instance_features 구현** (30분)
   ```abap
   " ApprovalStatus = 'PENDING'일 때만 approve/reject 버튼 활성화
   ```

5. **테스트** (30분)
   - [ ] 승인 후 자동 새로고침 확인
   - [ ] 반려 후 UI 상태 업데이트 확인

#### 산출물
- 수정된 `zbp_r_authuserrole.clas.abap`

#### 의존성
- Task 3.2 완료 후

---

### Task 4.4: 역할 계층 Side Effects (REQ-IMP-012)
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: Medium

#### 세부 작업

1. **Behavior에 Side Effects 추가** (15분)
   ```bash
   # 파일: src/zr_authrole.bdef.asddls
   ```
   ```cds
   side effects {
     field ParentRoleId affects field RoleLevel;
   }
   ```

2. **calculateRoleLevel Determination 구현** (2시간)
   ```bash
   # 파일: src/zbp_r_authrole.clas.abap
   ```
   ```abap
   METHOD calculateRoleLevel.
     " 1. ParentRoleId의 RoleLevel 조회
     " 2. RoleLevel = parent_level + 1
   ENDMETHOD.
   ```

3. **validateRoleHierarchy Validation** (1시간)
   ```abap
   METHOD validateRoleHierarchy FOR VALIDATE ON SAVE.
     " 순환 참조 방지
     " RoleId -> ParentRoleId -> ... -> RoleId (X)
   ENDMETHOD.
   ```

4. **테스트** (1시간)
   - [ ] 상위 역할 변경 시 레벨 자동 계산 확인
   - [ ] 순환 참조 시 Validation 오류 확인

#### 산출물
- 수정된 `zbp_r_authrole.clas.abap`

#### 의존성
- 없음

---

### Task 4.5: 감사 로그 Analytical List Page (REQ-IMP-013)
**소요 시간**: 0.5일
**담당자**: Frontend Developer
**우선순위**: Low

#### 세부 작업

1. **ZC_AUTHAUDITLOG_ALP Consumption View 생성** (1시간)
   ```bash
   # 파일: src/zc_authauditlog_alp.ddls.asddls
   ```
   ```cds
   @Analytics.dataCategory: #CUBE
   define view entity ZC_AUTHAUDITLOG_ALP as projection on ZI_AUTHAUDITLOG {
     @Analytics.dimension: true
     EventType,

     @Analytics.measure: true
     @Aggregation.default: #SUM
     cast( 1 as abap.int4 ) as LogCount,

     ...
   }
   ```

2. **Metadata Extension (ALP 어노테이션)** (1.5시간)
   ```bash
   # 파일: src/zc_authauditlog_alp_me.ddlx.asddlxs
   ```
   ```abap
   @UI.chart: [{
     chartType: #COLUMN,
     dimensions: ['EventType'],
     measures: ['LogCount']
   }]
   @UI.presentationVariant: [{
     sortOrder: [{ by: 'PerformedAt', direction: #DESC }],
     visualizations: [{type: #AS_CHART}, {type: #AS_LINEITEM}]
   }]
   ```

3. **Service Definition 수정** (30분)
   ```bash
   # 파일: src/zui_auth_o4.srvd.srvdsrv
   ```
   - [ ] ZC_AUTHAUDITLOG_ALP 노출

4. **Fiori App 생성** (1시간)
   - [ ] Analytical List Page 템플릿 사용
   - [ ] manifest.json 설정

5. **테스트** (30분)
   - [ ] 차트 렌더링 확인
   - [ ] 이벤트 유형별 집계 확인

#### 산출물
- `zc_authauditlog_alp.ddls`
- `zc_authauditlog_alp_me.ddlx`
- Fiori App

#### 의존성
- 기존 ZI_AUTHAUDITLOG 완료

---

### Task 4.6: SOD Matrix UI 개선 (REQ-IMP-014)
**소요 시간**: 0.5일
**담당자**: Frontend Developer
**우선순위**: Low

#### 세부 작업

1. **ZR_AUTHSODMATRIX에 Criticality 필드 추가** (30분)
   ```bash
   # 파일: src/zr_authsodmatrix.ddls.asddls
   ```
   ```cds
   case Severity
     when 'CRITICAL' then 3
     when 'WARNING'  then 2
     else 0
   end as SeverityCriticality,
   ```

2. **ZC_AUTHSODMATRIX Metadata Extension 개선** (2시간)
   ```bash
   # 파일: src/zc_authsodmatrix_me.ddlx.asddlxs
   ```
   ```abap
   @UI.lineItem: [{
     position: 10,
     criticality: 'SeverityCriticality',
     criticalityRepresentation: #WITH_ICON
   }]
   Role1Name;

   @UI.facet: [
     { id: 'ConflictInfo', label: '충돌 정보', ... },
     { id: 'ResolutionInfo', label: '해결 방안', ... }
   ]
   ```

3. **Object Page 레이아웃 개선** (1시간)
   - [ ] 충돌 상세 섹션
   - [ ] 해결 방안 섹션
   - [ ] MultiLineText 어노테이션

4. **테스트** (30분)
   - [ ] Criticality 아이콘 표시 확인
   - [ ] Object Page 레이아웃 확인

#### 산출물
- 수정된 `zr_authsodmatrix.ddls`
- 수정된 `zc_authsodmatrix_me.ddlx`

#### 의존성
- 없음

---

## Phase 5: 테스트 & 검증 (2일)

### Task 5.1: 통합 테스트
**소요 시간**: 1일
**담당자**: QA Engineer + Backend Developer
**우선순위**: High

#### 세부 작업

**시나리오 1: 역할 할당 흐름 (3시간)**
1. [ ] 직원 검색 (조직 모듈 연동)
2. [ ] 역할 선택 (Value Help)
3. [ ] SOD 검증 (충돌 발생 시 경고)
4. [ ] 범위 제약 추가 (회사, 부서)
5. [ ] Draft 저장 및 Activate
6. [ ] 승인 워크플로우
7. [ ] 활성화 확인

**시나리오 2: 예산 승인 권한 체크 (2시간)**
1. [ ] 예산 편성안 생성
2. [ ] 승인 요청
3. [ ] 권한 있는 사용자로 승인 (성공)
4. [ ] 권한 없는 사용자로 승인 (실패)

**시나리오 3: 범위 제약 테스트 (2시간)**
1. [ ] 부서 관리자에게 본인 부서만 범위 할당
2. [ ] 타 부서 예산 접근 시도 (차단 확인)
3. [ ] 본인 부서 예산 접근 (허용 확인)

**시나리오 4: 감사 로그 확인 (1시간)**
1. [ ] 권한 체크 로그 기록 확인
2. [ ] 승인/반려 로그 확인
3. [ ] ALP에서 집계 확인

#### 산출물
- 테스트 케이스 문서
- 테스트 결과 보고서

#### 의존성
- Phase 1~4 완료 후

---

### Task 5.2: ABAP Unit Test 작성
**소요 시간**: 0.5일
**담당자**: Backend Developer
**우선순위**: High

#### 세부 작업

1. **ZCL_AUTH_BUDGET_CHECK Unit Test** (2시간)
   ```bash
   # 파일: src/zcl_auth_budget_check.clas.testclasses.abap
   ```
   - [ ] check_budget_approval_authority 테스트
   - [ ] check_sod_violation 테스트
   - [ ] check_scope_access 테스트

2. **Behavior Validation Unit Test** (1.5시간)
   ```bash
   # 파일: src/zbp_r_authuserrole.clas.testclasses.abap
   ```
   - [ ] validateSOD 테스트
   - [ ] validateEmployeeExists 테스트
   - [ ] validateScopeReferences 테스트

3. **실행 및 커버리지 확인** (30분)
   - [ ] 전체 Unit Test 실행
   - [ ] 커버리지 80% 이상 목표

#### 산출물
- Unit Test Classes

#### 의존성
- Phase 4 완료 후

---

### Task 5.3: 성능 테스트
**소요 시간**: 0.5일
**담당자**: Performance Engineer
**우선순위**: Medium

#### 세부 작업

1. **권한 체크 성능 측정** (2시간)
   - [ ] 1000명 직원 대상 권한 조회 성능
   - [ ] 복잡한 범위 제약 조회 성능
   - [ ] 인덱스 효과 확인

2. **Value Help 성능 측정** (1시간)
   - [ ] 10,000건 이상 데이터에서 검색 성능
   - [ ] @Search 어노테이션 효과 확인

3. **최적화** (1시간)
   - [ ] 병목 지점 파악
   - [ ] 쿼리 튜닝 (필요 시)

#### 산출물
- 성능 테스트 보고서
- 최적화 권장사항

#### 의존성
- Task 5.1 완료 후

---

### Task 5.4: 사용자 승인 테스트 (UAT)
**소요 시간**: (별도 일정)
**담당자**: Business Users
**우선순위**: High

#### 준비 사항
1. [ ] UAT 환경 구성
2. [ ] 테스트 데이터 준비
3. [ ] 사용자 매뉴얼 작성
4. [ ] 교육 세션 진행

#### 산출물
- UAT 체크리스트
- 피드백 수집 문서

---

## 의존성 매트릭스

| Task | 선행 작업 | 외부 의존성 |
|------|----------|------------|
| 1.1 | - | - |
| 1.2 | - | - |
| 1.3 | - | - |
| 1.4 | 1.1, 1.2, 1.3 | - |
| **2.1** | - | **조직 모듈 ZI_ORGEMPLOYEE_VH** |
| **2.2** | - | **조직 모듈 ZEA_ORG_EMPLOYEE** |
| 2.3 | 2.2 | 조직 모듈 ZEA_ORG_COMPANY, ZEA_ORG_DEPARTMENT |
| 2.4 | 2.2, 2.3 | - |
| 2.5 | 2.2 | - |
| **3.1** | - | **예산 모듈 요구사항 확정** |
| 3.2 | 3.1 | - |
| **3.3** | 3.2 | **예산 모듈 Behavior Definition** |
| 3.4 | 3.2 | - |
| 4.1 | Phase 2 | - |
| 4.2 | 3.2 | - |
| 4.3 | 3.2 | - |
| 4.4 | - | - |
| 4.5 | - | - |
| 4.6 | - | - |
| 5.1 | Phase 1~4 | - |
| 5.2 | Phase 4 | - |
| 5.3 | 5.1 | - |

---

## 위험 관리

### 위험 1: 조직 모듈 미완성
**영향도**: High
**확률**: Medium
**완화 전략**:
- [ ] 조직 모듈 팀과 주간 동기화 미팅
- [ ] 조직 모듈 완료 일정 사전 확보 (Phase 2 시작 전)
- [ ] Mock 데이터로 선행 개발 (테스트용)

### 위험 2: 예산 권한 요구사항 변경
**영향도**: Medium
**확률**: Medium
**완화 전략**:
- [ ] Task 3.1 전 업무 담당자와 최종 확정
- [ ] 변경 가능성 있는 권한 객체는 설정 데이터로 관리 (코드 하드코딩 지양)

### 위험 3: 성능 이슈
**영향도**: Medium
**확률**: Low
**완화 전략**:
- [ ] Task 1.4, 2.4, 3.4에서 인덱스 사전 구성
- [ ] Phase 5에서 성능 테스트 및 튜닝

### 위험 4: SOD 로직 복잡도
**영향도**: Low
**확률**: Medium
**완화 전략**:
- [ ] Task 4.2에서 단계별 검증 (Virtual Element → Validation → Side Effects)
- [ ] Unit Test 철저히 작성

---

## 체크리스트 (전체 진행 상황)

### Phase 1: Value Help Views 구현
- [ ] Task 1.1: 역할 Value Help (0.5일)
- [ ] Task 1.2: 권한 객체 Value Help (0.5일)
- [ ] Task 1.3: 권한 액션 Value Help (0.5일)
- [ ] Task 1.4: 데이터베이스 인덱스 (1일)

### Phase 2: 조직 모듈 통합
- [ ] Task 2.1: 사용자 Value Help 조직 연동 (0.5일)
- [ ] Task 2.2: user_id → employee_id 변경 (2일)
- [ ] Task 2.3: 범위 제약 구조화 (1.5일)
- [ ] Task 2.4: 데이터베이스 인덱스 (0.5일)
- [ ] Task 2.5: DCL 정의 (0.5일)

### Phase 3: 예산 모듈 통합
- [ ] Task 3.1: 예산 권한 객체 정의 (1.5일)
- [ ] Task 3.2: 예산 승인 API 구현 (1.5일)
- [ ] Task 3.3: 예산 모듈 연동 (0.5일)
- [ ] Task 3.4: 감사 로그 인덱스 (0.5일)

### Phase 4: Behavior & UI 개선
- [ ] Task 4.1: Early Numbering (0.5일)
- [ ] Task 4.2: SOD Side Effects (1일)
- [ ] Task 4.3: Action Side Effects (0.5일)
- [ ] Task 4.4: 역할 계층 Side Effects (0.5일)
- [ ] Task 4.5: 감사 로그 ALP (0.5일)
- [ ] Task 4.6: SOD Matrix UI 개선 (0.5일)

### Phase 5: 테스트 & 검증
- [ ] Task 5.1: 통합 테스트 (1일)
- [ ] Task 5.2: ABAP Unit Test (0.5일)
- [ ] Task 5.3: 성능 테스트 (0.5일)
- [ ] Task 5.4: UAT (별도 일정)

---

## 다음 단계

1. **조직 모듈 팀과 협의**
   - ZI_ORGEMPLOYEE_VH 완료 일정 확인
   - ZEA_ORG_EMPLOYEE, ZEA_ORG_COMPANY, ZEA_ORG_DEPARTMENT 완료 확인

2. **예산 모듈 요구사항 최종 확정**
   - 업무 담당자와 권한 객체 목록 검증
   - 역할별 권한 매핑 승인

3. **Phase 1 착수**
   - Task 1.1 (역할 Value Help) 시작
   - 일일 진행 상황 보고

---

**문서 끝**
