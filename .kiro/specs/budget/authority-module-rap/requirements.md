# 권한 모듈 요구사항 문서 (SAP RAP)

## 소개

본 문서는 SAP BTP ABAP Environment 기반 예산 관리 시스템의 권한 모듈 요구사항을 정의합니다.

권한 모듈은 체계적인 역할 기반 접근 제어(RBAC), 직무 분리(SOD), 권한 감사 기능을 SAP RAP 모델로 구현합니다.

### 시스템 환경

- 플랫폼: SAP BTP ABAP Environment (Cloud)
- 개발 모델: RAP (RESTful ABAP Programming)
- UI 프레임워크: SAP Fiori Elements
- 데이터베이스: SAP HANA Cloud
- 인증: SAP BTP 통합 인증

### 핵심 목표

1. 13개 표준 역할 기반 RBAC 시스템 구축
2. SOD(Separation of Duties) 자동 검증
3. 공통코드(ZEA_CODE) 기반 일관된 코드 관리
4. 완전한 권한 감사 추적
5. SAP Fiori Elements 기반 직관적 UI

### 용어 정의

- System: 권한 모듈 (Authority Module)
- Role: 역할 (사용자에게 할당되는 권한 집합)
- Permission Object: 권한 객체 (보호되는 리소스)
- Permission Action: 권한 작업 (객체에 대한 작업)
- SOD: Separation of Duties (직무 분리)
- User Assignment: 사용자 역할 할당

## 요구사항

### 요구사항 1: 역할 관리 시스템

사용자 스토리: 시스템 관리자로서, 13개 표준 역할을 정의하고 관리하여 조직의 권한 체계를 구축하고 싶습니다.

#### 수락 기준

1. WHEN 시스템 관리자가 역할 관리 화면에 접근하면 THEN System은 13개 표준 역할 목록을 표시해야 합니다

   - 역할 코드, 역할명(한글/영문), 역할 설명
   - SOD 그룹 코드 (공통코드 참조: CODE_GROUP='AUTH_SOD_GROUP')
   - 도메인 범위 (공통코드 참조: CODE_GROUP='AUTH_DOMAIN')
   - 조직 범위 (공통코드 참조: CODE_GROUP='AUTH_ORG_SCOPE')
   - 역할 타입 (공통코드 참조: CODE_GROUP='AUTH_ROLE_TYPE')

2. WHEN 시스템 관리자가 새로운 역할을 생성하면 THEN System은 다음을 검증해야 합니다

   - 역할 코드 중복 검증 (Validation)
   - SOD 그룹 코드 유효성 검증 (공통코드 존재 확인)
   - 도메인 범위 코드 유효성 검증 (공통코드 존재 확인)
   - 조직 범위 코드 유효성 검증 (공통코드 존재 확인)

3. WHEN 역할에 계층 구조가 설정되면 THEN System은 자동으로 역할 경로(role_path)와 레벨(role_level)을 계산해야 합니다

   - 최대 5단계 계층 지원 (Validation)
   - 순환 참조 방지 (Validation)
   - 부모 역할 변경 시 자동 재계산 (Determination)

4. WHEN 시스템 역할(is_system_role=true)을 수정하려고 하면 THEN System은 수정을 거부해야 합니다

   - 시스템 역할은 삭제 불가 (Validation)
   - 시스템 역할의 핵심 속성 변경 불가 (Validation)

5. WHEN 역할에 보안 설정을 구성하면 THEN System은 다음을 저장해야 합니다
   - 최대 세션 시간 (max_session_hours, 숫자 필드)
   - MFA 필수 여부 (require_mfa, 체크박스)
   - IP 제한 (ip_restrictions, 텍스트 필드)
   - 시간 제한 (time_restrictions, 텍스트 필드)

### 요구사항 2: 권한 객체 및 작업 관리

사용자 스토리: 시스템 관리자로서, 도메인별 리소스(권한 객체)와 작업(액션)을 정의하여 세밀한 권한 제어를 하고 싶습니다.

#### 수락 기준

1. WHEN 시스템 관리자가 권한 객체를 생성하면 THEN System은 다음 정보를 저장해야 합니다

   - 객체 코드, 객체명(한글/영문), 설명
   - 도메인 코드 (공통코드 참조: CODE_GROUP='AUTH_DOMAIN')
   - 객체 타입 코드 (공통코드 참조: CODE_GROUP='AUTH_OBJECT_TYPE')
   - 모듈명 (자유 입력)
   - 보안 분류 코드 (공통코드 참조: CODE_GROUP='AUTH_SECURITY_CLASS')
   - PII 레벨 코드 (공통코드 참조: CODE_GROUP='AUTH_PII_LEVEL')

2. WHEN 권한 객체에 계층 구조가 설정되면 THEN System은 자동으로 객체 경로(object_path)를 계산해야 합니다

   - API 그룹 > API 엔드포인트 계층 지원
   - 부모 객체 변경 시 자동 재계산 (Determination)

3. WHEN 권한 객체에 대한 작업을 정의하면 THEN System은 다음을 저장해야 합니다

   - 작업 코드, 작업명(한글/영문), 설명
   - 작업 타입 코드 (공통코드 참조: CODE_GROUP='AUTH_ACTION_TYPE')
   - 리스크 레벨 코드 (공통코드 참조: CODE_GROUP='AUTH_RISK_LEVEL')
   - 레이트 리미트 (rate_limit_per_hour, 숫자 필드)
   - 승인 필요 여부 (requires_approval, 체크박스)
   - MFA 필요 여부 (requires_mfa, 체크박스)
   - 감사 레벨 코드 (공통코드 참조: CODE_GROUP='AUTH_AUDIT_LEVEL')

4. WHEN 고위험 작업(risk_level=HIGH/CRITICAL)이 정의되면 THEN System은 자동으로 승인 필요 플래그를 설정해야 합니다

   - Determination으로 자동 설정

5. WHEN 권한 객체가 삭제되면 THEN System은 관련된 모든 작업과 역할 권한 매핑을 CASCADE 삭제해야 합니다
   - Composition 관계로 자동 처리

### 요구사항 3: 사용자 역할 할당 및 범위 제한

사용자 스토리: 조직 관리자로서, 사용자에게 역할을 할당하고 조직/프로젝트 범위를 제한하여 적절한 권한을 부여하고 싶습니다.

#### 수락 기준

1. WHEN 조직 관리자가 사용자에게 역할을 할당하면 THEN System은 다음을 기록해야 합니다

   - 사용자 ID (user_id, 필수)
   - 역할 ID (role_id, 필수, Value Help)
   - 할당자 (granted_by, 자동 설정)
   - 할당 시간 (granted_at, 자동 설정)
   - 할당 사유 (assignment_reason, 필수)
   - 만료 시간 (expires_at, 선택적)

2. WHEN 역할 할당 시 조직 범위를 제한하면 THEN System은 scope_restrictions 필드에 다음을 저장해야 합니다

   - 조직 ID 목록 (텍스트 필드, 쉼표 구분)
   - 부서 ID 목록 (텍스트 필드, 쉼표 구분)
   - 프로젝트 코드 목록 (텍스트 필드, 쉼표 구분)
   - 추가 데이터 필터 (텍스트 필드)

3. WHEN 임시 권한(expires_at 설정)이 만료되면 THEN System은 자동으로 해당 역할을 비활성화해야 합니다

   - 배치 작업으로 만료 권한 정리
   - auto_revoke_at 시간 도달 시에도 자동 비활성화

4. WHEN 긴급 권한(is_emergency_grant=true)이 부여되면 THEN System은 다음을 수행해야 합니다

   - 자동 만료 시간 설정 (Determination, 최대 4시간)
   - 감사 로그에 긴급 권한 부여 기록
   - 승인자에게 알림 발송 (선택적)

5. WHEN 역할 할당이 승인 필요(approval_status=PENDING)로 생성되면 THEN System은 승인 워크플로우를 시작해야 합니다
   - 승인 상태 코드 (공통코드 참조: CODE_GROUP='AUTH_APPROVAL_STATUS')
   - 승인자 (approved_by)
   - 승인 시간 (approved_at)

### 요구사항 4: SOD (Separation of Duties) 검증

사용자 스토리: 보안 관리자로서, 직무 분리 원칙을 자동으로 검증하여 권한 충돌을 방지하고 싶습니다.

#### 수락 기준

1. WHEN 사용자에게 새로운 역할을 할당하려고 하면 THEN System은 SOD 매트릭스를 검증해야 합니다

   - 기존 역할과 신규 역할 간 충돌 확인 (Validation)
   - 충돌 타입 코드 (공통코드 참조: CODE_GROUP='AUTH_SOD_TYPE')

2. WHEN CRITICAL SOD 위반이 감지되면 THEN System은 역할 할당을 자동으로 차단해야 합니다

   - 예: BUD_PREPARER + APPR_EXECUTIVE 동시 보유 불가
   - 예: VCH_ACCOUNTANT + SEC_ADMIN 동시 보유 불가
   - 차단 사유를 사용자에게 명확히 표시 (Validation 메시지)

3. WHEN WARNING SOD 위반이 감지되면 THEN System은 승인 필요 상태로 전환해야 합니다

   - 예: SEC_VIEWER + BUD_PREPARER 조합
   - approval_status를 PENDING으로 설정 (Determination)

4. WHEN 사용자가 최대 역할 수(기본 2개)를 초과하려고 하면 THEN System은 할당을 거부해야 합니다

   - 시스템 설정(ZEA_SETTING)에서 최대 역할 수 조회
   - Validation으로 검증

5. WHEN 긴급 상황으로 SOD 위반을 허용해야 하면 THEN System은 다음을 수행해야 합니다

   - emergency_override 플래그 설정
   - 최대 허용 기간 제한 (max_override_duration)
   - 감사 로그에 상세 기록

6. WHEN SOD 규칙이 변경되면 THEN System은 기존 역할 할당을 재검증해야 합니다
   - 배치 작업으로 전체 사용자 검증
   - 위반 목록 리포트 생성

### 요구사항 5: 역할-권한 매핑 관리

사용자 스토리: 시스템 관리자로서, 역할에 권한을 할당하고 조건부 권한을 설정하여 유연한 권한 체계를 구축하고 싶습니다.

#### 수락 기준

1. WHEN 역할에 권한을 할당하면 THEN System은 역할-객체-작업 조합을 저장해야 합니다

   - role_id, object_id, action_id 조합의 유일성 보장 (Validation)

2. WHEN 권한에 조건을 설정하면 THEN System은 permission_conditions 필드에 다음을 저장해야 합니다

   - 데이터 범위 (data_scope, 텍스트 필드)
   - 시간 제한 (time_restrictions, 텍스트 필드)
   - 승인 필요 여부 (approval_required, 체크박스)
   - 위임 허용 여부 (delegation_allowed, 체크박스)

3. WHEN 역할에 레이트 리미트 오버라이드를 설정하면 THEN System은 기본 레이트 리미트 대신 역할별 제한을 적용해야 합니다

   - rate_limit_override 필드 사용

4. WHEN 역할에 대량 조회 제한(max_records_per_query)을 설정하면 THEN System은 쿼리 결과 수를 제한해야 합니다

   - max_records_per_query 필드 사용

5. WHEN 상위 역할에서 권한이 상속되면 THEN System은 inherited_from_parent 플래그를 설정해야 합니다

   - 상속된 권한은 하위 역할에서 직접 수정 불가 (Validation)
   - 상위 역할 권한 변경 시 자동 반영 (Determination)

6. WHEN 권한 위임이 허용된 역할이면 THEN 사용자는 자신의 권한을 다른 사용자에게 임시로 위임할 수 있어야 합니다
   - 위임 기간 제한
   - 위임 사실 감사 로그 기록

### 요구사항 6: 권한 감사 로깅

사용자 스토리: 감사자로서, 모든 권한 변경 이력을 추적하여 보안 감사를 수행하고 싶습니다.

#### 수락 기준

1. WHEN 역할 할당/해제가 발생하면 THEN System은 감사 로그(ZEA_AUTH_AUDIT_LOG)에 다음을 기록해야 합니다

   - 변경 타입 코드 (공통코드 참조: CODE_GROUP='AUTH_CHANGE_TYPE')
   - 대상 타입 코드 (공통코드 참조: CODE_GROUP='AUTH_TARGET_TYPE')
   - 대상 ID (target_id)
   - 변경 전 데이터 (old_data, 텍스트 필드)
   - 변경 후 데이터 (new_data, 텍스트 필드)
   - 변경자 (changed_by, 자동 설정)
   - 변경 사유 (change_reason, 필수)
   - 업무 정당성 (business_justification, 선택적)

2. WHEN 권한 변경이 승인 필요하면 THEN System은 승인 워크플로우 정보를 기록해야 합니다

   - 승인자 (approved_by)
   - 승인 시간 (approved_at)
   - 승인 사유 (approval_reason)

3. WHEN 감사 로그가 7년(2555일) 이상 보관되면 THEN System은 자동으로 아카이빙해야 합니다

   - 시스템 설정(ZEA_SETTING)에서 보관 기간 조회
   - 배치 작업으로 아카이빙

4. WHEN 감사자가 로그를 조회하면 THEN System은 다음 필터를 제공해야 합니다
   - 변경 타입별, 대상 타입별
   - 변경자별, 기간별
   - 승인 상태별

### 요구사항 7: 권한 정책 관리

사용자 스토리: 시스템 관리자로서, 권한 시스템의 정책을 중앙에서 관리하여 일관된 보안 정책을 적용하고 싶습니다.

#### 수락 기준

1. WHEN 시스템이 초기화되면 THEN 다음 기본 정책이 설정되어야 합니다 (ZEA_SETTING 활용)

   - MAX_ROLES_PER_USER: 2 (사용자당 최대 역할 수)
   - SOD_VALIDATION_ENABLED: true (SOD 검증 활성화)
   - AUDIT_LOG_RETENTION_DAYS: 2555 (감사 로그 보관 기간, 7년)
   - EMERGENCY_ACCESS_MAX_HOURS: 4 (긴급 접근 최대 시간)
   - MFA_REQUIRED_FOR_ADMIN: true (관리자 MFA 필수)

2. WHEN 정책 값을 변경하면 THEN System은 다음을 수행해야 합니다

   - 정책 타입에 따른 값 검증 (Validation)
   - 변경 이력 기록 (관리 필드 자동 업데이트)
   - 시스템 정책(is_system=true)은 승인 필요

3. WHEN 정책에 적용 범위가 설정되면 THEN System은 해당 역할/도메인에만 정책을 적용해야 합니다
   - applies_to_roles 필드 사용
   - applies_to_domains 필드 사용

### 요구사항 8: 권한 관리 UI

사용자 스토리: 시스템 관리자로서, 직관적인 UI를 통해 역할, 권한, 사용자 할당을 쉽게 관리하고 싶습니다.

#### 수락 기준

1. WHEN 역할 관리 화면에 접근하면 THEN System은 다음 기능을 제공해야 합니다

   - 역할 목록 조회 (필터: 역할 타입, SOD 그룹, 활성화 여부)
   - 역할 생성/수정/삭제 (Draft 지원)
   - 역할 계층 구조 표시 (role_path 기반)
   - 역할별 권한 목록 조회

2. WHEN 사용자 역할 할당 화면에 접근하면 THEN System은 다음 기능을 제공해야 합니다

   - 사용자 검색 (Value Help)
   - 사용자별 현재 역할 목록 표시
   - 역할 할당 (조직 범위 제한 설정 포함)
   - 역할 해제
   - SOD 위반 실시간 검증 및 경고 표시

3. WHEN 권한 객체 관리 화면에 접근하면 THEN System은 다음 기능을 제공해야 합니다

   - 권한 객체 목록 조회 (필터: 도메인, 객체 타입)
   - 권한 객체 생성/수정/삭제 (Draft 지원)
   - 객체별 작업 목록 조회 (Composition)

4. WHEN 감사 로그 조회 화면에 접근하면 THEN System은 다음 기능을 제공해야 합니다
   - 로그 목록 조회 (필터: 변경 타입, 대상 타입, 기간)
   - 로그 상세 조회 (변경 전후 데이터 비교)
   - 로그 내보내기 (CSV)

### 요구사항 9: 성능 및 확장성

사용자 스토리: 시스템 운영자로서, 대규모 사용자와 권한 데이터를 효율적으로 처리하고 싶습니다.

#### 수락 기준

1. WHEN 대량의 역할 할당이 필요하면 THEN System은 배치 처리를 지원해야 합니다

   - 한 번에 최대 1,000개 할당 처리
   - 트랜잭션 보장
   - 진행 상황 추적

2. WHEN 감사 로그가 대량으로 쌓이면 THEN System은 파티셔닝을 통해 성능을 유지해야 합니다

   - 연도별 파티션
   - 오래된 파티션 자동 아카이빙

3. WHEN 권한 검증 요청이 급증하면 THEN System은 레이트 리미팅을 적용해야 합니다
   - 사용자별, 역할별 레이트 리미트
   - 초과 시 에러 메시지 반환

### 요구사항 10: 보안 및 규정 준수

사용자 스토리: 보안 담당자로서, 권한 시스템이 보안 표준과 규정을 준수하도록 하고 싶습니다.

#### 수락 기준

1. WHEN 관리자 역할(SEC_ADMIN, ORG_ADMIN)에 접근하면 THEN System은 MFA를 요구해야 합니다

   - 시스템 설정(MFA_REQUIRED_FOR_ADMIN)으로 제어

2. WHEN 고위험 작업(risk_level=HIGH/CRITICAL)을 수행하면 THEN System은 추가 인증을 요구해야 합니다

   - 비밀번호 재입력 또는 MFA

3. WHEN 권한 변경이 발생하면 THEN System은 변경 전후 데이터를 모두 기록해야 합니다

   - 감사 추적 완전성 보장

4. WHEN SOD 위반이 감지되면 THEN System은 즉시 보안 담당자에게 알림을 발송해야 합니다
   - 선택적 기능

## 비기능 요구사항

### 성능

- 역할 목록 조회: 1,000건 기준 2초 이내
- 사용자 역할 할당: 1초 이내
- 감사 로그 조회: 10,000건 기준 3초 이내

### 가용성

- 시스템 가동률: 99.9% 이상
- SAP BTP 표준 SLA 준수

### 확장성

- 최대 10,000명 사용자 지원
- 최대 100개 역할 지원
- 최대 1,000개 권한 객체 지원

### 보안

- SAP BTP 통합 인증 사용
- 모든 데이터 전송 암호화 (HTTPS)
- 역할 기반 접근 제어 (RBAC)

### 감사

- 모든 권한 변경 이력 7년 보관
- 감사 로그 무결성 보장

## 공통코드 그룹 정의

| 코드 그룹            | 설명           | 예시 값                                                               |
| -------------------- | -------------- | --------------------------------------------------------------------- |
| AUTH_ROLE_TYPE       | 역할 타입      | SYSTEM, BUSINESS                                                      |
| AUTH_SOD_GROUP       | SOD 그룹       | VIEWER, PREPARER, CONTROLLER, APPROVER, ACCOUNTANT, ADMIN, AUDITOR    |
| AUTH_DOMAIN          | 도메인         | ORG, BUD, VCH, CRD, CMN, SEC, DOC, REF, REPORT                        |
| AUTH_ORG_SCOPE       | 조직 범위      | GLOBAL, COMPANY, DEPARTMENT, PROJECT, SELF                            |
| AUTH_OBJECT_TYPE     | 권한 객체 타입 | API, SCREEN, DATA, FUNCTION, REPORT                                   |
| AUTH_SECURITY_CLASS  | 보안 분류      | PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED                            |
| AUTH_PII_LEVEL       | PII 레벨       | NONE, LOW, MEDIUM, HIGH                                               |
| AUTH_ACTION_TYPE     | 작업 타입      | READ, WRITE, DELETE, APPROVE, EXECUTE, ADMIN                          |
| AUTH_RISK_LEVEL      | 리스크 레벨    | LOW, MEDIUM, HIGH, CRITICAL                                           |
| AUTH_AUDIT_LEVEL     | 감사 레벨      | NONE, BASIC, DETAILED, FULL                                           |
| AUTH_APPROVAL_STATUS | 승인 상태      | PENDING, APPROVED, REJECTED, EXPIRED                                  |
| AUTH_SOD_TYPE        | SOD 충돌 타입  | CRITICAL, WARNING, INFORMATIONAL                                      |
| AUTH_CHANGE_TYPE     | 변경 타입      | ROLE_ASSIGN, ROLE_REVOKE, ROLE_UPDATE, PERMISSION_GRANT, SOD_OVERRIDE |
| AUTH_TARGET_TYPE     | 대상 타입      | USER, ROLE, PERMISSION, SOD_RULE, SYSTEM_CONFIG                       |

---

작성일: 2025-01-22
작성자: Kiro AI Assistant
버전: 1.0.0
