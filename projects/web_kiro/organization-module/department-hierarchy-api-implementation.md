# 부서 계층 구조 API 구현 완료

## 개요

Task 4.2 "부서 계층 구조 API 구현"이 완료되었습니다. 이 문서는 구현된 API 엔드포인트와 사용 방법을 설명합니다.

## 구현된 API 엔드포인트

### 1. GET /api/org/departments/tree

부서 계층 구조를 트리 형태로 조회합니다.

**파일 위치:** `app/api/org/departments/tree/route.ts`

**권한:** ORG_ADMIN, ORG_EDITOR, ORG_VIEWER

**요청 파라미터:**

```typescript
{
  company_id: string;      // 필수: 회사 ID
  parent_id?: string;      // 선택: 특정 부서의 하위만 조회
  max_level?: number;      // 선택: 최대 조회 레벨 (기본값: 10)
}
```

**응답 예시:**

```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "company_id": "uuid",
      "dept_code": "D001",
      "dept_name": "경영지원본부",
      "parent_id": null,
      "dept_level": 1,
      "dept_path": "/D001",
      "sort_order": 0,
      "manager_id": "uuid",
      "is_active": true,
      "full_path": "경영지원본부",
      "depth": 1
    },
    {
      "id": "uuid",
      "company_id": "uuid",
      "dept_code": "D001001",
      "dept_name": "인사팀",
      "parent_id": "uuid",
      "dept_level": 2,
      "dept_path": "/D001/D001001",
      "sort_order": 0,
      "manager_id": "uuid",
      "is_active": true,
      "full_path": "경영지원본부 > 인사팀",
      "depth": 2
    }
  ]
}
```

**사용 예시:**

```typescript
// 회사의 전체 부서 계층 조회
const response = await fetch(
  `/api/org/departments/tree?company_id=${companyId}`
);

// 특정 부서의 하위 부서만 조회
const response = await fetch(
  `/api/org/departments/tree?company_id=${companyId}&parent_id=${parentId}`
);

// 최대 3레벨까지만 조회
const response = await fetch(
  `/api/org/departments/tree?company_id=${companyId}&max_level=3`
);
```

**특징:**

- 재귀 CTE를 활용한 효율적인 계층 구조 조회
- `full_path` 필드로 전체 경로 표시 (예: "본부 > 팀 > 파트")
- `depth` 필드로 현재 노드의 깊이 확인
- 활성 부서만 조회 (`is_active = true`)

---

### 2. POST /api/org/departments/[id]/move

부서를 다른 상위 부서로 이동합니다.

**파일 위치:** `app/api/org/departments/[id]/move/route.ts`

**권한:** ORG_ADMIN, ORG_EDITOR

**요청 본문:**

```typescript
{
  new_parent_id: string | null;  // 새 상위 부서 ID (null이면 루트로 이동)
  preview?: boolean;             // true면 미리보기만 수행 (기본값: false)
}
```

**응답 예시 (실제 이동):**

```json
{
  "success": true,
  "data": {
    "success": true,
    "department": {
      "id": "uuid",
      "dept_code": "D002",
      "dept_name": "재무팀",
      "parent_id": "new-parent-uuid",
      "dept_level": 2,
      "dept_path": "/D001/D002"
    },
    "updatedChildrenCount": 5
  }
}
```

**응답 예시 (미리보기):**

```json
{
  "success": true,
  "data": {
    "canMove": true,
    "newLevel": 2,
    "affectedChildrenCount": 5
  }
}
```

**사용 예시:**

```typescript
// 미리보기: 이동 가능 여부 확인
const previewResponse = await fetch(`/api/org/departments/${deptId}/move`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    new_parent_id: newParentId,
    preview: true,
  }),
});

// 실제 이동 실행
const moveResponse = await fetch(`/api/org/departments/${deptId}/move`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    new_parent_id: newParentId,
  }),
});

// 루트로 이동 (최상위 부서로 만들기)
const moveToRootResponse = await fetch(`/api/org/departments/${deptId}/move`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    new_parent_id: null,
  }),
});
```

**검증 사항:**

1. **순환 참조 방지**: 부서를 자신의 하위 부서로 이동할 수 없음
2. **최대 레벨 제한**: 이동 후 10레벨을 초과할 수 없음
3. **같은 회사 내**: 상위 부서는 같은 회사 내에 있어야 함
4. **하위 부서 레벨 검증**: 하위 부서들도 10레벨을 초과하지 않아야 함

**자동 처리:**

- 부서 경로(`dept_path`) 자동 업데이트
- 부서 레벨(`dept_level`) 자동 재계산
- 모든 하위 부서의 경로 및 레벨 일괄 업데이트

---

### 3. PUT /api/org/departments/rebuild-tree

부서 계층 구조를 재구성합니다 (경로 및 레벨 일괄 업데이트).

**파일 위치:** `app/api/org/departments/rebuild-tree/route.ts`

**권한:** ORG_ADMIN (관리자만 가능)

**요청 본문:**

```typescript
{
  company_id?: string;      // 선택: 특정 회사만 재구성
  department_id?: string;   // 선택: 특정 부서와 하위만 재구성
}
```

**응답 예시:**

```json
{
  "success": true,
  "data": {
    "success": true,
    "updatedCount": 45,
    "errors": [],
    "message": "45개 부서의 계층 구조가 재구성되었습니다"
  }
}
```

**응답 예시 (일부 실패):**

```json
{
  "success": true,
  "data": {
    "success": false,
    "updatedCount": 43,
    "errors": [
      {
        "id": "uuid-1",
        "error": "순환 참조 감지"
      },
      {
        "id": "uuid-2",
        "error": "상위 부서를 찾을 수 없음"
      }
    ],
    "message": "43개 부서 재구성 완료, 2개 실패"
  }
}
```

**사용 예시:**

```typescript
// 전체 부서 계층 재구성
const rebuildAllResponse = await fetch(`/api/org/departments/rebuild-tree`, {
  method: "PUT",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({}),
});

// 특정 회사의 부서만 재구성
const rebuildCompanyResponse = await fetch(
  `/api/org/departments/rebuild-tree`,
  {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      company_id: companyId,
    }),
  }
);

// 특정 부서와 하위 부서만 재구성
const rebuildDeptResponse = await fetch(`/api/org/departments/rebuild-tree`, {
  method: "PUT",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    department_id: deptId,
  }),
});
```

**사용 시나리오:**

1. **데이터 마이그레이션 후**: 대량의 부서 데이터를 가져온 후 경로 재계산
2. **데이터 정합성 복구**: 수동 데이터 수정으로 인한 불일치 해결
3. **정기 유지보수**: 주기적인 데이터 정합성 검증 및 복구

---

## 데이터베이스 함수 활용

구현된 API는 다음 데이터베이스 함수들을 활용합니다:

### 1. get_department_hierarchy()

```sql
get_department_hierarchy(
    p_company_id UUID,
    p_parent_id UUID,
    p_max_level INTEGER
)
```

- 재귀 CTE를 활용한 효율적인 계층 구조 조회
- `full_path`와 `depth` 자동 계산

### 2. check_circular_reference()

```sql
check_circular_reference(
    p_dept_id UUID,
    p_new_parent_id UUID
)
```

- 순환 참조 검사
- 부서 이동 전 필수 검증

### 3. update_department_path()

```sql
update_department_path(
    p_dept_id UUID
)
```

- 부서 경로 자동 업데이트
- 레벨 자동 재계산

---

## 에러 처리

### 에러 코드

```typescript
COMPANY_NOT_FOUND: "회사를 찾을 수 없습니다";
DEPARTMENT_NOT_FOUND: "부서를 찾을 수 없습니다";
DEPARTMENT_CIRCULAR_REFERENCE: "순환 참조가 발생합니다";
DEPARTMENT_MAX_LEVEL_EXCEEDED: "최대 부서 계층 레벨(10)을 초과할 수 없습니다";
INVALID_PARENT_DEPARTMENT: "유효하지 않은 상위 부서입니다";
```

### 에러 응답 예시

```json
{
  "success": false,
  "error": {
    "message": "순환 참조가 발생합니다. 부서는 자신의 하위 부서를 상위 부서로 설정할 수 없습니다",
    "code": "ORG_002",
    "details": {
      "errors": ["순환 참조 감지"],
      "warnings": []
    }
  }
}
```

---

## 성능 최적화

### 1. 데이터베이스 레벨

- 재귀 CTE 활용으로 효율적인 계층 조회
- 인덱스 활용: `company_id`, `parent_id`, `dept_level`
- 최대 레벨 제한으로 무한 루프 방지

### 2. API 레벨

- 필요한 데이터만 조회 (활성 부서만)
- 미리보기 모드로 불필요한 업데이트 방지
- 배치 업데이트로 트랜잭션 최소화

---

## 테스트

테스트 파일: `tests/organization/department-hierarchy-api.test.ts`

### 테스트 시나리오

1. **계층 구조 조회**
   - 회사별 전체 계층 조회
   - 특정 부서의 하위만 조회
   - 최대 레벨 제한 적용

2. **부서 이동**
   - 정상 이동
   - 순환 참조 방지
   - 최대 레벨 초과 방지
   - 미리보기 모드

3. **계층 구조 재구성**
   - 전체 재구성
   - 회사별 재구성
   - 부서별 재구성

---

## 다음 단계

Task 4.2가 완료되었으므로, Task 4 "부서 관리 API 구현 (계층 구조 포함)"의 모든 하위 태스크가 완료되었습니다:

- [x] 4.1 부서 기본 CRUD API 구현
- [x] 4.2 부서 계층 구조 API 구현
- [x] 4.3 부서 이동 및 검증 로직 구현

이제 다음 태스크로 진행할 수 있습니다:

- Task 6: 새로운 공통 컴포넌트 개발
- Task 7: 회사 관리 페이지 구현
- Task 8: 부서 관리 페이지 구현

---

## 참고 문서

- 요구사항: `.kiro/specs/organization-module/requirements.md` (요구사항 2.1-2.5)
- 설계: `.kiro/specs/organization-module/design.md`
- 데이터베이스 함수: `supabase/migrations/063_organization_hierarchy_functions.sql`
- 부서 이동 서비스: `lib/organization/department-move-service.ts`
