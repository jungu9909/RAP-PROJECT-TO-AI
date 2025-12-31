# 메뉴 등록 및 시드 데이터 생성 완료 요약

## 작업 개요

Task 9.4 완료 후 추가 요청사항:

1. ✅ 조직 관리 메뉴를 modern-layout.tsx에 등록
2. ✅ 대규모 조직 시드 데이터 생성 스크립트 작성

## 1. 메뉴 등록 (`components/layout/modern-layout.tsx`)

### 변경 내용

기존 조직 관리 메뉴를 확장하여 새로 구현된 페이지들을 추가했습니다.

#### 변경 전

```typescript
{
  key: "organization",
  label: "조직 관리",
  icon: Building2,
  items: [
    { label: "조직 구조", href: "/under-development?...", status: "Phase 4" },
    { label: "권한 관리", href: "/under-development?...", status: "Phase 4" },
    { label: "사용자 관리", href: "/admin/users", status: "완료" },
  ],
}
```

#### 변경 후

```typescript
{
  key: "organization",
  label: "조직 관리",
  icon: Building2,
  items: [
    { label: "회사 관리", href: "/organization/companies", status: "완료" },
    { label: "부서 관리", href: "/organization/departments", status: "완료" },
    { label: "직원 관리", href: "/organization/employees", status: "완료" },
    { label: "조직도", href: "/under-development?...", status: "Phase 4" },
    { label: "권한 관리", href: "/under-development?...", status: "Phase 4" },
    { label: "사용자 관리", href: "/admin/users", status: "완료" },
  ],
}
```

### 추가된 메뉴 항목

1. **회사 관리** (`/organization/companies`)
   - 상태: 완료
   - 기능: 회사 정보 조회, 생성, 수정, 삭제

2. **부서 관리** (`/organization/departments`)
   - 상태: 완료
   - 기능: 부서 트리 관리, 드래그 앤 드롭, 계층 구조 관리

3. **직원 관리** (`/organization/employees`)
   - 상태: 완료
   - 기능: 직원 정보 관리, PII 보호, 부서 소속 관리

4. **조직도** (개발 예정)
   - 상태: Phase 4
   - 기능: 조직도 시각화 및 인터랙션

5. **권한 관리** (개발 예정)
   - 상태: Phase 4
   - 기능: 역할 기반 접근 제어

## 2. 시드 데이터 생성 스크립트

### 생성된 파일

#### 2.1 `scripts/seed-organization-data.sql` (대규모)

**생성되는 조직 구조:**

```
회사: 1개
└── 본부: 5개
    └── 센터: 본부당 10개 (총 50개)
        └── 팀: 센터당 10개 (총 500개)
            └── 직원: 팀당 20명 (총 10,000명)
```

**상세 구성:**

1. **회사 (1개)**
   - 회사코드: GSITM
   - 회사명: GS ITM 주식회사
   - 사업자번호: 123-45-67890
   - 대표자: 김대표

2. **본부 (5개)**
   - 경영지원본부 (Management Support HQ)
   - 기술개발본부 (Technology Development HQ)
   - 영업본부 (Sales HQ)
   - 생산본부 (Production HQ)
   - 품질관리본부 (Quality Control HQ)

3. **센터 (50개)**
   - 각 본부당 10개 센터
   - 코드 형식: HQ01C01 ~ HQ05C10

4. **팀 (500개)**
   - 각 센터당 10개 팀
   - 코드 형식: HQ01C01T01 ~ HQ05C10T10

5. **직원 (10,000명)**
   - 각 팀당 20명
   - 직원 코드: EMP0010101 ~ EMP5101020
   - 직책 구성:
     - 팀장 (MGR): 1명
     - 파트장 (LEAD): 2명
     - 선임연구원 (SR): 7명
     - 연구원 (JR): 10명

**예상 실행 시간:** 5-10분

**용도:**

- 성능 테스트
- 대규모 조직 시뮬레이션
- 실제 운영 환경 유사 데이터

#### 2.2 `scripts/seed-organization-data-small.sql` (소규모)

**생성되는 조직 구조:**

```
회사: 1개
└── 본부: 2개
    └── 센터: 본부당 3개 (총 6개)
        └── 팀: 센터당 3개 (총 18개)
            └── 직원: 팀당 5명 (총 90명)
```

**예상 실행 시간:** 10-30초

**용도:**

- 개발 및 디버깅
- 빠른 테스트
- UI/UX 검증

#### 2.3 `scripts/README-organization-seed.md`

시드 데이터 사용 가이드 문서:

- 스크립트 설명
- 사용 방법
- 데이터 구조
- 확인 쿼리
- 문제 해결
- 커스터마이징 방법

### 데이터 특징

#### 1. 코드 체계

**부서 코드:**

```
본부: HQ01, HQ02, HQ03, HQ04, HQ05
센터: HQ01C01, HQ01C02, ..., HQ01C10
팀: HQ01C01T01, HQ01C01T02, ..., HQ01C01T10
```

**직원 코드:**

```
형식: EMP + 본부(1) + 센터(2) + 팀(2) + 직원(2)
예시: EMP0010101 (경영지원본부 1센터 1팀 1번 직원)
```

#### 2. 계층 구조

- dept_level: 1 (본부), 2 (센터), 3 (팀)
- dept_path: 전체 경로 정보 포함
- parent_id: 상위 부서 참조

#### 3. 부서장 배정

- 각 팀의 첫 번째 직원이 팀장으로 자동 배정
- manager_id 필드에 자동 설정

#### 4. 부서 소속

- 모든 직원은 주 소속 부서(is_primary=true)
- assignment_date는 입사일과 동일
- end_date는 NULL (현재 재직 중)

#### 5. 예산 권한

- 본부: 100억원 (10,000,000,000)
- 센터: 10억원 (1,000,000,000)
- 팀: 1억원 (100,000,000)

#### 6. 직원 정보

**이메일:**

```
형식: {직원코드}@gsitm.com
예시: emp0010101@gsitm.com
```

**전화번호:**

```
형식: 010-XXXX-XXXX
랜덤 생성
```

**입사일:**

```
최근 10년 내 랜덤 날짜
직원 번호가 작을수록 오래된 입사일
```

**이름:**

```
한글 성씨 + 이름 조합
랜덤 생성
```

## 3. 사용 방법

### 3.1 메뉴 접근

1. 애플리케이션 실행
2. 좌측 사이드바에서 "조직 관리" 클릭
3. 하위 메뉴 선택:
   - 회사 관리
   - 부서 관리
   - 직원 관리

### 3.2 시드 데이터 생성

#### 방법 1: Supabase Dashboard

```
1. Supabase Dashboard 접속
2. SQL Editor 메뉴 선택
3. 스크립트 파일 내용 복사 & 붙여넣기
4. "Run" 버튼 클릭
```

#### 방법 2: psql 명령줄

```bash
# 소규모 데이터 (개발용)
psql -h <host> -U <user> -d <database> -f scripts/seed-organization-data-small.sql

# 대규모 데이터 (성능 테스트용)
psql -h <host> -U <user> -d <database> -f scripts/seed-organization-data.sql
```

#### 방법 3: Node.js 스크립트 (package.json에 추가 필요)

```bash
npm run seed:org:small
npm run seed:org:full
```

### 3.3 데이터 확인

#### 전체 통계

```sql
SELECT
    '회사' as 구분, COUNT(*) as 개수
FROM org_companies WHERE is_active = true
UNION ALL
SELECT '본부', COUNT(*) FROM org_departments WHERE dept_level = 1
UNION ALL
SELECT '센터', COUNT(*) FROM org_departments WHERE dept_level = 2
UNION ALL
SELECT '팀', COUNT(*) FROM org_departments WHERE dept_level = 3
UNION ALL
SELECT '직원', COUNT(*) FROM org_employees WHERE is_active = true;
```

#### 본부별 센터 수

```sql
SELECT
    hq.dept_name as 본부명,
    COUNT(center.id) as 센터수
FROM org_departments hq
LEFT JOIN org_departments center ON center.parent_id = hq.id
WHERE hq.dept_level = 1
GROUP BY hq.dept_name;
```

#### 팀별 직원 수

```sql
SELECT
    d.dept_name as 팀명,
    COUNT(ed.employee_id) as 직원수
FROM org_departments d
LEFT JOIN org_employee_departments ed ON ed.department_id = d.id
WHERE d.dept_level = 3
GROUP BY d.dept_name
LIMIT 20;
```

## 4. 데이터 삭제

시드 데이터를 삭제하려면:

```sql
-- 역순으로 삭제 (외래 키 제약 조건 고려)
DELETE FROM org_employee_departments;
DELETE FROM org_employees;
DELETE FROM org_departments;
DELETE FROM org_companies;
```

## 5. 주의사항

### 5.1 기존 데이터 백업

- 스크립트 실행 전 기존 데이터를 백업하세요
- 스크립트는 기존 조직 데이터를 모두 삭제합니다

### 5.2 성능 고려

- 대규모 스크립트는 실행 시간이 오래 걸립니다
- 개발 환경에서는 소규모 스크립트 사용을 권장합니다

### 5.3 메모리 사용

- 대규모 데이터 생성 시 데이터베이스 메모리 사용량이 증가합니다
- 충분한 리소스가 있는지 확인하세요

### 5.4 트랜잭션

- 스크립트는 단일 트랜잭션으로 실행됩니다
- 오류 발생 시 모든 변경사항이 롤백됩니다

## 6. 문제 해결

### 6.1 "auth.users에 사용자가 없습니다" 오류

```sql
-- 테스트 사용자 생성
INSERT INTO auth.users (id, email)
VALUES (gen_random_uuid(), 'test@example.com');
```

### 6.2 외래 키 제약 조건 오류

```sql
-- 제약 조건 확인
SELECT * FROM information_schema.table_constraints
WHERE table_name LIKE 'org_%';
```

### 6.3 실행 시간 초과

- 소규모 스크립트 사용
- 배치 크기 조정
- 데이터베이스 성능 튜닝

## 7. 커스터마이징

### 직원 수 변경

```sql
-- 팀당 직원 수를 10명으로 변경
FOR v_employee_num IN 1..10 LOOP
```

### 센터 수 변경

```sql
-- 본부당 센터 수를 5개로 변경
FOR v_center_num IN 1..5 LOOP
```

### 본부 이름 변경

```sql
CASE v_hq_num
    WHEN 1 THEN '사용자정의본부1'
    WHEN 2 THEN '사용자정의본부2'
    ...
END
```

## 8. 테스트 시나리오

### 8.1 메뉴 네비게이션 테스트

1. 좌측 사이드바에서 "조직 관리" 클릭
2. "회사 관리" 메뉴 클릭 → `/organization/companies` 페이지 이동 확인
3. "부서 관리" 메뉴 클릭 → `/organization/departments` 페이지 이동 확인
4. "직원 관리" 메뉴 클릭 → `/organization/employees` 페이지 이동 확인

### 8.2 시드 데이터 생성 테스트

1. 소규모 스크립트 실행
2. 통계 쿼리로 데이터 확인
3. 각 페이지에서 데이터 표시 확인
4. 부서 트리 구조 확인
5. 직원 목록 및 필터링 확인

### 8.3 대규모 데이터 성능 테스트

1. 대규모 스크립트 실행
2. 페이지 로딩 시간 측정
3. 필터링 성능 확인
4. 검색 기능 성능 확인
5. 페이지네이션 동작 확인

## 9. 완료 체크리스트

- [x] modern-layout.tsx에 조직 관리 메뉴 등록
- [x] 회사 관리 메뉴 추가
- [x] 부서 관리 메뉴 추가
- [x] 직원 관리 메뉴 추가
- [x] 대규모 시드 데이터 스크립트 작성
- [x] 소규모 시드 데이터 스크립트 작성
- [x] 시드 데이터 사용 가이드 작성
- [x] 데이터 확인 쿼리 제공
- [x] 문제 해결 가이드 작성

## 10. 다음 단계

### Task 10: 조직도 시각화

- 10.1: 조직도 페이지 레이아웃 구현
- 10.2: 조직도 생성 및 표시 구현
- 10.3: 조직도 인터랙션 기능 구현
- 10.4: 조직도 내보내기 기능 구현

### 추가 개선 사항

- [ ] 시드 데이터 생성 Node.js 스크립트 작성
- [ ] package.json에 npm 스크립트 추가
- [ ] 시드 데이터 생성 진행 상황 UI 추가
- [ ] 데이터 백업/복원 기능 추가

## 참고 자료

- [조직 모듈 요구사항](./requirements.md)
- [조직 모듈 설계](./design.md)
- [Task 9.4 구현 요약](./task-9.4-implementation-summary.md)
- [시드 데이터 가이드](../../scripts/README-organization-seed.md)

---

**작성일:** 2024-01-14
**작성자:** Kiro AI Assistant
**버전:** 1.0.0
