# 권한 모듈 요구사항 문서

## 소개

본 문서는 GSITM 예산 관리 시스템의 권한 모듈(Authority Module) 요구사항을 정의합니다. 권한 모듈은 기존 조직 모듈의 세션 인증 시스템을 기반으로 체계적인 역할 기반 접근 제어(RBAC), 직무 분리(SOD), 동적 메뉴 관리, 권한 감사 기능을 제공합니다.

### 기존 시스템 연동

- **조직 모듈**: 쿠키 기반 세션 인증 (`lib/auth/session.ts`)
- **조직 범위 권한**: `org_user_scopes` 테이블 활용
- **기존 역할**: `ORG_ADMIN`, `ORG_EDITOR`, `ORG_VIEWER`, `HR_MANAGER`, `AUDITOR`

### 핵심 목표

1. 13개 표준 역할 기반 RBAC 시스템 구축
2. SOD(Separation of Duties) 자동 검증
3. 데이터베이스 기반 동적 메뉴 관리
4. 실시간 권한 검증 엔진 (< 50ms)
5. 완전한 권한 감사 추적

## 요구사항

### 요구사항 1: 역할 관리 시스템

**사용자 스토리:** 시스템 관리자로서, 13개 표준 역할을 정의하고 관리하여 조직의 권한 체계를 구축하고 싶습니다.

#### 수락 기준

1. WHEN 시스템 관리자가 역할 관리 화면에 접근하면 THEN 시스템은 13개 표준 역할 목록을 표시해야 합니다
   - 역할 코드, 역할명, 역할 설명, SOD 그룹, 도메인 범위, 조직 범위
   - 역할 타입: SYSTEM(시스템 역할), BUSINESS(업무 역할)

2. WHEN 시스템 관리자가 새로운 역할을 생성하면 THEN 시스템은 다음을 검증해야 합니다
   - 역할 코드 중복 검증
   - SOD 그룹 유효성 검증 (VIEWER, PREPARER, CONTROLLER, APPROVER, ACCOUNTANT, ADMIN, AUDITOR, PROJECT)
   - 도메인 범위 유효성 검증 (ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT)
   - 조직 범위 유효성 검증 (GLOBAL, COMPANY, DEPARTMENT, PROJECT, SELF)

3. WHEN 역할에 계층 구조가 설정되면 THEN 시스템은 자동으로 역할 경로(role_path)와 레벨(role_level)을 계산해야 합니다
   - 최대 5단계 계층 지원
   - 순환 참조 방지

4. WHEN 시스템 역할(is_system_role=true)을 수정하려고 하면 THEN 시스템은 수정을 거부해야 합니다
   - 시스템 역할은 삭제 불가
   - 시스템 역할의 핵심 속성 변경 불가

5. WHEN 역할에 보안 설정을 구성하면 THEN 시스템은 다음을 저장해야 합니다
   - 최대 세션 시간 (max_session_hours)
   - MFA 필수 여부 (require_mfa)
   - IP 제한 (ip_restrictions JSONB)
   - 시간 제한 (time_restrictions JSONB)

### 요구사항 2: 권한 객체 및 작업 관리

**사용자 스토리:** 시스템 관리자로서, 도메인별 리소스(권한 객체)와 작업(액션)을 정의하여 세밀한 권한 제어를 하고 싶습니다.

#### 수락 기준

1. WHEN 시스템 관리자가 권한 객체를 생성하면 THEN 시스템은 다음 정보를 저장해야 합니다
   - 객체 코드, 객체명, 설명
   - 도메인 (ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT)
   - 객체 타입 (API, SCREEN, DATA, FUNCTION, REPORT)
   - 모듈명
   - 보안 분류 (PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED)
   - PII 레벨 (NONE, LOW, MEDIUM, HIGH)

2. WHEN 권한 객체에 계층 구조가 설정되면 THEN 시스템은 자동으로 객체 경로(object_path)를 계산해야 합니다
   - API 그룹 > API 엔드포인트 계층 지원

3. WHEN 권한 객체에 대한 작업을 정의하면 THEN 시스템은 다음을 저장해야 합니다
   - 작업 코드, 작업명, 설명
   - 작업 타입 (read, write, delete, approve, execute, admin)
   - 리스크 레벨 (LOW, MEDIUM, HIGH, CRITICAL)
   - 레이트 리미트 (rate_limit_per_hour)
   - 승인 필요 여부 (requires_approval)
   - MFA 필요 여부 (requires_mfa)
   - 감사 레벨 (NONE, BASIC, DETAILED, FULL)

4. WHEN 고위험 작업(risk_level=HIGH/CRITICAL)이 정의되면 THEN 시스템은 자동으로 승인 필요 플래그를 설정해야 합니다

5. WHEN 권한 객체가 삭제되면 THEN 시스템은 관련된 모든 작업과 역할 권한 매핑을 CASCADE 삭제해야 합니다

### 요구사항 3: 사용자 역할 할당 및 범위 제한

**사용자 스토리:** 조직 관리자로서, 사용자에게 역할을 할당하고 조직/프로젝트 범위를 제한하여 적절한 권한을 부여하고 싶습니다.

#### 수락 기준

1. WHEN 조직 관리자가 사용자에게 역할을 할당하면 THEN 시스템은 다음을 기록해야 합니다
   - 할당자 (granted_by)
   - 할당 시간 (granted_at)
   - 할당 사유 (assignment_reason)
   - 만료 시간 (expires_at, 선택적)

2. WHEN 역할 할당 시 조직 범위를 제한하면 THEN 시스템은 scope_restrictions JSONB에 다음을 저장해야 합니다
   - organization_ids: 접근 가능한 조직 ID 배열
   - department_ids: 접근 가능한 부서 ID 배열
   - project_codes: 접근 가능한 프로젝트 코드 배열
   - data_filters: 추가 데이터 필터 (예: budget_year)

3. WHEN 임시 권한(expires_at 설정)이 만료되면 THEN 시스템은 자동으로 해당 역할을 비활성화해야 합니다
   - 매분 실행되는 배치 작업으로 만료 권한 정리
   - auto_revoke_at 시간 도달 시에도 자동 비활성화

4. WHEN 긴급 권한(is_emergency_grant=true)이 부여되면 THEN 시스템은 다음을 수행해야 합니다
   - 자동 만료 시간 설정 (정책에 따라 최대 4시간)
   - 감사 로그에 긴급 권한 부여 기록
   - 승인자에게 알림 발송

5. WHEN 역할 할당이 승인 필요(approval_status=PENDING)로 생성되면 THEN 시스템은 승인 워크플로우를 시작해야 합니다
   - 승인자에게 알림 발송
   - 승인/거부 시 상태 업데이트
   - 승인 시 역할 활성화

### 요구사항 4: SOD (Separation of Duties) 검증

**사용자 스토리:** 보안 관리자로서, 직무 분리 원칙을 자동으로 검증하여 권한 충돌을 방지하고 싶습니다.

#### 수락 기준

1. WHEN 사용자에게 새로운 역할을 할당하려고 하면 THEN 시스템은 SOD 매트릭스를 검증해야 합니다
   - 기존 역할과 신규 역할 간 충돌 확인
   - 충돌 타입: CRITICAL(차단), WARNING(경고), INFORMATIONAL(정보)

2. WHEN CRITICAL SOD 위반이 감지되면 THEN 시스템은 역할 할당을 자동으로 차단해야 합니다
   - 예: BUD_PREPARER + APPR_EXECUTIVE 동시 보유 불가
   - 예: VCH_ACCOUNTANT + SEC_ADMIN 동시 보유 불가
   - 차단 사유를 사용자에게 명확히 표시

3. WHEN WARNING SOD 위반이 감지되면 THEN 시스템은 승인 필요 상태로 전환해야 합니다
   - 예: SEC_VIEWER + BUD_PREPARER 조합
   - 승인자에게 경고 메시지와 함께 승인 요청

4. WHEN 사용자가 최대 역할 수(기본 2개)를 초과하려고 하면 THEN 시스템은 할당을 거부해야 합니다
   - 정책 설정(auth_permission_policies)에서 최대 역할 수 조정 가능

5. WHEN 긴급 상황으로 SOD 위반을 허용해야 하면 THEN 시스템은 다음을 수행해야 합니다
   - emergency_override 플래그 설정
   - 최대 허용 기간 제한 (max_override_duration)
   - 감사 로그에 상세 기록
   - 정기적인 검토 알림

6. WHEN SOD 규칙이 변경되면 THEN 시스템은 기존 역할 할당을 재검증해야 합니다
   - 새로운 위반 사항 탐지
   - 관리자에게 위반 목록 리포트 제공

### 요구사항 5: 역할-권한 매핑 관리

**사용자 스토리:** 시스템 관리자로서, 역할에 권한을 할당하고 조건부 권한을 설정하여 유연한 권한 체계를 구축하고 싶습니다.

#### 수락 기준

1. WHEN 역할에 권한을 할당하면 THEN 시스템은 역할-객체-작업 조합을 저장해야 합니다
   - role_id, object_id, action_id 조합의 유일성 보장

2. WHEN 권한에 조건을 설정하면 THEN 시스템은 permission_conditions JSONB에 다음을 저장해야 합니다
   - data_scope: 데이터 범위 (own_organization, own_department, own_data)
   - time_restrictions: 시간 제한 (business_hours, allowed_days)
   - approval_required: 승인 필요 여부
   - delegation_allowed: 위임 허용 여부

3. WHEN 역할에 레이트 리미트 오버라이드를 설정하면 THEN 시스템은 기본 레이트 리미트 대신 역할별 제한을 적용해야 합니다

4. WHEN 역할에 대량 조회 제한(max_records_per_query)을 설정하면 THEN 시스템은 쿼리 결과 수를 제한해야 합니다

5. WHEN 상위 역할에서 권한이 상속되면 THEN 시스템은 inherited_from_parent 플래그를 설정해야 합니다
   - 상속된 권한은 하위 역할에서 직접 수정 불가
   - 상위 역할 권한 변경 시 자동 반영

6. WHEN 권한 위임이 허용된 역할이면 THEN 사용자는 자신의 권한을 다른 사용자에게 임시로 위임할 수 있어야 합니다
   - 위임 기간 제한
   - 위임 사실 감사 로그 기록

### 요구사항 6: 실시간 권한 검증 엔진

**사용자 스토리:** 개발자로서, API 요청 시 사용자의 권한을 실시간으로 검증하여 보안을 강화하고 싶습니다.

#### 수락 기준

1. WHEN API 요청이 들어오면 THEN 시스템은 50ms 이내에 권한 검증을 완료해야 합니다
   - 캐시 활용으로 성능 최적화 (5분 TTL)
   - 캐시 키: user_id + domain + resource + action + context

2. WHEN 권한 검증을 수행하면 THEN 시스템은 다음 단계를 순차적으로 실행해야 합니다
   1. 사용자 활성화 상태 확인 (5ms 목표)
   2. 역할 기반 권한 확인 (15ms 목표)
   3. 컨텍스트 기반 제한 확인 (15ms 목표)
   4. 시간/IP 제한 확인 (5ms 목표)
   5. 레이트 리미트 확인 (5ms 목표)

3. WHEN 조직 범위 제한이 설정된 역할이면 THEN 시스템은 요청 컨텍스트의 조직 ID를 검증해야 합니다
   - scope_restrictions의 organization_ids와 비교
   - scope_restrictions의 department_ids와 비교
   - 계층적 권한 상속 확인 (상위 부서 권한 → 하위 부서 접근 가능)

4. WHEN 프로젝트 범위 제한이 설정된 역할이면 THEN 시스템은 요청 컨텍스트의 프로젝트 코드를 검증해야 합니다

5. WHEN 데이터 분류 레벨 제한이 있으면 THEN 시스템은 사용자 역할의 최대 접근 가능 분류 레벨을 확인해야 합니다
   - PUBLIC < INTERNAL < CONFIDENTIAL < RESTRICTED

6. WHEN 시간 제한이 설정된 역할이면 THEN 시스템은 현재 시간이 허용 시간대인지 확인해야 합니다
   - business_hours: 업무 시간만 허용
   - allowed_days: 허용된 요일만 허용

7. WHEN IP 제한이 설정된 역할이면 THEN 시스템은 요청 IP가 허용 목록에 있는지 확인해야 합니다

8. WHEN 권한 검증이 실패하면 THEN 시스템은 명확한 거부 사유를 반환해야 합니다
   - USER_INACTIVE: 사용자 비활성화
   - INSUFFICIENT_PERMISSIONS: 권한 부족
   - ORGANIZATION_ACCESS_DENIED: 조직 접근 거부
   - PROJECT_ACCESS_DENIED: 프로젝트 접근 거부
   - DATA_CLASSIFICATION_DENIED: 데이터 분류 레벨 거부
   - TIME_RESTRICTION_VIOLATED: 시간 제한 위반
   - IP_RESTRICTION_VIOLATED: IP 제한 위반
   - RATE_LIMIT_EXCEEDED: 레이트 리미트 초과

9. WHEN 권한 검증 결과가 캐시되면 THEN 시스템은 다음 이벤트 발생 시 캐시를 무효화해야 합니다
   - 사용자 역할 변경
   - 역할 권한 변경
   - 사용자 비활성화
   - 권한 정책 변경

### 요구사항 7: 동적 메뉴 관리 시스템

**사용자 스토리:** 사용자로서, 내가 가진 권한에 따라 접근 가능한 메뉴만 표시되어 혼란을 줄이고 싶습니다.

#### 수락 기준

1. WHEN 시스템 관리자가 메뉴를 생성하면 THEN 시스템은 다음 정보를 저장해야 합니다
   - 메뉴 코드, 메뉴명 (한글/영문), 아이콘, URL
   - 상위 메뉴 (계층 구조)
   - 정렬 순서
   - 메뉴 타입 (MENU, MENU_GROUP, EXTERNAL_LINK)
   - 활성화 여부

2. WHEN 메뉴에 필요 권한을 설정하면 THEN 시스템은 다음을 저장해야 합니다
   - 필요한 역할 목록 (required_roles)
   - 필요한 권한 객체-작업 조합 (required_permissions)
   - 권한 검증 모드 (ANY: 하나라도 만족, ALL: 모두 만족)

3. WHEN 사용자가 로그인하면 THEN 시스템은 사용자의 역할과 권한에 따라 접근 가능한 메뉴 목록을 반환해야 합니다
   - 계층 구조 유지
   - 비활성화된 메뉴 제외
   - 권한 없는 메뉴 제외
   - 하위 메뉴가 모두 권한 없으면 상위 메뉴도 제외

4. WHEN 메뉴 구조가 변경되면 THEN 시스템은 자동으로 메뉴 경로(menu_path)를 업데이트해야 합니다

5. WHEN 외부 링크 메뉴(EXTERNAL_LINK)가 클릭되면 THEN 시스템은 새 탭에서 URL을 열어야 합니다

6. WHEN 개발 중인 메뉴(status=DEVELOPMENT)가 있으면 THEN 시스템은 개발자 역할에게만 표시해야 합니다

### 요구사항 8: 권한 감사 로깅

**사용자 스토리:** 감사자로서, 모든 권한 검증 및 변경 이력을 추적하여 보안 감사를 수행하고 싶습니다.

#### 수락 기준

1. WHEN 권한 검증이 수행되면 THEN 시스템은 auth_permission_logs에 다음을 기록해야 합니다
   - 요청 ID (request_id)
   - 사용자 ID 및 역할 목록
   - 도메인, 객체 코드, 작업 코드
   - 검증 결과 (GRANTED, DENIED, ERROR)
   - 거부 사유 (denial_reason)
   - 처리 시간 (processing_time_ms)
   - 컨텍스트 정보 (IP, User-Agent, 세션 ID, 조직 ID, 부서 ID, 프로젝트 코드)

2. WHEN 권한 검증이 거부되면 THEN 시스템은 리스크 점수(risk_score)를 계산해야 합니다
   - 반복적인 거부: 높은 점수
   - 고위험 리소스 접근 시도: 높은 점수
   - 비정상 시간대 접근: 중간 점수

3. WHEN 이상 행위가 감지되면 THEN 시스템은 anomaly_flags JSONB에 다음을 기록해야 합니다
   - 이상 유형 (repeated_denial, unusual_time, unusual_location, privilege_escalation)
   - 이상 점수
   - 탐지 시간

4. WHEN 역할 할당/해제가 발생하면 THEN 시스템은 auth_audit_logs에 다음을 기록해야 합니다
   - 변경 타입 (ROLE_ASSIGN, ROLE_REVOKE, ROLE_UPDATE)
   - 대상 타입 (USER, ROLE, PERMISSION, SOD_RULE, SYSTEM_CONFIG)
   - 대상 ID
   - 변경 전 데이터 (old_data)
   - 변경 후 데이터 (new_data)
   - 변경 델타 (change_delta, 변경된 필드만)
   - 변경자 (changed_by)
   - 변경 사유 (change_reason)
   - 업무 정당성 (business_justification)

5. WHEN 권한 변경이 승인 필요하면 THEN 시스템은 승인 워크플로우 정보를 기록해야 합니다
   - 승인자 (approved_by)
   - 승인 시간 (approved_at)
   - 승인 사유 (approval_reason)

6. WHEN 감사 로그가 7년(2555일) 이상 보관되면 THEN 시스템은 자동으로 아카이빙해야 합니다
   - 정책 설정(AUDIT_LOG_RETENTION_DAYS)에서 보관 기간 조정 가능

7. WHEN 감사자가 로그를 조회하면 THEN 시스템은 다음 필터를 제공해야 합니다
   - 사용자별, 역할별, 도메인별, 결과별
   - 기간별, 리스크 점수별
   - 이상 행위 플래그별

### 요구사항 9: 권한 정책 관리

**사용자 스토리:** 시스템 관리자로서, 권한 시스템의 정책을 중앙에서 관리하여 일관된 보안 정책을 적용하고 싶습니다.

#### 수락 기준

1. WHEN 시스템이 초기화되면 THEN 다음 기본 정책이 설정되어야 합니다
   - MAX_ROLES_PER_USER: 2 (사용자당 최대 역할 수)
   - SESSION_TIMEOUT_MINUTES: 30 (세션 타임아웃)
   - MAX_LOGIN_ATTEMPTS: 5 (최대 로그인 시도)
   - PERMISSION_CACHE_TTL_SECONDS: 300 (권한 캐시 TTL)
   - SOD_VALIDATION_ENABLED: true (SOD 검증 활성화)
   - AUDIT_LOG_RETENTION_DAYS: 2555 (감사 로그 보관 기간, 7년)
   - EMERGENCY_ACCESS_MAX_HOURS: 4 (긴급 접근 최대 시간)
   - MFA_REQUIRED_FOR_ADMIN: true (관리자 MFA 필수)

2. WHEN 정책 값을 변경하면 THEN 시스템은 다음을 수행해야 합니다
   - 정책 타입에 따른 값 검증 (STRING, INTEGER, BOOLEAN, JSON)
   - 변경 이력 기록 (updated_by, updated_at)
   - 시스템 정책(is_system_policy=true)은 승인 필요

3. WHEN 정책에 적용 범위가 설정되면 THEN 시스템은 해당 역할/도메인에만 정책을 적용해야 합니다
   - applies_to_roles: 특정 역할에만 적용
   - applies_to_domains: 특정 도메인에만 적용

4. WHEN 정책이 변경되면 THEN 시스템은 관련 캐시를 무효화해야 합니다

### 요구사항 10: 권한 관리 UI

**사용자 스토리:** 시스템 관리자로서, 직관적인 UI를 통해 역할, 권한, 사용자 할당을 쉽게 관리하고 싶습니다.

#### 수락 기준

1. WHEN 역할 관리 화면에 접근하면 THEN 시스템은 다음 기능을 제공해야 합니다
   - 역할 목록 조회 (필터: 역할 타입, SOD 그룹, 활성화 여부)
   - 역할 생성/수정/삭제
   - 역할 계층 구조 시각화 (트리 뷰)
   - 역할별 권한 매트릭스 조회

2. WHEN 권한 매트릭스 화면에 접근하면 THEN 시스템은 다음을 표시해야 합니다
   - 행: 역할 목록
   - 열: 도메인별 객체-작업 조합
   - 셀: 권한 유무 (체크박스)
   - 일괄 권한 할당/해제 기능

3. WHEN 사용자 역할 할당 화면에 접근하면 THEN 시스템은 다음 기능을 제공해야 합니다
   - 사용자 검색 (이름, 이메일, 직원 코드)
   - 사용자별 현재 역할 목록 조회
   - 역할 할당 (조직 범위 제한 설정 포함)
   - 역할 해제
   - SOD 위반 실시간 검증 및 경고 표시

4. WHEN 역할 할당 시 조직 범위를 설정하면 THEN 시스템은 다음 UI를 제공해야 합니다
   - 조직 트리 선택기 (다중 선택)
   - 부서 트리 선택기 (다중 선택)
   - 프로젝트 검색 및 선택 (다중 선택)
   - 추가 데이터 필터 입력 (JSON 에디터)

5. WHEN SOD 매트릭스 관리 화면에 접근하면 THEN 시스템은 다음을 표시해야 합니다
   - 역할 간 충돌 매트릭스 (히트맵)
   - 충돌 타입별 색상 구분 (CRITICAL: 빨강, WARNING: 노랑, INFORMATIONAL: 파랑)
   - 충돌 규칙 추가/수정/삭제
   - 현재 위반 사용자 목록

6. WHEN 메뉴 관리 화면에 접근하면 THEN 시스템은 다음 기능을 제공해야 합니다
   - 메뉴 트리 구조 표시 (드래그 앤 드롭으로 순서 변경)
   - 메뉴 생성/수정/삭제
   - 메뉴별 필요 권한 설정
   - 메뉴 미리보기 (역할별)

7. WHEN 감사 로그 조회 화면에 접근하면 THEN 시스템은 다음 기능을 제공해야 합니다
   - 다양한 필터 옵션 (사용자, 역할, 도메인, 결과, 기간)
   - 로그 상세 조회 (컨텍스트 정보 포함)
   - 이상 행위 하이라이트
   - 로그 내보내기 (CSV, JSON)

8. WHEN 권한 정책 관리 화면에 접근하면 THEN 시스템은 다음 기능을 제공해야 합니다
   - 정책 목록 조회 (카테고리별)
   - 정책 값 수정 (타입별 입력 검증)
   - 정책 변경 이력 조회
   - 정책 적용 범위 설정

### 요구사항 11: 성능 및 확장성

**사용자 스토리:** 시스템 운영자로서, 대규모 사용자와 권한 데이터를 효율적으로 처리하고 싶습니다.

#### 수락 기준

1. WHEN 10,000명의 사용자가 동시에 권한 검증을 요청하면 THEN 시스템은 평균 50ms 이내에 응답해야 합니다
   - 다층 캐싱 전략 (메모리 캐시 + Redis)
   - 권한 매트릭스 사전 계산

2. WHEN 권한 캐시가 만료되면 THEN 시스템은 백그라운드에서 캐시를 갱신해야 합니다
   - 사용자 요청 블로킹 없이 비동기 갱신

3. WHEN 대량의 역할 할당이 필요하면 THEN 시스템은 배치 처리 API를 제공해야 합니다
   - 한 번에 최대 1,000개 할당 처리
   - 트랜잭션 보장
   - 진행 상황 추적

4. WHEN 감사 로그가 대량으로 쌓이면 THEN 시스템은 파티셔닝을 통해 성능을 유지해야 합니다
   - 월별 파티션
   - 오래된 파티션 자동 아카이빙

5. WHEN 권한 검증 요청이 급증하면 THEN 시스템은 레이트 리미팅을 적용해야 합니다
   - 사용자별, 역할별 레이트 리미트
   - 초과 시 429 Too Many Requests 응답

### 요구사항 12: 보안 및 규정 준수

**사용자 스토리:** 보안 담당자로서, 권한 시스템이 보안 표준과 규정을 준수하도록 하고 싶습니다.

#### 수락 기준

1. WHEN 관리자 역할(SEC_ADMIN, ORG_ADMIN)에 접근하면 THEN 시스템은 MFA를 요구해야 합니다
   - 정책 설정(MFA_REQUIRED_FOR_ADMIN)으로 제어

2. WHEN 고위험 작업(risk_level=HIGH/CRITICAL)을 수행하면 THEN 시스템은 추가 인증을 요구해야 합니다
   - 비밀번호 재입력 또는 MFA

3. WHEN 권한 데이터가 저장되면 THEN 시스템은 암호화를 적용해야 합니다
   - 민감한 JSONB 필드 암호화 (scope_restrictions, permission_conditions)
   - 전송 중 데이터 암호화 (HTTPS)

4. WHEN 권한 변경이 발생하면 THEN 시스템은 변경 전후 데이터를 모두 기록해야 합니다
   - 감사 추적 완전성 보장

5. WHEN SOD 위반이 감지되면 THEN 시스템은 즉시 보안 담당자에게 알림을 발송해야 합니다

6. WHEN 이상 행위가 반복되면 THEN 시스템은 자동으로 사용자 계정을 잠금 처리해야 합니다
   - 정책 설정(MAX_LOGIN_ATTEMPTS)으로 제어
   - 관리자 승인으로 잠금 해제

## 비기능 요구사항

### 성능

- 권한 검증: 평균 50ms 이내, 95 percentile 100ms 이내
- 메뉴 로딩: 1초 이내
- 감사 로그 조회: 10,000건 기준 2초 이내

### 가용성

- 시스템 가동률: 99.9% 이상
- 권한 캐시 장애 시 데이터베이스 직접 조회로 폴백

### 확장성

- 최대 100,000명 사용자 지원
- 최대 100개 역할 지원
- 최대 10,000개 권한 객체 지원

### 보안

- OWASP Top 10 보안 취약점 대응
- SOC 2 Type II 준수
- GDPR 개인정보 보호 준수

### 감사

- 모든 권한 변경 이력 7년 보관
- 권한 검증 로그 1년 보관 (이후 아카이빙)

---

**작성일:** 2025-01-14  
**작성자:** Kiro AI Assistant  
**버전:** 1.0.0
