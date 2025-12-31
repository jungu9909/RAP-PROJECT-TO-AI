# 전자결재 모듈 요구사항 문서

## Introduction

전자결재 모듈은 예산관리시스템의 핵심 워크플로우 엔진으로, 17종의 품의/결의 문서에 대한 작성, 승인, 집행, 정산까지의 전체 생명주기를 관리합니다. 본 모듈은 조직 계층 기반의 자동 결재선 산출, 예산 가용성 실시간 검증, 품의→결의 전환, 집행지시 및 회계 전표 연동을 통합하여 투명하고 효율적인 예산 집행 프로세스를 제공합니다.

주요 목표:

- 17종 전자결재 문서(품의 8종, 결의 9종)의 통합 관리
- 상태머신 기반의 명확한 워크플로우 제어
- 결재선 정책과 예산 통제의 자동화된 결합
- 품의→결의 전환 및 집행 이후 정산까지의 완전한 추적성
- 감사 및 컴플라이언스 요구사항 충족

## Requirements

### Requirement 1: 품의/결의 문서 작성 및 관리

**User Story:** 예산 집행 담당자로서, 17종의 품의/결의 문서를 유형별 템플릿에 따라 작성하고 임시저장할 수 있어야 하며, 필수 필드와 첨부 규칙이 자동으로 검증되어 오류 없는 문서를 상신할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 문서 작성 화면에 접근 THEN 시스템은 17종 문서 유형(품의 8종: 구매/제조/수리/외부거래처/내부직원/기타소득자/기타/수입, 결의 9종: 지출/공사/용역/구입/수입/여입/반납/여비/봉급)을 선택 가능하도록 제공 SHALL
2. WHEN 사용자가 특정 문서 유형을 선택 THEN 시스템은 해당 유형의 템플릿(`APR_DOC_TEMPLATE`)을 조회하여 필수 필드, 증빙 규칙, 입력 제약을 자동으로 적용 SHALL
3. WHEN 사용자가 문서 기본 정보(제목, 조직, 프로젝트, 세목, 금액, 통화)를 입력 THEN 시스템은 React Hook Form + Zod 스키마로 실시간 검증을 수행하고 오류 메시지를 표시 SHALL
4. WHEN 사용자가 문서 분류 정보를 설정 THEN 시스템은 분류코드(공통코드), 보안등급(1~5), 보존기간(1년~영구), 공개여부(부서원 열람/결재선만), 긴급결재 여부, 키워드를 입력받아 저장 SHALL
5. WHEN 사용자가 라인 항목(품목 설명, 수량, 단가, 금액, VAT)을 추가 THEN 시스템은 각 라인의 금액 계산을 자동으로 수행하고 총액을 업데이트 SHALL
6. WHEN 사용자가 첨부파일을 업로드 THEN 시스템은 Supabase Storage에 저장하고 문서와 연결하며, 파일 크기 및 형식 제한을 검증 SHALL
7. WHEN 사용자가 임시저장을 요청 THEN 시스템은 문서를 `DRAFT` 상태로 저장하고 자동 생성된 문서번호(P/R+연도+순번)를 부여 SHALL
8. WHEN 사용자가 임시저장된 문서를 수정 THEN 시스템은 작성자 본인만 수정 가능하도록 권한을 검증하고 수정 이력을 기록 SHALL
9. WHEN 문서가 공개(is_public=true)로 설정 THEN 같은 부서의 모든 직원이 문서를 조회할 수 있어야 하며, 비공개(is_public=false)인 경우 결재선 참여자와 회람자만 조회 가능 SHALL
10. WHEN 문서가 긴급(is_urgent=true)으로 설정 THEN 결재자에게 긴급 문서임을 시각적으로 표시하고 우선 처리 알림을 발송 SHALL
11. IF 리치 텍스트 필드(설명, 의견)가 입력되면 THEN 시스템은 DOMPurify로 XSS 방지 정화를 수행 SHALL

### Requirement 2: 문서 상태 관리 및 워크플로우

**User Story:** 결재 프로세스 관리자로서, 문서가 명확한 상태머신에 따라 전환되고 각 상태 변경이 추적되어, 워크플로우의 투명성과 무결성을 보장받을 수 있다.

#### Acceptance Criteria

1. WHEN 시스템이 초기화 THEN 문서 상태는 `DRAFT`, `SUBMITTED`, `UNDER_REVIEW`, `APPROVED`, `REJECTED`, `EXECUTION_ORDERED`, `SETTLED` 중 하나 SHALL
2. WHEN 문서가 `DRAFT` 상태 THEN 작성자는 `SUBMITTED`로 상신하거나 삭제할 수 있으며, 다른 상태로의 직접 전환은 차단 SHALL
3. WHEN 문서가 `SUBMITTED` 상태 THEN 시스템은 자동으로 `UNDER_REVIEW`로 전환하거나 결재자가 `REJECTED`로 반려 가능 SHALL
4. WHEN 문서가 `UNDER_REVIEW` 상태 THEN 결재자는 `APPROVED` 또는 `REJECTED`로 결정 가능 SHALL
5. WHEN 문서가 `APPROVED` 상태 THEN 집행 담당자는 `EXECUTION_ORDERED`로 집행지시를 발행 가능 SHALL
6. WHEN 문서가 `EXECUTION_ORDERED` 상태 THEN 집행 완료 후 `SETTLED`로 정산 완료 처리 가능 SHALL
7. WHEN 문서가 `REJECTED` 상태 THEN 작성자는 수정 후 `DRAFT`로 되돌려 재상신 가능하거나 문서를 종료 가능 SHALL
8. WHEN 상태 전환이 발생 THEN 시스템은 `APR_DOC_HISTORY`에 액션 타입, 수행자, 시각, 사유를 불변 기록으로 저장 SHALL
9. WHEN 상태 전환이 완료 THEN 시스템은 관련 사용자(작성자, 다음 결재자, 감사자)에게 알림을 발송 SHALL
10. IF 허용되지 않은 상태 전환이 시도되면 THEN 시스템은 오류 메시지와 함께 요청을 거부 SHALL

### Requirement 3: 결재선 자동 산출 및 관리

**User Story:** 결재 정책 관리자로서, 문서의 금액, 세목, 조직 정보에 따라 결재선이 자동으로 생성되고, 결재자 부재 시 대리자가 자동 지정되어 결재 지연을 최소화할 수 있다.

#### Acceptance Criteria

1. WHEN 문서가 상신(`SUBMITTED`) THEN 시스템은 문서 정보(금액, 세목, 조직)를 기반으로 결재선 정책을 조회 SHALL
2. WHEN 결재선 정책이 조회 THEN 시스템은 조직 정책 > 세목 정책 > 기본 정책 순서로 우선순위를 적용 SHALL
3. WHEN 금액이 예산 한도를 초과 THEN 시스템은 상위 결재자를 자동으로 추가하거나 상위 결재 정책을 적용 SHALL
4. WHEN 결재선이 생성 THEN 시스템은 최대 5단계까지 결재자를 배정하고 각 단계의 순서를 명확히 설정 SHALL
5. WHEN 결재자가 부재 또는 휴가 상태 THEN 시스템은 권한 모듈에서 대리자 정보를 조회하여 자동으로 `delegate_id`에 할당 SHALL
6. WHEN 결재선이 생성 완료 THEN 시스템은 각 결재자의 권한을 검증하고 권한이 없는 경우 오류를 반환 SHALL
7. WHEN 결재선 생성 시간이 2초를 초과 THEN 시스템은 성능 경고를 로깅하고 모니터링 알림을 발송 SHALL
8. IF 결재선 생성 중 오류 발생 THEN 시스템은 문서 상태를 `DRAFT`로 되돌리고 작성자에게 오류 사유를 통지 SHALL

### Requirement 4: 결재 처리 및 승인 흐름

**User Story:** 결재자로서, 결재 대기 문서를 조회하고 승인 또는 반려를 처리할 수 있으며, 결재 순서가 보장되고 처리 이력이 명확히 기록되어 책임 추적이 가능하다.

#### Acceptance Criteria

1. WHEN 결재자가 결재 대기함에 접근 THEN 시스템은 해당 결재자가 현재 단계의 결재자로 지정된 문서 목록을 표시 SHALL
2. WHEN 결재자가 문서 상세를 조회 THEN 시스템은 문서 내용, 라인 항목, 첨부파일, 결재선, 이력을 모두 표시 SHALL
3. WHEN 결재자가 승인을 처리 THEN 시스템은 현재 결재 단계를 완료하고 다음 결재자에게 알림을 발송 SHALL
4. WHEN 결재자가 반려를 처리 THEN 시스템은 문서 상태를 `REJECTED`로 변경하고 작성자에게 반려 사유와 함께 통지 SHALL
5. WHEN 마지막 결재자가 승인 THEN 시스템은 문서 상태를 `APPROVED`로 변경하고 예산 예약을 자동으로 수행 SHALL
6. WHEN 결재 처리가 완료 THEN 시스템은 `APR_DOC_HISTORY`에 결재자, 결정 시각, 의견을 기록 SHALL
7. WHEN 결재 순서를 건너뛰거나 중복 승인 시도 THEN 시스템은 요청을 거부하고 오류 메시지를 반환 SHALL
8. WHEN 결재 처리 시간이 1초를 초과 THEN 시스템은 성능 경고를 로깅 SHALL
9. IF 결재자가 권한이 없는 문서에 접근 시도 THEN 시스템은 접근을 차단하고 감사 로그에 기록 SHALL

### Requirement 5: 품의→결의 전환

**User Story:** 예산 집행 담당자로서, 승인된 품의 문서를 결의 문서로 전환하여 실제 집행 프로세스를 시작할 수 있으며, 예약된 예산이 자동으로 이관되어 수작업 오류를 방지할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 품의→결의 전환을 요청 THEN 시스템은 해당 품의가 `APPROVED` 상태인지 검증 SHALL
2. WHEN 품의가 승인 상태 THEN 시스템은 품의 유형에 매핑된 결의 유형을 자동으로 선택 SHALL
3. WHEN 결의 문서가 생성 THEN 시스템은 품의의 기본 정보(조직, 프로젝트, 세목, 금액, 첨부)를 상속 SHALL
4. WHEN 결의 문서가 생성 THEN 시스템은 품의의 예약액을 결의로 이관하고 품의의 예약 상태를 업데이트 SHALL
5. WHEN 전환이 완료 THEN 시스템은 품의와 결의 간 링크를 `APR_DOC_HDR`의 `source_doc_id` 필드에 저장 SHALL
6. WHEN 전환이 완료 THEN 시스템은 전환 이력을 `APR_DOC_HISTORY`에 기록하고 작성자에게 통지 SHALL
7. IF 품의가 승인 상태가 아니면 THEN 시스템은 전환을 거부하고 오류 메시지를 반환 SHALL
8. IF 전환 중 오류 발생 THEN 시스템은 트랜잭션을 롤백하고 예약액 이관을 취소 SHALL

### Requirement 6: 예산 가용성 검증 및 연동

**User Story:** 예산 관리자로서, 문서 상신 시 예산 가용성이 실시간으로 검증되고, 예산 부족 시 상신이 차단되거나 상위 결재가 자동으로 추가되어 예산 초과를 방지할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 문서를 상신 THEN 시스템은 예산 모듈의 가용성 검증 API(`/api/budget/availability`)를 호출 SHALL
2. WHEN 예산 검증 API가 호출 THEN 시스템은 문서의 조직, 프로젝트, 세목, 금액 정보를 전달 SHALL
3. WHEN 예산이 충분 THEN 시스템은 문서 상태를 `SUBMITTED`로 변경하고 결재선을 생성 SHALL
4. WHEN 예산이 부족하지만 허용 범위 내 THEN 시스템은 상위 결재자를 자동으로 추가하고 상신을 허용 SHALL
5. WHEN 예산이 허용 범위를 초과 THEN 시스템은 상신을 차단하고 사용자에게 예산 부족 메시지와 가용 금액을 표시 SHALL
6. WHEN 예산 검증 API 응답 시간이 500ms를 초과 THEN 시스템은 성능 경고를 로깅하고 모니터링 알림을 발송 SHALL
7. IF 예산 검증 API 호출이 실패 THEN 시스템은 재시도(최대 3회)를 수행하고 실패 시 상신을 차단 SHALL
8. IF 예산 검증 결과가 불명확 THEN 시스템은 보수적으로 상신을 차단하고 관리자에게 알림 SHALL

### Requirement 7: 예산 예약 및 확정

**User Story:** 예산 집행 담당자로서, 승인된 문서의 예산이 자동으로 예약되고 집행지시 시 확정되어, 예산 이중 사용을 방지하고 정확한 예산 집행 현황을 파악할 수 있다.

#### Acceptance Criteria

1. WHEN 문서가 최종 승인(`APPROVED`) THEN 시스템은 예산 모듈의 예약 API(`/api/budget/reservations`)를 호출하여 예산을 예약 SHALL
2. WHEN 예산 예약이 성공 THEN 시스템은 예약 ID를 문서에 연결하고 `BUD_RESERVATION` 테이블에 기록 SHALL
3. WHEN 집행지시가 발행(`EXECUTION_ORDERED`) THEN 시스템은 예산 모듈의 확정 API(`/api/budget/executions`)를 호출하여 예약을 확정으로 전환 SHALL
4. WHEN 예산 확정이 성공 THEN 시스템은 예약 상태를 해제하고 확정 ID를 `BUD_EXECUTION` 테이블에 기록 SHALL
5. WHEN 문서가 반려(`REJECTED`) THEN 시스템은 예약된 예산을 자동으로 해제하고 가용액을 복원 SHALL
6. WHEN 예산 예약/확정 API 호출이 실패 THEN 시스템은 재시도(최대 3회)를 수행하고 실패 시 보상 트랜잭션(예약 취소)을 실행 SHALL
7. WHEN 예산 처리가 완료 THEN 시스템은 처리 결과를 `APR_DOC_HISTORY`에 기록 SHALL
8. IF 예산 예약/확정 중 오류 발생 THEN 시스템은 문서 상태를 이전 상태로 롤백하고 관리자에게 알림 SHALL

### Requirement 8: 집행지시 생성 및 관리

**User Story:** 집행 담당자로서, 승인된 결의 문서에 대해 집행지시를 발행하고 전표 생성을 요청할 수 있으며, 집행 완료 후 정산 상태로 전환하여 전체 프로세스를 완료할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 집행지시를 요청 THEN 시스템은 해당 문서가 `APPROVED` 상태이고 결의 유형인지 검증 SHALL
2. WHEN 집행지시가 생성 THEN 시스템은 집행 예정일, 지시 사항, 집행 담당자 정보를 입력받아 저장 SHALL
3. WHEN 집행지시가 생성 THEN 시스템은 문서 상태를 `EXECUTION_ORDERED`로 변경하고 예산 확정을 수행 SHALL
4. WHEN 집행지시가 생성 THEN 시스템은 전표 모듈의 전표 생성 API(`/api/voucher/requests`)를 호출하여 회계 전표를 요청 SHALL
5. WHEN 전표 생성이 성공 THEN 시스템은 전표 ID를 집행지시에 연결하고 이력을 기록 SHALL
6. WHEN 집행이 완료 THEN 사용자는 집행 완료 처리를 수행하고 시스템은 문서 상태를 `SETTLED`로 변경 SHALL
7. WHEN 집행이 완료 THEN 시스템은 정산 완료 이벤트(`ExecutionSettled`)를 발행하고 관련 시스템에 통지 SHALL
8. IF 전표 생성 API 호출이 실패 THEN 시스템은 재시도(최대 3회)를 수행하고 실패 시 집행지시를 보류 상태로 변경 SHALL

### Requirement 9: 결재 이력 추적 및 감사

**User Story:** 감사 담당자로서, 모든 결재 과정의 상세 이력을 조회하고 처리 시간을 분석할 수 있으며, 이력이 불변으로 보관되어 감사 추적성을 보장받을 수 있다.

#### Acceptance Criteria

1. WHEN 문서의 상태가 변경되거나 결재 처리가 발생 THEN 시스템은 `APR_DOC_HISTORY`에 액션 타입, 수행자, 시각, 상세 내용을 자동으로 기록 SHALL
2. WHEN 이력이 기록 THEN 시스템은 `immutable` 플래그를 `true`로 설정하여 수정/삭제를 차단 SHALL
3. WHEN 사용자가 문서 이력을 조회 THEN 시스템은 시간 순서대로 정렬된 이력 목록을 표시 SHALL
4. WHEN 감사자가 이력을 조회 THEN 시스템은 수행자 정보, 액션 타입, 변경 전후 상태, 의견을 모두 표시 SHALL
5. WHEN 이력 데이터가 7년 이상 경과 THEN 시스템은 아카이브 정책에 따라 별도 저장소로 이관하되 조회는 가능하도록 유지 SHALL
6. WHEN 결재 완료 또는 집행지시 이벤트 발생 THEN 시스템은 외부 감사 시스템에 이벤트를 즉시 발행 SHALL
7. WHEN 이력 조회 요청이 발생 THEN 시스템은 조회 권한을 검증하고 권한이 없는 경우 접근을 차단 SHALL
8. IF 이력 기록 중 오류 발생 THEN 시스템은 오류를 로깅하고 관리자에게 알림하되 주 트랜잭션은 계속 진행 SHALL
