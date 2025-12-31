# 공통코드 시드 추가 사항 (조직 모듈)

다음 코드 그룹을 공통코드 테이블(`cmn_common_codes`)에 시드했습니다.

- SECURITY_LEVEL: PUBLIC, INTERNAL, CONFIDENTIAL
- DATA_CLASSIFICATION: NORMAL, SENSITIVE, RESTRICTED
- ORG_PERMISSION_LEVEL: VIEWER, EDITOR, ADMIN
- ORG_SCOPE_TYPE: COMPANY, DEPARTMENT, EMPLOYEE
- ORG_CHANGE_TYPE: CREATE, UPDATE, DELETE, MOVE
- ORG_ENTITY_TYPE: COMPANY, DEPARTMENT, EMPLOYEE
- ORG_APPROVAL_STATUS: PENDING, APPROVED, REJECTED, CANCELLED

마이그레이션 파일: `supabase/migrations/065_org_common_codes_seed.sql`

> 참고: 기존 `019_common_codes_seed_data.sql`은 수정하지 않고, 조직 모듈 전용 공통코드는 별도 마이그레이션(065)로 추가했습니다.
