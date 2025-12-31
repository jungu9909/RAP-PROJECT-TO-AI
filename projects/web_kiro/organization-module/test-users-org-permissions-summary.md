# 테스트 사용자 조직 권한 설정 완료

## 개요

테스트 사용자들에게 조직 모듈 권한을 부여하기 위한 마이그레이션 파일을 생성했습니다.

## 변경 사항

### 1. 새 파일 생성

- **파일**: `supabase/migrations/070_seed_test_users_with_org_permissions.sql`
- **작성일**: 2025-10-14
- **목적**: 테스트 사용자에게 조직 모듈 권한 부여

### 2. 기존 파일 수정

- **파일**: `supabase/migrations/040_seed_test_users.sql`
- **수정일**: 2025-10-14
- **변경 내용**: 조직 권한 설정 부분 제거 (070번으로 분리)
- **목적**: 전자결재 기본 사용자 데이터만 생성

### 3. 마이그레이션 분리 이유

- **040번**: 전자결재 모듈 테스트를 위한 기본 사용자 생성
- **070번**: 조직 모듈 권한 설정 (069번 조직 데이터 시드 이후 실행)
- **목적**: 실행 순서 의존성을 명확히 하기 위해 분리

## 사용자별 권한 매핑

### 1. 김작성 (00000000-0000-0000-0000-000000000101)

- **전자결재 역할**: PREPARER (작성자)
- **조직 권한**: ORG_VIEWER (조직 조회자) 🔍
- **권한 범위**: COMPANY (회사 전체)
- **권한 레벨**: VIEWER (조회만 가능)
- **하위 상속**: true (하위 부서/직원 조회 가능)

### 2. 이부장 (00000000-0000-0000-0000-000000000201)

- **전자결재 역할**: MANAGER (부서장, 1단계 승인)
- **조직 권한**: ORG_MANAGER (조직 관리자) ✏️
- **권한 범위**: COMPANY (회사 전체)
- **권한 레벨**: EDITOR (편집 가능)
- **하위 상속**: true (하위 부서/직원 편집 가능)

### 3. 박통제 (00000000-0000-0000-0000-000000000301)

- **전자결재 역할**: CONTROLLER (통제자, 2단계 승인)
- **조직 권한**: HR_ADMIN (HR 관리자) 👥
- **권한 범위**: COMPANY (회사 전체)
- **권한 레벨**: ADMIN (관리자)
- **하위 상속**: true (전체 조직 관리 가능)

### 4. 최재무 (00000000-0000-0000-0000-000000000401)

- **전자결재 역할**: FINANCE (재무담당, 3단계 최종 승인)
- **조직 권한**: 없음 (전자결재 전용)
- **비고**: 조직 모듈 접근 불가

### 5. 관리자 (00000000-0000-0000-0000-000000000501)

- **전자결재 역할**: ADMIN (시스템 관리자)
- **조직 권한**: ORG_ADMIN (조직 최고 관리자) ⭐
- **권한 범위**: COMPANY (회사 전체)
- **권한 레벨**: ADMIN (관리자)
- **하위 상속**: true (전체 조직 관리 가능)

## 권한 레벨 설명

### VIEWER (조회자)

- 조직 정보 조회만 가능
- 회사, 부서, 직원 정보 읽기 전용
- 수정/삭제 불가

### EDITOR (편집자)

- 조직 정보 조회 및 편집 가능
- 부서 정보 수정, 직원 정보 업데이트 가능
- 삭제는 제한적

### ADMIN (관리자)

- 모든 조직 정보 관리 가능
- 생성, 수정, 삭제 모두 가능
- 조직 구조 변경 가능
- 권한 관리 가능

## 마이그레이션 실행 순서

### 올바른 실행 순서

```bash
# 1. 기본 사용자 생성 (전자결재용)
040_seed_test_users.sql

# 2. 조직 모듈 스키마 생성
062_organization_module_schema.sql
063_organization_hierarchy_functions.sql
064_organization_rls_policies.sql
065_org_common_codes_seed.sql
066_create_v_org_companies_full.sql
067_add_org_companies_budget_columns.sql
068_relax_org_companies_business_number.sql

# 3. 조직 데이터 시드
069_seed_organization_small_fixed.sql

# 4. 조직 권한 설정 (새로 추가됨)
070_seed_test_users_with_org_permissions.sql
```

### 의존성 관계

```
040 (기본 사용자)
  ↓
062-069 (조직 모듈 + 데이터)
  ↓
070 (조직 권한 설정)
```

## 주의사항

1. **실행 순서 중요**
   - 070번은 반드시 040번과 069번 이후에 실행되어야 합니다
   - 040번: 사용자 생성
   - 069번: 조직 데이터 생성 (GSITM 회사)
   - 070번: 조직 권한 설정

2. **조직 데이터 의존성**
   - `org_user_scopes` 설정은 `org_companies` 테이블에 'GSITM' 회사가 존재해야 합니다
   - 회사가 없으면 조직 권한 설정을 건너뛰고 경고 메시지를 출력합니다

3. **Supabase Auth 계정**
   - 이 스크립트는 app_users 테이블만 생성합니다
   - 실제 로그인을 위해서는 Supabase Dashboard에서 Auth 계정을 수동으로 생성해야 합니다
   - 또는 `/auth/test-login` 페이지를 사용하여 테스트 로그인 가능

4. **권한 충돌 방지**
   - `ON CONFLICT DO NOTHING` 구문으로 중복 실행 시 안전합니다
   - 기존 데이터가 있으면 건너뜁니다

## 테스트 방법

### 1. 마이그레이션 실행

```bash
# Supabase CLI 사용
supabase db reset

# 또는 특정 마이그레이션만 실행
supabase migration up
```

### 2. 테스트 로그인

- URL: `http://localhost:3000/auth/test-login`
- 각 사용자로 로그인하여 권한 확인

### 3. 권한 검증 쿼리

```sql
-- 사용자별 조직 권한 확인
SELECT
    u.display_name,
    u.email_normalized,
    s.scope_type,
    s.permission_level,
    s.inherit_children,
    c.company_name
FROM app_users u
LEFT JOIN org_user_scopes s ON s.user_id = u.id
LEFT JOIN org_companies c ON c.id = s.scope_id AND s.scope_type = 'COMPANY'
WHERE u.status = 'active'
ORDER BY u.display_name;
```

### 4. 권한별 테스트 시나리오

#### 김작성 (VIEWER)

- ✅ 회사 목록 조회
- ✅ 부서 트리 조회
- ✅ 직원 목록 조회
- ❌ 부서 생성/수정/삭제
- ❌ 직원 정보 수정

#### 이부장 (EDITOR)

- ✅ 회사 목록 조회
- ✅ 부서 트리 조회
- ✅ 직원 목록 조회
- ✅ 부서 정보 수정
- ✅ 직원 정보 수정
- ❌ 부서 삭제 (제한적)

#### 박통제 (ADMIN)

- ✅ 모든 조회 기능
- ✅ 부서 생성/수정/삭제
- ✅ 직원 생성/수정/삭제
- ✅ 조직 구조 변경

#### 최재무 (권한 없음)

- ❌ 조직 모듈 접근 불가
- ✅ 전자결재 기능만 사용 가능

#### 관리자 (ADMIN)

- ✅ 모든 기능 사용 가능
- ✅ 권한 관리 가능

## 통계 출력

### 040번 실행 시

```
===========================================
✅ 테스트 사용자 시드 데이터 생성 완료
===========================================

생성된 데이터:
  - 활성 사용자 (app_users): 5 명
  - 사용자 프로필 (app_user_profiles): 5 명
  - 사용자 역할 (app_user_roles): 5 개
  - 프로바이더 매핑 (app_user_identities): 5 개

사용자 목록:
  1. 김작성 (EMP101) - preparer@gsitm.com - PREPARER
  2. 이부장 (EMP201) - manager@gsitm.com - MANAGER (1단계)
  3. 박통제 (EMP301) - controller@gsitm.com - CONTROLLER (2단계)
  4. 최재무 (EMP401) - finance@gsitm.com - FINANCE (3단계)
  5. 관리자 (EMP501) - admin@gsitm.com - ADMIN (관리자) ⭐

⚠️  주의사항:
  1. Supabase Auth에는 실제 로그인 계정이 없습니다.
     Dashboard에서 수동으로 생성하거나 회원가입 기능 사용
  2. 조직 권한은 070_seed_test_users_with_org_permissions.sql에서 설정됩니다.
  3. 테스트 로그인: /auth/test-login 페이지 사용
===========================================
```

### 070번 실행 시

```
===========================================
✅ 테스트 사용자 조직 권한 설정 완료
===========================================

조직 권한 (org_user_scopes): 4 개

사용자별 조직 권한:
  1. 김작성 (EMP101) - ORG_VIEWER (조직 조회자) 🔍
  2. 이부장 (EMP201) - ORG_MANAGER (조직 관리자) ✏️
  3. 박통제 (EMP301) - HR_ADMIN (HR 관리자) 👥
  4. 최재무 (EMP401) - 조직 권한 없음 (전자결재 전용)
  5. 관리자 (EMP501) - ORG_ADMIN (조직 최고 관리자) ⭐

⚠️  주의사항:
  1. 이 마이그레이션은 040, 069번 이후에 실행되어야 합니다.
  2. 테스트 로그인: /auth/test-login 페이지 사용
===========================================
```

## 관련 파일

### 마이그레이션 파일

- `supabase/migrations/040_seed_test_users.sql` - 기본 사용자 시드 (수정됨)
- `supabase/migrations/070_seed_test_users_with_org_permissions.sql` - 조직 권한 시드 (신규)
- `supabase/migrations/062_organization_module_schema.sql` - 조직 모듈 스키마
- `supabase/migrations/065_org_common_codes_seed.sql` - 조직 공통코드
- `supabase/migrations/069_seed_organization_small_fixed.sql` - 조직 데이터 시드

### 스크립트 파일

- `scripts/seed-organization-data-small-fixed.sql` - 조직 데이터 시드 스크립트

## 다음 단계

1. ✅ 테스트 사용자 조직 권한 설정 완료
2. ✅ 마이그레이션 파일 분리 완료 (040, 070)
3. ⏭️ 마이그레이션 실행 및 테스트
4. ⏭️ 권한 기반 UI 접근 제어 구현
5. ⏭️ 권한 검증 미들웨어 구현

## 문제 해결

### 조직 권한이 설정되지 않는 경우

```sql
-- GSITM 회사가 존재하는지 확인
SELECT * FROM org_companies WHERE company_code = 'GSITM';

-- 없으면 069번 마이그레이션 먼저 실행
-- 있으면 070번 마이그레이션 재실행
```

### 사용자가 없는 경우

```sql
-- 테스트 사용자 확인
SELECT * FROM app_users WHERE id IN (
    '00000000-0000-0000-0000-000000000101',
    '00000000-0000-0000-0000-000000000201',
    '00000000-0000-0000-0000-000000000301',
    '00000000-0000-0000-0000-000000000401',
    '00000000-0000-0000-0000-000000000501'
);

-- 없으면 040번 마이그레이션 먼저 실행
```

### 권한 재설정이 필요한 경우

```sql
-- 기존 조직 권한 삭제
DELETE FROM org_user_scopes WHERE user_id IN (
    '00000000-0000-0000-0000-000000000101',
    '00000000-0000-0000-0000-000000000201',
    '00000000-0000-0000-0000-000000000301',
    '00000000-0000-0000-0000-000000000501'
);

-- 070번 마이그레이션 재실행
```
