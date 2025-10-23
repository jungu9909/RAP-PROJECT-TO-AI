# 조직 모듈 개선사항 구현 계획

## 문서 정보
- **작성일**: 2025-10-23
- **작성자**: AI Agent (Claude Code)
- **기반 문서**: `IMPROVEMENTS.md`, `IMPROVEMENTS_DESIGN.md`
- **버전**: v1.0

---

## 1. 개요

### 1.1 목적
SAP RAP 조직모듈의 설계 개선사항을 체계적으로 구현하기 위한 단계별 작업 계획

### 1.2 전체 일정
- **총 예상 공수**: 9.5일 (약 2주)
- **Phase 1 (High Priority)**: 4일
- **Phase 2 (Medium Priority)**: 3일
- **Phase 3 (Testing & QA)**: 2.5일

### 1.3 구현 원칙
1. **테스트 주도 개발**: 각 구현 후 즉시 단위 테스트 작성 및 실행
2. **점진적 통합**: Phase별로 완료 후 통합 테스트 수행
3. **문서화**: 모든 변경사항을 코드 주석 및 설계 문서에 반영
4. **Code Review**: 각 Phase 완료 시 Superpowers Code Review 요청

---

## 2. Phase 1: Value Help Views 구현 (4일)

### Task 1.1: ZI_ORGCOMPANY_VH (회사 Value Help) 생성
- **우선순위**: High
- **예상 공수**: 0.5일
- **담당**: Developer
- **의존성**: 없음

#### 세부 작업
1. **CDS View 생성** (0.25일)
   - [ ] 파일 생성: `src/zi_orgcompany_vh.ddls`
   - [ ] Interface View `ZI_ORGCOMPANY` 참조
   - [ ] @Search 어노테이션 적용 (CompanyCode, CompanyName, CompanyNameEn)
   - [ ] where 절: IsActive = 'Y'
   - [ ] @ObjectModel.text.element로 CompanyName 설정

2. **단위 테스트 작성** (0.25일)
   - [ ] 테스트 클래스 생성: `zcl_test_orgcompany_vh`
   - [ ] 검색 기능 테스트
   - [ ] 활성/비활성 필터링 테스트
   - [ ] 성능 테스트 (100개 회사 < 500ms)

#### 산출물
- `src/zi_orgcompany_vh.ddls`
- `src/zcl_test_orgcompany_vh.clas.abap`

#### 검증 기준
- [ ] Fuzzy Search로 "삼성" 검색 시 "삼성전자", "삼성물산" 모두 조회됨
- [ ] IsActive = 'N'인 회사는 조회 안 됨
- [ ] CompanyId 선택 시 CompanyName이 텍스트로 표시됨

---

### Task 1.2: ZI_ORGDEPARTMENT_VH (부서 Value Help) 생성
- **우선순위**: High
- **예상 공수**: 1일
- **담당**: Developer
- **의존성**: DeptPath, DeptLevel 필드 활용

#### 세부 작업
1. **CDS View 생성** (0.5일)
   - [ ] 파일 생성: `src/zi_orgdepartment_vh.ddls`
   - [ ] Interface View `ZI_ORGDEPARTMENT` 참조
   - [ ] Association to `ZI_ORGCOMPANY_VH` 추가
   - [ ] @Search 어노테이션 적용 (DeptCode, DeptName, DeptNameEn, DeptPath)
   - [ ] @Consumption.filter.mandatory: CompanyId
   - [ ] where 절: IsActive = 'Y'
   - [ ] DeptPath, DeptLevel을 UI에 표시하도록 설정

2. **계층 구조 표시 테스트** (0.25일)
   - [ ] DeptPath가 "본사/기획팀/전략팀" 형식으로 표시되는지 확인
   - [ ] DeptLevel별로 들여쓰기가 가능한지 확인 (UI Extension 필요 시 검토)

3. **단위 테스트 작성** (0.25일)
   - [ ] 테스트 클래스 생성: `zcl_test_orgdepartment_vh`
   - [ ] 검색 기능 테스트
   - [ ] 회사별 필터링 테스트
   - [ ] 계층 구조 표시 테스트
   - [ ] 성능 테스트 (10,000개 부서 < 1초)

#### 산출물
- `src/zi_orgdepartment_vh.ddls`
- `src/zcl_test_orgdepartment_vh.clas.abap`

#### 검증 기준
- [ ] CompanyId 필터링 시 해당 회사의 부서만 조회됨
- [ ] DeptPath로 계층 구조를 텍스트로 확인 가능
- [ ] IsActive = 'N'인 부서는 조회 안 됨
- [ ] 상위 부서 선택 시 순환 참조 방지 확인

---

### Task 1.3: ZI_ORGEMPLOYEE_VH (직원 Value Help) 생성
- **우선순위**: High
- **예상 공수**: 1일
- **담당**: Developer
- **의존성**: ZI_ORGEMPDEPT 연계

#### 세부 작업
1. **CDS View 생성** (0.5일)
   - [ ] 파일 생성: `src/zi_orgemployee_vh.ddls`
   - [ ] Interface View `ZI_ORGEMPLOYEE` 참조
   - [ ] Association to `ZI_ORGEMPDEPT` 추가 (주 소속 부서 조회)
   - [ ] Association to `ZI_ORGDEPARTMENT_VH` 추가 (부서 정보 표시)
   - [ ] @Search 어노테이션 적용 (EmployeeCode, EmployeeName, EmployeeNameEn, Email)
   - [ ] where 절: IsActive = 'Y'
   - [ ] PrimaryDepartmentId, PrimaryDeptName, PrimaryDeptPath 추가

2. **단위 테스트 작성** (0.25일)
   - [ ] 테스트 클래스 생성: `zcl_test_orgemployee_vh`
   - [ ] 검색 기능 테스트
   - [ ] 현재 소속 부서 정보 표시 테스트
   - [ ] 부서별 필터링 테스트
   - [ ] 성능 테스트 (100,000명 < 2초)

3. **통합 테스트** (0.25일)
   - [ ] 부서장 지정 시 직원 선택 기능 테스트
   - [ ] 직원 소속 배정 시 직원 선택 기능 테스트

#### 산출물
- `src/zi_orgemployee_vh.ddls`
- `src/zcl_test_orgemployee_vh.clas.abap`

#### 검증 기준
- [ ] 직원 코드/이름/이메일로 검색 가능
- [ ] 현재 주 소속 부서 정보가 표시됨
- [ ] IsActive = 'N'인 직원(퇴사자)은 조회 안 됨
- [ ] PositionCode, JobTitle 정보가 표시됨

---

### Task 1.4: Consumption Views에 Value Help 어노테이션 적용
- **우선순위**: High
- **예상 공수**: 1일
- **담당**: Developer
- **의존성**: Task 1.1, 1.2, 1.3 완료 후

#### 세부 작업
1. **ZC_ORGDEPARTMENT Metadata Extension 업데이트** (0.5일)
   - [ ] 파일 수정: `src/zc_orgdepartment.ddlx` (또는 생성)
   - [ ] CompanyId 필드에 ZI_ORGCOMPANY_VH 적용
   - [ ] ParentId 필드에 ZI_ORGDEPARTMENT_VH 적용 (회사별 필터링)
   - [ ] ManagerId 필드에 ZI_ORGEMPLOYEE_VH 적용
   - [ ] DeptPath 필드를 lineItem에 추가 (계층 구조 표시)

2. **ZC_ORGEMPLOYEE Metadata Extension 업데이트** (0.25일)
   - [ ] 파일 수정: `src/zc_orgemployee.ddlx` (또는 생성)
   - [ ] 필요 시 직급/직책 필드에 공통코드 Value Help 적용

3. **ZC_ORGEMPDEPT Metadata Extension 업데이트** (0.25일)
   - [ ] 파일 수정: `src/zc_orgempdept.ddlx` (또는 생성)
   - [ ] DepartmentId 필드에 ZI_ORGDEPARTMENT_VH 적용
   - [ ] EmployeeId 필드에 ZI_ORGEMPLOYEE_VH 적용

#### 산출물
- `src/zc_orgcompany.ddlx` (수정)
- `src/zc_orgdepartment.ddlx` (수정 또는 생성)
- `src/zc_orgemployee.ddlx` (수정 또는 생성)
- `src/zc_orgempdept.ddlx` (수정 또는 생성)

#### 검증 기준
- [ ] Fiori Preview에서 각 Value Help가 정상 작동
- [ ] Value Help 팝업에서 검색이 정상 작동
- [ ] 선택한 값이 필드에 올바르게 반영됨
- [ ] Text Element가 올바르게 표시됨 (예: 부서 코드 옆에 부서명 표시)

---

### Task 1.5: 데이터베이스 인덱스 생성
- **우선순위**: High
- **예상 공수**: 0.5일
- **담당**: Developer / DBA
- **의존성**: 없음

#### 세부 작업
1. **회사 테이블 인덱스** (0.1일)
   - [ ] ZEA_ORG_COMPANY~001 생성 (is_active, company_code, company_name)
   - [ ] 인덱스 효과 검증 (EXPLAIN PLAN)

2. **부서 테이블 인덱스** (0.2일)
   - [ ] ZEA_ORG_DEPARTMENT~001 생성 (is_active, company_id, dept_path, dept_code)
   - [ ] ZEA_ORG_DEPARTMENT~002 생성 (company_id, parent_id, is_active)
   - [ ] ZEA_ORG_DEPARTMENT~003 생성 (company_id, dept_path, sort_order, is_active)
   - [ ] 인덱스 효과 검증 (EXPLAIN PLAN)

3. **직원 테이블 인덱스** (0.1일)
   - [ ] ZEA_ORG_EMPLOYEE~001 생성 (is_active, employee_code, employee_name, email)
   - [ ] 인덱스 효과 검증 (EXPLAIN PLAN)

4. **직원 소속 테이블 인덱스** (0.1일)
   - [ ] ZEA_ORG_EMP_DEPT~001 생성 (employee_id, is_primary, is_active)
   - [ ] ZEA_ORG_EMP_DEPT~002 생성 (department_id, is_active, is_primary)
   - [ ] 인덱스 효과 검증 (EXPLAIN PLAN)

#### 산출물
- SQL 스크립트: `db/indexes.sql`
- 성능 테스트 결과 문서

#### 검증 기준
- [ ] Value Help 조회 시 인덱스가 사용됨 (SQL Trace 확인)
- [ ] 10,000개 부서 환경에서 조회 속도 < 1초
- [ ] 100,000명 직원 환경에서 조회 속도 < 2초

---

## 3. Phase 2: Behavior Definition 개선 (3일)

### Task 2.1: Early Numbering 전략 명시
- **우선순위**: Medium
- **예상 공수**: 0.5일
- **담당**: Developer
- **의존성**: 없음

#### 세부 작업
1. **ZR_ORGCOMPANY Behavior Definition 수정** (0.15일)
   - [ ] 파일 수정: `src/zr_orgcompany.bdef`
   - [ ] `early numbering` 키워드 추가
   - [ ] determination setDefaultValues의 timing을 `on save`로 명시
   - [ ] 주석 추가: "UUID는 create 시 자동 생성됨"

2. **ZR_ORGEMPLOYEE Behavior Definition 수정** (0.15일)
   - [ ] 파일 수정: `src/zr_orgemployee.bdef`
   - [ ] `early numbering` 키워드 추가
   - [ ] determination setDefaultValues의 timing을 `on save`로 명시

3. **코드 리뷰 및 문서화** (0.2일)
   - [ ] 변경사항을 design.md에 반영
   - [ ] Behavior Implementation 클래스에 주석 추가

#### 산출물
- `src/zr_orgcompany.bdef` (수정)
- `src/zr_orgemployee.bdef` (수정)
- `design.md` 업데이트

#### 검증 기준
- [ ] 신규 회사 생성 시 CompanyId가 자동 생성됨
- [ ] 신규 직원 생성 시 EmployeeId가 자동 생성됨
- [ ] UUID 중복이 발생하지 않음

---

### Task 2.2: 부서 이동 Side Effects 구현
- **우선순위**: Medium
- **예상 공수**: 1일
- **담당**: Developer
- **의존성**: moveDepartment Action 구현 필요

#### 세부 작업
1. **ZR_ORGDEPARTMENT Behavior Definition에 Side Effects 추가** (0.3일)
   - [ ] 파일 수정: `src/zr_orgdepartment.bdef`
   - [ ] side effects 블록 추가
   - [ ] action moveDepartment affects entity Department
   - [ ] field ParentId affects field DeptLevel, field DeptPath

2. **moveDepartment Action 구현 검증** (0.3일)
   - [ ] Action이 하위 부서의 DeptLevel, DeptPath를 업데이트하는지 확인
   - [ ] 재귀 로직으로 모든 하위 부서 업데이트 확인

3. **UI 테스트** (0.2일)
   - [ ] Fiori Preview에서 부서 이동 Action 실행
   - [ ] 하위 부서의 DeptLevel, DeptPath가 즉시 UI에 반영되는지 확인
   - [ ] 새로고침 없이 변경사항이 표시되는지 확인

4. **단위 테스트 작성** (0.2일)
   - [ ] moveDepartment Action 테스트
   - [ ] Side Effects 검증 테스트

#### 산출물
- `src/zr_orgdepartment.bdef` (수정)
- `src/zbp_r_orgdepartment.clas.abap` (검증)
- `src/zcl_test_side_effects_dept.clas.abap` (신규)

#### 검증 기준
- [ ] 부서 A를 부서 B 하위로 이동 시, 부서 A의 DeptLevel이 즉시 업데이트됨
- [ ] 부서 A의 하위 부서들의 DeptPath도 즉시 업데이트됨
- [ ] UI에서 새로고침 없이 변경사항 확인 가능

---

### Task 2.3: 주 소속 변경 Side Effects 구현
- **우선순위**: Medium
- **예상 공수**: 0.5일
- **담당**: Developer
- **의존성**: managePrimaryAssignment Determination 구현 필요

#### 세부 작업
1. **ZR_ORGEMPDEPT Behavior Definition에 Side Effects 추가** (0.2일)
   - [ ] 파일 수정: `src/zr_orgempdept.bdef`
   - [ ] side effects 블록 추가
   - [ ] field IsPrimary affects entity Assignment

2. **managePrimaryAssignment Determination 검증** (0.2일)
   - [ ] Determination이 동일 직원의 다른 주 소속을 해제하는지 확인
   - [ ] EML로 UPDATE ENTITIES 수행 확인

3. **UI 테스트 및 단위 테스트** (0.1일)
   - [ ] Fiori Preview에서 주 소속 변경
   - [ ] 기존 주 소속의 IsPrimary가 즉시 해제되는지 확인

#### 산출물
- `src/zr_orgempdept.bdef` (수정)
- `src/zbp_r_orgempdept.clas.abap` (검증)
- `src/zcl_test_side_effects_emp.clas.abap` (신규)

#### 검증 기준
- [ ] 직원의 새로운 주 소속 부서 지정 시 기존 주 소속이 즉시 해제됨
- [ ] UI에서 새로고침 없이 변경사항 확인 가능
- [ ] 최소 하나의 주 소속이 유지됨 (Validation 확인)

---

### Task 2.4: Tree Table UI Annotations 보완
- **우선순위**: Low
- **예상 공수**: 1일
- **담당**: Developer
- **의존성**: Task 1.4 완료 후

#### 세부 작업
1. **ZC_ORGDEPARTMENT Metadata Extension에 Tree Table Annotations 추가** (0.5일)
   - [ ] 파일 수정: `src/zc_orgdepartment.ddlx`
   - [ ] @UI.presentationVariant 추가 (DeptPath, SortOrder 정렬)
   - [ ] DeptPath를 lineItem에 추가 (계층 구조 표시)
   - [ ] DeptLevel을 lineItem에 추가 (레벨 표시)

2. **Tree Table 대안 검토** (0.3일)
   - [ ] Fiori Elements의 Tree Table 지원 여부 확인
   - [ ] DeptPath 텍스트 기반 계층 표시 검증
   - [ ] Custom UI5 Fragment 필요 여부 검토

3. **UI 테스트** (0.2일)
   - [ ] Fiori Preview에서 부서 목록 조회
   - [ ] DeptPath로 계층 구조를 텍스트로 확인 가능한지 검증
   - [ ] 사용자가 계층 구조를 이해하기 쉬운지 UX 검토

#### 산출물
- `src/zc_orgdepartment.ddlx` (수정)
- Tree Table 대안 검토 문서

#### 검증 기준
- [ ] 부서 목록에서 DeptPath가 표시됨 (예: "본사/기획팀/전략팀")
- [ ] DeptPath 기준으로 정렬됨 (계층 순서)
- [ ] SortOrder 기준으로 동일 레벨 내 정렬됨

---

## 4. Phase 3: 테스트 및 QA (2.5일)

### Task 3.1: Value Help 통합 테스트
- **우선순위**: High
- **예상 공수**: 0.5일
- **담당**: QA / Developer
- **의존성**: Phase 1 완료 후

#### 테스트 시나리오
1. **회사 Value Help 테스트**
   - [ ] 회사 코드로 검색: "100" 입력 → "100", "1001", "1002" 조회됨
   - [ ] 회사명으로 검색: "삼성" 입력 → "삼성전자", "삼성물산" 조회됨
   - [ ] 비활성 회사는 조회 안 됨 확인

2. **부서 Value Help 테스트**
   - [ ] 회사별 필터링: 회사 A 선택 → 회사 A의 부서만 조회됨
   - [ ] DeptPath 표시: "본사/기획팀/전략팀" 형식으로 표시됨
   - [ ] 상위 부서 선택 시 순환 참조 방지 확인

3. **직원 Value Help 테스트**
   - [ ] 직원 코드로 검색: "E001" 입력 → "E001", "E0010" 조회됨
   - [ ] 직원명으로 검색: "김" 입력 → "김철수", "김영희" 조회됨
   - [ ] 현재 소속 부서 정보가 표시됨
   - [ ] 퇴사자는 조회 안 됨 확인

#### 산출물
- 통합 테스트 결과 문서
- 버그 리포트 (발견 시)

---

### Task 3.2: Side Effects 통합 테스트
- **우선순위**: Medium
- **예상 공수**: 0.5일
- **담당**: QA / Developer
- **의존성**: Phase 2 완료 후

#### 테스트 시나리오
1. **부서 이동 Side Effects 테스트**
   - [ ] 부서 A를 부서 B 하위로 이동
   - [ ] 부서 A의 DeptLevel, DeptPath가 UI에 즉시 반영됨
   - [ ] 부서 A의 하위 부서들도 UI에 즉시 반영됨
   - [ ] 새로고침 없이 확인 가능

2. **주 소속 변경 Side Effects 테스트**
   - [ ] 직원의 주 소속 부서를 변경
   - [ ] 기존 주 소속의 IsPrimary가 UI에 즉시 해제됨
   - [ ] 새로고침 없이 확인 가능

#### 산출물
- Side Effects 테스트 결과 문서
- 버그 리포트 (발견 시)

---

### Task 3.3: 성능 테스트
- **우선순위**: Medium
- **예상 공수**: 0.5일
- **담당**: QA / Performance Engineer
- **의존성**: Phase 1, 2 완료 후

#### 테스트 시나리오
1. **Value Help 응답 시간 측정**
   - [ ] 회사 ValueHelp (100개 회사): < 500ms
   - [ ] 부서 ValueHelp (10,000개 부서): < 1초
   - [ ] 직원 ValueHelp (100,000명): < 2초

2. **Tree Table 로딩 시간 측정**
   - [ ] 초기 로딩 (10,000개 부서, 10레벨): < 2초
   - [ ] 노드 확장/축소: < 500ms

3. **데이터베이스 인덱스 효과 검증**
   - [ ] SQL Trace로 인덱스 사용 확인
   - [ ] EXPLAIN PLAN으로 실행 계획 확인

#### 산출물
- 성능 테스트 결과 문서
- SQL Trace 로그
- 성능 개선 권장사항 (필요 시)

---

### Task 3.4: 보안 테스트 (선택 사항)
- **우선순위**: Low
- **예상 공수**: 1일
- **담당**: Security / Developer
- **의존성**: Value Help DCL 구현 완료 후

#### 테스트 시나리오
1. **조직 범위 권한 테스트**
   - [ ] 회사 A 권한만 있는 사용자: 회사 A만 ValueHelp에 표시됨
   - [ ] 부서 A 권한만 있는 사용자: 부서 A만 ValueHelp에 표시됨

2. **계층 권한 상속 테스트**
   - [ ] 상위 부서 권한이 있는 사용자: 하위 부서 접근 가능
   - [ ] DeptPath 기반 필터링 정상 작동 확인

#### 산출물
- 보안 테스트 결과 문서
- 권한 설정 가이드

---

## 5. 일정 요약

| Phase | 작업 내용 | 예상 공수 | 시작일 | 종료일 |
|-------|----------|----------|--------|--------|
| Phase 1 | Value Help Views 구현 | 4일 | D+0 | D+3 |
| - Task 1.1 | 회사 Value Help | 0.5일 | D+0 | D+0 |
| - Task 1.2 | 부서 Value Help | 1일 | D+0 | D+1 |
| - Task 1.3 | 직원 Value Help | 1일 | D+1 | D+2 |
| - Task 1.4 | Metadata Extension 업데이트 | 1일 | D+2 | D+3 |
| - Task 1.5 | 데이터베이스 인덱스 | 0.5일 | D+0 | D+0 |
| Phase 2 | Behavior Definition 개선 | 3일 | D+4 | D+6 |
| - Task 2.1 | Early Numbering 명시 | 0.5일 | D+4 | D+4 |
| - Task 2.2 | 부서 이동 Side Effects | 1일 | D+4 | D+5 |
| - Task 2.3 | 주 소속 Side Effects | 0.5일 | D+5 | D+5 |
| - Task 2.4 | Tree Table UI Annotations | 1일 | D+5 | D+6 |
| Phase 3 | 테스트 및 QA | 2.5일 | D+7 | D+9 |
| - Task 3.1 | Value Help 통합 테스트 | 0.5일 | D+7 | D+7 |
| - Task 3.2 | Side Effects 통합 테스트 | 0.5일 | D+7 | D+7 |
| - Task 3.3 | 성능 테스트 | 0.5일 | D+8 | D+8 |
| - Task 3.4 | 보안 테스트 (선택) | 1일 | D+8 | D+9 |
| **합계** | | **9.5일** | | |

---

## 6. 리스크 관리

### 6.1 기술적 리스크

| 리스크 | 확률 | 영향 | 완화 전략 |
|--------|------|------|----------|
| Fiori Elements가 Tree Table을 지원하지 않음 | 높음 | 중간 | DeptPath 텍스트 기반 계층 표시 사용 |
| 대용량 데이터 성능 저하 | 중간 | 높음 | 데이터베이스 인덱스 최적화, Pagination 적용 |
| Side Effects가 작동하지 않음 | 낮음 | 중간 | RAP Best Practice 준수, 공식 문서 참고 |
| 계층 권한 상속 복잡도 | 중간 | 중간 | DeptPath 기반 단순 필터링, 성능 테스트 |

### 6.2 일정 리스크

| 리스크 | 확률 | 영향 | 완화 전략 |
|--------|------|------|----------|
| 개발자 리소스 부족 | 중간 | 높음 | 우선순위 조정, Phase 1에 집중 |
| 테스트 환경 부족 | 낮음 | 중간 | 개발 환경에서 테스트 먼저 수행 |
| 버그 발견으로 인한 지연 | 중간 | 중간 | 단위 테스트 철저히 수행, Code Review 강화 |

---

## 7. 성공 기준

### 7.1 기능 성공 기준
- [ ] 모든 Value Help가 정상 작동 (검색, 필터링, 선택)
- [ ] 부서 계층 구조가 시각적으로 표시됨 (DeptPath)
- [ ] Side Effects가 정상 작동 (UI 자동 새로고침)
- [ ] Early Numbering이 정상 작동 (UUID 자동 생성)

### 7.2 성능 성공 기준
- [ ] 회사 ValueHelp < 500ms
- [ ] 부서 ValueHelp < 1초
- [ ] 직원 ValueHelp < 2초
- [ ] Tree Table 초기 로딩 < 2초

### 7.3 품질 성공 기준
- [ ] 모든 단위 테스트 통과 (100% Pass)
- [ ] 통합 테스트 통과 (Critical Bug = 0)
- [ ] Code Review 승인 (Superpowers Code Reviewer)
- [ ] 문서화 완료 (design.md, tasks.md 업데이트)

---

## 8. 산출물 체크리스트

### 8.1 코드 산출물
- [ ] `src/zi_orgcompany_vh.ddls` (신규)
- [ ] `src/zi_orgdepartment_vh.ddls` (신규)
- [ ] `src/zi_orgemployee_vh.ddls` (신규)
- [ ] `src/zc_orgcompany.ddlx` (수정)
- [ ] `src/zc_orgdepartment.ddlx` (수정 또는 신규)
- [ ] `src/zc_orgemployee.ddlx` (수정 또는 신규)
- [ ] `src/zc_orgempdept.ddlx` (수정 또는 신규)
- [ ] `src/zr_orgcompany.bdef` (수정)
- [ ] `src/zr_orgemployee.bdef` (수정)
- [ ] `src/zr_orgdepartment.bdef` (수정)
- [ ] `src/zr_orgempdept.bdef` (수정)
- [ ] `db/indexes.sql` (신규)

### 8.2 테스트 산출물
- [ ] `src/zcl_test_orgcompany_vh.clas.abap` (신규)
- [ ] `src/zcl_test_orgdepartment_vh.clas.abap` (신규)
- [ ] `src/zcl_test_orgemployee_vh.clas.abap` (신규)
- [ ] `src/zcl_test_side_effects_dept.clas.abap` (신규)
- [ ] `src/zcl_test_side_effects_emp.clas.abap` (신규)

### 8.3 문서 산출물
- [ ] `IMPROVEMENTS.md` (업데이트)
- [ ] `IMPROVEMENTS_DESIGN.md` (업데이트)
- [ ] `IMPROVEMENTS_TASKS.md` (본 문서)
- [ ] `design.md` (업데이트)
- [ ] 통합 테스트 결과 문서
- [ ] 성능 테스트 결과 문서
- [ ] 보안 테스트 결과 문서 (선택)

---

## 9. 다음 단계

### 9.1 즉시 시작 가능한 작업
1. ✅ 개선사항 구현 계획 문서 작성 완료 (본 문서)
2. ⏭️ Task 1.1: ZI_ORGCOMPANY_VH 생성 시작
3. ⏭️ Task 1.5: 데이터베이스 인덱스 생성 (병렬 작업 가능)

### 9.2 Phase 1 완료 후
1. Superpowers Code Review 요청
2. 통합 테스트 수행
3. Phase 2 시작

### 9.3 전체 완료 후
1. 최종 Code Review
2. Production 배포 계획 수립
3. 사용자 매뉴얼 작성
4. 교육 자료 준비

---

## 10. 참고 문서

- `IMPROVEMENTS.md` - 개선사항 요약 및 비즈니스 영향
- `IMPROVEMENTS_DESIGN.md` - 상세 설계 (CDS, Behavior Definition 등)
- `requirements.md` - 조직 모듈 요구사항
- `design.md` - 조직 모듈 원래 설계
- `.kiro/specs/budget/common-module-rap/IMPROVEMENTS_BASED_ON_RAP110.md` - RAP Best Practice
- `.kiro/specs/budget/common-module-rap/value-help-design.md` - Value Help 설계 패턴
- `.kiro/specs/fiori_element_type.md` - Fiori Element Type 가이드

---

**문서 작성 완료**
**다음 단계**: Phase 1 구현 시작
