# 예산 전자결재 모듈 요구사항 문서

## Introduction

예산 전자결재 모듈은 SAP RAP(RESTful ABAP Programming) 기반으로 구현되는 예산관리시스템의 핵심 워크플로우 엔진입니다. 예산 증액, 예산 사용, 지급 요청, 지출 결의, 자금 집행의 5단계 전자결재 프로세스를 통해 체계적인 예산 통제를 제공합니다. 본 모듈은 조직 모듈, 권한 모듈, 마스터 데이터 모듈과 긴밀하게 연동되며, SAP RAP의 3계층 아키텍처(Interface → Root → Consumption View)를 따라 구현됩니다.

주요 목표:

- 5단계 예산 전자결재 프로세스의 통합 관리 (예산증액 → 예산사용 → 지급요청 → 지출결의 → 자금집행)
- SAP RAP 기반 상태머신을 통한 명확한 워크플로우 제어
- 예산 가용성 실시간 검증 및 자동 결재선 산출
- Draft 기능을 활용한 임시저장 및 단계별 승인 처리
- 감사 및 컴플라이언스 요구사항 충족을 위한 완전한 추적성

## Glossary

- **Budget_Approval_System**: SAP RAP 기반 예산 전자결재 시스템
- **Approval_Document**: 전자결재 문서 (5단계 프로세스의 각 단계별 문서)
- **Budget_Increase**: 예산 증액 신청 문서 (1단계)
- **Budget_Usage**: 예산 사용 신청 문서 (2단계)
- **Payment_Request**: 지급 요청 문서 (3단계)
- **Expenditure_Resolution**: 지출 결의 문서 (4단계)
- **Fund_Execution**: 자금 집행 문서 (5단계)
- **Approval_Line**: 결재선 정보 (결재자 순서 및 권한)
- **Budget_Availability**: 예산 가용성 검증 결과
- **Draft_Mode**: SAP RAP Draft 기능을 활용한 임시저장 모드
- **Workflow_Status**: 문서 상태 (DRAFT, SUBMITTED, APPROVED, REJECTED, COMPLETED)
- **Common_System**: 공통 모듈 (코드, 설정, 로그 관리)
- **Authority_System**: 권한 모듈 (역할 기반 접근 제어)
- **Master_Data_System**: 마스터 데이터 모듈 (SAP 동기화 데이터)
- **Budget_System**: 예산 모듈 (예산 분류, 계획, 가용성 관리)

## Requirements

### Requirement 1: 예산 증액 신청 문서 작성 및 관리

**User Story:** 예산 담당자로서, 예산 증액이 필요한 경우 증액 신청 문서를 작성하고 임시저장할 수 있어야 하며, 필수 필드와 예산 가용성이 자동으로 검증되어 정확한 증액 신청을 상신할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 예산 증액 신청 화면에 접근 THEN Budget_Approval_System은 Master_Data_System의 CompanyCode, CostCenter, GLAccount, ProfitCenter, WBSElement를 ValueHelp로 제공 SHALL
2. WHEN 사용자가 증액 사유와 금액을 입력 THEN Budget_Approval_System은 필수 필드 검증을 수행하고 오류 메시지를 표시 SHALL
3. WHEN 사용자가 예산 분류를 선택 THEN Budget_Approval_System은 Budget_System의 4단계 예산 분류 체계(관-항-목-세목)를 참조하여 선택 가능하도록 제공 SHALL
4. WHEN 사용자가 임시저장을 요청 THEN Budget_Approval_System은 SAP RAP Draft 기능을 사용하여 문서를 DRAFT 상태로 저장 SHALL
5. WHEN 사용자가 상신을 요청 THEN Budget_Approval_System은 Budget_System의 예산 가용성 검증 API를 호출하여 증액 가능 여부를 확인 SHALL
6. WHEN 예산 가용성 검증이 통과 THEN Budget_Approval_System은 Authority_System을 통해 결재선을 자동 생성하고 문서 상태를 SUBMITTED로 변경 SHALL
7. WHEN 문서가 상신 완료 THEN Budget_Approval_System은 첫 번째 결재자에게 알림을 발송하고 Common_System에 이력을 기록 SHALL
8. IF 예산 가용성 검증이 실패하면 THEN Budget_Approval_System은 상신을 차단하고 사용자에게 오류 메시지를 표시 SHALL

### Requirement 2: 5단계 전자결재 워크플로우 관리

**User Story:** 결재 프로세스 관리자로서, 예산 증액부터 자금 집행까지 5단계 전자결재 프로세스가 순차적으로 진행되고 각 단계별 상태 변경이 추적되어, 워크플로우의 투명성과 무결성을 보장받을 수 있다.

#### Acceptance Criteria

1. WHEN Budget_Approval_System이 초기화 THEN 문서 상태는 DRAFT, SUBMITTED, UNDER_REVIEW, APPROVED, REJECTED, NEXT_STAGE, COMPLETED 중 하나 SHALL
2. WHEN 1단계(예산증액)가 승인 THEN Budget_Approval_System은 자동으로 2단계(예산사용) 문서를 생성하고 연결 관계를 설정 SHALL
3. WHEN 2단계(예산사용)가 승인 THEN Budget_Approval_System은 자동으로 3단계(지급요청) 문서를 생성하고 예산 예약을 수행 SHALL
4. WHEN 3단계(지급요청)가 승인 THEN Budget_Approval_System은 자동으로 4단계(지출결의) 문서를 생성 SHALL
5. WHEN 4단계(지출결의)가 승인 THEN Budget_Approval_System은 자동으로 5단계(자금집행) 문서를 생성 SHALL
6. WHEN 5단계(자금집행)가 승인 THEN Budget_Approval_System은 예산 확정 처리를 수행하고 전체 프로세스를 COMPLETED 상태로 변경 SHALL
7. WHEN 각 단계에서 반려 발생 THEN Budget_Approval_System은 문서 상태를 REJECTED로 변경하고 신청자에게 반려 사유와 함께 알림을 발송 SHALL
8. WHEN 상태 전환이 발생 THEN Budget_Approval_System은 Common_System을 통해 모든 변경 이력을 불변 기록으로 저장 SHALL

### Requirement 3: 결재선 자동 산출 및 권한 검증

**User Story:** 결재 정책 관리자로서, 문서의 금액, 예산 분류, 조직 정보에 따라 결재선이 자동으로 생성되고, Authority_System을 통해 결재자 권한이 검증되어 적절한 결재 프로세스가 보장된다.

#### Acceptance Criteria

1. WHEN 문서가 상신(SUBMITTED) THEN Budget_Approval_System은 문서 정보(금액, 예산분류, 조직)를 기반으로 Authority_System의 결재선 정책을 조회 SHALL
2. WHEN 결재선 정책이 조회 THEN Budget_Approval_System은 조직 정책 > 예산분류 정책 > 기본 정책 순서로 우선순위를 적용 SHALL
3. WHEN 금액이 예산 한도를 초과 THEN Budget_Approval_System은 Authority_System을 통해 상위 결재자를 자동으로 추가 SHALL
4. WHEN 결재선이 생성 THEN Budget_Approval_System은 최대 5단계까지 결재자를 배정하고 각 단계의 순서를 명확히 설정 SHALL
5. WHEN 결재자가 부재 또는 휴가 상태 THEN Budget_Approval_System은 Authority_System에서 대리자 정보를 조회하여 자동으로 할당 SHALL
6. WHEN 결재선 생성이 완료 THEN Budget_Approval_System은 각 결재자의 권한을 Authority_System을 통해 검증하고 권한이 없는 경우 오류를 반환 SHALL
7. WHEN 결재선 생성 시간이 2초를 초과 THEN Budget_Approval_System은 성능 경고를 로깅하고 모니터링 알림을 발송 SHALL
8. IF 결재선 생성 중 오류 발생 THEN Budget_Approval_System은 문서 상태를 DRAFT로 되돌리고 작성자에게 오류 사유를 통지 SHALL

### Requirement 4: 결재 처리 및 승인 흐름

**User Story:** 결재자로서, 결재 대기 문서를 조회하고 승인 또는 반려를 처리할 수 있으며, 결재 순서가 보장되고 처리 이력이 명확히 기록되어 책임 추적이 가능하다.

#### Acceptance Criteria

1. WHEN 결재자가 결재 대기함에 접근 THEN Budget_Approval_System은 Authority_System을 통해 해당 결재자가 현재 단계의 결재자로 지정된 문서 목록을 표시 SHALL
2. WHEN 결재자가 문서 상세를 조회 THEN Budget_Approval_System은 문서 내용, 예산 정보, 첨부파일, 결재선, 이력을 모두 표시 SHALL
3. WHEN 결재자가 승인을 처리 THEN Budget_Approval_System은 현재 결재 단계를 완료하고 다음 결재자에게 알림을 발송 SHALL
4. WHEN 결재자가 반려를 처리 THEN Budget_Approval_System은 문서 상태를 REJECTED로 변경하고 작성자에게 반려 사유와 함께 통지 SHALL
5. WHEN 마지막 결재자가 승인 THEN Budget_Approval_System은 해당 단계를 완료하고 다음 단계 문서 생성 또는 전체 프로세스 완료 처리를 수행 SHALL
6. WHEN 결재 처리가 완료 THEN Budget_Approval_System은 Common_System을 통해 결재자, 결정 시각, 의견을 기록 SHALL
7. WHEN 결재 순서를 건너뛰거나 중복 승인 시도 THEN Budget_Approval_System은 요청을 거부하고 오류 메시지를 반환 SHALL
8. IF 결재자가 권한이 없는 문서에 접근 시도 THEN Budget_Approval_System은 접근을 차단하고 Common_System 감사 로그에 기록 SHALL

### Requirement 5: 예산 가용성 검증 및 연동

**User Story:** 예산 관리자로서, 각 단계별 문서 상신 시 예산 가용성이 실시간으로 검증되고, 예산 부족 시 상신이 차단되거나 상위 결재가 자동으로 추가되어 예산 초과를 방지할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 문서를 상신 THEN Budget_Approval_System은 Budget_System의 가용성 검증 API를 호출하여 실시간 예산 상태를 확인 SHALL
2. WHEN 예산 검증 API가 호출 THEN Budget_Approval_System은 문서의 조직, 예산분류, 금액 정보를 Budget_System에 전달 SHALL
3. WHEN 예산이 충분 THEN Budget_Approval_System은 문서 상태를 SUBMITTED로 변경하고 결재선을 생성 SHALL
4. WHEN 예산이 부족하지만 허용 범위 내 THEN Budget_Approval_System은 Authority_System을 통해 상위 결재자를 자동으로 추가하고 상신을 허용 SHALL
5. WHEN 예산이 허용 범위를 초과 THEN Budget_Approval_System은 상신을 차단하고 사용자에게 예산 부족 메시지와 가용 금액을 표시 SHALL
6. WHEN 예산 검증 API 응답 시간이 500ms를 초과 THEN Budget_Approval_System은 성능 경고를 로깅하고 모니터링 알림을 발송 SHALL
7. IF 예산 검증 API 호출이 실패 THEN Budget_Approval_System은 재시도(최대 3회)를 수행하고 실패 시 상신을 차단 SHALL
8. IF 예산 검증 결과가 불명확 THEN Budget_Approval_System은 보수적으로 상신을 차단하고 관리자에게 알림 SHALL

### Requirement 6: 예산 예약 및 확정 처리

**User Story:** 예산 집행 담당자로서, 승인된 문서의 예산이 자동으로 예약되고 최종 집행 시 확정되어, 예산 이중 사용을 방지하고 정확한 예산 집행 현황을 파악할 수 있다.

#### Acceptance Criteria

1. WHEN 2단계(예산사용)가 승인 THEN Budget_Approval_System은 Budget_System의 예약 API를 호출하여 예산을 예약 상태로 변경 SHALL
2. WHEN 예산 예약이 성공 THEN Budget_Approval_System은 예약 ID를 문서에 연결하고 예약 정보를 저장 SHALL
3. WHEN 5단계(자금집행)가 승인 THEN Budget_Approval_System은 Budget_System의 확정 API를 호출하여 예약을 확정으로 전환 SHALL
4. WHEN 예산 확정이 성공 THEN Budget_Approval_System은 예약 상태를 해제하고 확정 ID를 저장 SHALL
5. WHEN 문서가 반려(REJECTED) THEN Budget_Approval_System은 예약된 예산을 자동으로 해제하고 가용액을 복원 SHALL
6. WHEN 예산 예약/확정 API 호출이 실패 THEN Budget_Approval_System은 재시도(최대 3회)를 수행하고 실패 시 보상 트랜잭션을 실행 SHALL
7. WHEN 예산 처리가 완료 THEN Budget_Approval_System은 처리 결과를 Common_System을 통해 이력에 기록 SHALL
8. IF 예산 예약/확정 중 오류 발생 THEN Budget_Approval_System은 문서 상태를 이전 상태로 롤백하고 관리자에게 알림 SHALL

### Requirement 7: SAP RAP Draft 기능을 활용한 임시저장

**User Story:** 문서 작성자로서, 작성 중인 문서를 임시저장하고 나중에 이어서 작성할 수 있으며, Draft 상태에서 필드 검증과 자동 계산이 수행되어 사용자 경험을 향상시킬 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 문서 작성 중 임시저장을 요청 THEN Budget_Approval_System은 SAP RAP Draft 테이블에 데이터를 저장 SHALL
2. WHEN Draft 데이터가 저장 THEN Budget_Approval_System은 자동으로 문서 번호를 생성하고 Draft 플래그를 설정 SHALL
3. WHEN 사용자가 Draft 문서를 다시 열기 THEN Budget_Approval_System은 저장된 Draft 데이터를 로드하고 편집 가능 상태로 표시 SHALL
4. WHEN Draft 상태에서 필드 값이 변경 THEN Budget_Approval_System은 실시간으로 유효성 검증을 수행하고 오류 메시지를 표시 SHALL
5. WHEN 사용자가 Draft에서 최종 저장을 요청 THEN Budget_Approval_System은 모든 필수 필드를 검증하고 Active 테이블로 데이터를 이동 SHALL
6. WHEN Draft 데이터가 Active로 전환 THEN Budget_Approval_System은 Draft 테이블에서 해당 데이터를 삭제 SHALL
7. WHEN Draft 문서가 7일 이상 미사용 THEN Budget_Approval_System은 자동으로 Draft 데이터를 정리하고 사용자에게 알림 SHALL
8. IF Draft 저장 중 오류 발생 THEN Budget_Approval_System은 오류 메시지를 표시하고 사용자가 재시도할 수 있도록 허용 SHALL

### Requirement 8: 문서 연결 관계 및 추적성 관리

**User Story:** 감사 담당자로서, 5단계 전자결재 프로세스의 모든 문서 간 연결 관계를 추적하고 전체 프로세스의 진행 상황을 파악할 수 있으며, 각 단계별 처리 이력이 완전히 보관되어 감사 추적성을 보장받을 수 있다.

#### Acceptance Criteria

1. WHEN 다음 단계 문서가 생성 THEN Budget_Approval_System은 이전 단계 문서와의 연결 관계를 parent_doc_id 필드에 저장 SHALL
2. WHEN 사용자가 문서 상세를 조회 THEN Budget_Approval_System은 연결된 모든 단계의 문서 정보를 트리 구조로 표시 SHALL
3. WHEN 문서의 상태가 변경되거나 결재 처리가 발생 THEN Budget_Approval_System은 Common_System을 통해 액션 타입, 수행자, 시각, 상세 내용을 자동으로 기록 SHALL
4. WHEN 이력이 기록 THEN Budget_Approval_System은 immutable 플래그를 설정하여 수정/삭제를 차단 SHALL
5. WHEN 사용자가 프로세스 전체 이력을 조회 THEN Budget_Approval_System은 5단계 모든 문서의 이력을 시간 순서대로 통합하여 표시 SHALL
6. WHEN 감사자가 이력을 조회 THEN Budget_Approval_System은 Authority_System을 통해 권한을 검증하고 수행자 정보, 액션 타입, 변경 전후 상태를 모두 표시 SHALL
7. WHEN 프로세스 완료 또는 반려 이벤트 발생 THEN Budget_Approval_System은 외부 감사 시스템에 이벤트를 즉시 발행 SHALL
8. IF 이력 기록 중 오류 발생 THEN Budget_Approval_System은 오류를 로깅하고 관리자에게 알림하되 주 트랜잭션은 계속 진행 SHALL

### Requirement 9: 첨부파일 관리 및 보안

**User Story:** 문서 작성자로서, 각 단계별 문서에 필요한 첨부파일을 업로드하고 관리할 수 있으며, 파일 보안과 접근 권한이 적절히 제어되어 안전한 문서 관리가 가능하다.

#### Acceptance Criteria

1. WHEN 사용자가 첨부파일을 업로드 THEN Budget_Approval_System은 파일 크기(최대 10MB), 형식(PDF, DOC, XLS, JPG, PNG), 개수(최대 5개) 제한을 검증 SHALL
2. WHEN 첨부파일이 업로드 완료 THEN Budget_Approval_System은 Common_System의 파일 관리 기능을 사용하여 파일을 저장하고 문서와 연결 SHALL
3. WHEN 사용자가 첨부파일을 다운로드 THEN Budget_Approval_System은 Authority_System을 통해 접근 권한을 검증하고 허가된 사용자만 다운로드를 허용 SHALL
4. WHEN 문서가 다음 단계로 진행 THEN Budget_Approval_System은 이전 단계의 첨부파일을 자동으로 상속하고 추가 첨부 가능하도록 허용 SHALL
5. WHEN 첨부파일에 바이러스가 감지 THEN Budget_Approval_System은 파일 업로드를 차단하고 사용자에게 경고 메시지를 표시 SHALL
6. WHEN 문서가 완료 또는 반려 상태 THEN Budget_Approval_System은 첨부파일을 읽기 전용으로 변경하고 수정을 차단 SHALL
7. WHEN 첨부파일 보존 기간이 만료 THEN Budget_Approval_System은 Common_System의 보존 정책에 따라 파일을 아카이브하거나 삭제 SHALL
8. IF 첨부파일 업로드 중 오류 발생 THEN Budget_Approval_System은 부분 업로드된 파일을 정리하고 사용자에게 재시도 옵션을 제공 SHALL
