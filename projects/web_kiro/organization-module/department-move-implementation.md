# 부서 이동 및 검증 로직 구현 문서

## 개요

Task 4.3: 부서 이동 및 검증 로직 구현이 완료되었습니다. 이 문서는 구현된 기능과 사용 방법을 설명합니다.

## 구현 날짜

2025-01-14

## 구현된 기능

### 1. 순환 참조 방지 알고리즘

**데이터베이스 함수:** `check_circular_reference()`

```sql
-- 이미 구현됨 (063_organization_hierarchy_functions.sql)
CREATE OR REPLACE FUNCTION check_circular_reference(
    p_dept_id UUID,
    p_new_parent_id UUID
)
RETURNS BOOLEAN
```

**기능:**

- 부서가 자기 자신을 부모로 설정하는 것을 방지
- 부서가 자신의 하위 부서를 부모로 설정하는 것을 방지
- 재귀 CTE를 사용하여 상위 부서 체인 추적
- 최대 20레벨까지 추적하여 무한 루프 방지

**서비스 레이어:** `lib/organization/department-move-service.ts`

```typescript
export async function checkCircularReference(
  deptId: string,
  newParentId: string
): Promise<boolean>;
```

### 2. 최대 10레벨 제한 검증

**검증 로직:**

1. **직접 레벨 검증**
   - 새 부모 부서의 레벨이 10이면 하위 부서 생성 불가
   - 에러 코드: `DEPARTMENT_MAX_LEVEL_EXCEEDED`

2. **하위 부서 포함 레벨 검증**
   - 이동하려는 부서의 하위 부서 깊이 계산
   - 새 위치에서의 최대 레벨 = 새 부모 레벨 + 1 + 하위 깊이
   - 계산된 최대 레벨이 10을 초과하면 이동 거부

**구현 함수:**

```typescript
// 부서의 최대 하위 깊이 계산
export async function getMaxDepthFromDepartment(
  deptId: string
): Promise<number>;

// 하위 부서 개수 계산
export async function getChildDepartmentCount(deptId: string): Promise<number>;
```

### 3. 부서 경로(dept_path) 자동 업데이트

**데이터베이스 함수:** `update_department_path()`

```sql
-- 이미 구현됨 (063_organization_hierarchy_functions.sql)
CREATE OR REPLACE FUNCTION update_department_path(
    p_dept_id UUID
)
RETURNS VOID
```

**기능:**

- 부서의 전체 경로 재계산 (예: `/ROOT/A001/A001001`)
- 부서 레벨 자동 업데이트
- 재귀 CTE를 사용하여 상위 부서 경로 추적

**서비스 레이어:**

```typescript
export async function updateDepartmentPath(deptId: string): Promise<void>;
```

### 4. 하위 부서들의 레벨 및 경로 일괄 업데이트

**재귀 업데이트 로직:**

```typescript
export async function updateChildDepartmentsPaths(
  parentId: string
): Promise<number>;
```

**동작 방식:**

1. 직접 하위 부서들 조회
2. 각 하위 부서의 경로 업데이트
3. 재귀적으로 하위 부서의 하위 부서들도 업데이트
4. 업데이트된 부서 개수 반환

**에러 처리:**

- 개별 부서 업데이트 실패 시 로그만 남기고 계속 진행
- 전체 프로세스 실패 방지

## API 엔드포인트

### POST /api/org/departments/[id]/move

부서를 새로운 상위 부서로 이동합니다.

**권한:** ORG_ADMIN, ORG_EDITOR

**요청 본문:**

```json
{
  "new_parent_id": "uuid-string" // 또는 null (루트로 이동)
}
```

**응답 (성공):**

```json
{
  "success": true,
  "data": {
    "id": "dept-uuid",
    "company_id": "company-uuid",
    "dept_code": "D001",
    "dept_name": "영업부",
    "parent_id": "new-parent-uuid",
    "dept_level": 2,
    "dept_path": "/ROOT/D001"
    // ... 기타 필드
  }
}
```

**응답 (에러):**

```json
{
  "success": false,
  "error": {
    "message": "순환 참조가 발생합니다",
    "code": "ORG_004",
    "details": {
      "department_id": "dept-uuid",
      "department_name": "영업부",
      "new_parent_id": "parent-uuid",
      "new_parent_name": "마케팅부"
    }
  }
}
```

### GET /api/org/departments/[id]/move/validate

부서 이동 가능 여부를 미리 검증합니다 (실제 이동 없이).

**권한:** ORG_ADMIN, ORG_EDITOR, ORG_VIEWER

**쿼리 파라미터:**

- `new_parent_id`: 새 상위 부서 ID (또는 "null")

**응답:**

```json
{
  "success": true,
  "data": {
    "isValid": true,
    "errors": [],
    "warnings": ["50개의 하위 부서가 함께 이동됩니다"]
  }
}
```

## 검증 규칙

### 1. 순환 참조 검증

**검증 항목:**

- ✅ 자기 자신을 부모로 설정 불가
- ✅ 하위 부서를 부모로 설정 불가
- ✅ 재귀적으로 상위 부서 체인 확인

**에러 메시지:**

> "순환 참조가 발생합니다. 부서는 자신의 하위 부서를 상위 부서로 설정할 수 없습니다"

### 2. 최대 레벨 검증

**검증 항목:**

- ✅ 새 부모 부서의 레벨이 10 이상이면 거부
- ✅ 이동 후 하위 부서의 최대 레벨이 10을 초과하면 거부

**에러 메시지:**

> "최대 부서 계층 레벨(10)을 초과할 수 없습니다"
> "부서 이동 시 하위 부서의 최대 레벨(11)이 허용 범위(10)를 초과합니다"

### 3. 회사 일치 검증

**검증 항목:**

- ✅ 새 부모 부서가 같은 회사에 속해야 함

**에러 메시지:**

> "상위 부서는 같은 회사 내에 있어야 합니다"

### 4. 부서 존재 검증

**검증 항목:**

- ✅ 이동하려는 부서가 존재해야 함
- ✅ 새 부모 부서가 존재해야 함 (null이 아닌 경우)

**에러 메시지:**

> "부서를 찾을 수 없습니다"
> "존재하지 않는 상위 부서입니다"

## 사용 예시

### 예시 1: 부서를 다른 부서 하위로 이동

```bash
curl -X POST http://localhost:3000/api/org/departments/dept-123/move \
  -H "Content-Type: application/json" \
  -d '{
    "new_parent_id": "parent-456"
  }'
```

### 예시 2: 부서를 루트로 이동

```bash
curl -X POST http://localhost:3000/api/org/departments/dept-123/move \
  -H "Content-Type: application/json" \
  -d '{
    "new_parent_id": null
  }'
```

### 예시 3: 이동 가능 여부 미리 확인

```bash
curl http://localhost:3000/api/org/departments/dept-123/move/validate?new_parent_id=parent-456
```

## 서비스 레이어 함수

### validateDepartmentMove()

부서 이동 전 모든 검증 수행

```typescript
export async function validateDepartmentMove(
  deptId: string,
  newParentId: string | null
): Promise<DepartmentMoveValidation>;
```

**반환값:**

```typescript
{
    isValid: boolean;
    errors: string[];
    warnings: string[];
}
```

### moveDepartment()

부서 이동 실행 (검증 + 이동 + 경로 업데이트)

```typescript
export async function moveDepartment(
  deptId: string,
  newParentId: string | null,
  userId: string
): Promise<DepartmentMoveResult>;
```

**반환값:**

```typescript
{
  success: boolean;
  department: Department;
  updatedChildrenCount: number;
}
```

### canMoveDepartment()

부서 이동 가능 여부 확인 (미리보기)

```typescript
export async function canMoveDepartment(
  deptId: string,
  newParentId: string | null
): Promise<{
  canMove: boolean;
  reason?: string;
  newLevel?: number;
  affectedChildrenCount?: number;
}>;
```

## 성능 고려사항

### 1. 재귀 업데이트 최적화

- 하위 부서가 많은 경우 처리 시간이 소요될 수 있음
- 50개 이상의 하위 부서가 있으면 경고 메시지 표시
- 개별 업데이트 실패 시에도 전체 프로세스 계속 진행

### 2. 데이터베이스 함수 활용

- 순환 참조 검사는 데이터베이스 함수로 처리 (성능 최적화)
- 경로 업데이트도 데이터베이스 함수로 처리
- 네트워크 왕복 최소화

### 3. 트랜잭션 처리

- 부서 이동은 단일 UPDATE 쿼리로 처리
- 경로 업데이트는 별도 함수로 처리 (실패 시에도 이동은 완료)

## 에러 코드

| 코드    | 설명                         |
| ------- | ---------------------------- |
| ORG_004 | 순환 참조 발생               |
| ORG_005 | 최대 레벨 초과               |
| ORG_009 | 부서를 찾을 수 없음          |
| ORG_010 | 상위 부서를 찾을 수 없음     |
| ORG_011 | 잘못된 상위 부서 (다른 회사) |

## 테스트

테스트 파일: `lib/organization/__tests__/department-move-service.test.ts`

**테스트 케이스:**

- ✅ 같은 부모로 이동 시 경고 반환
- ✅ 순환 참조 발생 시 에러 반환
- ✅ 최대 레벨 초과 시 에러 반환
- ✅ 다른 회사 부서로 이동 시 에러 반환
- ✅ 정상적인 이동 시 검증 통과

## 다음 단계

Task 5: 직원 관리 API 구현 (PII 보호)

- 직원 CRUD API
- 역할별 PII 마스킹
- 부서 소속 관리

## 참고사항

1. **데이터베이스 트리거**
   - 부서 이동 시 `trigger_update_dept_hierarchy()` 자동 실행
   - 계층 레벨 자동 계산
   - 순환 참조 자동 검사

2. **경로 형식**
   - 루트 부서: `/DEPT_CODE`
   - 하위 부서: `/PARENT_PATH/DEPT_CODE`
   - 예: `/ROOT/A001/A001001`

3. **레벨 계산**
   - 루트 부서: 레벨 1
   - 하위 부서: 부모 레벨 + 1
   - 최대 레벨: 10

## 구현 완료 체크리스트

- [x] 순환 참조 방지 알고리즘 구현
- [x] 최대 10레벨 제한 검증
- [x] 부서 경로(dept_path) 자동 업데이트
- [x] 하위 부서들의 레벨 및 경로 일괄 업데이트
- [x] API 엔드포인트 생성 (POST /api/org/departments/[id]/move)
- [x] 검증 엔드포인트 생성 (GET /api/org/departments/[id]/move/validate)
- [x] 서비스 레이어 함수 구현
- [x] 에러 처리 및 표준화
- [x] TypeScript 타입 안정성 확인
- [x] 테스트 파일 생성
- [x] 문서화 완료
