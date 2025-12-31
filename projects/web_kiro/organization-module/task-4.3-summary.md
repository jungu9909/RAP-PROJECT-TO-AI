# Task 4.3 구현 요약

## 완료된 작업

Task 4.3: 부서 이동 및 검증 로직 구현이 성공적으로 완료되었습니다.

## 구현된 파일

### 1. API 엔드포인트

- **`app/api/org/departments/[id]/move/route.ts`**
  - POST: 부서 이동 실행
  - GET: 부서 이동 가능 여부 검증 (미리보기)

### 2. 서비스 레이어

- **`lib/organization/department-move-service.ts`**
  - 부서 이동 비즈니스 로직
  - 검증 함수들
  - 경로 업데이트 함수들

### 3. 테스트

- **`lib/organization/__tests__/department-move-service.test.ts`**
  - 단위 테스트 구조 생성

### 4. 문서

- **`.kiro/specs/organization-module/department-move-implementation.md`**
  - 상세 구현 문서
  - API 사용 예시
  - 검증 규칙 설명

## 핵심 기능

### ✅ 1. 순환 참조 방지 알고리즘

- 데이터베이스 함수 `check_circular_reference()` 활용
- 자기 자신을 부모로 설정 방지
- 하위 부서를 부모로 설정 방지
- 재귀 CTE로 상위 부서 체인 추적

### ✅ 2. 최대 10레벨 제한 검증

- 새 부모 부서의 레벨 검사
- 이동 후 하위 부서의 최대 레벨 계산
- 계산된 최대 레벨이 10을 초과하면 이동 거부

### ✅ 3. 부서 경로(dept_path) 자동 업데이트

- 데이터베이스 함수 `update_department_path()` 활용
- 부서의 전체 경로 재계산
- 부서 레벨 자동 업데이트

### ✅ 4. 하위 부서들의 레벨 및 경로 일괄 업데이트

- 재귀 함수로 모든 하위 부서 업데이트
- 업데이트된 부서 개수 반환
- 개별 실패 시에도 전체 프로세스 계속 진행

## API 사용 예시

### 부서 이동

```bash
POST /api/org/departments/{id}/move
{
  "new_parent_id": "parent-uuid" // 또는 null
}
```

### 이동 가능 여부 확인

```bash
GET /api/org/departments/{id}/move/validate?new_parent_id=parent-uuid
```

## 검증 규칙

1. ✅ 순환 참조 방지
2. ✅ 최대 10레벨 제한
3. ✅ 같은 회사 내 부서만 이동 가능
4. ✅ 부서 존재 확인

## 에러 처리

- `ORG_004`: 순환 참조 발생
- `ORG_005`: 최대 레벨 초과
- `ORG_009`: 부서를 찾을 수 없음
- `ORG_010`: 상위 부서를 찾을 수 없음
- `ORG_011`: 잘못된 상위 부서

## 성능 최적화

- 데이터베이스 함수 활용으로 네트워크 왕복 최소화
- 50개 이상의 하위 부서가 있으면 경고 메시지 표시
- 개별 업데이트 실패 시에도 전체 프로세스 계속 진행

## 요구사항 충족

- ✅ 요구사항 2.2: 순환 참조 방지
- ✅ 요구사항 2.3: 최대 10레벨 제한
- ✅ 요구사항 2.4: 부서 경로 자동 업데이트

## 다음 단계

Task 5: 직원 관리 API 구현 (PII 보호)
