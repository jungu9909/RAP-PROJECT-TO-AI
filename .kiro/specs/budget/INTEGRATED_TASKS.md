# 통합 구현 계획: 조직 모듈 + 권한 모듈 병렬 실행

## 문서 정보
- **작성일**: 2025-10-23
- **대상 모듈**: Organization Module + Authority Module
- **목적**: 두 모듈의 병렬 실행을 통한 개발 효율성 극대화
- **총 예상 기간**: 12일 (조직 9.5일 + 권한 15일 → 병렬화로 12일)

---

## 목차
1. [실행 전략](#1-실행-전략)
2. [Phase별 작업 계획](#2-phase별-작업-계획)
3. [의존성 맵](#3-의존성-맵)
4. [팀 역할 분담](#4-팀-역할-분담)
5. [일일 체크포인트](#5-일일-체크포인트)
6. [위험 관리](#6-위험-관리)

---

## 1. 실행 전략

### 1.1 병렬 실행 원칙

```
┌─────────────────────────────────────────────────────────────┐
│  Day 1-4: Foundation Phase (병렬 실행)                      │
├─────────────────────────────────────────────────────────────┤
│  Track A: 조직 모듈 기본 구현 (tasks.md)                    │
│  Track B: 권한 모듈 Value Help Views (독립 작업 가능)       │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  Day 5-8: Integration Phase (조직→권한 의존성 해결)         │
├─────────────────────────────────────────────────────────────┤
│  Track A: 조직 모듈 Value Help & Improvements               │
│  Track B: 권한 모듈 조직 통합 (조직 VH 의존)               │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  Day 9-12: Enhancement & Testing Phase                      │
├─────────────────────────────────────────────────────────────┤
│  Track A: 조직 모듈 QA                                      │
│  Track B: 권한 모듈 예산 통합 + Behavior 개선              │
│  Track C: 통합 테스트 (Cross-Module)                       │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 핵심 의존성
```
조직 모듈                           권한 모듈
─────────────────────────────────────────────────────────
ZEA_ORG_EMPLOYEE (D+2)    ──────►  employee_id FK (D+6)
ZI_ORGEMPLOYEE_VH (D+5)   ──────►  사용자 Value Help (D+6)
ZEA_ORG_COMPANY (D+2)     ──────►  범위 제약 FK (D+7)
ZEA_ORG_DEPARTMENT (D+2)  ──────►  범위 제약 FK (D+7)
```

---

## 2. Phase별 작업 계획

### Phase 1: Foundation (Day 1-4, 병렬 실행)

#### Track A: 조직 모듈 기본 구현
**담당**: Developer A (Organization Team)
**목표**: 기본 테이블 및 CDS Views 구축

| Day | Task ID | 작업 내용 | 산출물 | 우선순위 |
|-----|---------|----------|--------|----------|
| **D+1** | ORG-1.1 | 도메인/데이터 엘리먼트 생성 | 30개 도메인, 30개 데이터 엘리먼트 | Critical |
| **D+1** | ORG-2.1 | ZEA_ORG_COMPANY 테이블 생성 | Active + Draft 테이블 | Critical |
| **D+2** | ORG-2.2 | ZEA_ORG_DEPARTMENT 테이블 생성 | Active + Draft 테이블 | Critical |
| **D+2** | ORG-2.3 | ZEA_ORG_EMPLOYEE 테이블 생성 | Active + Draft 테이블 | **Critical** ⭐ |
| **D+2** | ORG-2.4 | ZEA_ORG_EMP_DEPT 테이블 생성 | Active 테이블 | High |
| **D+3** | ORG-3.1 | ZI_ORGCOMPANY Interface View | CDS View | High |
| **D+3** | ORG-3.2 | ZI_ORGDEPARTMENT Interface View | CDS View | High |
| **D+3** | ORG-3.3 | ZI_ORGEMPLOYEE Interface View | CDS View | **Critical** ⭐ |
| **D+4** | ORG-4.1 | ZR_ORGCOMPANY Root View | CDS View | Medium |
| **D+4** | ORG-4.2 | ZR_ORGDEPARTMENT Root View | CDS View | Medium |
| **D+4** | ORG-4.3 | ZR_ORGEMPLOYEE Root View | CDS View | High |

**마일스톤 (D+4 완료)**:
- [ ] ✅ ZEA_ORG_EMPLOYEE 테이블 완성 → 권한 모듈 FK 가능
- [ ] ✅ ZI_ORGEMPLOYEE 생성 완료 → 권한 모듈 연동 준비

---

#### Track B: 권한 모듈 Value Help Views (독립 작업)
**담당**: Developer B (Authority Team)
**목표**: 조직 의존성 없는 권한 모듈 자체 Value Help 구현

| Day | Task ID | 작업 내용 | 산출물 | 의존성 |
|-----|---------|----------|--------|--------|
| **D+1** | AUTH-1.1 | ZI_AUTHROLE_VH 생성 | Interface + Consumption View | 없음 ✅ |
| **D+1** | AUTH-1.1 | ZC_AUTHROLE_VH Metadata Extension | Metadata Extension | 없음 ✅ |
| **D+2** | AUTH-1.2 | ZI_AUTHPERMOBJECT_VH 생성 | Interface + Consumption View | 없음 ✅ |
| **D+2** | AUTH-1.2 | ZC_AUTHPERMOBJECT_VH Metadata | Metadata Extension | 없음 ✅ |
| **D+3** | AUTH-1.3 | ZI_AUTHPERMACTION_VH 생성 | Interface + Consumption View | 없음 ✅ |
| **D+3** | AUTH-1.3 | ZC_AUTHPERMACTION_VH Metadata | Metadata Extension | 없음 ✅ |
| **D+4** | AUTH-1.4 | 권한 테이블 인덱스 생성 | SQL 스크립트 | 없음 ✅ |

**마일스톤 (D+4 완료)**:
- [ ] ✅ 권한 모듈 자체 Value Help 완성 (조직 제외)
- [ ] ✅ 인덱스 최적화 완료

---

### Phase 2: Integration (Day 5-8, 조직→권한 연동)

#### Track A: 조직 모듈 Improvements
**담당**: Developer A (Organization Team)
**목표**: Value Help Views 및 개선사항 구현

| Day | Task ID | 작업 내용 | 산출물 | 우선순위 |
|-----|---------|----------|--------|----------|
| **D+5** | ORG-IMP-1.1 | ZI_ORGCOMPANY_VH 생성 | Value Help View | High |
| **D+5** | ORG-IMP-1.2 | ZI_ORGDEPARTMENT_VH 생성 | Value Help View | High |
| **D+5** | ORG-IMP-1.3 | ZI_ORGEMPLOYEE_VH 생성 | Value Help View | **Critical** ⭐ |
| **D+6** | ORG-IMP-1.4 | Metadata Extension 업데이트 | 4개 Metadata Extensions | Medium |
| **D+6** | ORG-IMP-1.5 | 조직 테이블 인덱스 생성 | SQL 스크립트 | High |
| **D+7** | ORG-IMP-2.1 | Early Numbering 명시 | Behavior Definition 수정 | Medium |
| **D+7** | ORG-IMP-2.2 | 부서 이동 Side Effects | Behavior Implementation | Medium |
| **D+8** | ORG-IMP-2.3 | 주 소속 Side Effects | Behavior Implementation | Medium |
| **D+8** | ORG-IMP-2.4 | Tree Table UI Annotations | Metadata Extension | Low |

**마일스톤 (D+5 완료 - CRITICAL)**:
- [ ] ✅ **ZI_ORGEMPLOYEE_VH 완성** → AUTH-2.1 시작 가능

---

#### Track B: 권한 모듈 조직 통합
**담당**: Developer B (Authority Team)
**목표**: 조직 모듈과의 통합 (employee_id, 범위 제약)

| Day | Task ID | 작업 내용 | 산출물 | 의존성 |
|-----|---------|----------|--------|--------|
| **D+5** | AUTH-2.1-PREP | 조직 연동 준비 작업 | Mock Data / Stub | 없음 ✅ |
| **D+6** | AUTH-2.1 | 사용자 Value Help 조직 연동 | ZC_AUTHUSERROLE 수정 | **ORG-IMP-1.3** ⚠️ |
| **D+6** | AUTH-2.2-Day1 | user_id → employee_id 테이블 변경 | 테이블 스키마, FK | **ORG-2.3** ⚠️ |
| **D+6** | AUTH-2.2-Day1 | 데이터 마이그레이션 스크립트 | SQL 스크립트 | ORG-2.3 |
| **D+7** | AUTH-2.2-Day2 | ZI_AUTHUSERROLE 수정 | Interface View | ORG-3.3 |
| **D+7** | AUTH-2.2-Day2 | ZR_AUTHUSERROLE 수정 | Root View | ORG-4.3 |
| **D+7** | AUTH-2.3 | 범위 제약 구조화 (Day 1) | ZEA_AUTH_USER_SCOPE 테이블 | **ORG-2.1, 2.2** ⚠️ |
| **D+8** | AUTH-2.3 | 범위 제약 구조화 (Day 2) | ZI/ZR/ZC_AUTHUSERSCOPE | ORG-3.1, 3.2 |
| **D+8** | AUTH-2.4 | 조직 통합 인덱스 생성 | SQL 스크립트 | AUTH-2.2, 2.3 |

**마일스톤 (D+8 완료)**:
- [ ] ✅ 조직-권한 모듈 완전 통합
- [ ] ✅ employee_id FK 연결 완료
- [ ] ✅ 범위 제약 테이블 완성

---

### Phase 3: Enhancement & Testing (Day 9-12)

#### Track A: 조직 모듈 QA
**담당**: Developer A + QA Engineer
**목표**: 조직 모듈 최종 테스트 및 문서화

| Day | Task ID | 작업 내용 | 산출물 | 우선순위 |
|-----|---------|----------|--------|----------|
| **D+9** | ORG-TEST-1 | Value Help 통합 테스트 | 테스트 결과 문서 | High |
| **D+9** | ORG-TEST-2 | Side Effects 통합 테스트 | 테스트 결과 문서 | Medium |
| **D+10** | ORG-TEST-3 | 성능 테스트 | 성능 리포트 | Medium |
| **D+11** | ORG-TEST-4 | 보안 테스트 (선택) | 보안 리포트 | Low |
| **D+11** | ORG-DOC | 문서화 완료 | 최종 설계 문서 | High |

---

#### Track B: 권한 모듈 예산 통합 + Behavior
**담당**: Developer B (Authority Team)
**목표**: 예산 모듈 연동 및 고급 기능 구현

| Day | Task ID | 작업 내용 | 산출물 | 의존성 |
|-----|---------|----------|--------|--------|
| **D+9** | AUTH-3.1 | 예산 권한 객체 정의 (Day 1) | 시드 데이터 JSON | 없음 ✅ |
| **D+10** | AUTH-3.1 | 예산 권한 객체 정의 (Day 2) | 역할별 매핑 데이터 | 없음 ✅ |
| **D+10** | AUTH-3.2-Day1 | ZCL_AUTH_BUDGET_CHECK 구현 | ABAP Class | AUTH-3.1 |
| **D+11** | AUTH-3.2-Day2 | 권한 체크 API 완성 | ABAP Class + Unit Test | AUTH-3.2-Day1 |
| **D+11** | AUTH-4.1 | Early Numbering 구현 | Behavior Definition | 없음 ✅ |
| **D+11** | AUTH-4.2 | SOD Side Effects 구현 | Virtual Element + Calculator | AUTH-3.2 |
| **D+12** | AUTH-4.3 | Action Side Effects 구현 | approve/reject Actions | AUTH-3.2 |
| **D+12** | AUTH-4.4 | 역할 계층 Side Effects | calculateRoleLevel | 없음 ✅ |

---

#### Track C: 통합 테스트 (Cross-Module)
**담당**: QA Engineer + Developer A + Developer B
**목표**: 조직-권한 모듈 통합 시나리오 검증

| Day | Task ID | 작업 내용 | 테스트 시나리오 | 우선순위 |
|-----|---------|----------|----------------|----------|
| **D+10** | CROSS-1 | 직원 생성 → 역할 할당 플로우 | E2E 시나리오 1 | Critical |
| **D+10** | CROSS-2 | 부서 범위 권한 체크 | E2E 시나리오 2 | High |
| **D+11** | CROSS-3 | 조직 변경 → 권한 재검증 | E2E 시나리오 3 | High |
| **D+11** | CROSS-4 | Value Help 연동 테스트 | UI 통합 테스트 | Medium |
| **D+12** | CROSS-5 | 성능 테스트 (통합) | 부하 테스트 | Medium |
| **D+12** | CROSS-6 | 최종 검수 | UAT 준비 | High |

---

## 3. 의존성 맵

### 3.1 Critical Path (병목 지점)

```mermaid
graph LR
    A[D+2: ORG-2.3<br/>ZEA_ORG_EMPLOYEE] --> B[D+3: ORG-3.3<br/>ZI_ORGEMPLOYEE]
    B --> C[D+5: ORG-IMP-1.3<br/>ZI_ORGEMPLOYEE_VH]
    C --> D[D+6: AUTH-2.1<br/>사용자 Value Help]
    C --> E[D+6: AUTH-2.2<br/>employee_id 전환]

    A --> F[D+6: AUTH-2.2<br/>FK 설정]

    G[D+2: ORG-2.1/2.2<br/>회사/부서 테이블] --> H[D+7: AUTH-2.3<br/>범위 제약 FK]

    style A fill:#ff6b6b,stroke:#c92a2a,color:#fff
    style C fill:#ff6b6b,stroke:#c92a2a,color:#fff
    style D fill:#4dabf7,stroke:#1971c2,color:#fff
    style E fill:#4dabf7,stroke:#1971c2,color:#fff
```

**Critical Path 작업**:
1. ✅ D+2: ZEA_ORG_EMPLOYEE 완성 (조직 팀)
2. ✅ D+3: ZI_ORGEMPLOYEE 완성 (조직 팀)
3. ✅ D+5: ZI_ORGEMPLOYEE_VH 완성 (조직 팀) ← **가장 중요한 마일스톤**
4. ⏭️ D+6: AUTH-2.1, AUTH-2.2 시작 가능 (권한 팀)

### 3.2 병렬 실행 가능 작업 (Independent Tracks)

| 기간 | Track A (조직) | Track B (권한) | 병렬 실행 가능 여부 |
|------|---------------|---------------|-------------------|
| D+1-4 | 기본 테이블 + CDS | 권한 자체 Value Help | ✅ **완전 병렬** |
| D+5 | 조직 Value Help 구현 | 준비 작업 (Mock) | ✅ **완전 병렬** |
| D+6-8 | 조직 Improvements | 조직 통합 작업 | ⚠️ **부분 병렬** (D+5 완료 후) |
| D+9-12 | 조직 QA | 예산 통합 + Behavior | ✅ **완전 병렬** |

---

## 4. 팀 역할 분담

### 4.1 팀 구성

```
┌─────────────────────────────────────────────────────────┐
│  Team Lead (Tech Lead)                                  │
│  - 전체 일정 관리                                        │
│  - 의존성 해결 조율                                      │
│  - Critical Path 모니터링                               │
└─────────────────────────────────────────────────────────┘
            ↓                               ↓
┌────────────────────────┐     ┌────────────────────────┐
│  Developer A           │     │  Developer B           │
│  (Organization Module) │     │  (Authority Module)    │
│  - Track A 전담        │     │  - Track B 전담        │
│  - D+1-8 집중 투입     │     │  - D+1-12 전체 투입    │
└────────────────────────┘     └────────────────────────┘
            ↓                               ↓
┌────────────────────────────────────────────────────────┐
│  QA Engineer                                           │
│  - D+9부터 투입                                        │
│  - Track A/B/C 통합 테스트                            │
└────────────────────────────────────────────────────────┘
            ↓
┌────────────────────────────────────────────────────────┐
│  Database Specialist (지원 역할)                       │
│  - D+4, D+6, D+8: 인덱스 생성 지원                    │
│  - D+10: 성능 테스트 지원                              │
└────────────────────────────────────────────────────────┘
```

### 4.2 일일 작업 할당

#### Developer A (조직 모듈) - 8일 집중 투입

| Day | 작업 시간 | 주요 작업 | 결과물 |
|-----|----------|----------|--------|
| D+1 | 8h | 도메인 생성 + 회사 테이블 | 30개 도메인, ZEA_ORG_COMPANY |
| D+2 | 8h | 부서/직원 테이블 생성 | ZEA_ORG_DEPARTMENT, **ZEA_ORG_EMPLOYEE** |
| D+3 | 8h | Interface Views 생성 | ZI_ORGCOMPANY/DEPARTMENT/**EMPLOYEE** |
| D+4 | 8h | Root Views 생성 | ZR_ORGCOMPANY/DEPARTMENT/EMPLOYEE |
| D+5 | 8h | **Value Help Views 생성** | **ZI_ORGEMPLOYEE_VH** ⭐ |
| D+6 | 6h | Metadata Extension 업데이트 | 4개 Metadata Extensions |
| D+7 | 6h | Early Numbering + Side Effects | Behavior Definitions |
| D+8 | 4h | Tree Table Annotations | Metadata Extension |
| D+9-11 | 지원 | QA 테스트 지원 | - |

#### Developer B (권한 모듈) - 12일 전체 투입

| Day | 작업 시간 | 주요 작업 | 결과물 |
|-----|----------|----------|--------|
| D+1 | 6h | 역할 Value Help | ZI_AUTHROLE_VH |
| D+2 | 6h | 권한 객체 Value Help | ZI_AUTHPERMOBJECT_VH |
| D+3 | 6h | 권한 액션 Value Help | ZI_AUTHPERMACTION_VH |
| D+4 | 6h | 인덱스 생성 | SQL 스크립트 |
| D+5 | 4h | 조직 연동 준비 (Mock) | Stub Code |
| D+6 | 8h | **사용자 VH + employee_id 전환** | ZC_AUTHUSERROLE 수정, 테이블 변경 |
| D+7 | 8h | employee_id 통합 완성 | ZI/ZR_AUTHUSERROLE 수정 |
| D+8 | 8h | 범위 제약 구조화 | ZEA_AUTH_USER_SCOPE 완성 |
| D+9 | 8h | 예산 권한 객체 정의 | 시드 데이터 |
| D+10 | 8h | ZCL_AUTH_BUDGET_CHECK 구현 | ABAP Class |
| D+11 | 8h | Early Numbering + SOD Side Effects | Behavior + Virtual Element |
| D+12 | 8h | Action Side Effects + 역할 계층 | approve/reject Actions |

---

## 5. 일일 체크포인트

### Daily Standup (매일 09:00, 15분)

```markdown
## Daily Standup Template

**날짜**: 2025-10-__
**참석자**: Tech Lead, Dev A, Dev B, (QA)

### Developer A (조직 모듈)
- ✅ 어제 완료:
- 🚧 오늘 작업:
- ⚠️ 블로커:

### Developer B (권한 모듈)
- ✅ 어제 완료:
- 🚧 오늘 작업:
- ⚠️ 블로커:

### 의존성 체크
- [ ] ORG → AUTH 전달 준비 완료?
- [ ] AUTH → ORG 요청사항?

### 리스크
- 일정 지연 가능성:
- 기술적 이슈:
```

### Critical Checkpoint (주요 마일스톤 검증)

#### Checkpoint 1: D+2 End of Day
**목표**: 조직 테이블 완성 → 권한 FK 가능 확인
```bash
✅ 검증 항목:
- [ ] ZEA_ORG_EMPLOYEE 테이블 존재
- [ ] employee_id (UUID) PRIMARY KEY 설정
- [ ] Activation 성공 (오류 없음)
- [ ] SELECT * FROM ZEA_ORG_EMPLOYEE → 정상 조회

⏭️ 다음 단계 허가:
- [ ] AUTH-2.2 (employee_id FK 설정) 진행 가능
```

#### Checkpoint 2: D+5 End of Day (가장 중요!)
**목표**: ZI_ORGEMPLOYEE_VH 완성 → 권한 모듈 연동 시작
```bash
✅ 검증 항목:
- [ ] ZI_ORGEMPLOYEE_VH CDS View Activation 성공
- [ ] Fiori Preview에서 Value Help 팝업 확인
- [ ] 검색 기능 정상 작동 (직원 코드, 이름, 이메일)
- [ ] IsActive = 'Y' 필터링 정상 작동

⏭️ 다음 단계 허가:
- [ ] AUTH-2.1 (사용자 Value Help 조직 연동) 진행 가능
```

#### Checkpoint 3: D+8 End of Day
**목표**: 조직-권한 통합 완료 확인
```bash
✅ 검증 항목:
- [ ] ZEA_AUTH_USER_ROLE.employee_id FK → ZEA_ORG_EMPLOYEE 설정됨
- [ ] ZEA_AUTH_USER_SCOPE.company_id FK → ZEA_ORG_COMPANY 설정됨
- [ ] ZEA_AUTH_USER_SCOPE.department_id FK → ZEA_ORG_DEPARTMENT 설정됨
- [ ] ZC_AUTHUSERROLE에서 조직 정보 조회 가능 (직원명, 회사명, 부서명)

⏭️ 다음 단계 허가:
- [ ] Phase 3 (Enhancement & Testing) 진행 가능
```

---

## 6. 위험 관리

### 6.1 Critical Risk: 조직 모듈 지연 (D+5 마일스톤 미달성)

**시나리오**: ZI_ORGEMPLOYEE_VH가 D+5에 완성되지 않음

**영향**:
- AUTH-2.1 (사용자 Value Help) 블로킹
- AUTH-2.2 (employee_id 전환) 지연
- 전체 일정 2-3일 지연 가능

**완화 전략**:
```bash
Plan A (예방):
- D+4 End of Day에 조직 팀 진행 상황 확인
- 지연 징후 발견 시 즉시 리소스 추가 투입 (Dev B 지원)

Plan B (대응):
- Dev B는 AUTH-3.1 (예산 권한 객체) 먼저 진행 (독립 작업)
- Mock ZI_ORGEMPLOYEE_VH 생성 (임시 Stub) → AUTH-2.1 선행 개발
- 조직 VH 완성 후 교체
```

### 6.2 Medium Risk: 예산 모듈 요구사항 변경

**시나리오**: AUTH-3.1 (예산 권한 객체) 작업 중 요구사항 변경 발생

**영향**:
- AUTH-3.2 (권한 체크 API) 재작업
- D+9-10 일정 1-2일 지연 가능

**완화 전략**:
```bash
Plan A (예방):
- D+8 전에 예산 모듈 담당자와 권한 객체 목록 최종 확정
- 변경 Freeze 기한: D+8 EOD

Plan B (대응):
- 권한 객체는 설정 데이터(JSON)로 관리 → 코드 수정 최소화
- 코어 API는 범용적으로 설계 (권한 객체 코드 파라미터화)
```

### 6.3 Low Risk: 성능 이슈

**시나리오**: D+10 성능 테스트에서 목표 미달 (직원 VH > 2초)

**영향**:
- D+10-11 성능 튜닝 추가 작업
- QA 일정 1일 지연 가능

**완화 전략**:
```bash
Plan A (예방):
- D+6 인덱스 생성 시 철저한 검증 (EXPLAIN PLAN)
- D+8 Smoke 성능 테스트 (소규모 데이터)

Plan B (대응):
- 인덱스 추가 생성 (covering index)
- Value Help에 Pagination 적용 (@ObjectModel.resultSet.sizeCategory)
- 검색 필드 제한 (필수 필터 추가)
```

---

## 7. 통합 타임라인 (Gantt Chart)

```
Day    │ Track A (조직)              │ Track B (권한)              │ Track C (통합)
───────┼────────────────────────────┼────────────────────────────┼──────────────────
D+1    │ ████ 도메인+회사테이블      │ ███ 역할 VH                 │
D+2    │ ████ 부서+직원테이블⭐      │ ███ 권한객체 VH             │
D+3    │ ████ Interface Views⭐     │ ███ 권한액션 VH             │
D+4    │ ████ Root Views            │ ███ 인덱스 생성             │
───────┼────────────────────────────┼────────────────────────────┼──────────────────
D+5    │ ████ Value Help⭐⭐⭐        │ ██ 조직연동 준비            │
D+6    │ ███ Metadata Extension     │ ████ employee_id 전환       │
D+7    │ ███ Early Numbering        │ ████ 범위제약 구조화 (1)    │
D+8    │ ██ Tree Table Annotations  │ ████ 범위제약 구조화 (2)    │
───────┼────────────────────────────┼────────────────────────────┼──────────────────
D+9    │ ███ Value Help 테스트      │ ████ 예산 권한 객체 (1)     │ ██ E2E 시나리오 1
D+10   │ ███ 성능 테스트            │ ████ 예산 권한 객체 (2)     │ ███ E2E 시나리오 2
D+11   │ ██ 보안 테스트 (선택)      │ ████ Early Numbering+SOD    │ ███ E2E 시나리오 3
D+12   │ ██ 문서화                  │ ████ Action Side Effects    │ ███ 최종 검수
───────┴────────────────────────────┴────────────────────────────┴──────────────────

범례:
████ = 8시간 작업
███  = 6시간 작업
██   = 4시간 작업
⭐   = Critical Milestone
```

---

## 8. 성공 기준 (통합)

### 8.1 기능 성공 기준
- [ ] **조직 모듈**: 3개 Value Help 정상 작동 (회사, 부서, 직원)
- [ ] **권한 모듈**: 4개 Value Help 정상 작동 (역할, 사용자, 권한객체, 권한액션)
- [ ] **통합**: 권한 모듈에서 조직 정보 조회 가능 (직원명, 부서명, 회사명)
- [ ] **통합**: 범위 제약 FK 정상 작동 (회사/부서 범위 필터링)
- [ ] **Side Effects**: SOD 검증 실시간 반영
- [ ] **Early Numbering**: UUID 자동 생성

### 8.2 성능 성공 기준
- [ ] 조직 회사 VH < 500ms
- [ ] 조직 부서 VH < 1초
- [ ] 조직 직원 VH < 2초
- [ ] 권한 역할 VH < 500ms
- [ ] 권한 객체 VH < 500ms
- [ ] 통합 시나리오 (직원 선택 → 역할 할당) < 3초

### 8.3 품질 성공 기준
- [ ] 모든 Unit Test 통과 (100%)
- [ ] 통합 테스트 Critical Bug = 0
- [ ] E2E 시나리오 6개 모두 통과
- [ ] Code Review 승인 (2회: D+8, D+12)
- [ ] 문서화 완료 (design.md 업데이트)

---

## 9. 체크리스트 (전체 진행 상황)

### Phase 1: Foundation (D+1-4)
#### Track A: 조직 모듈 기본 구현
- [ ] ORG-1.1: 도메인/데이터 엘리먼트 생성
- [ ] ORG-2.1: ZEA_ORG_COMPANY 테이블 생성
- [ ] ORG-2.2: ZEA_ORG_DEPARTMENT 테이블 생성
- [ ] ORG-2.3: **ZEA_ORG_EMPLOYEE 테이블 생성** ⭐
- [ ] ORG-2.4: ZEA_ORG_EMP_DEPT 테이블 생성
- [ ] ORG-3.1: ZI_ORGCOMPANY Interface View
- [ ] ORG-3.2: ZI_ORGDEPARTMENT Interface View
- [ ] ORG-3.3: **ZI_ORGEMPLOYEE Interface View** ⭐
- [ ] ORG-4.1: ZR_ORGCOMPANY Root View
- [ ] ORG-4.2: ZR_ORGDEPARTMENT Root View
- [ ] ORG-4.3: ZR_ORGEMPLOYEE Root View

#### Track B: 권한 모듈 Value Help
- [ ] AUTH-1.1: 역할 Value Help 생성
- [ ] AUTH-1.2: 권한 객체 Value Help 생성
- [ ] AUTH-1.3: 권한 액션 Value Help 생성
- [ ] AUTH-1.4: 권한 테이블 인덱스 생성

### Phase 2: Integration (D+5-8)
#### Track A: 조직 모듈 Improvements
- [ ] ORG-IMP-1.1: ZI_ORGCOMPANY_VH 생성
- [ ] ORG-IMP-1.2: ZI_ORGDEPARTMENT_VH 생성
- [ ] ORG-IMP-1.3: **ZI_ORGEMPLOYEE_VH 생성** ⭐⭐⭐
- [ ] ORG-IMP-1.4: Metadata Extension 업데이트
- [ ] ORG-IMP-1.5: 조직 테이블 인덱스 생성
- [ ] ORG-IMP-2.1: Early Numbering 명시
- [ ] ORG-IMP-2.2: 부서 이동 Side Effects
- [ ] ORG-IMP-2.3: 주 소속 Side Effects
- [ ] ORG-IMP-2.4: Tree Table UI Annotations

#### Track B: 권한 모듈 조직 통합
- [ ] AUTH-2.1: 사용자 Value Help 조직 연동
- [ ] AUTH-2.2: user_id → employee_id 전환 (2일)
- [ ] AUTH-2.3: 범위 제약 구조화 (1.5일)
- [ ] AUTH-2.4: 조직 통합 인덱스 생성
- [ ] AUTH-2.5: DCL 정의

### Phase 3: Enhancement & Testing (D+9-12)
#### Track A: 조직 모듈 QA
- [ ] ORG-TEST-1: Value Help 통합 테스트
- [ ] ORG-TEST-2: Side Effects 통합 테스트
- [ ] ORG-TEST-3: 성능 테스트
- [ ] ORG-TEST-4: 보안 테스트 (선택)
- [ ] ORG-DOC: 문서화 완료

#### Track B: 권한 모듈 예산 통합 + Behavior
- [ ] AUTH-3.1: 예산 권한 객체 정의 (1.5일)
- [ ] AUTH-3.2: ZCL_AUTH_BUDGET_CHECK 구현 (1.5일)
- [ ] AUTH-3.3: 예산 모듈 연동
- [ ] AUTH-3.4: 감사 로그 인덱스
- [ ] AUTH-4.1: Early Numbering 구현
- [ ] AUTH-4.2: SOD Side Effects
- [ ] AUTH-4.3: Action Side Effects
- [ ] AUTH-4.4: 역할 계층 Side Effects
- [ ] AUTH-4.5: 감사 로그 ALP
- [ ] AUTH-4.6: SOD Matrix UI 개선

#### Track C: 통합 테스트
- [ ] CROSS-1: 직원 생성 → 역할 할당 플로우
- [ ] CROSS-2: 부서 범위 권한 체크
- [ ] CROSS-3: 조직 변경 → 권한 재검증
- [ ] CROSS-4: Value Help 연동 테스트
- [ ] CROSS-5: 성능 테스트 (통합)
- [ ] CROSS-6: 최종 검수

---

## 10. 다음 단계

### 즉시 시작 (D+1 아침)
1. **Developer A**: ORG-1.1 (도메인 생성) 시작
2. **Developer B**: AUTH-1.1 (역할 Value Help) 시작
3. **Tech Lead**: Daily Standup 설정 (매일 09:00)

### D+1 End of Day
- Track A: 도메인 30개 + ZEA_ORG_COMPANY 완성
- Track B: ZI_AUTHROLE_VH 완성
- **Daily Report** 제출

### D+2 End of Day (Checkpoint 1)
- Track A: **ZEA_ORG_EMPLOYEE 완성** ⭐
- Track B: ZI_AUTHPERMOBJECT_VH 완성
- **Checkpoint 1 검증** 실행

### D+5 End of Day (Checkpoint 2 - 최중요!)
- Track A: **ZI_ORGEMPLOYEE_VH 완성** ⭐⭐⭐
- Track B: 조직 연동 준비 완료
- **Checkpoint 2 검증** 실행
- **Go/No-Go Decision**: Phase 2 Integration 진입 승인

---

## 11. 참고 문서

### 조직 모듈
- `.kiro/specs/budget/sap-rap-organization-module/requirements.md`
- `.kiro/specs/budget/sap-rap-organization-module/design.md`
- `.kiro/specs/budget/sap-rap-organization-module/tasks.md`
- `.kiro/specs/budget/sap-rap-organization-module/IMPROVEMENTS.md`
- `.kiro/specs/budget/sap-rap-organization-module/IMPROVEMENTS_DESIGN.md`
- `.kiro/specs/budget/sap-rap-organization-module/IMPROVEMENTS_TASKS.md`

### 권한 모듈
- `.kiro/specs/budget/authority-module-rap/requirements.md`
- `.kiro/specs/budget/authority-module-rap/design.md`
- `.kiro/specs/budget/authority-module-rap/tasks.md`
- `.kiro/specs/budget/authority-module-rap/IMPROVEMENTS.md`
- `.kiro/specs/budget/authority-module-rap/IMPROVEMENTS_DESIGN.md`
- `.kiro/specs/budget/authority-module-rap/IMPROVEMENTS_TASKS.md`

### 공통 참고
- `.kiro/specs/budget/common-module-rap/value-help-design.md`
- `.kiro/specs/fiori_element_type.md`
- `.kiro/steering/sap-rap-core.md`
- `.kiro/steering/sap-rap-patterns.md`

---

**문서 작성 완료**

**다음 단계**:
1. 팀 킥오프 미팅 (일정 공유, 역할 확인)
2. D+1 작업 시작 (병렬 실행)
3. Daily Standup 프로세스 시작

**중요**: D+5 마일스톤 달성이 전체 프로젝트 성공의 핵심입니다! ⭐⭐⭐
