# Design Document

## Overview

전표(Journal) 모듈은 결재 완료 문서를 SAP 전표로 자동 변환하고 생성하는 시스템입니다. 멱등성 보장, 환율 스냅샷, 자동 재처리, 감사 로그를 핵심 기능으로 하며, OData/SOAP 인터페이스를 통해 SAP 시스템과 안전하게 연동합니다.

## Architecture

### System Architecture

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        UI[Dashboard UI<br/>TanStack Query]
    end

    subgraph "API Layer"
        API[Next.js API Routes]
        CREATE[/api/journal/create]
        RETRY[/api/journal/retry]
        SAP_CB[/api/journal/sap-callback]
        RATES[/api/journal/rates]
    end

    subgraph "Service Layer"
        MAPPER[Mapper Service]
        IDEM[Idempotency Service]
        SAP_ADAPTER[SAP Adapter]
        RETRY_QUEUE[Retry Queue Service]
        AUDIT[Audit Publisher]
    end

    subgraph "Data Layer"
        DB[(Supabase PostgreSQL)]
        REDIS[(Redis Queue)]
    end

    subgraph "External Systems"
        APPROVAL[Approval Module]
        SAP[SAP System<br/>OData/SOAP]
        BUDGET[Budget Module]
        RATE_SVC[Exchange Rate Service]
    end

    APPROVAL -->|Approved Event| CREATE
    CREATE --> MAPPER
    MAPPER --> IDEM
    IDEM --> DB
    MAPPER --> SAP_ADAPTER
    SAP_ADAPTER --> SAP
    SAP -->|Response| SAP_CB
    SAP_CB --> AUDIT
    AUDIT --> DB
    SAP_CB -->|Success| BUDGET
    SAP_CB -->|Failure| RETRY_QUEUE
    RETRY_QUEUE --> REDIS
    RETRY_QUEUE --> DB
    RETRY --> RETRY_QUEUE
    RETRY_QUEUE --> SAP_ADAPTER
    RATES --> RATE_SVC
    RATES --> DB
    UI --> API
    API --> DB
```

### Data Flow

1. **전표 생성 플로우**
   - 결재 모듈 → Webhook → `/api/journal/create`
   - 입력 검증 → 멱등키 확인 → 데이터 매핑
   - 환율 스냅샷 생성 → DB 저장
   - SAP Adapter 호출 → 비동기 전송
   - 응답 수신 → 상태 업데이트 → 이력 기록

2. **재처리 플로우**
   - 실패 감지 → 실패 큐 적재
   - Cron Job → 재시도 대상 조회
   - 재시도 실행 → 성공/실패 판단
   - 성공 시 큐 제거, 실패 시 카운트 증가

3. **모니터링 플로우**
   - UI 요청 → API 조회
   - 필터/페이지네이션 적용
   - 실시간 폴링 → 상태 업데이트

## Components and Interfaces

### 1. API Endpoints

#### POST `/api/journal/create`

```typescript
interface CreateJournalRequest {
  sourceDocId: string;
  sourceType: "APPROVAL" | "SETTLEMENT";
  approvalStatus: string;
  lines: JournalLine[];
  totalDebit: number;
  totalCredit: number;
  currency: string;
  postingDate: string;
  idempotentKey: string;
}

interface CreateJournalResponse {
  journalId: string;
  status: "PENDING" | "PROCESSING";
}
```

#### POST `/api/journal/retry`

```typescript
interface RetryJournalRequest {
  queueId: string;
  mode: "AUTO" | "MANUAL";
}

interface RetryJournalResponse {
  success: boolean;
  journalId: string;
  newStatus: string;
}
```

#### POST `/api/journal/sap-callback`

```typescript
interface SAPCallbackRequest {
  journalId: string;
  success: boolean;
  responseCode: string;
  message: string;
  sapDocumentNumber?: string;
}
```

#### GET `/api/journal/list`

```typescript
interface ListJournalsQuery {
  status?: string[];
  dateFrom?: string;
  dateTo?: string;
  minAmount?: number;
  maxAmount?: number;
  page?: number;
  pageSize?: number;
}

interface ListJournalsResponse {
  journals: Journal[];
  total: number;
  page: number;
  pageSize: number;
}
```

#### POST `/api/journal/upload`

```typescript
interface UploadJournalRequest {
  file: File; // Excel file (.xlsx)
}

interface UploadJournalResponse {
  totalRows: number;
  successCount: number;
  failureCount: number;
  results: UploadResult[];
}

interface UploadResult {
  rowNumber: number;
  success: boolean;
  journalId?: string;
  errors?: string[];
}

// Excel Column Mapping (Row 6 = Header, Row 7+ = Data)
interface ExcelJournalRow {
  증빙일자: string; // Col A - Posting Reference Date
  전기일자: string; // Col B - Posting Date
  차대구분: "S" | "H"; // Col C - Debit/Credit (S=Debit, H=Credit)
  코스트센터: string; // Col D - Cost Center
  계정코드: string; // Col E - GL Account (Required)
  적요: string; // Col F - Description
  통화키: string; // Col G - Currency (Required)
  환율: number; // Col H - Exchange Rate
  전표통화금액: number; // Col I - Amount in Doc Currency (Required)
  현지금액: number; // Col J - Amount in Local Currency
  과세표준액: number; // Col K - Tax Base Amount
  BP유형: string; // Col L - Business Partner Type
  BP코드: string; // Col M - Business Partner Code
  부가세사업장: string; // Col N - Business Place
  세금코드: string; // Col O - Tax Code
  지급조건: string; // Col P - Payment Terms
  지급방법: string; // Col Q - Payment Method
  지급예정일: string; // Col R - Due Date
  국가: string; // Col S - Country
  WBS: string; // Col T - WBS Element
  활동: string; // Col U - Activity
  사원코드: string; // Col V - Employee Code
  참조1: string; // Col W - Reference 1
  참조2: string; // Col X - Reference 2
  참조3: string; // Col Y - Reference 3
}
```

### 2. Service Components

#### Mapper Service

```typescript
class JournalMapper {
  // 결재 데이터를 전표 DTO로 변환
  mapApprovalToJournal(approval: ApprovalDocument): JournalDTO;

  // 엑셀 데이터를 전표 DTO로 변환
  mapExcelToJournal(excelRows: ExcelJournalRow[]): JournalDTO[];

  // 차변/대변 검증
  validateBalance(lines: JournalLine[]): ValidationResult;

  // 프로젝트/코스트센터 매핑
  mapOrganizationData(approval: ApprovalDocument): OrganizationMapping;

  // 금액 계산 검증 (전표통화금액 × 환율 = 현지금액)
  validateAmountCalculation(
    docAmount: number,
    exchangeRate: number,
    localAmount: number
  ): boolean;

  // 세금 계산 (과세표준액 + 세액 = 전표통화금액)
  calculateTax(
    taxBase: number,
    taxCode: string
  ): { taxAmount: number; totalAmount: number };
}
```

#### Idempotency Service

```typescript
class IdempotencyService {
  // 멱등키 생성
  generateKey(sourceDocId: string, sourceType: string): string;

  // 중복 검증 (Redis + DB)
  checkDuplicate(key: string): Promise<boolean>;

  // 락 획득/해제
  acquireLock(key: string, ttl: number): Promise<boolean>;
  releaseLock(key: string): Promise<void>;
}
```

#### SAP Adapter

```typescript
class SAPAdapter {
  // OData 전송
  sendViaOData(journal: JournalDTO): Promise<SAPResponse>;

  // SOAP 전송
  sendViaSOAP(journal: JournalDTO): Promise<SAPResponse>;

  // 토큰 관리
  getAuthToken(): Promise<string>;
  refreshToken(): Promise<string>;

  // 재시도 전략
  retryWithBackoff(fn: () => Promise<any>, maxRetries: number): Promise<any>;
}
```

#### Retry Queue Service

```typescript
class RetryQueueService {
  // 실패 큐 적재
  enqueue(journalId: string, error: Error): Promise<void>;

  // 재시도 대상 조회
  getRetryTargets(): Promise<FailedQueue[]>;

  // 재처리 실행
  processRetry(queueId: string): Promise<RetryResult>;

  // 큐 제거
  dequeue(queueId: string): Promise<void>;
}
```

#### Audit Publisher

```typescript
class AuditPublisher {
  // 이력 기록
  recordHistory(
    journalId: string,
    action: ActionType,
    actor: string,
    payload: any
  ): Promise<void>;

  // 감사 이벤트 발행
  publishAuditEvent(event: AuditEvent): Promise<void>;

  // 민감 데이터 마스킹
  maskSensitiveData(data: any): any;
}
```

### 3. UI Components

#### 공통 템플릿 활용

전표 모듈의 모든 UI 페이지는 `BasePageWithTree` 공통 템플릿을 기반으로 구현합니다.

**BasePageWithTree 주요 기능:**

- 트리 구조 데이터 표시 (TreeTable 컴포넌트)
- 인라인 편집 및 일괄 저장
- 엑셀 업로드/다운로드
- 필터링 및 검색
- 무한 스크롤
- 권한 기반 액션 제어
- 워크플로우 표시

**트리 구조 설계:**

```typescript
interface JournalTreeNode {
  id: string;
  parentId?: string;
  level: number;
  type: "status" | "date" | "journal";
  // 상태별 분류
  // └─ 날짜별 분류
  //    └─ 전표 항목
}
```

**트리 계층 구조:**

1. Level 0: 상태별 그룹 (PENDING, PROCESSING, SUCCESS, FAILED, RETRY_WAIT)
2. Level 1: 날짜별 그룹 (전기일자 기준)
3. Level 2: 개별 전표 항목

#### JournalListPage (전표 목록)

**BasePageWithTree 설정:**

```typescript
<BasePageWithTree
  title="전표 관리"
  description="SAP 전표 생성 및 모니터링"
  icon={FileText}
  data={journalTreeData}
  columns={journalColumns}
  treeOptions={{
    idField: "id",
    parentIdField: "parentId",
    levelField: "level",
    defaultExpanded: true,
    defaultExpandLevel: 1
  }}
  enableTableFilterBar={true}
  filterBarBasicFields={[
    { name: "status", label: "상태", type: "select" },
    { name: "postingDate", label: "전기일자", type: "daterange" },
    { name: "amount", label: "금액", type: "numberrange" }
  ]}
  showDataDownload={true}
  readOnly={false}
  onBatchSave={handleJournalUpdate}
  onDelete={handleJournalDelete}
/>
```

**주요 기능:**

- 상태별 트리 구조 표시
- 전표 상태 배지 (색상 구분)
- 필터링: 상태, 기간, 금액
- 실시간 폴링 (30초 간격, TanStack Query refetchInterval)
- 전표 상세 조회 (행 클릭)
- 엑셀 다운로드

#### FailureQueuePage (실패 큐 모니터링)

**BasePageWithTree 설정:**

```typescript
<BasePageWithTree
  title="실패 큐 관리"
  description="전표 생성 실패 건 모니터링 및 재처리"
  icon={AlertCircle}
  data={failureQueueTreeData}
  columns={failureQueueColumns}
  treeOptions={{
    idField: "queueId",
    parentIdField: "failureCode",
    levelField: "level",
    defaultExpanded: true
  }}
  enableTableFilterBar={true}
  filterBarBasicFields={[
    { name: "failureCode", label: "실패 코드", type: "select" },
    { name: "retryCount", label: "재시도 횟수", type: "numberrange" }
  ]}
  hideAddButton={true}
  hideSaveButton={true}
  readOnly={true}
  comboboxOptions={{
    action: [
      { value: "retry", label: "재시도" },
      { value: "cancel", label: "취소" }
    ]
  }}
  onBatchSave={handleRetryAction}
/>
```

**트리 구조:**

1. Level 0: 실패 코드별 그룹 (VALIDATION_ERROR, SAP-500, SAP-TIMEOUT 등)
2. Level 1: 개별 실패 건

**주요 기능:**

- 실패 코드별 그룹화
- 재시도 횟수 표시
- 다음 재시도 예정 시각 표시
- 재시도/취소 액션 버튼
- 실패 상세 정보 조회

#### JournalHistoryPage (전표 이력)

**BasePageWithTree 설정:**

```typescript
<BasePageWithTree
  title="전표 이력"
  description="전표 처리 과정 타임라인"
  icon={History}
  data={historyTreeData}
  columns={historyColumns}
  treeOptions={{
    idField: "historyId",
    parentIdField: "journalId",
    levelField: "level",
    defaultExpanded: false
  }}
  enableTableFilterBar={true}
  filterBarBasicFields={[
    { name: "actionType", label: "액션 유형", type: "select" },
    { name: "createdAt", label: "발생일시", type: "daterange" }
  ]}
  readOnly={true}
  hideAddButton={true}
  hideSaveButton={true}
  hideDeleteButton={true}
  showDataDownload={true}
/>
```

**트리 구조:**

1. Level 0: 전표별 그룹
2. Level 1: 이력 항목 (시간순 정렬)

**주요 기능:**

- 타임라인 형태 이력 표시
- 액션별 필터링 (CREATED, SENT, FAILED, RETRY_REQUESTED 등)
- 상세 payload 조회 (모달)
- 감사 로그 다운로드 (엑셀)
- 민감 데이터 마스킹 표시

#### 공통 컴포넌트

**JournalStatusBadge**

```typescript
interface JournalStatusBadgeProps {
  status: JournalStatus;
  size?: "sm" | "md" | "lg";
}

// 상태별 색상 매핑
const statusColors = {
  PENDING: "bg-yellow-100 text-yellow-800",
  PROCESSING: "bg-blue-100 text-blue-800",
  SUCCESS: "bg-green-100 text-green-800",
  FAILED: "bg-red-100 text-red-800",
  RETRY_WAIT: "bg-orange-100 text-orange-800",
  CANCELLED: "bg-gray-100 text-gray-800",
};
```

**JournalAmountCell**

```typescript
// 금액 표시 셀 (통화 포맷팅)
interface JournalAmountCellProps {
  amount: number;
  currency: string;
  type: "debit" | "credit";
}
```

**RetryCountdownTimer**

```typescript
// 재시도 카운트다운 타이머
interface RetryCountdownTimerProps {
  nextRetryAt: Date;
  onExpire?: () => void;
}
```

## Data Models

### Database Schema

#### VCH_JOURNAL_HDR (전표 헤더)

```sql
CREATE TABLE vch_journal_hdr (
  journal_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_doc_id UUID NOT NULL,
  source_type TEXT NOT NULL CHECK (source_type IN ('APPROVAL', 'SETTLEMENT')),
  status TEXT NOT NULL CHECK (status IN ('PENDING', 'PROCESSING', 'SUCCESS', 'FAILED', 'RETRY_WAIT', 'CANCELLED')),
  posting_date DATE NOT NULL,
  currency_code CHAR(3) NOT NULL,
  total_debit NUMERIC(18,2) NOT NULL,
  total_credit NUMERIC(18,2) NOT NULL,
  idempotent_key TEXT UNIQUE NOT NULL,
  sap_document_number TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  created_by UUID NOT NULL,
  updated_by UUID NOT NULL
);

CREATE INDEX idx_journal_hdr_status ON vch_journal_hdr(status);
CREATE INDEX idx_journal_hdr_posting_date ON vch_journal_hdr(posting_date);
CREATE INDEX idx_journal_hdr_source_doc ON vch_journal_hdr(source_doc_id);
```

#### VCH_JOURNAL_LINE (전표 라인)

```sql
CREATE TABLE vch_journal_line (
  line_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES vch_journal_hdr(journal_id) ON DELETE CASCADE,
  line_no INT NOT NULL,
  gl_account TEXT NOT NULL,
  debit_amount NUMERIC(18,2) DEFAULT 0,
  credit_amount NUMERIC(18,2) DEFAULT 0,
  cost_center TEXT,
  project_id UUID,
  tax_code TEXT,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_journal_line_journal ON vch_journal_line(journal_id);
CREATE INDEX idx_journal_line_gl_account ON vch_journal_line(gl_account);
```

#### VCH_FAILED_QUEUE (실패 큐)

```sql
CREATE TABLE vch_failed_queue (
  queue_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES vch_journal_hdr(journal_id),
  failure_code TEXT NOT NULL,
  failure_reason TEXT,
  retry_count INT DEFAULT 0,
  next_retry_at TIMESTAMPTZ,
  last_response JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_failed_queue_journal ON vch_failed_queue(journal_id);
CREATE INDEX idx_failed_queue_next_retry ON vch_failed_queue(next_retry_at);
CREATE INDEX idx_failed_queue_retry_count ON vch_failed_queue(retry_count);
```

#### VCH_EXCHANGE_RATE (환율 스냅샷)

```sql
CREATE TABLE vch_exchange_rate (
  snapshot_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES vch_journal_hdr(journal_id),
  base_currency CHAR(3) NOT NULL,
  target_currency CHAR(3) NOT NULL,
  rate NUMERIC(18,6) NOT NULL,
  captured_at TIMESTAMPTZ DEFAULT NOW(),
  source TEXT NOT NULL
);

CREATE INDEX idx_exchange_rate_journal ON vch_exchange_rate(journal_id);
```

#### VCH_JOURNAL_HISTORY (전표 이력)

```sql
CREATE TABLE vch_journal_history (
  history_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES vch_journal_hdr(journal_id),
  action_type TEXT NOT NULL CHECK (action_type IN ('CREATED', 'SENT', 'FAILED', 'RETRY_REQUESTED', 'RETRY_SUCCEEDED', 'CANCELLED')),
  actor TEXT NOT NULL,
  payload JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_journal_history_journal ON vch_journal_history(journal_id);
CREATE INDEX idx_journal_history_action ON vch_journal_history(action_type);
CREATE INDEX idx_journal_history_created ON vch_journal_history(created_at);
```

### RLS Policies

```sql
-- 전표 헤더: 생성자와 운영자만 조회 가능
CREATE POLICY journal_hdr_select ON vch_journal_hdr
  FOR SELECT
  USING (
    created_by = current_setting('app.current_user_id')::uuid OR
    EXISTS (
      SELECT 1 FROM app_user_roles
      WHERE user_id = current_setting('app.current_user_id')::uuid
      AND role_code IN ('ADMIN', 'JOURNAL_OPERATOR')
      AND is_active = true
    )
  );

-- 실패 큐: 운영자만 접근 가능
CREATE POLICY failed_queue_all ON vch_failed_queue
  FOR ALL
  USING (
    EXISTS (
      SELECT 1 FROM app_user_roles
      WHERE user_id = current_setting('app.current_user_id')::uuid
      AND role_code IN ('ADMIN', 'JOURNAL_OPERATOR')
      AND is_active = true
    )
  );

-- 이력: 모든 인증 사용자 조회 가능, 수정 불가
CREATE POLICY journal_history_select ON vch_journal_history
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM app_users
      WHERE id = current_setting('app.current_user_id')::uuid
      AND status = 'active'
    )
  );
```

## Error Handling

### Error Codes

| 코드                 | 설명                  | 재시도 가능 |
| -------------------- | --------------------- | ----------- |
| `VALIDATION_ERROR`   | 입력 데이터 검증 실패 | No          |
| `DUPLICATE_KEY`      | 멱등키 중복           | No          |
| `BALANCE_MISMATCH`   | 차변/대변 불일치      | No          |
| `SAP-401`            | SAP 인증 실패         | Yes         |
| `SAP-500`            | SAP 서버 오류         | Yes         |
| `SAP-TIMEOUT`        | SAP 응답 타임아웃     | Yes         |
| `RATE_SERVICE_ERROR` | 환율 서비스 오류      | Yes         |
| `SYS-DB_ERROR`       | 데이터베이스 오류     | Yes         |
| `SYS-NETWORK_ERROR`  | 네트워크 오류         | Yes         |

### Retry Strategy

```typescript
interface RetryConfig {
  maxRetries: 3;
  initialDelay: 300000; // 5분
  backoffMultiplier: 2;
  maxDelay: 1800000; // 30분
}

function calculateNextRetry(retryCount: number): Date {
  const delay = Math.min(
    initialDelay * Math.pow(backoffMultiplier, retryCount),
    maxDelay
  );
  return new Date(Date.now() + delay);
}
```

### Circuit Breaker

```typescript
interface CircuitBreakerConfig {
  failureThreshold: 5;
  successThreshold: 2;
  timeout: 60000; // 1분
  halfOpenRequests: 3;
}
```

## Testing Strategy

### Unit Tests

- Mapper 로직 (차변/대변 검증, 데이터 변환)
- Idempotency 서비스 (멱등키 생성/검증)
- SAP Adapter (mock 응답 처리)
- Retry Queue (재시도 로직)

### Integration Tests

- 전표 생성 → SAP 전송 → 응답 처리 플로우
- 실패 → 큐 적재 → 재시도 → 성공 시나리오
- 환율 스냅샷 생성 및 조회
- 예산 모듈 이벤트 발행

### Performance Tests

- 단건 전표 생성: 2초 이내
- 배치 처리: 1만건/시간
- 동시 요청: 100건/초
- 실패 큐 처리: 1000건/분

### Security Tests

- WS-Security 서명 검증
- 권한 우회 시도 차단
- 감사 로그 변조 방지
- 민감 데이터 마스킹 확인

## Deployment Considerations

### Environment Variables

```env
# SAP 연동
SAP_ODATA_ENDPOINT=https://sap.example.com/odata
SAP_SOAP_ENDPOINT=https://sap.example.com/soap
SAP_WS_SECURITY_KEY=***
SAP_CLIENT_ID=***
SAP_CLIENT_SECRET=***

# Redis
REDIS_URL=redis://localhost:6379
REDIS_QUEUE_PREFIX=journal:

# 환율 서비스
EXCHANGE_RATE_API_URL=https://rates.example.com
EXCHANGE_RATE_API_KEY=***

# 알림
SLACK_WEBHOOK_URL=***
PAGERDUTY_API_KEY=***
```

### Monitoring Metrics

- 전표 생성 성공률
- 평균 응답 시간
- 실패 큐 크기
- 재시도 횟수
- SAP 호출 성공률
- 환율 조회 응답 시간

### Alerting Rules

- 실패 큐 10건 이상
- 재시도 3회 이상
- 응답 지연 5초 이상
- SAP 호출 실패율 1% 이상
- 환율 서비스 장애

### Backup Strategy

- 전표 데이터: 매일 02:00 전체 백업
- 감사 로그: 매일 03:00 증분 백업
- 실패 큐: 실시간 Redis + DB 이중 저장
- 보존 기간: 7년

## Future Enhancements

1. **다중 ERP 지원**
   - 어댑터 플러그인 구조
   - Oracle, MS Dynamics 연동

2. **전표 템플릿 관리**
   - 템플릿 UI/메타데이터 저장소
   - 사용자 정의 매핑 규칙

3. **AI 기반 오류 분류**
   - 오류 원인 자동 분석
   - 해결 방법 추천

4. **실시간 대시보드**
   - WebSocket 기반 실시간 업데이트
   - 전표 생성 현황 시각화
