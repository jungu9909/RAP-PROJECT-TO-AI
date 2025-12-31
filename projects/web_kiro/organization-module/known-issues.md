# 조직모듈 알려진 이슈

## TypeScript 타입 에러

### 1. Supabase 관계 쿼리 타입 에러

**파일:**

- `app/api/org/departments/route.ts` (라인 95)
- `app/api/org/departments/[id]/route.ts` (라인 61)

**에러 내용:**

```
Type 'ParserError<"Unable to parse renamed field at `manager:auth.users(id, email)`">'
is not assignable to type 'Department | undefined'
```

**원인:**

Supabase의 관계 쿼리에서 `auth.users` 테이블을 참조할 때 TypeScript 타입 추론이 제대로 작동하지 않음.

**해결 방법:**

1. **임시 해결책**: 타입 단언 사용

```typescript
const { data, error } = await supabase
  .from("org_departments")
  .select(
    `
        *,
        company:org_companies(*),
        manager:auth.users(id, email)
    `
  )
  .eq("id", id)
  .single();

// 타입 단언 추가
const department = data as unknown as Department;
```

2. **권장 해결책**: 별도 쿼리로 분리

```typescript
// 부서 정보 조회
const { data: dept, error: deptError } = await supabase
  .from("org_departments")
  .select("*, company:org_companies(*)")
  .eq("id", id)
  .single();

// 관리자 정보 별도 조회
if (dept?.manager_id) {
  const { data: manager } = await supabase
    .from("auth.users")
    .select("id, email")
    .eq("id", dept.manager_id)
    .single();

  dept.manager = manager;
}
```

3. **최선의 해결책**: 뷰 생성

```sql
-- 부서 상세 정보 뷰 생성
CREATE VIEW org_departments_detail AS
SELECT
    d.*,
    c.company_name,
    u.email as manager_email
FROM org_departments d
LEFT JOIN org_companies c ON d.company_id = c.id
LEFT JOIN auth.users u ON d.manager_id = u.id;
```

**영향:**

- 런타임에는 정상 작동
- TypeScript 컴파일 시 에러 발생
- 개발 경험에만 영향

**우선순위:** 낮음 (기능은 정상 작동)

**해결 예정:** Task 13 (성능 최적화) 단계에서 뷰 생성으로 해결

---

## 참고

이 이슈는 Task 4.1에서 발생한 것으로, Task 4.2 구현과는 무관합니다.
Task 4.2에서 구현한 새로운 API들은 모두 타입 에러가 없습니다:

- ✅ `app/api/org/departments/tree/route.ts`
- ✅ `app/api/org/departments/[id]/move/route.ts`
- ✅ `app/api/org/departments/rebuild-tree/route.ts`
