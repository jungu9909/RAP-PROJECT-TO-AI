# Requirements Document

## Introduction

SAP RAP 전표모듈은 예산관리시스템에서 결재 완료된 문서를 SAP 시스템의 전표로 자동 변환하고 생성하는 핵심 모듈입니다. SAP RAP (RESTFUL ABAP Programming) 아키텍처를 기반으로 CDS View, Behavior Definition, Service Definition을 통해 구현되며, 결재 모듈에서 승인된 데이터를 받아 전표 헤더와 라인을 생성하고 SAP 내부 시스템에서 직접 처리합니다. 전표 생성 실패 시 자동 재처리 메커니즘을 제공하며, 모든 처리 과정은 감사 로그로 7년간 보존됩니다.

## Glossary

- **SAP_RAP_System**: SAP RAP 아키텍처 기반 전표 관리 시스템
- **Journal_Entity**: 전표 헤더 및 라인 정보를 관리하는 RAP 엔티티
- **Approval_Module**: 결재 승인 처리를 담당하는 외부 모듈
- **Budget_Module**: 예산 집행 및 확정을 관리하는 모듈
- **Retry_Queue**: 실패한 전표 생성 건을 관리하는 재처리 큐
- **Exchange_Rate_Service**: 환율 정보를 제공하는 내부 서비스
- **Audit_Log**: 전표 처리 과정의 모든 이력을 기록하는 감사 로그

## Requirements

### Requirement 1: 전표 자동 생성

**User Story:** As a 시스템 관리자, I want 결재 완료 문서가 자동으로 전표로 변환되기를, so that 수동 입력 없이 SAP 시스템 내에서 전표를 생성할 수 있다.

#### Acceptance Criteria

1. WHEN 결재 모듈에서 `APPROVED` 또는 `EXECUTION_ORDERED` 상태 이벤트를 수신하면, THE SAP_RAP_System SHALL 전표 생성 프로세스를 자동으로 시작해야 한다
2. WHEN 전표 생성 요청을 받으면, THE SAP_RAP_System SHALL 결재 데이터를 전표 헤더(`ZEA_JOURNAL_HDR`)와 라인(`ZEA_JOURNAL_LINE`)으로 매핑해야 한다
3. WHEN 전표 데이터를 매핑할 때, THE SAP_RAP_System SHALL 차변 합계와 대변 합계가 일치하는지 검증하고, 불일치 시 `VALIDATION_ERROR`를 반환해야 한다
4. WHEN 전표 생성이 완료되면, THE SAP_RAP_System SHALL 전표 상태를 `PENDING`으로 설정하고 전표 ID를 반환해야 한다
5. WHEN 전표 생성 중 오류가 발생하면, THE SAP_RAP_System SHALL 명확한 오류 메시지와 함께 실패 사유를 기록해야 한다

### Requirement 2: 멱등성 보장

**User Story:** As a 시스템 관리자, I want 동일한 결재 문서로 중복 전표가 생성되지 않기를, so that 데이터 무결성을 유지할 수 있다.

#### Acceptance Criteria

1. WHEN 전표 생성 요청 시, THE SAP_RAP_System SHALL `idempotent_key`가 필수로 포함되어야 한다
2. WHEN 동일한 `idempotent_key`로 재요청하면, THE SAP_RAP_System SHALL 중복 생성을 방지하고 기존 전표 ID를 반환해야 한다
3. WHEN 동시에 동일한 `idempotent_key`로 요청이 들어오면, THE SAP_RAP_System SHALL DB unique 제약으로 하나만 처리되어야 한다
4. WHEN 멱등키 검증이 실패하면, THE SAP_RAP_System SHALL 전표 생성을 중단하고 중복 생성 방지 메시지를 반환해야 한다

### Requirement 3: 환율 스냅샷 관리

**User Story:** As a 재무 담당자, I want 전표 생성 시점의 환율이 정확히 기록되기를, so that 나중에 환율 변동과 무관하게 정확한 금액을 확인할 수 있다.

#### Acceptance Criteria

1. WHEN 전표를 생성할 때, THE SAP_RAP_System SHALL 해당 시점의 환율을 조회하여 `ZEA_EXCHANGE_RATE` 테이블에 스냅샷으로 저장해야 한다
2. WHEN Exchange_Rate_Service가 응답하지 않으면, THE SAP_RAP_System SHALL 전일 기준 fallback 환율을 사용하고 경고를 기록해야 한다
3. WHEN 전표를 재처리할 때, THE SAP_RAP_System SHALL 기존에 저장된 환율 스냅샷을 재사용해야 한다
4. WHEN 환율 스냅샷을 저장할 때, THE SAP_RAP_System SHALL 기준 통화, 대상 통화, 환율, 캡처 시각, 제공자 정보를 모두 포함해야 한다

### Requirement 4: SAP 내부 시스템 연동

**User Story:** As a 시스템 관리자, I want 전표가 SAP 시스템 내부에서 안전하게 처리되기를, so that 외부 인터페이스 없이 직접 전표를 생성할 수 있다.

#### Acceptance Criteria

1. WHEN 전표 데이터가 준비되면, THE SAP_RAP_System SHALL SAP 내부 BAPI 또는 EML을 통해 전표를 생성해야 한다
2. WHEN SAP 내부에서 전표를 생성할 때, THE SAP_RAP_System SHALL 사용자 권한 및 인증을 검증해야 한다
3. WHEN 전표 생성 결과를 받으면, THE SAP_RAP_System SHALL 성공/실패 여부를 파싱하여 전표 상태를 업데이트해야 한다
4. WHEN 전표 생성이 30초 이상 지연되면, THE SAP_RAP_System SHALL 타임아웃 처리하고 재시도 로직을 실행해야 한다
5. WHEN 전표 생성이 성공하면, THE SAP_RAP_System SHALL 전표 상태를 `SUCCESS`로 변경하고 예산 확정 이벤트를 발행해야 한다

### Requirement 5: 실패 처리 및 재시도

**User Story:** As a 운영자, I want 전표 생성 실패 건이 자동으로 재처리되기를, so that 수동 개입 없이 대부분의 오류를 해결할 수 있다.

#### Acceptance Criteria

1. WHEN 전표 생성이 실패하면, THE SAP_RAP_System SHALL 실패 정보를 `ZEA_FAILED_QUEUE`에 저장하고 상태를 `FAILED`로 설정해야 한다
2. WHEN 실패 건의 재시도 횟수가 3회 미만이면, THE SAP_RAP_System SHALL 자동으로 `RETRY_WAIT` 상태로 전환하고 5분 후 재시도해야 한다
3. WHEN 재시도가 3회를 초과하면, THE SAP_RAP_System SHALL `FAILED_FINAL` 상태로 표시하고 운영자에게 알림을 발송해야 한다
4. WHEN 운영자가 수동 재처리를 요청하면, THE SAP_RAP_System SHALL 재시도 횟수를 초기화하고 즉시 재처리를 실행해야 한다
5. WHEN 재처리가 성공하면, THE SAP_RAP_System SHALL 실패 큐에서 제거하고 이력을 `RETRY_SUCCEEDED`로 업데이트해야 한다

### Requirement 6: 감사 로그 및 이력 관리

**User Story:** As a 감사 담당자, I want 모든 전표 처리 과정이 기록되기를, so that 규정 준수와 문제 추적이 가능하다.

#### Acceptance Criteria

1. WHEN 전표 생성, 실패, 재처리 이벤트가 발생하면, THE SAP_RAP_System SHALL `ZEA_JOURNAL_HISTORY`에 불변 기록으로 저장해야 한다
2. WHEN Audit_Log를 저장할 때, THE SAP_RAP_System SHALL 액션 유형, 실행자, 타임스탬프, 요약 정보를 포함해야 한다
3. WHEN 외부 시스템에 전송한 payload를 저장할 때, THE SAP_RAP_System SHALL 민감 데이터를 마스킹해야 한다
4. WHEN Audit_Log를 조회할 때, THE SAP_RAP_System SHALL 수정이나 삭제가 불가능해야 한다
5. WHEN 전표 및 이력 데이터를 보관할 때, THE SAP_RAP_System SHALL 7년 이상 보존 정책을 적용해야 한다

### Requirement 7: 예산 모듈 연동

**User Story:** As a 예산 담당자, I want 전표 생성 성공 시 예산이 자동으로 확정되기를, so that 예산 집행 상태가 실시간으로 반영된다.

#### Acceptance Criteria

1. WHEN 전표 생성이 성공하면, THE SAP_RAP_System SHALL `budget.execution.confirmed` 이벤트를 발행해야 한다
2. WHEN 예산 확정 이벤트를 발행할 때, THE SAP_RAP_System SHALL 전표 ID, 금액, 프로젝트 정보를 포함해야 한다
3. WHEN 전표 생성이 실패하면, THE SAP_RAP_System SHALL 예산 확정 이벤트를 발행하지 않아야 한다
4. WHEN 재처리로 전표가 성공하면, THE SAP_RAP_System SHALL 그때 예산 확정 이벤트를 발행해야 한다

### Requirement 8: Fiori UI 운영 모니터링

**User Story:** As a 운영자, I want 전표 상태와 실패 건을 Fiori UI에서 실시간으로 모니터링할 수 있기를, so that 문제를 빠르게 파악하고 대응할 수 있다.

#### Acceptance Criteria

1. WHEN 운영자가 전표 목록 화면에 접근하면, THE SAP_RAP_System SHALL 상태별, 기간별, 금액별로 필터링된 전표 목록을 조회할 수 있어야 한다
2. WHEN 운영자가 실패 큐 화면에 접근하면, THE SAP_RAP_System SHALL 실패 코드, 재시도 횟수, 다음 재시도 예정 시각을 확인할 수 있어야 한다
3. WHEN 운영자가 실패 건을 선택하면, THE SAP_RAP_System SHALL 재시도 또는 취소 액션을 실행할 수 있어야 한다
4. WHEN 운영자가 전표 이력을 조회하면, THE SAP_RAP_System SHALL 타임라인 형태로 모든 처리 과정을 확인할 수 있어야 한다
5. WHEN 중요 이벤트가 발생하면, THE SAP_RAP_System SHALL SAP 알림 시스템을 통해 실시간 알림을 받아야 한다

### Requirement 9: 엑셀 업로드 전표 생성

**User Story:** As a 회계 담당자, I want 엑셀 파일로 대량의 전표를 업로드할 수 있기를, so that 수동 입력 없이 효율적으로 전표를 생성할 수 있다.

#### Acceptance Criteria

1. WHEN 사용자가 엑셀 파일을 업로드하면, THE SAP_RAP_System SHALL 헤더(6행)와 데이터(7행 이후)를 파싱해야 한다
2. WHEN 엑셀 데이터를 파싱할 때, THE SAP_RAP_System SHALL 필수 컬럼(전기일자, 차대 구분, 계정 코드, 전표통화금액, 통화키)이 모두 존재해야 한다
3. WHEN 금액 계산 시, THE SAP_RAP_System SHALL 전표통화금액 × 환율 = 현지금액 일관성을 검증해야 한다
4. WHEN 전표를 생성할 때, THE SAP_RAP_System SHALL 차변 합계와 대변 합계가 일치해야 한다 (전표통화/현지금액 모두)
5. WHEN 업로드가 완료되면, THE SAP_RAP_System SHALL 행별 성공/실패 결과와 오류 메시지를 제공해야 한다

### Requirement 10: 세무 및 BP 처리

**User Story:** As a 회계 담당자, I want 전표에 세금 코드와 BP 정보가 자동으로 처리되기를, so that 세무 신고와 채권/채무 관리가 정확하게 이루어진다.

#### Acceptance Criteria

1. WHEN 세금 코드가 입력되면, THE SAP_RAP_System SHALL 과세표준액과 세액을 자동으로 계산해야 한다
2. WHEN 부가세사업장과 국가를 입력하면, THE SAP_RAP_System SHALL 유효한 매핑인지 검증해야 한다
3. WHEN BP 유형과 코드를 입력하면, THE SAP_RAP_System SHALL 매입/매출 방향과 일치하는지 확인해야 한다
4. WHEN BP 정보가 있는 전표를 생성하면, THE SAP_RAP_System SHALL AP/AR 오픈아이템을 자동으로 생성해야 한다
5. WHEN 지급조건, 지급방법, 지급예정일을 입력하면, THE SAP_RAP_System SHALL 논리적 일관성(전기일자 이후)을 검증해야 한다

### Requirement 11: 원가 객체 및 조직 검증

**User Story:** As a 원가 담당자, I want 전표의 원가 객체가 유효한지 자동으로 검증되기를, so that 잘못된 원가 배부를 방지할 수 있다.

#### Acceptance Criteria

1. WHEN 코스트센터를 입력하면, THE SAP_RAP_System SHALL 유효기간과 사용 여부를 확인해야 한다
2. WHEN WBS와 활동을 입력하면, THE SAP_RAP_System SHALL 프로젝트 구조와 일치하는지 검증해야 한다
3. WHEN 사원코드를 입력하면, THE SAP_RAP_System SHALL 해당 직원이 존재하고 활성 상태인지 확인해야 한다
4. WHEN 원가 객체가 유효하지 않으면, THE SAP_RAP_System SHALL 명확한 오류 메시지와 함께 전표 생성을 거부해야 한다

### Requirement 12: RAP 아키텍처 준수

**User Story:** As a 개발자, I want SAP RAP 표준 아키텍처를 준수하기를, so that 유지보수성과 확장성을 보장할 수 있다.

#### Acceptance Criteria

1. THE SAP*RAP_System SHALL Interface View (ZI*\_), Root View (ZR\_\_), Consumption View (ZC\_\*) 3계층 구조를 따라야 한다
2. THE SAP_RAP_System SHALL Behavior Definition에서 Validation은 `on save`, Determination은 `on modify` 타이밍을 사용해야 한다
3. THE SAP_RAP_System SHALL 모든 EML 작업에 `IN LOCAL MODE`를 사용해야 한다
4. THE SAP_RAP_System SHALL 에러 메시지를 한글로 작성하고 `failed`와 `reported` 테이블 모두에 에러를 보고해야 한다
5. THE SAP_RAP_System SHALL 모든 사용자 대면 필드에 한글 레이블을 추가해야 한다

## Non-Functional Requirements

### Performance

- 단건 전표 생성 응답 시간: 2초 이내
- 배치 처리 성능: 1만건/시간
- 환율 조회 응답 시간: 500ms 이내
- SAP 내부 BAPI 호출 타임아웃: 30초

### Reliability

- 전표 생성 성공률: 99.9% 이상
- 자동 재시도: 최대 3회, 5분 간격
- 실패 건 재처리 SLA: 30분 이내
- 서킷브레이커: 연속 실패 5회 시 활성화

### Security

- SAP 내부 인증: 사용자 권한 기반 접근 제어
- API 인증: SAP 표준 인증 메커니즘
- 운영자 기능: 추가 권한 검증
- 민감 데이터: 로그에서 마스킹 처리

### Compliance

- 데이터 보존: 전표 및 이력 7년 이상
- 감사 로그: Append Only, 수정 불가
- 감사 이벤트: SAP 감사 시스템과 동기화
- 백업: SAP 표준 백업 정책 준수

### Scalability

- 동시 전표 생성: 100건/초
- 실패 큐 크기: 최대 10,000건
- 이력 데이터: 파티셔닝으로 성능 유지
- 메모리 사용량: 최적화된 CDS View 활용

## Technical Constraints

- SAP RAP (RESTFUL ABAP Programming) 아키텍처 사용
- CDS View 3계층 구조 (Interface, Root, Consumption)
- Behavior Definition 및 Implementation 활용
- Service Definition 및 Binding (OData V4)
- Fiori Elements 기반 UI 구현
- SAP 표준 BAPI 및 EML 사용
- ABAP Unit Test 기반 테스트 구현
