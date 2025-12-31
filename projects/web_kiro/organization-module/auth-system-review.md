# 조직 모듈 인증 시스템 검토 및 수정

## 문제 발견

조직 모듈이 **Supabase Auth를 사용하지 않고** 별도의 **쿠키 기반 세션 인증 시스템**을 사용하고 있음을 확인했습니다.

## 인증 시스템 구조

### 1. 세션 관리 (`lib/auth/session.ts`)

```typescript
export interface SessionData {
  user_id: string;
  employee_code: string;
  employee_name: string;
  display_name: string;
  email: string;
  company_code?: string;
  department_code?: string;
  roles: string[];
  role_names?: string[];
  job_title?: string;
  phone?: string;
  max_approval_step?: number | null;
  status: string;
  created_at: number;
  expires_at: number;
}
```

**특징:**

- 쿠키 기반 세션 (`session-token`)
- Base64 인코딩된 JSON 데이터
- 24시간 유효 기간
- HttpOnly, Secure 쿠키 사용

### 2. 인증 미들웨어 (`lib/organization/auth-middleware.ts`)

```typescript
// Supabase Auth 대신 별도 세션 사용
export async function requireAuth(): Promise<SessionData> {
  const session = await getSession(); // 쿠키에서 세션 가져오기

  if (!session) {
    throw new OrganizationError(
      "인증이 필요합니다",
      organizationErrorCodes.INSUFFICIENT_PERMISSIONS,
      401
    );
  }

  return session;
}
```

**역할 기반 권한:**

- `ORG_ADMIN`: 조직 관리자 (모든 권한)
- `ORG_EDITOR`: 조직 편집자 (생성, 수정)
- `ORG_VIEWER`: 조직 조회자 (읽기 전용)
- `HR_MANAGER`: HR 관리자 (직원 정보 전체 접근)
- `AUDITOR`: 감사자 (감사 로그 접근, PII 마스킹)

## 문제점

### 기존 시드 데이터 스크립트

```sql
-- ❌ 잘못된 코드 (Supabase Auth 사용)
created_by: (SELECT id FROM auth.users LIMIT 1),
updated_by: (SELECT id FROM auth.users LIMIT 1)
```

**문제:**

- `auth.users` 테이블이 존재하지 않거나 사용하지 않음
- 조직 모듈은 `org_employees` 테이블의 ID를 사용자 ID로 사용

## 해결 방법

### 수정된 시드 데이터 스크립트

```sql
-- ✅ 올바른 코드 (별도 세션 인증 시스템 사용)

-- 1. 임시 시스템 사용자 ID 생성
CREATE TEMP TABLE IF NOT EXISTS temp_system_user (id UUID);
DELETE FROM temp_system_user;
INSERT INTO temp_system_user VALUES (gen_random_uuid());

-- 2. 시스템 사용자 ID 사용
created_by: (SELECT id FROM temp_system_user),
updated_by: (SELECT id FROM temp_system_user)
```

**장점:**

- `auth.users` 테이블에 의존하지 않음
- 실제 환경에서는 실제 직원 ID로 교체 가능
- 스크립트 독립적으로 실행 가능

## 수정된 파일

### 1. `scripts/seed-organization-data-small-fixed.sql`

**변경 사항:**

- ✅ `auth.users` 참조 제거
- ✅ 임시 시스템 사용자 ID 생성
- ✅ 모든 `created_by`, `updated_by`에 시스템 사용자 ID 사용

**생성 데이터:**

- 회사: 1개
- 본부: 2개
- 센터: 6개
- 팀: 18개
- 직원: 90명

### 2. `scripts/seed-organization-data-fixed.sql`

**변경 사항:**

- ✅ `auth.users` 참조 제거
- ✅ 임시 시스템 사용자 ID 생성
- ✅ 모든 `created_by`, `updated_by`에 시스템 사용자 ID 사용

**생성 데이터:**

- 회사: 1개
- 본부: 5개
- 센터: 50개
- 팀: 500개
- 직원: 10,000명

## 사용 방법

### 1. Supabase Dashboard에서 실행

```
1. Supabase Dashboard 접속
2. SQL Editor 선택
3. 수정된 스크립트 복사 & 붙여넣기:
   - 소규모: seed-organization-data-small-fixed.sql
   - 대규모: seed-organization-data-fixed.sql
4. "Run" 버튼 클릭
```

### 2. 실행 후 확인

```sql
-- 통계 확인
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

## 실제 환경 적용 시 고려사항

### 1. 실제 직원 ID 사용

실제 환경에서는 시스템 사용자 ID를 실제 직원 ID로 교체해야 합니다:

```sql
-- 실제 직원 ID 사용 예시
CREATE TEMP TABLE IF NOT EXISTS temp_system_user (id UUID);
DELETE FROM temp_system_user;

-- 실제 관리자 직원 ID 사용
INSERT INTO temp_system_user
SELECT id FROM org_employees
WHERE employee_code = 'ADMIN001'
LIMIT 1;

-- 또는 특정 UUID 사용
-- INSERT INTO temp_system_user VALUES ('550e8400-e29b-41d4-a716-446655440000');
```

### 2. 세션 생성

시드 데이터 생성 후 직원들이 로그인할 수 있도록 세션을 생성해야 합니다:

```typescript
// 로그인 API에서 세션 생성
import { createSession } from "@/lib/auth/session";

await createSession({
  user_id: employee.id,
  employee_code: employee.employee_code,
  employee_name: employee.employee_name,
  display_name: employee.employee_name,
  email: employee.email,
  roles: ["ORG_VIEWER"], // 기본 역할
  status: "active",
});
```

### 3. 역할 배정

직원들에게 적절한 역할을 배정해야 합니다:

```sql
-- 예시: 특정 직원에게 ORG_ADMIN 역할 부여
-- (실제로는 별도 역할 관리 테이블이 필요할 수 있음)
UPDATE org_employees
SET roles = ARRAY['ORG_ADMIN']
WHERE employee_code = 'EMP0010101';
```

## 데이터베이스 스키마 확인

### org_employees 테이블

```sql
-- 직원 테이블이 사용자 테이블 역할도 수행
CREATE TABLE org_employees (
    id UUID PRIMARY KEY,              -- 사용자 ID로도 사용
    employee_code VARCHAR(20),
    employee_name VARCHAR(50),        -- PII
    email VARCHAR(100) UNIQUE,        -- PII, 로그인 ID
    -- ... 기타 필드
);
```

### 세션 저장

세션은 데이터베이스가 아닌 **쿠키**에 저장됩니다:

- 쿠키 이름: `session-token`
- 형식: Base64 인코딩된 JSON
- 유효 기간: 24시간
- 보안: HttpOnly, Secure

## 마이그레이션 고려사항

### Supabase Auth로 마이그레이션하려면?

만약 나중에 Supabase Auth로 마이그레이션하려면:

1. **auth.users 테이블 생성**

   ```sql
   -- Supabase Auth 활성화
   ```

2. **org_employees와 auth.users 연결**

   ```sql
   ALTER TABLE org_employees
   ADD COLUMN auth_user_id UUID REFERENCES auth.users(id);
   ```

3. **기존 직원 데이터 마이그레이션**

   ```sql
   -- 각 직원에 대해 auth.users 레코드 생성
   -- auth_user_id 필드 업데이트
   ```

4. **인증 미들웨어 수정**
   ```typescript
   // lib/organization/auth-middleware.ts
   // getSession() 대신 Supabase Auth 사용
   ```

## 테스트 체크리스트

- [ ] 시드 데이터 스크립트 실행 성공
- [ ] 통계 쿼리로 데이터 확인
- [ ] 회사 관리 페이지에서 데이터 표시 확인
- [ ] 부서 관리 페이지에서 계층 구조 확인
- [ ] 직원 관리 페이지에서 목록 표시 확인
- [ ] 로그인 기능 테스트
- [ ] 역할 기반 권한 테스트
- [ ] PII 마스킹 기능 테스트

## 결론

조직 모듈은 Supabase Auth 대신 **별도의 쿠키 기반 세션 인증 시스템**을 사용합니다. 시드 데이터 스크립트를 이에 맞게 수정하여 `auth.users` 테이블에 의존하지 않도록 했습니다.

**수정된 스크립트:**

- ✅ `scripts/seed-organization-data-small-fixed.sql` (소규모)
- ✅ `scripts/seed-organization-data-fixed.sql` (대규모)

**기존 스크립트:**

- ❌ `scripts/seed-organization-data-small.sql` (Supabase Auth 사용)
- ❌ `scripts/seed-organization-data.sql` (Supabase Auth 사용)

**권장 사항:**

- 개발/테스트: `seed-organization-data-small-fixed.sql` 사용
- 성능 테스트: `seed-organization-data-fixed.sql` 사용

---

**작성일:** 2024-01-14
**검토자:** Kiro AI Assistant
**버전:** 1.0.0
