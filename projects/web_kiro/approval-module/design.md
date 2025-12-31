# 전자결재 모듈 설계 문서

## 개요

본 문서는 GSITM 예산 관리 시스템의 전자결재 모듈(Approval Module) 설계를 정의합니다. 17종의 품의/결의 문서에 대한 작성, 승인, 집행, 정산까지의 전체 생명주기를 관리하며, 조직 모듈, 권한 모듈, 예산 모듈과 긴밀하게 연동됩니다.

### 설계 원칙

1. **상태머신 기반 워크플로우**: 명확한 상태 전환 규칙으로 무결성 보장
2. **자동화 우선**: 결재선 산출, 예산 검증, 전표 생성의 자동화
3. **감사 추적성**: 모든 액션의 불변 이력 기록
4. **성능 목표**: 결재선 생성 2초, 결재 처리 1초, 예산 검증 500ms 이내
5. **확장성**: 동시 500건 결재 처리, 월 10만 건 문서 처리 지원

## 아키텍처

### 시스템 아키텍처 다이어그램

```mermaid
graph TB
    subgraph "Frontend Layer"
        DocUI[문서 작성 UI]
        PendingUI[결재 대기함 UI]
        ExecUI[집행 관리 UI]
        HistoryUI[이력 조회 UI]
    end

    subgraph "API Layer"
        DocAPI[문서 API]
        ProcessAPI[결재 처리 API]
        LineAPI[결재선 API]
        ConvertAPI[전환 API]
        ExecAPI[집행 API]
    end

    subgraph "Service Layer"
        WorkflowSvc[워크플로우 서비스]
        LineSvc[결재선 서비스]
        BudgetSvc[예산 연동 서비스]
        ExecSvc[집행 서비스]
        HistorySvc[이력 서비스]
        NotifySvc[알림 서비스]
    end

    subgraph "Data Layer"
        DocDB[(apr_doc_hdr<br/>apr_doc_line)]
        LineDB[(apr_approval_line)]
        HistDB[(apr_doc_history)]
        TmplDB[(apr_doc_template)]
        BudgetDB[(bud_reservation<br/>bud_execution)]
    end

    subgraph "External Systems"
        BudgetAPI[예산 모듈 API]
        AuthAPI[권한 모듈 API]
        VoucherAPI[전표 모듈 API]
        OrgAPI[조직 모듈 API]
    end

    DocUI --> DocAPI
    PendingUI --> ProcessAPI
    ExecUI --> ExecAPI
    HistoryUI --> DocAPI

    DocAPI --> WorkflowSvc
    ProcessAPI --> WorkflowSvc
    LineAPI --> LineSvc
    ConvertAPI --> WorkflowSvc
    ExecAPI --> ExecSvc

    WorkflowSvc --> LineSvc
    WorkflowSvc --> BudgetSvc
    WorkflowSvc --> HistorySvc
    WorkflowSvc --> NotifySvc
    ExecSvc --> BudgetSvc
    ExecSvc --> VoucherAPI

    LineSvc --> AuthAPI
    LineSvc --> OrgAPI
    BudgetSvc --> BudgetAPI

    WorkflowSvc --> DocDB
    WorkflowSvc --> LineDB
    LineSvc --> LineDB
    HistorySvc --> HistDB
    WorkflowSvc --> TmplDB
    BudgetSvc --> BudgetDB
```

### 기술 스택

```typescript
const TechStack = {
  frontend: {
    framework: "Next.js 14 (App Router)",
    ui: "shadcn/ui + TailwindCSS",
    state: "TanStack Query",
    forms: "React Hook Form + Zod",
    language: "TypeScript",
  },
  backend: {
    database: "Supabase PostgreSQL",
    auth: "Supabase Auth + RLS",
    storage: "Supabase Storage (첨부파일)",
    api: "Next.js API Routes",
    validation: "Zod",
  },
  integration: {
    budget: "REST API",
    authority: "REST API",
    voucher: "REST API",
    notification: "Event-driven",
  },
};
```

## 데이터 모델

### ERD

```mermaid
erDiagram
    APR_DOC_HDR ||--o{ APR_DOC_LINE : contains
    APR_DOC_HDR ||--o{ APR_APPROVAL_LINE : has
    APR_DOC_HDR ||--o{ APR_DOC_HISTORY : tracks
    APR_DOC_HDR }o--|| APR_DOC_TEMPLATE : uses
    APR_DOC_HDR }o--o| APR_DOC_HDR : converts_from
    APR_DOC_HDR ||--o| BUD_RESERVATION : reserves
    APR_DOC_HDR ||--o| BUD_EXECUTION : executes
    APR_APPROVAL_LINE }o--|| AUTH_USERS : approver
    APR_APPROVAL_LINE }o--o| AUTH_USERS : delegate

    APR_DOC_HDR {
        uuid doc_id PK
        text doc_type
        text status
        text title
        uuid organization_id FK
        uuid project_id FK
        text account_code
        numeric total_amount
        numeric vat_amount
        char currency_code
        uuid source_doc_id FK
        varchar classification_code
        smallint security_level
        varchar retention_period
        boolean is_public
        boolean is_urgent
        text_array keywords
        uuid created_by FK
        timestamptz created_at
    }

    APR_DOC_LINE {
        uuid line_id PK
        uuid doc_id FK
        integer line_no
        text description
        numeric quantity
        numeric unit_price
        numeric amount
        numeric vat_amount
        uuid project_id FK
        uuid_array attachment_ids
    }

    APR_APPROVAL_LINE {
        uuid approval_line_id PK
        uuid doc_id FK
        smallint step_no
        uuid approver_id FK
        uuid delegate_id FK
        text status
        timestamptz decided_at
        text comment
    }

    APR_DOC_HISTORY {
        uuid history_id PK
        uuid doc_id FK
        text action_type
        uuid actor_id FK
        timestamptz action_at
        jsonb payload
        boolean immutable
    }

    APR_DOC_TEMPLATE {
        uuid template_id PK
        text doc_type
        jsonb required_fields
        jsonb attachment_rules
        jsonb validation_schema
        boolean is_active
    }

    BUD_RESERVATION {
        uuid reservation_id PK
        uuid doc_id FK
        text status
        numeric reserved_amount
        timestamptz reserved_at
    }

    BUD_EXECUTION {
        uuid execution_id PK
        uuid doc_id FK
        uuid reservation_id FK
        numeric execution_amount
        timestamptz executed_at
    }
```

### 데이터베이스 스키마

#### 1. 문서 헤더 테이블 (apr_doc_hdr)

```sql
CREATE TABLE apr_doc_hdr (
  doc_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_type TEXT NOT NULL CHECK (doc_type IN (
    'PR_PURCHASE', 'PR_MANUFACTURE', 'PR_REPAIR', 'PR_EXTERNAL',
    'PR_INTERNAL', 'PR_INCOME_EARNER', 'PR_ETC', 'PR_INCOME',
    'RS_EXPENSE', 'RS_CONSTRUCTION', 'RS_SERVICE', 'RS_PURCHASE',
    'RS_INCOME', 'RS_TRANSFER', 'RS_RETURN', 'RS_TRAVEL', 'RS_SALARY'
  )),
  status TEXT NOT NULL DEFAULT 'DRAFT' CHECK (status IN (
    'DRAFT', 'SUBMITTED', 'UNDER_REVIEW', 'APPROVED',
    'REJECTED', 'EXECUTION_ORDERED', 'SETTLED'
  )),
  doc_number VARCHAR(50) UNIQUE NOT NULL,
  title TEXT NOT NULL,
  organization_id UUID NOT NULL REFERENCES org_departments(id),
  project_id UUID REFERENCES projects(id),
  account_code TEXT NOT NULL,
  total_amount NUMERIC(18,2) NOT NULL CHECK (total_amount >= 0),
  vat_amount NUMERIC(18,2) CHECK (vat_amount >= 0),
  currency_code CHAR(3) NOT NULL DEFAULT 'KRW',
  source_doc_id UUID REFERENCES apr_doc_hdr(doc_id),

  -- 문서 분류 정보
  classification_code VARCHAR(50), -- 분류코드 (공통코드)
  security_level SMALLINT DEFAULT 3 CHECK (security_level BETWEEN 1 AND 5), -- 보안등급 (1~5)
  retention_period VARCHAR(20) DEFAULT '3Y' CHECK (retention_period IN ('1Y','2Y','3Y','5Y','10Y','SEMI_PERMANENT','PERMANENT')), -- 보존기간
  is_public BOOLEAN DEFAULT TRUE, -- 공개여부 (true: 부서원 열람, false: 결재선만)
  is_urgent BOOLEAN DEFAULT FALSE, -- 긴급결재 여부
  keywords TEXT[], -- 검색 키워드 배열

  created_by UUID NOT NULL REFERENCES auth.users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  updated_by UUID NOT NULL REFERENCES auth.users(id)
);

CREATE INDEX idx_apr_doc_hdr_type ON apr_doc_hdr(doc_type);
CREATE INDEX idx_apr_doc_hdr_status ON apr_doc_hdr(status);
CREATE INDEX idx_apr_doc_hdr_org ON apr_doc_hdr(organization_id);
CREATE INDEX idx_apr_doc_hdr_created_by ON apr_doc_hdr(created_by);
CREATE INDEX idx_apr_doc_hdr_created_at ON apr_doc_hdr(created_at);
CREATE INDEX idx_apr_doc_hdr_source ON apr_doc_hdr(source_doc_id);
CREATE INDEX idx_apr_doc_hdr_classification ON apr_doc_hdr(classification_code);
CREATE INDEX idx_apr_doc_hdr_security ON apr_doc_hdr(security_level);
CREATE INDEX idx_apr_doc_hdr_urgent ON apr_doc_hdr(is_urgent) WHERE is_urgent = TRUE;
CREATE INDEX idx_apr_doc_hdr_keywords ON apr_doc_hdr USING GIN(keywords);

COMMENT ON TABLE apr_doc_hdr IS '전자결재 문서 헤더';
COMMENT ON COLUMN apr_doc_hdr.doc_type IS '문서 유형 (PR: 품의, RS: 결의)';
COMMENT ON COLUMN apr_doc_hdr.status IS '문서 상태';
COMMENT ON COLUMN apr_doc_hdr.doc_number IS '문서 번호 (P/R+연도+순번)';
COMMENT ON COLUMN apr_doc_hdr.source_doc_id IS '전환 원본 문서 ID (품의→결의)';
COMMENT ON COLUMN apr_doc_hdr.classification_code IS '문서 분류코드 (공통코드 참조)';
COMMENT ON COLUMN apr_doc_hdr.security_level IS '보안등급 (1:최고급, 2:고급, 3:일반, 4:낮음, 5:공개)';
COMMENT ON COLUMN apr_doc_hdr.retention_period IS '보존기간 (1Y~10Y, SEMI_PERMANENT, PERMANENT)';
COMMENT ON COLUMN apr_doc_hdr.is_public IS '공개여부 (true: 부서원 열람, false: 결재선만)';
COMMENT ON COLUMN apr_doc_hdr.is_urgent IS '긴급결재 여부';
COMMENT ON COLUMN apr_doc_hdr.keywords IS '검색용 키워드 배열';
```

#### 2. 문서 라인 테이블 (apr_doc_line)

```sql
CREATE TABLE apr_doc_line (
  line_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_id UUID NOT NULL REFERENCES apr_doc_hdr(doc_id) ON DELETE CASCADE,
  line_no INTEGER NOT NULL CHECK (line_no > 0),
  description TEXT NOT NULL,
  quantity NUMERIC(12,2) DEFAULT 1 CHECK (quantity > 0),
  unit_price NUMERIC(18,2) DEFAULT 0 CHECK (unit_price >= 0),
  amount NUMERIC(18,2) NOT NULL CHECK (amount >= 0),
  vat_amount NUMERIC(18,2) CHECK (vat_amount >= 0),
  project_id UUID REFERENCES projects(id),
  attachment_ids UUID[] DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(doc_id, line_no)
);

CREATE INDEX idx_apr_doc_line_doc ON apr_doc_line(doc_id);
CREATE INDEX idx_apr_doc_line_project ON apr_doc_line(project_id);

COMMENT ON TABLE apr_doc_line IS '전자결재 문서 라인 항목';
COMMENT ON COLUMN apr_doc_line.attachment_ids IS '첨부파일 ID 배열';
```

#### 3. 결재선 테이블 (apr_approval_line)

```sql
CREATE TABLE apr_approval_line (
  approval_line_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_id UUID NOT NULL REFERENCES apr_doc_hdr(doc_id) ON DELETE CASCADE,
  step_no SMALLINT NOT NULL CHECK (step_no BETWEEN 1 AND 5),
  approver_id UUID NOT NULL REFERENCES auth.users(id),
  delegate_id UUID REFERENCES auth.users(id),
  status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN (
    'PENDING', 'APPROVED', 'REJECTED', 'SKIPPED'
  )),
  decided_at TIMESTAMPTZ,
  comment TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(doc_id, step_no),
  CONSTRAINT ck_apr_approval_line_no_self_delegate
    CHECK (approver_id != delegate_id)
);

CREATE INDEX idx_apr_approval_line_doc ON apr_approval_line(doc_id);
CREATE INDEX idx_apr_approval_line_approver ON apr_approval_line(approver_id);
CREATE INDEX idx_apr_approval_line_status ON apr_approval_line(status);

COMMENT ON TABLE apr_approval_line IS '결재선 정보';
COMMENT ON COLUMN apr_approval_line.step_no IS '결재 단계 (1~5)';
COMMENT ON COLUMN apr_approval_line.delegate_id IS '대리 결재자 ID';
```

#### 4. 문서 이력 테이블 (apr_doc_history)

```sql
CREATE TABLE apr_doc_history (
  history_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_id UUID NOT NULL REFERENCES apr_doc_hdr(doc_id) ON DELETE CASCADE,
  action_type TEXT NOT NULL CHECK (action_type IN (
    'CREATED', 'UPDATED', 'SUBMITTED', 'APPROVED', 'REJECTED',
    'CONVERTED', 'EXECUTION_ORDERED', 'SETTLED', 'BUDGET_RESERVED',
    'BUDGET_CONFIRMED', 'VOUCHER_CREATED'
  )),
  actor_id UUID NOT NULL REFERENCES auth.users(id),
  action_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  payload JSONB,
  immutable BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_apr_doc_history_doc ON apr_doc_history(doc_id);
CREATE INDEX idx_apr_doc_history_actor ON apr_doc_history(actor_id);
CREATE INDEX idx_apr_doc_history_action_at ON apr_doc_history(action_at);
CREATE INDEX idx_apr_doc_history_action_type ON apr_doc_history(action_type);

COMMENT ON TABLE apr_doc_history IS '문서 이력 추적 (불변)';
COMMENT ON COLUMN apr_doc_history.immutable IS '수정/삭제 불가 플래그';
COMMENT ON COLUMN apr_doc_history.payload IS '액션 상세 정보 (JSON)';

-- 이력 수정/삭제 방지 트리거
CREATE OR REPLACE FUNCTION prevent_history_modification()
RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'UPDATE' OR TG_OP = 'DELETE' THEN
    IF OLD.immutable = TRUE THEN
      RAISE EXCEPTION '이력 레코드는 수정/삭제할 수 없습니다.';
    END IF;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_prevent_history_modification
  BEFORE UPDATE OR DELETE ON apr_doc_history
  FOR EACH ROW EXECUTE FUNCTION prevent_history_modification();
```

#### 5. 문서 템플릿 테이블 (apr_doc_template)

```sql
CREATE TABLE apr_doc_template (
  template_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_type TEXT NOT NULL UNIQUE,
  template_name VARCHAR(100) NOT NULL,
  required_fields JSONB NOT NULL DEFAULT '[]',
  attachment_rules JSONB DEFAULT '{}',
  validation_schema JSONB DEFAULT '{}',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_apr_doc_template_type ON apr_doc_template(doc_type);
CREATE INDEX idx_apr_doc_template_active ON apr_doc_template(is_active);

COMMENT ON TABLE apr_doc_template IS '문서 유형별 템플릿';
COMMENT ON COLUMN apr_doc_template.required_fields IS '필수 필드 목록 (JSON 배열)';
COMMENT ON COLUMN apr_doc_template.attachment_rules IS '첨부 규칙 (최소/최대 개수, 파일 형식)';
COMMENT ON COLUMN apr_doc_template.validation_schema IS 'Zod 스키마 정의';
```

#### 6. 결재선 정책 테이블 (apr_approval_policy)

```sql
CREATE TABLE apr_approval_policy (
  policy_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  policy_name VARCHAR(100) NOT NULL,
  organization_id UUID REFERENCES org_departments(id),
  account_code TEXT,
  min_amount NUMERIC(18,2) DEFAULT 0,
  max_amount NUMERIC(18,2),
  approval_steps JSONB NOT NULL,
  priority INTEGER DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_apr_approval_policy_org ON apr_approval_policy(organization_id);
CREATE INDEX idx_apr_approval_policy_account ON apr_approval_policy(account_code);
CREATE INDEX idx_apr_approval_policy_amount ON apr_approval_policy(min_amount, max_amount);
CREATE INDEX idx_apr_approval_policy_priority ON apr_approval_policy(priority DESC);

COMMENT ON TABLE apr_approval_policy IS '결재선 정책';
COMMENT ON COLUMN apr_approval_policy.approval_steps IS '결재 단계 정의 (역할, 직책 등)';
COMMENT ON COLUMN apr_approval_policy.priority IS '정책 우선순위 (높을수록 우선)';
```

## 컴포넌트 설계

### 서비스 계층

#### 1. DocumentService

문서 생명주기 관리를 담당합니다.

```typescript
interface DocumentService {
  // 문서 작성
  createDraft(input: CreateDocumentInput): Promise<Document>;
  updateDraft(docId: string, input: UpdateDocumentInput): Promise<Document>;

  // 문서 조회
  getDocument(docId: string): Promise<Document>;
  listDocuments(filter: DocumentFilter): Promise<PaginatedDocuments>;

  // 상태 전환
  submit(docId: string): Promise<Document>;
  changeStatus(
    docId: string,
    status: DocumentStatus,
    reason?: string
  ): Promise<Document>;

  // 첨부파일
  attachFiles(docId: string, files: File[]): Promise<string[]>;
  deleteAttachment(docId: string, attachmentId: string): Promise<void>;
}
```

#### 2. ApprovalLineService

결재선 생성 및 관리를 담당합니다.

```typescript
interface ApprovalLineService {
  // 결재선 생성
  generate(docId: string): Promise<ApprovalLine[]>;

  // 결재선 조회
  listByDocument(docId: string): Promise<ApprovalLine[]>;
  getCurrentApprover(docId: string): Promise<ApprovalLine | null>;

  // 대리자 관리
  assignDelegate(lineId: string, delegateId: string): Promise<ApprovalLine>;

  // 검증
  validateSequence(docId: string): Promise<boolean>;
}

interface ApprovalLineGenerator {
  // 정책 조회
  findPolicy(doc: Document): Promise<ApprovalPolicy>;

  // 결재자 결정
  resolveApprovers(policy: ApprovalPolicy, doc: Document): Promise<Approver[]>;

  // 대리자 확인
  checkDelegates(approvers: Approver[]): Promise<Approver[]>;
}
```

#### 3. WorkflowService

상태머신 기반 워크플로우를 제어합니다.

```typescript
interface WorkflowService {
  // 상태 전환
  advance(docId: string, action: WorkflowAction): Promise<Document>;
  reject(docId: string, reason: string): Promise<Document>;
  complete(docId: string): Promise<Document>;

  // 이벤트 발행
  triggerEvent(event: WorkflowEvent): Promise<void>;

  // 상태 검증
  canTransition(doc: Document, targetStatus: DocumentStatus): boolean;
  getNextStates(doc: Document): DocumentStatus[];
}

type WorkflowAction =
  | { type: "SUBMIT" }
  | { type: "APPROVE"; comment?: string }
  | { type: "REJECT"; reason: string }
  | { type: "CONVERT"; targetType: DocumentType }
  | { type: "EXECUTE"; executionDate: Date }
  | { type: "SETTLE" };
```

#### 4. BudgetIntegrationService

예산 모듈과의 연동을 담당합니다.

```typescript
interface BudgetIntegrationService {
  // 예산 검증
  validateAvailability(doc: Document): Promise<BudgetValidationResult>;

  // 예산 예약
  reserve(docId: string, amount: number): Promise<Reservation>;
  releaseReservation(reservationId: string): Promise<void>;

  // 예산 확정
  confirmExecution(docId: string, reservationId: string): Promise<Execution>;
}

interface BudgetValidationResult {
  isAvailable: boolean;
  availableAmount: number;
  requiredApprovalLevel?: number;
  message?: string;
}
```

#### 5. ExecutionService

집행지시 및 전표 연동을 담당합니다.

```typescript
interface ExecutionService {
  // 집행지시
  createOrder(input: CreateExecutionInput): Promise<Execution>;
  getStatus(executionId: string): Promise<ExecutionStatus>;
  completeExecution(executionId: string): Promise<Execution>;

  // 전표 연동
  requestVoucher(docId: string): Promise<VoucherRequest>;
  getVoucherStatus(voucherId: string): Promise<VoucherStatus>;
}

interface CreateExecutionInput {
  docId: string;
  executionDate: Date;
  instructions: string;
  assignedTo: string;
}
```

#### 6. HistoryService

감사 이력 관리를 담당합니다.

```typescript
interface HistoryService {
  // 이력 기록
  logAction(input: LogActionInput): Promise<History>;

  // 이력 조회
  listHistory(docId: string): Promise<History[]>;
  getHistory(historyId: string): Promise<History>;

  // 통계
  summarizeLeadTime(docId: string): Promise<LeadTimeSummary>;
  getApprovalMetrics(filter: MetricsFilter): Promise<ApprovalMetrics>;
}

interface LogActionInput {
  docId: string;
  actionType: ActionType;
  actorId: string;
  payload?: Record<string, any>;
}
```

### API 엔드포인트

#### 문서 관리 API

```typescript
// GET /api/approval/documents
// 문서 목록 조회
interface ListDocumentsQuery {
  status?: DocumentStatus[];
  docType?: DocumentType[];
  organizationId?: string;
  createdBy?: string;
  dateFrom?: string;
  dateTo?: string;
  page?: number;
  limit?: number;
}

// GET /api/approval/documents/[id]
// 문서 상세 조회

// POST /api/approval/documents
// 문서 작성
interface CreateDocumentRequest {
  docType: DocumentType;
  title: string;
  organizationId: string;
  projectId?: string;
  accountCode: string;
  lines: DocumentLine[];
  attachments?: File[];

  // 문서 분류 정보
  classificationCode?: string;
  securityLevel?: 1 | 2 | 3 | 4 | 5;
  retentionPeriod?:
    | "1Y"
    | "2Y"
    | "3Y"
    | "5Y"
    | "10Y"
    | "SEMI_PERMANENT"
    | "PERMANENT";
  isPublic?: boolean;
  isUrgent?: boolean;
  keywords?: string[];
}

// PUT /api/approval/documents/[id]
// 문서 수정

// POST /api/approval/documents/[id]/submit
// 문서 상신
```

#### 결재 처리 API

```typescript
// GET /api/approval/pending
// 결재 대기 목록 조회
interface PendingApprovalsQuery {
  approverId?: string;
  page?: number;
  limit?: number;
}

// POST /api/approval/process
// 결재 승인/반려 처리
interface ProcessApprovalRequest {
  docId: string;
  action: "APPROVE" | "REJECT";
  comment?: string;
}

// GET /api/approval/line/[docId]
// 결재선 조회

// POST /api/approval/line/generate
// 결재선 생성
interface GenerateApprovalLineRequest {
  docId: string;
}
```

#### 전환 및 집행 API

```typescript
// POST /api/approval/convert
// 품의→결의 전환
interface ConvertDocumentRequest {
  sourceDocId: string;
  targetDocType: DocumentType;
  reason?: string;
}

// GET /api/approval/conversions
// 전환 이력 조회

// POST /api/approval/execution
// 집행지시 생성
interface CreateExecutionRequest {
  docId: string;
  executionDate: string;
  instructions: string;
  assignedTo: string;
}

// GET /api/approval/execution/[id]
// 집행 상태 조회

// PUT /api/approval/execution/[id]
// 집행 완료 처리
interface CompleteExecutionRequest {
  finalAmount?: number;
  completionNote?: string;
}
```

## 상태머신 설계

### 상태 전환 다이어그램

```mermaid
stateDiagram-v2
    [*] --> DRAFT: 문서 작성

    DRAFT --> SUBMITTED: 상신
    DRAFT --> [*]: 삭제

    SUBMITTED --> UNDER_REVIEW: 자동 전환
    SUBMITTED --> REJECTED: 초기 반려

    UNDER_REVIEW --> APPROVED: 최종 승인
    UNDER_REVIEW --> REJECTED: 반려

    APPROVED --> EXECUTION_ORDERED: 집행지시

    EXECUTION_ORDERED --> SETTLED: 정산 완료

    REJECTED --> DRAFT: 수정 후 재상신
    REJECTED --> [*]: 종료

    SETTLED --> [*]: 완료
```

### 상태 전환 규칙

```typescript
const StateTransitionRules: Record<
  DocumentStatus,
  {
    allowedNext: DocumentStatus[];
    requiredConditions: string[];
    sideEffects: string[];
  }
> = {
  DRAFT: {
    allowedNext: ["SUBMITTED"],
    requiredConditions: ["필수 필드 완성", "예산 검증 통과"],
    sideEffects: ["결재선 생성", "예산 검증 API 호출", "상신 알림 발송"],
  },
  SUBMITTED: {
    allowedNext: ["UNDER_REVIEW", "REJECTED"],
    requiredConditions: ["결재선 존재"],
    sideEffects: ["첫 번째 결재자에게 알림"],
  },
  UNDER_REVIEW: {
    allowedNext: ["APPROVED", "REJECTED"],
    requiredConditions: ["현재 결재자 권한 확인"],
    sideEffects: ["결재 이력 기록", "다음 결재자 알림 또는 최종 승인"],
  },
  APPROVED: {
    allowedNext: ["EXECUTION_ORDERED"],
    requiredConditions: ["결의 문서 유형", "예산 예약 완료"],
    sideEffects: ["예산 예약", "승인 완료 알림"],
  },
  REJECTED: {
    allowedNext: ["DRAFT"],
    requiredConditions: ["작성자 본인"],
    sideEffects: ["기존 결재선 폐기", "반려 알림"],
  },
  EXECUTION_ORDERED: {
    allowedNext: ["SETTLED"],
    requiredConditions: ["집행 담당자 권한"],
    sideEffects: ["예산 확정", "전표 생성 요청", "집행 알림"],
  },
  SETTLED: {
    allowedNext: [],
    requiredConditions: [],
    sideEffects: ["정산 완료 이벤트 발행"],
  },
};
```

## 결재선 산출 로직

### 결재선 생성 플로우

```mermaid
flowchart TD
    A[문서 상신] --> B{예산 초과?}
    B -->|No| C[기본 정책 조회]
    B -->|Yes| D[상위 결재 정책 조회]

    C --> E[조직 정책 확인]
    D --> E

    E --> F{조직 정책 존재?}
    F -->|Yes| G[조직 정책 적용]
    F -->|No| H[세목 정책 확인]

    H --> I{세목 정책 존재?}
    I -->|Yes| J[세목 정책 적용]
    I -->|No| K[기본 정책 적용]

    G --> L[금액 구간별 결재자 결정]
    J --> L
    K --> L

    L --> M[역할/권한 검증]
    M --> N{결재자 부재?}
    N -->|Yes| O[대리자 자동 지정]
    N -->|No| P[결재선 정렬]

    O --> P
    P --> Q{5단계 초과?}
    Q -->|Yes| R[상위 단계 병합]
    Q -->|No| S[결재선 생성 완료]

    R --> S
```

### 결재선 정책 우선순위

```typescript
interface ApprovalPolicyMatcher {
  match(doc: Document): ApprovalPolicy | null;
}

class PolicyPriorityMatcher implements ApprovalPolicyMatcher {
  private policies: ApprovalPolicy[];

  match(doc: Document): ApprovalPolicy | null {
    // 1. 조직 + 세목 + 금액 매칭
    let matched = this.policies.find(
      (p) =>
        p.organizationId === doc.organizationId &&
        p.accountCode === doc.accountCode &&
        p.minAmount <= doc.totalAmount &&
        (p.maxAmount === null || p.maxAmount >= doc.totalAmount)
    );

    if (matched) return matched;

    // 2. 조직 + 금액 매칭
    matched = this.policies.find(
      (p) =>
        p.organizationId === doc.organizationId &&
        p.accountCode === null &&
        p.minAmount <= doc.totalAmount &&
        (p.maxAmount === null || p.maxAmount >= doc.totalAmount)
    );

    if (matched) return matched;

    // 3. 세목 + 금액 매칭
    matched = this.policies.find(
      (p) =>
        p.organizationId === null &&
        p.accountCode === doc.accountCode &&
        p.minAmount <= doc.totalAmount &&
        (p.maxAmount === null || p.maxAmount >= doc.totalAmount)
    );

    if (matched) return matched;

    // 4. 기본 정책 (금액만 매칭)
    matched = this.policies.find(
      (p) =>
        p.organizationId === null &&
        p.accountCode === null &&
        p.minAmount <= doc.totalAmount &&
        (p.maxAmount === null || p.maxAmount >= doc.totalAmount)
    );

    return matched || null;
  }
}
```

## 예산 연동 설계

### 예산 검증 플로우

```mermaid
sequenceDiagram
    participant User
    participant DocAPI
    participant WorkflowSvc
    participant BudgetSvc
    participant BudgetAPI
    participant LineSvc

    User->>DocAPI: 문서 상신
    DocAPI->>WorkflowSvc: submit(docId)
    WorkflowSvc->>BudgetSvc: validateAvailability(doc)
    BudgetSvc->>BudgetAPI: POST /api/budget/availability
    BudgetAPI-->>BudgetSvc: { isAvailable, availableAmount }

    alt 예산 충분
        BudgetSvc-->>WorkflowSvc: { isAvailable: true }
        WorkflowSvc->>LineSvc: generate(docId)
        LineSvc-->>WorkflowSvc: approvalLines
        WorkflowSvc-->>DocAPI: { status: SUBMITTED }
    else 예산 부족 (허용 범위 내)
        BudgetSvc-->>WorkflowSvc: { isAvailable: true, requiredLevel: 3 }
        WorkflowSvc->>LineSvc: generate(docId, { minLevel: 3 })
        LineSvc-->>WorkflowSvc: approvalLines (상위 결재자 포함)
        WorkflowSvc-->>DocAPI: { status: SUBMITTED }
    else 예산 부족 (초과)
        BudgetSvc-->>WorkflowSvc: { isAvailable: false }
        WorkflowSvc-->>DocAPI: Error: 예산 부족
    end

    DocAPI-->>User: 상신 결과
```

### 예산 예약/확정 플로우

```mermaid
sequenceDiagram
    participant Approver
    participant ProcessAPI
    participant WorkflowSvc
    participant BudgetSvc
    participant BudgetAPI
    participant HistorySvc

    Approver->>ProcessAPI: 최종 승인
    ProcessAPI->>WorkflowSvc: advance(docId, APPROVE)
    WorkflowSvc->>WorkflowSvc: 모든 결재 완료 확인

    WorkflowSvc->>BudgetSvc: reserve(docId, amount)
    BudgetSvc->>BudgetAPI: POST /api/budget/reservations
    BudgetAPI-->>BudgetSvc: { reservationId }
    BudgetSvc-->>WorkflowSvc: reservation

    WorkflowSvc->>HistorySvc: logAction(BUDGET_RESERVED)
    WorkflowSvc->>WorkflowSvc: changeStatus(APPROVED)
    WorkflowSvc-->>ProcessAPI: { status: APPROVED }
    ProcessAPI-->>Approver: 승인 완료

    Note over Approver,BudgetAPI: 집행지시 시점

    Approver->>ProcessAPI: 집행지시
    ProcessAPI->>WorkflowSvc: advance(docId, EXECUTE)
    WorkflowSvc->>BudgetSvc: confirmExecution(docId, reservationId)
    BudgetSvc->>BudgetAPI: POST /api/budget/executions
    BudgetAPI-->>BudgetSvc: { executionId }
    BudgetSvc->>BudgetAPI: DELETE /api/budget/reservations/{id}
    BudgetSvc-->>WorkflowSvc: execution

    WorkflowSvc->>HistorySvc: logAction(BUDGET_CONFIRMED)
    WorkflowSvc-->>ProcessAPI: { status: EXECUTION_ORDERED }
```

## 에러 처리 전략

### 에러 타입 정의

```typescript
enum ApprovalErrorCode {
  // 문서 관련
  DOCUMENT_NOT_FOUND = "APR_001",
  INVALID_DOCUMENT_TYPE = "APR_002",
  INVALID_STATUS_TRANSITION = "APR_003",
  DOCUMENT_ALREADY_SUBMITTED = "APR_004",

  // 결재선 관련
  APPROVAL_LINE_NOT_FOUND = "APR_101",
  INVALID_APPROVAL_SEQUENCE = "APR_102",
  APPROVER_NOT_AUTHORIZED = "APR_103",
  MAX_APPROVAL_STEPS_EXCEEDED = "APR_104",

  // 예산 관련
  BUDGET_VALIDATION_FAILED = "APR_201",
  BUDGET_INSUFFICIENT = "APR_202",
  BUDGET_RESERVATION_FAILED = "APR_203",
  BUDGET_EXECUTION_FAILED = "APR_204",

  // 권한 관련
  UNAUTHORIZED_ACCESS = "APR_301",
  INSUFFICIENT_PERMISSION = "APR_302",

  // 연동 관련
  EXTERNAL_API_ERROR = "APR_401",
  VOUCHER_CREATION_FAILED = "APR_402",
}

class ApprovalError extends Error {
  constructor(
    public code: ApprovalErrorCode,
    message: string,
    public details?: Record<string, any>
  ) {
    super(message);
    this.name = "ApprovalError";
  }
}
```

### 재시도 및 보상 트랜잭션

```typescript
interface RetryConfig {
  maxAttempts: number;
  backoffMs: number;
  backoffMultiplier: number;
}

class BudgetIntegrationService {
  private retryConfig: RetryConfig = {
    maxAttempts: 3,
    backoffMs: 1000,
    backoffMultiplier: 2,
  };

  async reserve(docId: string, amount: number): Promise<Reservation> {
    let lastError: Error;

    for (let attempt = 1; attempt <= this.retryConfig.maxAttempts; attempt++) {
      try {
        const response = await fetch("/api/budget/reservations", {
          method: "POST",
          body: JSON.stringify({ docId, amount }),
        });

        if (!response.ok) throw new Error("Reservation failed");

        return await response.json();
      } catch (error) {
        lastError = error;

        if (attempt < this.retryConfig.maxAttempts) {
          const delay =
            this.retryConfig.backoffMs *
            Math.pow(this.retryConfig.backoffMultiplier, attempt - 1);
          await new Promise((resolve) => setTimeout(resolve, delay));
        }
      }
    }

    // 모든 재시도 실패 시 보상 트랜잭션
    await this.compensateReservationFailure(docId);
    throw new ApprovalError(
      ApprovalErrorCode.BUDGET_RESERVATION_FAILED,
      "예산 예약에 실패했습니다.",
      { docId, attempts: this.retryConfig.maxAttempts }
    );
  }

  private async compensateReservationFailure(docId: string): Promise<void> {
    // 문서 상태를 이전 상태로 롤백
    await this.workflowService.rollback(docId, "UNDER_REVIEW");

    // 관리자에게 알림
    await this.notificationService.notifyAdmin({
      type: "BUDGET_RESERVATION_FAILED",
      docId,
      message: "예산 예약 실패로 인한 자동 롤백",
    });
  }
}
```

## 보안 설계

### Row Level Security (RLS)

```sql
-- 문서 조회 권한: 작성자, 결재선 참여자, 감사자, 공개 문서의 경우 같은 부서원
CREATE POLICY apr_doc_hdr_select_policy ON apr_doc_hdr
  FOR SELECT
  USING (
    created_by = auth.uid()
    OR doc_id IN (
      SELECT doc_id FROM apr_approval_line
      WHERE approver_id = auth.uid() OR delegate_id = auth.uid()
    )
    OR doc_id IN (
      SELECT doc_id FROM apr_circulation
      WHERE recipient_id = auth.uid()
    )
    OR (
      is_public = TRUE
      AND organization_id IN (
        SELECT department_id FROM org_employee_departments
        WHERE employee_id = auth.uid() AND is_primary = TRUE
      )
    )
    OR EXISTS (
      SELECT 1 FROM auth_user_roles ur
      JOIN auth_roles r ON ur.role_id = r.role_id
      WHERE ur.user_id = auth.uid() AND r.role_code = 'AUDITOR'
    )
  );

-- 문서 수정 권한: 작성자 본인, DRAFT 상태만
CREATE POLICY apr_doc_hdr_update_policy ON apr_doc_hdr
  FOR UPDATE
  USING (
    created_by = auth.uid() AND status = 'DRAFT'
  );

-- 결재선 조회 권한: 문서 조회 권한과 동일
CREATE POLICY apr_approval_line_select_policy ON apr_approval_line
  FOR SELECT
  USING (
    doc_id IN (SELECT doc_id FROM apr_doc_hdr WHERE /* RLS 조건 */)
  );

-- 이력 조회 권한: 문서 조회 권한과 동일
CREATE POLICY apr_doc_history_select_policy ON apr_doc_history
  FOR SELECT
  USING (
    doc_id IN (SELECT doc_id FROM apr_doc_hdr WHERE /* RLS 조건 */)
  );
```

-- 이력 조회 권한: 문서 조회 권한과 동일
CREATE POLICY apr_doc_history_select_policy ON apr_doc_history
FOR SELECT
USING (
doc_id IN (SELECT doc_id FROM apr_doc_hdr WHERE /_ RLS 조건 _/)
);

````

### 입력 검증 및 Sanitization

```typescript
// Zod 스키마 정의
const CreateDocumentSchema = z.object({
  docType: z.enum([
    "PR_PURCHASE",
    "PR_MANUFACTURE",
    "PR_REPAIR",
    "PR_EXTERNAL",
    "PR_INTERNAL",
    "PR_INCOME_EARNER",
    "PR_ETC",
    "PR_INCOME",
    "RS_EXPENSE",
    "RS_CONSTRUCTION",
    "RS_SERVICE",
    "RS_PURCHASE",
    "RS_INCOME",
    "RS_TRANSFER",
    "RS_RETURN",
    "RS_TRAVEL",
    "RS_SALARY",
  ]),
  title: z.string().min(1).max(200),
  organizationId: z.string().uuid(),
  projectId: z.string().uuid().optional(),
  accountCode: z.string().regex(/^[A-Z0-9-]+$/),
  totalAmount: z.number().min(0).max(999999999999.99),
  vatAmount: z.number().min(0).max(999999999999.99).optional(),
  currencyCode: z.string().length(3).default("KRW"),

  // 문서 분류 정보
  classificationCode: z.string().max(50).optional(),
  securityLevel: z.number().int().min(1).max(5).default(3),
  retentionPeriod: z.enum(['1Y', '2Y', '3Y', '5Y', '10Y', 'SEMI_PERMANENT', 'PERMANENT']).default('3Y'),
  isPublic: z.boolean().default(true),
  isUrgent: z.boolean().default(false),
  keywords: z.array(z.string().max(50)).max(10).optional(),

  lines: z
    .array(
      z.object({
        description: z.string().min(1).max(500),
        quantity: z.number().min(0.01),
        unitPrice: z.number().min(0),
        amount: z.number().min(0),
        vatAmount: z.number().min(0).optional(),
        projectId: z.string().uuid().optional(),
      })
    )
    .min(1)
    .max(100),
});

// DOMPurify를 사용한 리치 텍스트 정화
import DOMPurify from "isomorphic-dompurify";

function sanitizeRichText(html: string): string {
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ["p", "br", "strong", "em", "u", "ul", "ol", "li"],
    ALLOWED_ATTR: [],
  });
}

// API 핸들러에서 사용
export async function POST(request: Request) {
  try {
    const body = await request.json();

    // Zod 검증
    const validated = CreateDocumentSchema.parse(body);

    // 리치 텍스트 필드 정화
    validated.title = sanitizeRichText(validated.title);
    validated.lines = validated.lines.map((line) => ({
      ...line,
      description: sanitizeRichText(line.description),
    }));

    // 서비스 호출
    const document = await documentService.createDraft(validated);

    return NextResponse.json(document);
  } catch (error) {
    if (error instanceof z.ZodError) {
      return NextResponse.json(
        { error: "입력 검증 실패", details: error.errors },
        { status: 400 }
      );
    }
    throw error;
  }
}
````

### CSRF 및 재전송 방지

```typescript
// Idempotency Key를 사용한 중복 요청 방지
interface IdempotencyService {
  check(key: string): Promise<boolean>;
  store(key: string, result: any, ttlSeconds: number): Promise<void>;
  get(key: string): Promise<any | null>;
}

class RedisIdempotencyService implements IdempotencyService {
  async check(key: string): Promise<boolean> {
    const exists = await redis.exists(`idempotency:${key}`);
    return exists === 1;
  }

  async store(key: string, result: any, ttlSeconds: number): Promise<void> {
    await redis.setex(`idempotency:${key}`, ttlSeconds, JSON.stringify(result));
  }

  async get(key: string): Promise<any | null> {
    const data = await redis.get(`idempotency:${key}`);
    return data ? JSON.parse(data) : null;
  }
}

// API 핸들러에서 사용
export async function POST(request: Request) {
  const idempotencyKey = request.headers.get("X-Idempotency-Key");

  if (!idempotencyKey) {
    return NextResponse.json(
      { error: "Idempotency-Key 헤더가 필요합니다." },
      { status: 400 }
    );
  }

  // 이미 처리된 요청인지 확인
  const cached = await idempotencyService.get(idempotencyKey);
  if (cached) {
    return NextResponse.json(cached);
  }

  // 요청 처리
  const result = await processApproval(request);

  // 결과 캐싱 (24시간)
  await idempotencyService.store(idempotencyKey, result, 86400);

  return NextResponse.json(result);
}
```

## 성능 최적화

### 데이터베이스 최적화

```sql
-- 복합 인덱스 추가
CREATE INDEX idx_apr_doc_hdr_composite ON apr_doc_hdr(status, created_at DESC, organization_id);
CREATE INDEX idx_apr_approval_line_composite ON apr_approval_line(approver_id, status, doc_id);

-- 파티셔닝 (연도별)
CREATE TABLE apr_doc_hdr_2024 PARTITION OF apr_doc_hdr
  FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

CREATE TABLE apr_doc_hdr_2025 PARTITION OF apr_doc_hdr
  FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');

-- 이력 테이블 파티셔닝 (월별)
CREATE TABLE apr_doc_history_2024_01 PARTITION OF apr_doc_history
  FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

-- 통계 정보 자동 수집
ALTER TABLE apr_doc_hdr SET (autovacuum_analyze_scale_factor = 0.05);
ALTER TABLE apr_approval_line SET (autovacuum_analyze_scale_factor = 0.05);
```

### 캐싱 전략

```typescript
// TanStack Query를 사용한 클라이언트 캐싱
const useDocument = (docId: string) => {
  return useQuery({
    queryKey: ["approval", "document", docId],
    queryFn: () => fetchDocument(docId),
    staleTime: 5 * 60 * 1000, // 5분
    cacheTime: 30 * 60 * 1000, // 30분
  });
};

const useApprovalLine = (docId: string) => {
  return useQuery({
    queryKey: ["approval", "line", docId],
    queryFn: () => fetchApprovalLine(docId),
    staleTime: 2 * 60 * 1000, // 2분
  });
};

// 서버 사이드 캐싱 (Redis)
class CachedApprovalLineService implements ApprovalLineService {
  async listByDocument(docId: string): Promise<ApprovalLine[]> {
    const cacheKey = `approval:line:${docId}`;

    // 캐시 확인
    const cached = await redis.get(cacheKey);
    if (cached) {
      return JSON.parse(cached);
    }

    // DB 조회
    const lines = await this.db.query(
      "SELECT * FROM apr_approval_line WHERE doc_id = $1 ORDER BY step_no",
      [docId]
    );

    // 캐시 저장 (5분)
    await redis.setex(cacheKey, 300, JSON.stringify(lines));

    return lines;
  }

  async generate(docId: string): Promise<ApprovalLine[]> {
    const lines = await this.generateLines(docId);

    // 캐시 무효화
    await redis.del(`approval:line:${docId}`);

    return lines;
  }
}
```

### 배치 처리 최적화

```typescript
// 대량 문서 조회 시 N+1 문제 해결
class OptimizedDocumentService {
  async listDocuments(filter: DocumentFilter): Promise<PaginatedDocuments> {
    // 문서 목록 조회
    const documents = await this.db.query(
      `SELECT * FROM apr_doc_hdr WHERE status = ANY($1) LIMIT $2 OFFSET $3`,
      [filter.statuses, filter.limit, filter.offset]
    );

    const docIds = documents.map((d) => d.doc_id);

    // 결재선 일괄 조회
    const approvalLines = await this.db.query(
      `SELECT * FROM apr_approval_line WHERE doc_id = ANY($1)`,
      [docIds]
    );

    // 결재선을 문서별로 그룹화
    const linesByDoc = approvalLines.reduce(
      (acc, line) => {
        if (!acc[line.doc_id]) acc[line.doc_id] = [];
        acc[line.doc_id].push(line);
        return acc;
      },
      {} as Record<string, ApprovalLine[]>
    );

    // 문서에 결재선 매핑
    return documents.map((doc) => ({
      ...doc,
      approvalLines: linesByDoc[doc.doc_id] || [],
    }));
  }
}
```

## 알림 및 이벤트

### 이벤트 정의

```typescript
type ApprovalEvent =
  | {
      type: "DocumentSubmitted";
      docId: string;
      docType: DocumentType;
      amount: number;
      approvalLine: ApprovalLine[];
      submittedBy: string;
      submittedAt: Date;
    }
  | {
      type: "ApprovalCompleted";
      docId: string;
      reservedAmount: number;
      approvalHistory: History[];
      completedAt: Date;
    }
  | {
      type: "ExecutionOrdered";
      docId: string;
      executionId: string;
      amount: number;
      executionDate: Date;
      orderedBy: string;
    }
  | {
      type: "ExecutionSettled";
      docId: string;
      executionId: string;
      finalAmount: number;
      settledAt: Date;
    }
  | {
      type: "DocumentRejected";
      docId: string;
      rejectedBy: string;
      reason: string;
      rejectedAt: Date;
    };
```

### 알림 서비스

```typescript
interface NotificationService {
  send(notification: Notification): Promise<void>;
  sendBatch(notifications: Notification[]): Promise<void>;
}

interface Notification {
  recipientId: string;
  type: NotificationType;
  title: string;
  message: string;
  data?: Record<string, any>;
  channels: NotificationChannel[];
}

type NotificationChannel = "EMAIL" | "IN_APP" | "SLACK" | "SMS";

class ApprovalNotificationService implements NotificationService {
  async send(notification: Notification): Promise<void> {
    // 채널별 발송
    const promises = notification.channels.map((channel) => {
      switch (channel) {
        case "EMAIL":
          return this.sendEmail(notification);
        case "IN_APP":
          return this.sendInApp(notification);
        case "SLACK":
          return this.sendSlack(notification);
        case "SMS":
          return this.sendSMS(notification);
      }
    });

    await Promise.allSettled(promises);
  }

  private async sendEmail(notification: Notification): Promise<void> {
    const template = this.getEmailTemplate(notification.type);
    await emailService.send({
      to: notification.recipientId,
      subject: notification.title,
      html: template.render(notification),
    });
  }

  private getEmailTemplate(type: NotificationType): EmailTemplate {
    const templates: Record<NotificationType, EmailTemplate> = {
      APPROVAL_REQUESTED: new ApprovalRequestedTemplate(),
      APPROVAL_COMPLETED: new ApprovalCompletedTemplate(),
      DOCUMENT_REJECTED: new DocumentRejectedTemplate(),
      EXECUTION_ORDERED: new ExecutionOrderedTemplate(),
    };

    return templates[type];
  }
}
```

### 이벤트 발행

```typescript
// Supabase Realtime을 사용한 이벤트 발행
class RealtimeEventPublisher {
  private supabase: SupabaseClient;

  async publish(event: ApprovalEvent): Promise<void> {
    await this.supabase.from("approval_events").insert({
      event_type: event.type,
      payload: event,
      published_at: new Date().toISOString(),
    });

    // Realtime 채널로 브로드캐스트
    await this.supabase.channel("approval-events").send({
      type: "broadcast",
      event: event.type,
      payload: event,
    });
  }
}

// 워크플로우 서비스에서 이벤트 발행
class WorkflowService {
  async advance(docId: string, action: WorkflowAction): Promise<Document> {
    // 상태 전환 로직...

    // 이벤트 발행
    if (action.type === "APPROVE" && this.isLastApprover(docId)) {
      await this.eventPublisher.publish({
        type: "ApprovalCompleted",
        docId,
        reservedAmount: document.totalAmount,
        approvalHistory: await this.historyService.listHistory(docId),
        completedAt: new Date(),
      });
    }

    return document;
  }
}
```

## 테스트 전략

### 단위 테스트

```typescript
// 결재선 생성 로직 테스트
describe("ApprovalLineGenerator", () => {
  let generator: ApprovalLineGenerator;
  let mockPolicyRepo: jest.Mocked<ApprovalPolicyRepository>;

  beforeEach(() => {
    mockPolicyRepo = {
      findByDocument: jest.fn(),
    } as any;

    generator = new ApprovalLineGenerator(mockPolicyRepo);
  });

  it("금액 구간에 따라 적절한 결재선을 생성해야 함", async () => {
    const doc: Document = {
      docId: "test-doc-id",
      totalAmount: 5000000,
      organizationId: "org-1",
      accountCode: "ACC-001",
    };

    const policy: ApprovalPolicy = {
      policyId: "policy-1",
      approvalSteps: [
        { step: 1, role: "TEAM_LEADER", minAmount: 0 },
        { step: 2, role: "DEPARTMENT_HEAD", minAmount: 1000000 },
        { step: 3, role: "EXECUTIVE", minAmount: 5000000 },
      ],
    };

    mockPolicyRepo.findByDocument.mockResolvedValue(policy);

    const lines = await generator.generate(doc);

    expect(lines).toHaveLength(3);
    expect(lines[0].stepNo).toBe(1);
    expect(lines[1].stepNo).toBe(2);
    expect(lines[2].stepNo).toBe(3);
  });

  it("결재자 부재 시 대리자를 자동 지정해야 함", async () => {
    // 테스트 구현...
  });

  it("5단계를 초과하는 경우 상위 단계를 병합해야 함", async () => {
    // 테스트 구현...
  });
});

// 상태 전환 로직 테스트
describe("WorkflowService", () => {
  it("DRAFT에서 SUBMITTED로 전환 시 예산 검증을 수행해야 함", async () => {
    // 테스트 구현...
  });

  it("잘못된 상태 전환 시 에러를 발생시켜야 함", async () => {
    // 테스트 구현...
  });

  it("최종 승인 시 예산 예약을 수행해야 함", async () => {
    // 테스트 구현...
  });
});
```

### 통합 테스트

```typescript
// 전체 결재 플로우 통합 테스트
describe("Approval Flow Integration", () => {
  let testDb: TestDatabase;
  let testUser: User;

  beforeAll(async () => {
    testDb = await setupTestDatabase();
    testUser = await createTestUser();
  });

  afterAll(async () => {
    await testDb.cleanup();
  });

  it("문서 작성부터 집행까지 전체 플로우가 정상 동작해야 함", async () => {
    // 1. 문서 작성
    const doc = await documentService.createDraft({
      docType: "RS_EXPENSE",
      title: "테스트 지출 결의",
      organizationId: testUser.organizationId,
      accountCode: "ACC-001",
      totalAmount: 1000000,
      lines: [
        {
          description: "테스트 항목",
          quantity: 1,
          unitPrice: 1000000,
          amount: 1000000,
        },
      ],
    });

    expect(doc.status).toBe("DRAFT");

    // 2. 문서 상신
    const submitted = await documentService.submit(doc.docId);
    expect(submitted.status).toBe("SUBMITTED");

    // 3. 결재선 확인
    const approvalLines = await approvalLineService.listByDocument(doc.docId);
    expect(approvalLines.length).toBeGreaterThan(0);

    // 4. 결재 처리
    for (const line of approvalLines) {
      await workflowService.advance(doc.docId, {
        type: "APPROVE",
        comment: "승인합니다",
      });
    }

    // 5. 최종 승인 확인
    const approved = await documentService.getDocument(doc.docId);
    expect(approved.status).toBe("APPROVED");

    // 6. 예산 예약 확인
    const reservation = await budgetService.getReservation(doc.docId);
    expect(reservation).toBeDefined();
    expect(reservation.reservedAmount).toBe(doc.totalAmount);

    // 7. 집행지시
    const execution = await executionService.createOrder({
      docId: doc.docId,
      executionDate: new Date(),
      instructions: "집행 진행",
      assignedTo: testUser.userId,
    });

    expect(execution).toBeDefined();

    // 8. 예산 확정 확인
    const budgetExecution = await budgetService.getExecution(doc.docId);
    expect(budgetExecution).toBeDefined();
  });
});
```

### E2E 테스트 (Playwright)

```typescript
// 결재 대기함에서 승인 처리 E2E 테스트
test("결재자가 대기 문서를 승인할 수 있어야 함", async ({ page }) => {
  // 로그인
  await page.goto("/login");
  await page.fill('input[name="email"]', "approver@test.com");
  await page.fill('input[name="password"]', "password");
  await page.click('button[type="submit"]');

  // 결재 대기함 이동
  await page.goto("/approval/pending");

  // 첫 번째 대기 문서 클릭
  await page.click('tr[data-testid="pending-document"]:first-child');

  // 문서 상세 확인
  await expect(page.locator("h1")).toContainText("지출 결의");

  // 승인 버튼 클릭
  await page.click('button[data-testid="approve-button"]');

  // 의견 입력
  await page.fill('textarea[name="comment"]', "승인합니다");

  // 확인
  await page.click('button[data-testid="confirm-approve"]');

  // 성공 메시지 확인
  await expect(page.locator('[role="alert"]')).toContainText("승인되었습니다");

  // 대기함에서 제거 확인
  await page.goto("/approval/pending");
  await expect(page.locator('tr[data-testid="pending-document"]')).toHaveCount(
    0
  );
});
```

## 모니터링 및 로깅

### 로깅 전략

```typescript
interface Logger {
  info(message: string, context?: Record<string, any>): void;
  warn(message: string, context?: Record<string, any>): void;
  error(message: string, error: Error, context?: Record<string, any>): void;
}

class StructuredLogger implements Logger {
  info(message: string, context?: Record<string, any>): void {
    console.log(
      JSON.stringify({
        level: "INFO",
        message,
        timestamp: new Date().toISOString(),
        ...context,
      })
    );
  }

  error(message: string, error: Error, context?: Record<string, any>): void {
    console.error(
      JSON.stringify({
        level: "ERROR",
        message,
        error: {
          name: error.name,
          message: error.message,
          stack: error.stack,
        },
        timestamp: new Date().toISOString(),
        ...context,
      })
    );
  }
}

// 서비스에서 사용
class WorkflowService {
  private logger: Logger;

  async advance(docId: string, action: WorkflowAction): Promise<Document> {
    this.logger.info("워크플로우 진행 시작", {
      docId,
      action: action.type,
      userId: this.currentUser.id,
    });

    try {
      const result = await this.processAction(docId, action);

      this.logger.info("워크플로우 진행 완료", {
        docId,
        action: action.type,
        newStatus: result.status,
      });

      return result;
    } catch (error) {
      this.logger.error("워크플로우 진행 실패", error, {
        docId,
        action: action.type,
      });
      throw error;
    }
  }
}
```

### 성능 메트릭

```typescript
interface MetricsCollector {
  recordDuration(
    metric: string,
    durationMs: number,
    tags?: Record<string, string>
  ): void;
  recordCount(
    metric: string,
    count: number,
    tags?: Record<string, string>
  ): void;
}

class ApprovalMetrics {
  private collector: MetricsCollector;

  async measureApprovalLineGeneration<T>(fn: () => Promise<T>): Promise<T> {
    const start = Date.now();
    try {
      const result = await fn();
      const duration = Date.now() - start;

      this.collector.recordDuration("approval.line.generation", duration, {
        status: "success",
      });

      return result;
    } catch (error) {
      const duration = Date.now() - start;

      this.collector.recordDuration("approval.line.generation", duration, {
        status: "error",
      });

      throw error;
    }
  }

  recordApprovalProcessed(status: "approved" | "rejected"): void {
    this.collector.recordCount("approval.processed", 1, { status });
  }
}
```

## 배포 및 운영

### 데이터베이스 마이그레이션

```typescript
// Supabase 마이그레이션 파일
// supabase/migrations/001_approval_module_schema.sql

-- 1. 테이블 생성
-- (위의 스키마 정의 참조)

-- 2. 시드 데이터
INSERT INTO apr_doc_template (doc_type, template_name, required_fields) VALUES
  ('PR_PURCHASE', '구매 품의', '["title", "organizationId", "accountCode", "totalAmount"]'),
  ('RS_EXPENSE', '지출 결의', '["title", "organizationId", "accountCode", "totalAmount"]');

-- 3. 기본 결재선 정책
INSERT INTO apr_approval_policy (policy_name, min_amount, max_amount, approval_steps, priority) VALUES
  ('기본 정책 (100만원 미만)', 0, 999999, '[{"step":1,"role":"TEAM_LEADER"},{"step":2,"role":"DEPARTMENT_HEAD"}]', 0),
  ('기본 정책 (100만원 이상)', 1000000, NULL, '[{"step":1,"role":"TEAM_LEADER"},{"step":2,"role":"DEPARTMENT_HEAD"},{"step":3,"role":"EXECUTIVE"}]', 0);
```

### 환경 변수 설정

```bash
# .env.local
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# 예산 모듈 API
BUDGET_API_URL=https://api.example.com/budget
BUDGET_API_KEY=your-budget-api-key

# 전표 모듈 API
VOUCHER_API_URL=https://api.example.com/voucher
VOUCHER_API_KEY=your-voucher-api-key

# Redis (캐싱)
REDIS_URL=redis://localhost:6379

# 알림 서비스
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=noreply@example.com
SMTP_PASSWORD=your-smtp-password

SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

### 헬스체크

```typescript
// app/api/health/route.ts
export async function GET() {
  const checks = {
    database: await checkDatabase(),
    redis: await checkRedis(),
    budgetApi: await checkBudgetApi(),
    voucherApi: await checkVoucherApi(),
  };

  const isHealthy = Object.values(checks).every(
    (check) => check.status === "ok"
  );

  return NextResponse.json(
    {
      status: isHealthy ? "healthy" : "unhealthy",
      timestamp: new Date().toISOString(),
      checks,
    },
    { status: isHealthy ? 200 : 503 }
  );
}

async function checkDatabase(): Promise<HealthCheck> {
  try {
    await supabase.from("apr_doc_hdr").select("count").limit(1);
    return { status: "ok" };
  } catch (error) {
    return { status: "error", message: error.message };
  }
}
```

## 향후 개선 사항

### Phase 2 기능

1. **모바일 결재 앱**
   - React Native 기반 모바일 앱 개발
   - 푸시 알림 지원
   - 오프라인 모드 지원

2. **AI 기반 결재선 추천**
   - 과거 결재 이력 분석
   - 문서 내용 기반 자동 분류
   - 최적 결재선 추천

3. **고급 분석 대시보드**
   - 결재 소요 시간 분석
   - 병목 구간 식별
   - 예산 집행률 시각화

4. **전자서명 통합**
   - 공인인증서 연동
   - 생체 인증 지원
   - 블록체인 기반 위변조 방지

### 기술 부채 관리

1. **코드 품질**
   - ESLint/Prettier 규칙 강화
   - 테스트 커버리지 80% 이상 유지
   - 정기적인 코드 리뷰

2. **성능 개선**
   - 쿼리 최적화 (EXPLAIN ANALYZE)
   - 인덱스 튜닝
   - 캐싱 전략 고도화

3. **보안 강화**
   - 정기적인 보안 감사
   - 의존성 취약점 스캔
   - 침투 테스트

## 참고 문서

- [조직 모듈 설계](../organization-module/design.md)
- [권한 모듈 설계](../authority-module/design.md)
- [예산 모듈 API 문서](../../docs/Budget/TECH_SPECS.md)
- [Supabase RLS 가이드](https://supabase.com/docs/guides/auth/row-level-security)
- [Next.js App Router 문서](https://nextjs.org/docs/app)
- [TanStack Query 문서](https://tanstack.com/query/latest)
