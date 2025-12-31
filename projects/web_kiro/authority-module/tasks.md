# 권한 모듈 구현 작업 목록

## 개요

본 문서는 권한 모듈의 구현 작업을 단계별로 정의합니다. 각 작업은 테스트 주도 개발(TDD) 방식으로 진행하며, 점진적으로 기능을 구축합니다.

## 작업 목록

- [ ] 1. 데이터베이스 스키마 및 마이그레이션 생성
  - 11개 권한 관리 테이블 생성 (auth_roles, auth_user_roles, auth_permission_objects, auth_permission_actions, auth_role_permissions, auth_sod_matrix, auth_menus, auth_menu_permissions, auth_permission_logs, auth_audit_logs, auth_permission_policies)
  - 계층 구조 자동 업데이트 트리거 구현 (역할, 메뉴)
  - SOD 검증 함수 구현 (check_sod_violation)
  - 만료 권한 자동 비활성화 함수 구현 (auto_expire_user_roles)
  - 인덱스 및 제약조건 설정
  - _요구사항: 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 4.1, 5.1, 6.1, 7.1, 8.1, 9.1_

- [ ] 2. 13개 표준 역할 시드 데이터 생성
  - 시스템 역할 정의 (SEC_ADMIN, SEC_VIEWER, AUDITOR)
  - 예산 역할 정의 (BUD_PREPARER, BUD_CONTROLLER)
  - 승인 역할 정의 (APPR_LINE_MANAGER, APPR_EXECUTIVE)
  - 조직 역할 정의 (ORG_ADMIN, ORG_EDITOR, ORG_VIEWER)
  - 회계 역할 정의 (VCH_ACCOUNTANT, CRD_ADMIN)
  - 프로젝트 역할 정의 (PM_PROJECT)
  - 역할별 도메인 범위, 조직 범위, 보안 설정 구성
  - _요구사항: 1.1, 1.2, 1.5_

- [ ] 3. SOD 매트릭스 시드 데이터 생성
  - CRITICAL 분리 규칙 정의 (BUD_PREPARER ↔ APPR_EXECUTIVE, VCH_ACCOUNTANT ↔ SEC_ADMIN 등)
  - WARNING 분리 규칙 정의 (SEC_VIEWER ↔ BUD_PREPARER 등)
  - 각 규칙별 위반 사유, 자동 차단 설정, 승인 필요 여부 구성
  - _요구사항: 4.1, 4.2, 4.3_

- [ ] 4. 권한 객체 및 작업 시드 데이터 생성
  - 도메인별 권한 객체 정의 (ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT)
  - 각 객체별 작업 정의 (read, write, delete, approve, execute, admin)
  - 리스크 레벨, 레이트 리미트, 승인 필요 여부, 감사 레벨 설정
  - _요구사항: 2.1, 2.2, 2.3, 2.4_

- [ ] 5. 역할-권한 매핑 시드 데이터 생성
  - 13개 역할별 권한 매트릭스 구성
  - 권한 조건 설정 (data_scope, time_restrictions, approval_required)
  - 레이트 리미트 오버라이드, 대량 조회 제한 설정
  - _요구사항: 5.1, 5.2, 5.3, 5.4_

- [ ] 6. 기본 정책 설정 시드 데이터 생성
  - 8개 기본 정책 설정 (MAX_ROLES_PER_USER, SESSION_TIMEOUT_MINUTES, SOD_VALIDATION_ENABLED 등)
  - 정책 카테고리별 분류 (SESSION, SECURITY, SOD, AUDIT, PERFORMANCE)
  - _요구사항: 9.1, 9.2_

- [ ] 7. TypeScript 타입 정의 및 인터페이스 생성
  - 권한 관련 타입 정의 (Role, UserRole, PermissionObject, PermissionAction, RolePermission, SODRule, Menu)
  - API 요청/응답 인터페이스 정의
  - 에러 코드 및 에러 클래스 정의
  - _요구사항: 모든 요구사항_

- [ ] 8. 권한 검증 엔진 핵심 로직 구현
- [ ] 8.1 캐시 관리 기능 구현
  - 캐시 키 생성 로직 (buildCacheKey)
  - 캐시 저장/조회/만료 확인 로직
  - 캐시 무효화 로직 (사용자별, 도메인별)
  - _요구사항: 6.1, 6.9_

- [ ] 8.2 사용자 상태 및 역할 조회 기능 구현
  - 사용자 활성화 상태 확인 (checkUserStatus)
  - 사용자 역할 목록 조회 (getUserRoles)
  - 세션 정보 연동 (lib/auth/session.ts)
  - _요구사항: 6.2_

- [ ] 8.3 도메인 권한 확인 기능 구현
  - 역할-객체-작업 매핑 조회 (checkDomainPermission)
  - Supabase 쿼리 최적화 (조인 최소화)
  - _요구사항: 6.2_

- [ ] 8.4 컨텍스트 기반 제한 검증 구현
  - 조직 범위 검증 (checkOrganizationAccess)
  - 프로젝트 범위 검증 (checkProjectAccess)
  - 데이터 분류 레벨 검증 (checkDataClassificationAccess)
  - _요구사항: 6.3, 6.4, 6.5_

- [ ] 8.5 환경 제한 검증 구현
  - 시간 제한 검증 (time_restrictions)
  - IP 제한 검증 (ip_restrictions)
  - 레이트 리미트 검증
  - _요구사항: 6.6, 6.7, 6.8_

- [ ] 8.6 권한 검증 메인 메서드 통합
  - checkPermission 메서드 구현 (5단계 순차 검증)
  - 성능 측정 및 로깅
  - 에러 처리 및 폴백
  - _요구사항: 6.1, 6.2, 6.8_

- [ ] 9. SOD 검증 엔진 구현
- [ ] 9.1 현재 사용자 역할 조회 기능 구현
  - getCurrentUserRoles 메서드
  - 활성화된 역할만 조회
  - _요구사항: 4.1_

- [ ] 9.2 SOD 매트릭스 검증 기능 구현
  - checkSODMatrix 메서드
  - check_sod_violation 함수 호출
  - 충돌 타입별 분류 (CRITICAL, WARNING, INFORMATIONAL)
  - _요구사항: 4.1, 4.2, 4.3_

- [ ] 9.3 역할 할당 검증 메인 메서드 구현
  - validateRoleAssignment 메서드
  - 최대 역할 수 검증
  - SOD 위반 검증
  - 검증 결과 반환 (valid, violation, message, requiresApproval)
  - _요구사항: 4.1, 4.2, 4.3, 4.4_

- [ ] 9.4 실시간 SOD 모니터링 기능 구현
  - monitorSODCompliance 메서드
  - 전체 사용자 SOD 위반 탐지
  - 조직 리스크 점수 계산
  - 위반 리포트 생성
  - _요구사항: 4.6_

- [ ]\* 9.5 SOD 엔진 단위 테스트 작성
  - CRITICAL 위반 차단 테스트
  - WARNING 위반 승인 필요 테스트
  - 최대 역할 수 초과 테스트
  - _요구사항: 4.1, 4.2, 4.4_

- [ ] 10. 메뉴 필터링 엔진 구현
- [ ] 10.1 사용자 메뉴 조회 기능 구현
  - getUserMenus 메서드
  - 사용자 역할 기반 메뉴 필터링
  - 계층 구조 유지
  - _요구사항: 7.3_

- [ ] 10.2 메뉴 접근 권한 확인 기능 구현
  - checkMenuAccess 메서드
  - 역할 기반 권한 확인
  - 객체-작업 기반 권한 확인
  - permission_mode (ANY/ALL) 처리
  - _요구사항: 7.2, 7.3_

- [ ] 10.3 메뉴 트리 구축 기능 구현
  - buildMenuTree 메서드
  - 계층 구조 재구성
  - 빈 메뉴 그룹 제거 (filterEmptyMenuGroups)
  - _요구사항: 7.3, 7.4_

- [ ] 10.4 개발 중 메뉴 필터링 구현
  - status=DEVELOPMENT 메뉴 처리
  - 개발자 역할 확인
  - _요구사항: 7.6_

- [ ]\* 10.5 메뉴 엔진 단위 테스트 작성
  - 권한 있는 메뉴만 반환 테스트
  - 계층 구조 유지 테스트
  - 빈 메뉴 그룹 제거 테스트
  - _요구사항: 7.3_

- [ ] 11. 감사 로깅 엔진 구현
- [ ] 11.1 권한 검증 로그 기록 기능 구현
  - logPermissionCheck 메서드
  - 배치 큐 관리
  - 리스크 점수 계산 (calculateRiskScore)
  - _요구사항: 8.1, 8.2_

- [ ] 11.2 이상 행위 탐지 기능 구현
  - detectAnomalies 메서드
  - 반복적인 거부 탐지
  - 비정상 시간대 접근 탐지
  - 권한 상승 시도 탐지
  - _요구사항: 8.3_

- [ ] 11.3 권한 변경 감사 로그 기록 기능 구현
  - logAuditChange 메서드
  - 변경 델타 계산 (calculateChangeDelta)
  - 승인 워크플로우 정보 기록
  - _요구사항: 8.4, 8.5_

- [ ] 11.4 배치 로그 처리 기능 구현
  - startBatchProcessor 메서드
  - flushLogs 메서드 (5초 간격 또는 100건 단위)
  - 실패 시 재시도 로직
  - _요구사항: 8.1_

- [ ]\* 11.5 감사 엔진 단위 테스트 작성
  - 로그 기록 테스트
  - 리스크 점수 계산 테스트
  - 이상 행위 탐지 테스트
  - _요구사항: 8.1, 8.2, 8.3_

- [ ] 12. 역할 관리 API 구현
- [ ] 12.1 역할 목록 조회 API 구현
  - GET /api/authority/roles
  - 필터링 (role_type, sod_group, is_active)
  - 페이지네이션
  - _요구사항: 1.1_

- [ ] 12.2 역할 상세 조회 API 구현
  - GET /api/authority/roles/[id]
  - 계층 구조 정보 포함
  - 권한 매트릭스 포함 (선택적)
  - _요구사항: 1.1_

- [ ] 12.3 역할 생성 API 구현
  - POST /api/authority/roles
  - 입력 검증 (Zod 스키마)
  - 역할 코드 중복 검증
  - SOD 그룹, 도메인 범위 유효성 검증
  - 계층 구조 자동 계산 (트리거)
  - _요구사항: 1.2, 1.3_

- [ ] 12.4 역할 수정 API 구현
  - PUT /api/authority/roles/[id]
  - 시스템 역할 수정 방지
  - 변경 감사 로그 기록
  - _요구사항: 1.4_

- [ ] 12.5 역할 삭제 API 구현
  - DELETE /api/authority/roles/[id]
  - 시스템 역할 삭제 방지
  - 사용 중인 역할 삭제 방지
  - 소프트 삭제 (is_active=false)
  - _요구사항: 1.4_

- [ ]\* 12.6 역할 관리 API 통합 테스트 작성
  - CRUD 작업 테스트
  - 권한 검증 테스트
  - 에러 처리 테스트
  - _요구사항: 1.1, 1.2, 1.3, 1.4_

- [ ] 13. 사용자 역할 할당 API 구현
- [ ] 13.1 사용자 역할 목록 조회 API 구현
  - GET /api/authority/user-roles?userId=[userId]
  - 활성화된 역할만 조회
  - 만료 예정 역할 표시
  - _요구사항: 3.1_

- [ ] 13.2 역할 할당 API 구현
  - POST /api/authority/user-roles
  - SOD 검증 (sodEngine.validateRoleAssignment)
  - 조직 범위 제한 설정 (scope_restrictions)
  - 임시 권한 설정 (expires_at)
  - 긴급 권한 처리 (is_emergency_grant)
  - 승인 워크플로우 시작 (approval_status=PENDING)
  - 감사 로그 기록
  - _요구사항: 3.1, 3.2, 3.4, 4.1, 4.2, 4.3_

- [ ] 13.3 역할 해제 API 구현
  - DELETE /api/authority/user-roles/[id]
  - 소프트 삭제 (is_active=false)
  - 감사 로그 기록
  - 권한 캐시 무효화
  - _요구사항: 3.1_

- [ ] 13.4 역할 승인/거부 API 구현
  - POST /api/authority/user-roles/[id]/approve
  - POST /api/authority/user-roles/[id]/reject
  - approval_status 업데이트
  - 승인 시 역할 활성화
  - 감사 로그 기록
  - _요구사항: 3.5_

- [ ]\* 13.5 사용자 역할 할당 API 통합 테스트 작성
  - 역할 할당 테스트
  - SOD 위반 차단 테스트
  - 승인 워크플로우 테스트
  - _요구사항: 3.1, 3.2, 3.5, 4.1_

- [ ] 14. 권한 검증 API 및 미들웨어 구현
- [ ] 14.1 권한 검증 API 구현
  - POST /api/authority/check-permission
  - permissionEngine.checkPermission 호출
  - 검증 결과 반환
  - 감사 로그 기록 (auditEngine.logPermissionCheck)
  - _요구사항: 6.1, 6.2, 6.8, 8.1_

- [ ] 14.2 권한 검증 미들웨어 구현
  - withPermission HOF (Higher-Order Function)
  - API 핸들러 래핑
  - 자동 권한 검증 및 거부 처리
  - _요구사항: 6.1, 6.8_

- [ ] 14.3 권한 데코레이터 구현 (선택적)
  - @RequirePermission 데코레이터
  - 메타데이터 기반 권한 검증
  - _요구사항: 6.1_

- [ ]\* 14.4 권한 검증 API 성능 테스트 작성
  - 10,000건 동시 요청 테스트
  - 평균 응답 시간 50ms 이내 검증
  - 캐시 효율성 테스트
  - _요구사항: 6.1, 11.1_

- [ ] 15. 메뉴 관리 API 구현
- [ ] 15.1 메뉴 목록 조회 API 구현
  - GET /api/authority/menus
  - 계층 구조 반환
  - 필터링 (status, menu_type)
  - _요구사항: 7.1_

- [ ] 15.2 사용자 메뉴 조회 API 구현
  - GET /api/authority/menus/user
  - menuEngine.getUserMenus 호출
  - 권한 기반 필터링
  - _요구사항: 7.3_

- [ ] 15.3 메뉴 생성 API 구현
  - POST /api/authority/menus
  - 입력 검증
  - 계층 구조 자동 계산 (트리거)
  - _요구사항: 7.1_

- [ ] 15.4 메뉴 수정 API 구현
  - PUT /api/authority/menus/[id]
  - 정렬 순서 변경
  - 필요 권한 설정
  - _요구사항: 7.1, 7.2_

- [ ] 15.5 메뉴 삭제 API 구현
  - DELETE /api/authority/menus/[id]
  - 하위 메뉴 확인
  - 소프트 삭제
  - _요구사항: 7.1_

- [ ]\* 15.6 메뉴 관리 API 통합 테스트 작성
  - CRUD 작업 테스트
  - 권한 필터링 테스트
  - 계층 구조 테스트
  - _요구사항: 7.1, 7.3_

- [ ] 16. 감사 로그 조회 API 구현
- [ ] 16.1 권한 검증 로그 조회 API 구현
  - GET /api/authority/audit/permission-logs
  - 필터링 (user_id, domain, result, 기간)
  - 페이지네이션
  - 이상 행위 하이라이트
  - _요구사항: 8.7_

- [ ] 16.2 권한 변경 감사 로그 조회 API 구현
  - GET /api/authority/audit/audit-logs
  - 필터링 (change_type, target_type, changed_by, 기간)
  - 변경 델타 표시
  - _요구사항: 8.4, 8.7_

- [ ] 16.3 감사 로그 내보내기 API 구현
  - GET /api/authority/audit/export
  - CSV, JSON 형식 지원
  - 대용량 데이터 스트리밍
  - _요구사항: 8.7_

- [ ]\* 16.4 감사 로그 API 통합 테스트 작성
  - 로그 조회 테스트
  - 필터링 테스트
  - 내보내기 테스트
  - _요구사항: 8.7_

- [ ] 17. 정책 관리 API 구현
- [ ] 17.1 정책 목록 조회 API 구현
  - GET /api/authority/policies
  - 카테고리별 필터링
  - _요구사항: 9.1_

- [ ] 17.2 정책 값 수정 API 구현
  - PUT /api/authority/policies/[key]
  - 정책 타입별 값 검증
  - 시스템 정책 승인 필요 처리
  - 변경 이력 기록
  - 캐시 무효화
  - _요구사항: 9.2, 9.3, 9.4_

- [ ]\* 17.3 정책 관리 API 통합 테스트 작성
  - 정책 조회 테스트
  - 정책 수정 테스트
  - 캐시 무효화 테스트
  - _요구사항: 9.1, 9.2, 9.4_

- [ ] 18. 역할 관리 UI 구현
- [ ] 18.1 역할 목록 페이지 구현
  - app/authority/roles/page.tsx
  - 역할 목록 테이블 (필터링, 정렬, 페이지네이션)
  - 역할 생성 버튼
  - 역할 수정/삭제 액션
  - _요구사항: 10.1_

- [ ] 18.2 역할 생성/수정 모달 구현
  - components/authority/role-form-modal.tsx
  - React Hook Form + Zod 검증
  - 역할 코드, 역할명, 설명 입력
  - SOD 그룹, 도메인 범위, 조직 범위 선택
  - 보안 설정 (MFA, IP 제한, 시간 제한)
  - _요구사항: 10.1_

- [ ] 18.3 역할 계층 구조 시각화 컴포넌트 구현
  - components/authority/role-hierarchy-tree.tsx
  - 트리 뷰 (react-arborist 또는 유사 라이브러리)
  - 드래그 앤 드롭으로 계층 변경
  - _요구사항: 10.1_

- [ ] 18.4 역할별 권한 매트릭스 컴포넌트 구현
  - components/authority/role-permission-matrix.tsx
  - 행: 역할, 열: 도메인-객체-작업
  - 체크박스로 권한 할당/해제
  - 일괄 권한 할당 기능
  - _요구사항: 10.1_

- [ ] 19. 사용자 역할 할당 UI 구현
- [ ] 19.1 사용자 역할 할당 페이지 구현
  - app/authority/user-roles/page.tsx
  - 사용자 검색 (이름, 이메일, 직원 코드)
  - 사용자별 현재 역할 목록 표시
  - 역할 할당/해제 버튼
  - _요구사항: 10.3_

- [ ] 19.2 역할 할당 모달 구현
  - components/authority/user-role-assign-modal.tsx
  - 역할 선택 (드롭다운)
  - 조직 범위 선택 (조직 트리, 부서 트리, 프로젝트 검색)
  - 임시 권한 설정 (만료 시간)
  - 할당 사유 입력
  - SOD 위반 실시간 검증 및 경고 표시
  - _요구사항: 10.3, 10.4_

- [ ] 19.3 조직 범위 선택 컴포넌트 구현
  - components/authority/organization-scope-selector.tsx
  - 조직 트리 선택기 (다중 선택)
  - 부서 트리 선택기 (다중 선택)
  - 프로젝트 검색 및 선택
  - _요구사항: 10.4_

- [ ] 20. SOD 매트릭스 관리 UI 구현
- [ ] 20.1 SOD 매트릭스 페이지 구현
  - app/authority/sod-matrix/page.tsx
  - 역할 간 충돌 매트릭스 (히트맵)
  - 충돌 타입별 색상 구분
  - 충돌 규칙 추가/수정/삭제
  - _요구사항: 10.5_

- [ ] 20.2 현재 SOD 위반 사용자 목록 컴포넌트 구현
  - components/authority/sod-violations-list.tsx
  - 위반 사용자 목록 표시
  - 위반 상세 정보 (충돌 역할, 심각도)
  - 해결 액션 (역할 해제, 예외 승인)
  - _요구사항: 10.5_

- [ ] 21. 메뉴 관리 UI 구현
- [ ] 21.1 메뉴 관리 페이지 구현
  - app/authority/menus/page.tsx
  - 메뉴 트리 구조 표시
  - 드래그 앤 드롭으로 순서 변경
  - 메뉴 생성/수정/삭제 버튼
  - _요구사항: 10.6_

- [ ] 21.2 메뉴 생성/수정 모달 구현
  - components/authority/menu-form-modal.tsx
  - 메뉴 코드, 메뉴명 (한글/영문), 아이콘, URL 입력
  - 상위 메뉴 선택
  - 메뉴 타입 선택 (MENU, MENU_GROUP, EXTERNAL_LINK)
  - 필요 권한 설정 (역할, 객체-작업)
  - _요구사항: 10.6_

- [ ] 21.3 메뉴 미리보기 컴포넌트 구현
  - components/authority/menu-preview.tsx
  - 역할별 메뉴 미리보기
  - 실제 메뉴 렌더링 시뮬레이션
  - _요구사항: 10.6_

- [ ] 22. 감사 로그 조회 UI 구현
- [ ] 22.1 감사 로그 조회 페이지 구현
  - app/authority/audit-logs/page.tsx
  - 탭: 권한 검증 로그, 권한 변경 로그
  - 필터 옵션 (사용자, 역할, 도메인, 결과, 기간)
  - 로그 테이블 (페이지네이션)
  - _요구사항: 10.7_

- [ ] 22.2 로그 상세 조회 모달 구현
  - components/authority/audit-log-detail-modal.tsx
  - 컨텍스트 정보 표시
  - 변경 델타 표시 (old_data vs new_data)
  - 이상 행위 플래그 하이라이트
  - _요구사항: 10.7_

- [ ] 22.3 로그 내보내기 기능 구현
  - CSV, JSON 다운로드 버튼
  - 대용량 데이터 스트리밍 처리
  - _요구사항: 10.7_

- [ ] 23. 정책 관리 UI 구현
- [ ] 23.1 정책 관리 페이지 구현
  - app/authority/policies/page.tsx
  - 정책 목록 (카테고리별 그룹화)
  - 정책 값 수정 인라인 편집
  - 정책 변경 이력 조회
  - _요구사항: 10.8_

- [ ] 23.2 정책 값 편집 컴포넌트 구현
  - components/authority/policy-value-editor.tsx
  - 정책 타입별 입력 검증 (STRING, INTEGER, BOOLEAN, JSON)
  - 시스템 정책 수정 시 승인 필요 경고
  - _요구사항: 10.8_

- [ ] 24. 동적 메뉴 시스템 통합
- [ ] 24.1 modern-layout.tsx 메뉴 로딩 로직 수정
  - 하드코딩된 menuItems 제거
  - API 호출로 사용자 메뉴 조회 (GET /api/authority/menus/user)
  - 메뉴 상태 관리 (Zustand 또는 TanStack Query)
  - _요구사항: 7.3_

- [ ] 24.2 메뉴 렌더링 로직 수정
  - 동적 메뉴 데이터 기반 렌더링
  - 외부 링크 메뉴 처리 (새 탭 열기)
  - 개발 중 메뉴 표시 (개발자 역할만)
  - _요구사항: 7.3, 7.5, 7.6_

- [ ] 24.3 메뉴 캐싱 및 갱신 로직 구현
  - 메뉴 데이터 캐싱 (5분 TTL)
  - 역할 변경 시 메뉴 갱신
  - _요구사항: 7.3_

- [ ] 25. 권한 검증 미들웨어 통합
- [ ] 25.1 기존 API 라우트에 권한 검증 적용
  - 예산 관리 API (BUD 도메인)
  - 조직 관리 API (ORG 도메인)
  - 기준정보 API (CMN 도메인)
  - _요구사항: 6.1_

- [ ] 25.2 페이지 레벨 권한 검증 구현
  - 페이지 접근 시 권한 확인
  - 권한 없으면 403 페이지로 리다이렉트
  - _요구사항: 6.1_

- [ ] 26. 성능 최적화 및 모니터링
- [ ] 26.1 권한 캐시 최적화
  - 캐시 히트율 모니터링
  - 캐시 크기 제한 (LRU 정책)
  - _요구사항: 11.1, 11.2_

- [ ] 26.2 데이터베이스 쿼리 최적화
  - 인덱스 활용 확인
  - N+1 쿼리 제거
  - 쿼리 실행 계획 분석
  - _요구사항: 11.1_

- [ ] 26.3 감사 로그 파티셔닝 구현
  - 월별 파티션 생성
  - 오래된 파티션 아카이빙
  - _요구사항: 11.4_

- [ ] 26.4 성능 모니터링 대시보드 구현
  - 권한 검증 평균 응답 시간
  - 캐시 히트율
  - SOD 위반 현황
  - 이상 행위 탐지 현황
  - _요구사항: 11.1_

- [ ] 27. 보안 강화
- [ ] 27.1 RLS (Row Level Security) 정책 적용
  - 모든 권한 테이블에 RLS 활성화
  - 역할 기반 데이터 접근 제어
  - _요구사항: 12.1_

- [ ] 27.2 민감 데이터 암호화
  - scope_restrictions, permission_conditions JSONB 필드 암호화
  - 암호화 키 관리
  - _요구사항: 12.3_

- [ ] 27.3 레이트 리미팅 구현
  - 사용자별, 역할별 레이트 리미트
  - 429 Too Many Requests 응답
  - _요구사항: 12.5_

- [ ] 27.4 이상 행위 자동 대응
  - 반복적인 권한 거부 시 계정 잠금
  - 보안 담당자 알림 발송
  - _요구사항: 12.6_

- [ ] 28. 문서화 및 배포 준비
- [ ] 28.1 API 문서 작성
  - OpenAPI (Swagger) 스펙 작성
  - API 엔드포인트 설명
  - 요청/응답 예시
  - _요구사항: 모든 요구사항_

- [ ] 28.2 사용자 가이드 작성
  - 역할 관리 가이드
  - 사용자 역할 할당 가이드
  - SOD 매트릭스 관리 가이드
  - 메뉴 관리 가이드
  - _요구사항: 모든 요구사항_

- [ ] 28.3 배포 스크립트 작성
  - 데이터베이스 마이그레이션 스크립트
  - 시드 데이터 스크립트
  - 롤백 스크립트
  - _요구사항: 모든 요구사항_

- [ ] 28.4 모니터링 및 알림 설정
  - 권한 검증 실패율 알림
  - SOD 위반 알림
  - 이상 행위 탐지 알림
  - 시스템 오류 알림
  - _요구사항: 12.5_

---

## 작업 순서 권장사항

1. **Phase 1 (기반 구축)**: Task 1-7 (데이터베이스, 타입 정의)
2. **Phase 2 (핵심 엔진)**: Task 8-11 (권한 검증, SOD, 메뉴, 감사)
3. **Phase 3 (API 구현)**: Task 12-17 (역할, 사용자 역할, 권한 검증, 메뉴, 감사, 정책 API)
4. **Phase 4 (UI 구현)**: Task 18-24 (관리 UI, 동적 메뉴 통합)
5. **Phase 5 (통합 및 최적화)**: Task 25-27 (권한 검증 통합, 성능 최적화, 보안 강화)
6. **Phase 6 (배포 준비)**: Task 28 (문서화, 배포 스크립트)

## 테스트 전략

- 단위 테스트: 각 서비스 클래스 및 함수
- 통합 테스트: API 엔드포인트 및 워크플로우
- 성능 테스트: 권한 검증 응답 시간, 동시 요청 처리
- 보안 테스트: SQL 인젝션, XSS, CSRF, 권한 우회 시도

---

**작성일:** 2025-01-14  
**작성자:** Kiro AI Assistant  
**버전:** 1.0.0
