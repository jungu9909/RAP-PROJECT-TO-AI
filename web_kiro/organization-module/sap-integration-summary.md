# SAP 회사코드 마스터데이터 연동 구현 완료

## 구현 개요

SAP에서 동기화된 회사코드 마스터데이터(`company_codes_master`)와 조직모듈의 회사 테이블(`org_companies`)을 성공적으로 연동했습니다.

## 구현된 항목

### 1. 데이터베이스 스키마 ✅

**파일**: `supabase/migrations/20240114_create_org_companies_with_sap.sql`

**구현 내용**:

- `org_companies` 테이블 생성 (SAP 외래키 참조)
- `v_org_companies_full` 통합 뷰 생성
- 자동 동기화 트리거 구현
- RLS 정책 설정
- 인덱스 최적화

**주요 특징**:

```sql
-- SAP 마스터데이터 참조 (외래키)
FOREIGN KEY (company_code)
  REFERENCES company_codes_master(company_code)
  ON UPDATE CASCADE
  ON DELETE RESTRICT

-- 통합 뷰 (SAP + 조직 정보)
CREATE VIEW v_org_companies_full AS
SELECT
  oc.*,
  ccm.company_code_name,
  ccm.currency,
  ccm.country,
  ...
FROM org_companies oc
INNER JOIN company_codes_master ccm
  ON oc.company_code = ccm.company_code
```

### 2. API 구현 ✅

#### GET `/api/org/companies`

- 통합 뷰에서 회사 목록 조회
- 검색, 필터링, 페이징 지원
- SAP 정보 자동 포함

#### POST `/api/org/companies`

- SAP 회사코드 검증
- 중복 체크
- 조직 회사 등록

#### GET `/api/org/companies/[id]`

- 개별 회사 상세 조회
- 통합 뷰 사용

#### PUT `/api/org/companies/[id]`

- 회사 정보 수정
- 조직 전용 필드만 수정 가능

#### DELETE `/api/org/companies/[id]`

- Soft delete
- 하위 부서 존재 시 삭제 방지

### 3. 프론트엔드 컴포넌트 ✅

#### SapCompanyCodeSelector

**파일**: `components/organization/sap-company-code-selector.tsx`

**기능**:

- SAP 마스터데이터에서 회사코드 조회
- 이미 등록된 회사코드 자동 제외
- 검색 기능
- 로딩 상태 표시

**사용 예시**:

```tsx
<SapCompanyCodeSelector
  value={companyCode}
  onChange={setCompanyCode}
  onCompanySelect={setSelectedCompany}
  excludeRegistered
/>
```

#### CompanyRegistrationForm

**파일**: `components/organization/company-registration-form.tsx`

**기능**:

- SAP 회사코드 선택
- 보안 레벨 설정
- 데이터 분류 설정
- 추가 정보 입력 (사업자등록번호, 대표자명 등)
- React Hook Form + Zod 검증

**사용 예시**:

```tsx
<CompanyRegistrationForm
  onSuccess={(company) => {
    console.log("등록 완료:", company);
  }}
  onCancel={() => {
    console.log("취소");
  }}
/>
```

## 데이터 흐름

### 회사 등록 프로세스

```mermaid
sequenceDiagram
    participant U as User
    participant F as Form
    participant API as API
    participant DB as Database

    U->>F: SAP 회사코드 선택
    F->>API: GET /api/masterdata/company-codes
    API->>DB: company_codes_master 조회
    DB-->>API: SAP 회사코드 목록
    API-->>F: 사용 가능한 코드 표시

    U->>F: 회사 정보 입력 및 제출
    F->>API: POST /api/org/companies
    API->>DB: SAP 코드 검증
    DB-->>API: 유효성 확인
    API->>DB: org_companies 등록
    DB-->>API: 등록 완료
    API->>DB: v_org_companies_full 조회
    DB-->>API: 통합 정보
    API-->>F: 등록 성공
    F-->>U: 성공 메시지
```

### 자동 동기화

```mermaid
sequenceDiagram
    participant SAP as SAP System
    participant Master as company_codes_master
    participant Trigger as Sync Trigger
    participant Org as org_companies

    SAP->>Master: 회사코드 비활성화
    Master->>Trigger: UPDATE 이벤트
    Trigger->>Org: is_active = false
    Org-->>Trigger: 업데이트 완료
    Trigger-->>Master: 동기화 완료
```

## 통합 전략

### 하이브리드 접근 방식

1. **SAP 마스터데이터**: 단일 진실 공급원 (Single Source of Truth)
   - 회사코드, 회사명, 통화, 국가 등 기본 정보
   - SAP에서만 관리

2. **조직 회사 테이블**: 확장 정보
   - 보안 레벨, 데이터 분류
   - 예산 책임, 승인 권한
   - 조직 관리 전용 필드

3. **통합 뷰**: 조회 최적화
   - JOIN 결과를 뷰로 제공
   - 애플리케이션에서 단일 쿼리로 조회

## 주요 제약사항

### 1. 데이터 무결성

- SAP에 없는 회사코드는 등록 불가
- 외래키 제약조건으로 참조 무결성 보장
- 조직에서 사용 중인 회사코드는 SAP에서 삭제 불가

### 2. 동기화 정책

- SAP 비활성화 → 조직 자동 비활성화
- SAP 활성화 → 조직 수동 활성화 (관리자 승인)
- 삭제는 soft delete만 허용

### 3. 권한 관리

- 회사 등록: 관리자만 가능
- 회사 조회: 인증된 사용자
- 회사 수정/삭제: 관리자만 가능

## 파일 구조

```
.
├── supabase/
│   └── migrations/
│       └── 20240114_create_org_companies_with_sap.sql
├── app/
│   └── api/
│       └── org/
│           └── companies/
│               ├── route.ts (GET, POST)
│               └── [id]/
│                   └── route.ts (GET, PUT, DELETE)
├── components/
│   └── organization/
│       ├── sap-company-code-selector.tsx
│       ├── company-registration-form.tsx
│       └── index.ts
└── .kiro/
    └── specs/
        └── organization-module/
            ├── sap-integration-design.md
            └── sap-integration-summary.md
```

## 테스트 시나리오

### 1. SAP 회사코드 선택

- [ ] SAP 마스터데이터 조회 성공
- [ ] 이미 등록된 회사코드 제외
- [ ] 검색 기능 동작
- [ ] 로딩 상태 표시

### 2. 회사 등록

- [ ] 유효한 SAP 코드로 등록 성공
- [ ] 유효하지 않은 SAP 코드 거부
- [ ] 중복 회사코드 거부
- [ ] 입력 검증 (Zod)

### 3. 회사 조회

- [ ] 목록 조회 (통합 뷰)
- [ ] 검색 필터링
- [ ] 페이징
- [ ] 개별 회사 상세 조회

### 4. 회사 수정

- [ ] 보안 레벨 변경
- [ ] 추가 정보 수정
- [ ] 존재하지 않는 회사 오류

### 5. 회사 삭제

- [ ] Soft delete 성공
- [ ] 하위 부서 존재 시 삭제 방지

### 6. 자동 동기화

- [ ] SAP 비활성화 시 조직 자동 비활성화
- [ ] 트리거 동작 확인

## 다음 단계

이제 다음 작업을 진행할 수 있습니다:

1. **회사 관리 페이지 구현** (Task 7)
   - BasePage + BaseTable 활용
   - 회사 목록 표시
   - 등록/수정/삭제 기능

2. **부서 관리 구현** (Task 8)
   - 회사 선택 후 부서 관리
   - 계층 구조 표시

3. **직원 관리 구현** (Task 9)
   - 부서별 직원 관리

## 참고 문서

- [SAP 통합 설계 문서](./sap-integration-design.md)
- [조직모듈 설계 문서](./design.md)
- [구현 태스크 목록](./tasks.md)

## 구현 완료 체크리스트

- ✅ 데이터베이스 스키마 생성
- ✅ 통합 뷰 생성
- ✅ 자동 동기화 트리거
- ✅ API 엔드포인트 구현
- ✅ SAP 회사코드 선택 컴포넌트
- ✅ 회사 등록 폼 컴포넌트
- ✅ TypeScript 타입 안전성
- ✅ Zod 검증 스키마
- ✅ 에러 처리
- ✅ 문서화

**SAP 통합 구현 완료!** 🎉
