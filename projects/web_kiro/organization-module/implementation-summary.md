# 조직모듈 구현 요약

## Task 3: 회사 관리 API 구현 - 완료 ✅

### 구현 날짜

2025-01-14

### 구현된 기능

#### 3.1 회사 관리 API Routes 구현 ✅

**파일 생성:**

- `app/api/org/companies/route.ts` - 회사 목록 조회 및 생성 API
- `app/api/org/companies/[id]/route.ts` - 회사 상세 조회, 수정, 삭제 API

**구현된 엔드포인트:**

1. **GET /api/org/companies**
   - 회사 목록 조회
   - 필터링 지원: 검색어, 보안 레벨, 활성 상태
   - 페이지네이션 지원 (기본 50개/페이지)
   - 정렬: 회사 코드 오름차순

2. **POST /api/org/companies**
   - 회사 생성
   - 회사 코드 중복 검증
   - 사업자등록번호 중복 검증
   - Zod 스키마 검증
   - XSS 방지 처리

3. **GET /api/org/companies/[id]**
   - 회사 상세 조회
   - 404 에러 처리

4. **PUT /api/org/companies/[id]**
   - 회사 정보 수정
   - 변경 전 데이터 조회 (이력 기록용)
   - 회사 코드 중복 검증 (변경 시)
   - 사업자등록번호 중복 검증 (변경 시)

5. **DELETE /api/org/companies/[id]**
   - 회사 삭제
   - 하위 부서 존재 검증
   - 하위 부서가 있으면 삭제 거부

#### 3.2 회사 관리 보안 미들웨어 적용 ✅

**파일 생성:**

- `lib/organization/error-handler.ts` - 에러 처리 및 표준화
- `lib/organization/auth-middleware.ts` - 인증/권한 미들웨어
- `lib/organization/pii-masking.ts` - PII 마스킹 서비스

**구현된 보안 기능:**

1. **인증 검증 (JWT 토큰 확인)**
   - `requireAuth()` - 세션 쿠키 기반 인증 확인
   - 401 Unauthorized 에러 처리

2. **권한 검증 (역할 기반)**
   - `requireRole()` - 역할 기반 권한 확인
   - 지원 역할:
     - `ORG_ADMIN` - 조직 관리자 (모든 권한)
     - `ORG_EDITOR` - 조직 편집자 (생성, 수정)
     - `ORG_VIEWER` - 조직 조회자 (읽기 전용)
     - `HR_MANAGER` - HR 관리자 (직원 정보 전체 접근)
     - `AUDITOR` - 감사자 (감사 로그 접근, PII 마스킹)
   - 403 Forbidden 에러 처리

3. **조직 범위 제한**
   - `checkOrganizationScope()` - 조직 범위 접근 권한 확인
   - `requireOrganizationScope()` - 조직 범위 제한 미들웨어
   - 계층적 권한 상속 지원 (상위 부서 → 하위 부서)
   - 임시 권한 만료 처리

4. **PII 마스킹 서비스**
   - 역할별 마스킹 레벨 정의:
     - `NONE` - 마스킹 없음 (HR_MANAGER)
     - `PARTIAL` - 부분 마스킹 (ORG_ADMIN, ORG_EDITOR)
     - `FULL` - 전체 마스킹 (ORG_VIEWER, AUDITOR)
   - 필드별 마스킹 함수:
     - `maskName()` - 이름 마스킹 (예: "홍\*동")
     - `maskEmail()` - 이메일 마스킹 (예: "h\*\*\*@example.com")
     - `maskPhone()` - 전화번호 마스킹 (예: "010-\*\*\*\*-5678")
   - PII 접근 로그 기록 함수

5. **에러 처리 표준화**
   - `OrganizationError` 클래스
   - 에러 코드 정의:
     - `ORG_001` - 회사 코드 중복
     - `ORG_002` - 회사에 하위 부서 존재
     - `ORG_008` - 권한 부족
     - `ORG_010` - 사업자등록번호 오류
     - `ORG_012` - 리소스 없음
     - `ORG_013` - 검증 오류
   - XSS 방지 함수 (`sanitizeString`, `sanitizeObject`)

### API 권한 매핑

| 엔드포인트              | HTTP 메서드 | 필요 권한             |
| ----------------------- | ----------- | --------------------- |
| /api/org/companies      | GET         | 인증된 사용자         |
| /api/org/companies      | POST        | ORG_ADMIN, ORG_EDITOR |
| /api/org/companies/[id] | GET         | 인증된 사용자         |
| /api/org/companies/[id] | PUT         | ORG_ADMIN, ORG_EDITOR |
| /api/org/companies/[id] | DELETE      | ORG_ADMIN             |

### 검증 규칙

1. **회사 코드**
   - 필수 입력
   - 최대 10자
   - 대문자와 숫자만 허용
   - 중복 불가

2. **회사명**
   - 필수 입력
   - 최대 100자

3. **사업자등록번호**
   - 선택 입력
   - 형식: XXX-XX-XXXXX
   - 중복 불가

4. **보안 레벨**
   - PUBLIC, INTERNAL, CONFIDENTIAL 중 선택
   - 기본값: INTERNAL

### 테스트 가이드

#### 회사 생성 테스트

```bash
curl -X POST http://localhost:3000/api/org/companies \
  -H "Content-Type: application/json" \
  -d '{
    "company_code": "TEST001",
    "company_name": "테스트 회사",
    "business_number": "123-45-67890",
    "security_level": "INTERNAL"
  }'
```

#### 회사 목록 조회 테스트

```bash
curl http://localhost:3000/api/org/companies?search=테스트&page=1&limit=10
```

#### 회사 상세 조회 테스트

```bash
curl http://localhost:3000/api/org/companies/{company_id}
```

#### 회사 수정 테스트

```bash
curl -X PUT http://localhost:3000/api/org/companies/{company_id} \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "수정된 회사명",
    "is_active": true
  }'
```

#### 회사 삭제 테스트

```bash
curl -X DELETE http://localhost:3000/api/org/companies/{company_id}
```

### 다음 단계

Task 4: 부서 관리 API 구현 (계층 구조 포함)

- 부서 CRUD API
- 계층 구조 조회 및 관리
- 부서 이동 및 순환 참조 방지

### 참고사항

1. **인증 시스템**
   - 현재 세션 쿠키 기반 인증 사용
   - `lib/auth/session.ts`의 `getSession()` 함수 활용

2. **데이터베이스**
   - Supabase PostgreSQL 사용
   - RLS (Row Level Security) 정책 적용 예정

3. **변경 이력**
   - 현재는 TODO로 표시
   - 향후 `org_change_approvals` 테이블에 기록 예정

4. **조직 범위 제한**
   - `org_user_scopes` 테이블 활용
   - 계층적 권한 상속 지원

### 구현 완료 체크리스트

- [x] 회사 CRUD API 엔드포인트 생성
- [x] 필터링 및 페이지네이션 구현
- [x] 회사 코드 중복 검증
- [x] 사업자등록번호 중복 검증
- [x] 하위 부서 존재 시 삭제 방지
- [x] Zod 스키마 검증
- [x] XSS 방지 처리
- [x] 인증 미들웨어 구현
- [x] 역할 기반 권한 검증
- [x] 조직 범위 제한 구현
- [x] PII 마스킹 서비스 구현
- [x] 에러 처리 표준화
- [x] TypeScript 타입 안정성 확인

---

## Task 4.3: 부서 이동 및 검증 로직 구현 - 완료 ✅

### 구현 날짜

2025-01-14

### 구현된 기능

#### 4.3 부서 이동 및 검증 로직 구현 ✅

**파일 생성:**

- `app/api/org/departments/[id]/move/route.ts` - 부서 이동 API 엔드포인트
- `lib/organization/department-move-service.ts` - 부서 이동 서비스 레이어
- `lib/organization/__tests__/department-move-service.test.ts` - 테스트 파일
- `.kiro/specs/organization-module/department-move-implementation.md` - 구현 문서

**구현된 기능:**

1. **순환 참조 방지 알고리즘**
   - 데이터베이스 함수 `check_circular_reference()` 활용
   - 자기 자신을 부모로 설정 방지
   - 하위 부서를 부모로 설정 방지
   - 재귀 CTE로 상위 부서 체인 추적
   - 최대 20레벨까지 추적하여 무한 루프 방지

2. **최대 10레벨 제한 검증**
   - 새 부모 부서의 레벨이 10이면 하위 부서 생성 불가
   - 이동 후 하위 부서의 최대 레벨 계산
   - 계산된 최대 레벨이 10을 초과하면 이동 거부
   - 상세한 에러 정보 제공 (현재 깊이, 새 레벨 등)

3. **부서 경로(dept_path) 자동 업데이트**
   - 데이터베이스 함수 `update_department_path()` 활용
   - 부서의 전체 경로 재계산 (예: `/ROOT/A001/A001001`)
   - 부서 레벨 자동 업데이트
   - 재귀 CTE로 상위 부서 경로 추적

4. **하위 부서들의 레벨 및 경로 일괄 업데이트**
   - 재귀 함수로 모든 하위 부서 업데이트
   - 직접 하위 부서 조회 후 각각 경로 업데이트
   - 하위 부서의 하위 부서들도 재귀적으로 업데이트
   - 업데이트된 부서 개수 반환
   - 개별 실패 시에도 전체 프로세스 계속 진행

**API 엔드포인트:**

1. **POST /api/org/departments/[id]/move**
   - 부서 이동 실행
   - 권한: ORG_ADMIN, ORG_EDITOR
   - 요청: `{ "new_parent_id": "uuid" | null }`
   - 모든 검증 수행 후 이동 실행
   - 경로 및 레벨 자동 업데이트

2. **GET /api/org/departments/[id]/move/validate**
   - 부서 이동 가능 여부 미리 검증
   - 권한: ORG_ADMIN, ORG_EDITOR, ORG_VIEWER
   - 쿼리: `?new_parent_id=uuid`
   - 실제 이동 없이 검증만 수행
   - 에러 및 경고 메시지 반환

**서비스 레이어 함수:**

```typescript
// 부서 이동 전 검증
validateDepartmentMove(deptId, newParentId): Promise<DepartmentMoveValidation>

// 순환 참조 검사
checkCircularReference(deptId, newParentId): Promise<boolean>

// 부서의 최대 하위 깊이 계산
getMaxDepthFromDepartment(deptId): Promise<number>

// 하위 부서 개수 계산
getChildDepartmentCount(deptId): Promise<number>

// 부서 경로 업데이트
updateDepartmentPath(deptId): Promise<void>

// 하위 부서들의 경로 일괄 업데이트
updateChildDepartmentsPaths(parentId): Promise<number>

// 부서 이동 실행
moveDepartment(deptId, newParentId, userId): Promise<DepartmentMoveResult>

// 부서 이동 가능 여부 확인
canMoveDepartment(deptId, newParentId): Promise<{...}>
```

### 검증 규칙

1. **순환 참조 검증**
   - ✅ 자기 자신을 부모로 설정 불가
   - ✅ 하위 부서를 부모로 설정 불가
   - ✅ 재귀적으로 상위 부서 체인 확인

2. **최대 레벨 검증**
   - ✅ 새 부모 부서의 레벨이 10 이상이면 거부
   - ✅ 이동 후 하위 부서의 최대 레벨이 10을 초과하면 거부

3. **회사 일치 검증**
   - ✅ 새 부모 부서가 같은 회사에 속해야 함

4. **부서 존재 검증**
   - ✅ 이동하려는 부서가 존재해야 함
   - ✅ 새 부모 부서가 존재해야 함 (null이 아닌 경우)

### 사용 예시

#### 부서를 다른 부서 하위로 이동

```bash
curl -X POST http://localhost:3000/api/org/departments/dept-123/move \
  -H "Content-Type: application/json" \
  -d '{
    "new_parent_id": "parent-456"
  }'
```

#### 부서를 루트로 이동

```bash
curl -X POST http://localhost:3000/api/org/departments/dept-123/move \
  -H "Content-Type: application/json" \
  -d '{
    "new_parent_id": null
  }'
```

#### 이동 가능 여부 미리 확인

```bash
curl http://localhost:3000/api/org/departments/dept-123/move/validate?new_parent_id=parent-456
```

### 성능 고려사항

1. **재귀 업데이트 최적화**
   - 하위 부서가 많은 경우 처리 시간 소요 가능
   - 50개 이상의 하위 부서가 있으면 경고 메시지 표시
   - 개별 업데이트 실패 시에도 전체 프로세스 계속 진행

2. **데이터베이스 함수 활용**
   - 순환 참조 검사는 데이터베이스 함수로 처리
   - 경로 업데이트도 데이터베이스 함수로 처리
   - 네트워크 왕복 최소화

3. **트랜잭션 처리**
   - 부서 이동은 단일 UPDATE 쿼리로 처리
   - 경로 업데이트는 별도 함수로 처리

### 에러 코드

| 코드    | 설명                         |
| ------- | ---------------------------- |
| ORG_004 | 순환 참조 발생               |
| ORG_005 | 최대 레벨 초과               |
| ORG_009 | 부서를 찾을 수 없음          |
| ORG_010 | 상위 부서를 찾을 수 없음     |
| ORG_011 | 잘못된 상위 부서 (다른 회사) |

### 다음 단계

Task 5: 직원 관리 API 구현 (PII 보호)

- 직원 CRUD API
- 역할별 PII 마스킹
- 부서 소속 관리

### 구현 완료 체크리스트

- [x] 순환 참조 방지 알고리즘 구현
- [x] 최대 10레벨 제한 검증
- [x] 부서 경로(dept_path) 자동 업데이트
- [x] 하위 부서들의 레벨 및 경로 일괄 업데이트
- [x] API 엔드포인트 생성
- [x] 검증 엔드포인트 생성
- [x] 서비스 레이어 함수 구현
- [x] 에러 처리 및 표준화
- [x] TypeScript 타입 안정성 확인
- [x] 테스트 파일 생성
- [x] 문서화 완료
