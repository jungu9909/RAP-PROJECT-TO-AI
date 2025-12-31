# Budget 모듈 설계 문서

## Overview

Budget 모듈은 예산관리시스템의 핵심 모듈로, 4레벨 예산 분류체계 관리, 예산 편성, 예산 통제, 전자결재 프로세스 등을 담당합니다.
본 설계는 RFP 요구사항과 기존 구현을 기반으로 작성되었으며, Supabase PostgreSQL, Next.js 14, shadcn/ui를 활용합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Classifications│  │Budget Planning│  │Budget Control│      │
│  │     Page      │  │     Page      │  │    Page      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                   ┌────────▼────────┐                        │
│                   │  TanStack Query │                        │
│                   │   + Zustand     │                        │
│                   └────────┬────────┘                        │
└────────────────────────────┼──────────────────────────────────┘
                             │
┌────────────────────────────┼──────────────────────────────────┐
│                     API Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │/api/budget/  │  │/api/budget/  │  │/api/budget/  │       │
│  │classifications│  │budget-planning│  │availability  │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                   ┌────────▼────────┐                        │
│                   │ Batch Handler   │                        │
│                   │  /api/ops/batch │                        │
│                   └────────┬────────┘                        │
└────────────────────────────┼──────────────────────────────────┘
                             │
┌────────────────────────────┼──────────────────────────────────┐
│                   Database Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │bud_          │  │bud_planning_ │  │bud_          │       │
│  │classifications│  │items_master  │  │executions    │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │bud_groups    │  │bud_period_   │  │bud_carryover_│       │
│  │              │  │allocations   │  │headers       │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└───────────────────────────────────────────────────────────────┘
```

### Data Flow

```
1. 예산 분류 관리 플로우:
   User → Classifications Page → API → Batch Handler → DB

2. 예산 편성 플로우:
   User → Budget Planning Page → SAP Sync → DB → API → User

3. 예산 가용성 검증 플로우:
   User → Budget Control → Cache Check → DB Query → Response

4. 전자결재 플로우:
   User → Approval Request → Workflow Engine → Email → Approver
```

## Components and Interfaces

### Frontend Components

#### 1. BudgetClassificationsPage

**위치:** `app/budget/classifications/page.tsx`
**목적:** 4레벨 예산 분류체계 관리

**주요 기능:**

- 계층형 트리 구조 표시
- CRUD 작업 (생성, 수정, 삭제)
- GL 계정 연계 (ValueHelp)
- Excel 업로드/다운로드
- 상위 분류 비활성화 시 하위 자동 비활성화

**Props:**

```typescript
interface BudgetClassificationsPageProps {
  // 페이지 컴포넌트는 props 없음
}
```

**State:**

```typescript
interface BudgetClassificationsState {
  classifications: BudgetClassificationItem[];
  isLoading: boolean;
  error: Error | null;
  glAccountDialogOpen: boolean;
  addClassificationDialogOpen: boolean;
  editingRecords: Record<string, Partial<BudgetClassificationTableRow>>;
}
```

#### 2. BudgetPlanningPage

**위치:** `app/budget/budget-planning/page.tsx`
**목적:** 예산 편성 데이터 관리

**주요 기능:**

- SAP 데이터 동기화
- 무한 스크롤 데이터 로딩
- 임시저장/최종저장
- 필터링 및 검색
- 버전 관리

**State:**

```typescript
interface BudgetPlanningState {
  data: BudgetPlanningItem[];
  isLoading: boolean;
  hasNextPage: boolean;
  isFetchingNextPage: boolean;
  selectedCount: number;
  editingKeys: string[];
  editingRecords: Record<string, Partial<BudgetPlanningItem>>;
}
```

### API Endpoints

#### 1. Budget Classifications API

**Endpoint:** `/api/budget/classifications`

**GET - 분류 조회**

```typescript
// Request
GET /api/budget/classifications?level=1&is_active=true&page=1&limit=100

// Response
{
  success: true,
  data: BudgetClassificationItem[],
  pagination: {
    page: 1,
    limit: 100,
    total: 250,
    hasMore: true
  },
  summary: {
    totalCount: 250,
    activeCount: 200,
    inactiveCount: 50
  }
}
```

**POST - 배치 작업**

```typescript
// Request
POST /api/budget/classifications
{
  requestId: "budget-classifications-1234567890",
  context: {
    page: "BudgetClassificationsPage",
    user: "user-id",
    tenant: "GS"
  },
  operations: [
    {
      type: "create" | "update" | "delete",
      entity: "BudgetClassification",
      data: {
        level: 1,
        code: "100",
        name: "인건비",
        parent_id: null,
        gl_account: "600100",
        is_active: true
      }
    }
  ],
  options: {
    atomic: true,
    dryRun: false,
    return: "perOp"
  }
}

// Response
{
  result: "success" | "partial" | "failed",
  results: [
    {
      status: "ok" | "error",
      error?: {
        message: string
      }
    }
  ]
}
```

#### 2. Budget Planning Items API

**Endpoint:** `/api/budget/budget-planning-items`

**GET - 편성 항목 조회**

```typescript
// Request
GET /api/budget/budget-planning-items?$top=100&$skip=0&$count=true

// Response
{
  items: BudgetPlanningItem[],
  totalApprox: 1000,
  itemCount: 100
}
```

**POST - SAP 동기화**

```typescript
// Request
POST /api/budget/budget-planning-items/sync

// Response
{
  success: true,
  syncedCount: 1000,
  syncDate: "2025-01-15T10:30:00Z"
}
```

#### 3. Budget Availability API (미구현)

**Endpoint:** `/api/budget/availability`

**POST - 가용성 검증**

```typescript
// Request
POST /api/budget/availability
{
  classificationId: "uuid",
  organizationId: "uuid",
  amount: 1000000,
  fiscalYear: 2025
}

// Response
{
  available: true,
  availableAmount: 5000000,
  plannedAmount: 10000000,
  executedAmount: 4000000,
  reservedAmount: 1000000,
  executionRate: 40,
  exceedsPolicy: false,
  approvalRequired: false,
  policyMessages: [],
  recommendedActions: []
}
```

### Database Schema

#### 1. bud_classifications

```sql
CREATE TABLE bud_classifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    level INTEGER NOT NULL CHECK (level BETWEEN 1 AND 4),
    code VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    name_en VARCHAR(100),
    parent_id UUID REFERENCES bud_classifications(id),
    gl_account VARCHAR(20),
    gl_group_id VARCHAR(20),
    is_active BOOLEAN DEFAULT true,
    hierarchy_path TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(level, code)
);

-- 인덱스
CREATE INDEX idx_bud_classifications_level ON bud_classifications(level);
CREATE INDEX idx_bud_classifications_parent_id ON bud_classifications(parent_id);
CREATE INDEX idx_bud_classifications_code ON bud_classifications(code);
CREATE INDEX idx_bud_classifications_is_active ON bud_classifications(is_active);

-- RLS 정책
ALTER TABLE bud_classifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view active classifications" ON bud_classifications
  FOR SELECT USING (is_active = true);

CREATE POLICY "Authenticated users can manage classifications" ON bud_classifications
  FOR ALL USING (auth.role() = 'authenticated');
```

#### 2. bud_planning_items_master

```sql
CREATE TABLE bud_planning_items_master (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sap_id VARCHAR(50) UNIQUE,

    -- GL 계정 정보
    gl_account VARCHAR(20),
    gl_account_name VARCHAR(100),
    chart_of_accounts VARCHAR(10),

    -- 회사 정보
    company_code VARCHAR(10),
    company_code_name VARCHAR(100),

    -- 코스트센터/프로핏센터
    cost_center VARCHAR(20),
    cost_center_name VARCHAR(100),
    profit_center VARCHAR(20),
    profit_center_name VARCHAR(100),

    -- 회계 정보
    ledger_fiscal_year VARCHAR(4),
    fiscal_period VARCHAR(3),
    fiscal_year_variant VARCHAR(2),

    -- 금액 정보
    transaction_currency CHAR(3),
    amount_in_transaction_currency DECIMAL(15,2),
    company_code_currency CHAR(3),
    amount_in_company_code_currency DECIMAL(15,2),

    -- 관리 정보
    management_type VARCHAR(20),
    management_type_name VARCHAR(50),
    version_id UUID,

    -- 상태 정보
    is_active BOOLEAN DEFAULT true,
    is_temp BOOLEAN DEFAULT false,
    temp_save_date TIMESTAMPTZ,

    -- 동기화 정보
    sync_date TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_bud_planning_items_gl_account ON bud_planning_items_master(gl_account);
CREATE INDEX idx_bud_planning_items_company_code ON bud_planning_items_master(company_code);
CREATE INDEX idx_bud_planning_items_cost_center ON bud_planning_items_master(cost_center);
CREATE INDEX idx_bud_planning_items_fiscal_year ON bud_planning_items_master(ledger_fiscal_year);
CREATE INDEX idx_bud_planning_items_version_id ON bud_planning_items_master(version_id);
CREATE INDEX idx_bud_planning_items_is_active ON bud_planning_items_master(is_active);
```

#### 3. bud_groups (미구현)

```sql
CREATE TABLE bud_groups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_code VARCHAR(20) UNIQUE NOT NULL,
    group_name VARCHAR(100) NOT NULL,
    company_id UUID NOT NULL,
    chart_of_accounts VARCHAR(10),
    gl_group_id UUID,
    display_order INTEGER DEFAULT 0,
    currency_code CHAR(3) DEFAULT 'KRW',
    valid_from DATE NOT NULL,
    valid_to DATE DEFAULT '9999-12-31',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### 4. bud_executions (미구현)

```sql
CREATE TABLE bud_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plan_id UUID REFERENCES bud_plans(id),
    execution_date DATE NOT NULL,
    execution_amount DECIMAL(15,2) NOT NULL,
    document_type VARCHAR(20),
    document_number VARCHAR(50),
    description TEXT,
    sap_document_number VARCHAR(20),
    status VARCHAR(20) DEFAULT 'PENDING',
    created_by UUID REFERENCES auth.users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### 5. bud_approval_workflow (미구현)

```sql
CREATE TABLE bud_approval_workflow (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_type VARCHAR(30) NOT NULL,
    request_id UUID NOT NULL,
    step_order INTEGER NOT NULL,
    approver_id UUID REFERENCES auth.users(id),
    approval_status VARCHAR(20) DEFAULT 'PENDING',
    approved_at TIMESTAMPTZ,
    rejection_reason TEXT,
    auto_mail_sent BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Data Models

### TypeScript Interfaces

#### BudgetClassificationItem

```typescript
interface BudgetClassificationItem {
  id: string;
  level: number;
  level_label: string;
  code: string;
  name: string;
  name_en?: string | null;
  parent_id?: string | null;
  parent_code?: string | null;
  parent_name?: string | null;
  gl_account?: string | null;
  gl_group_id?: string | null;
  is_active: boolean;
  hierarchy_path?: string;
  created_at: string;
  updated_at: string;
}
```

#### BudgetPlanningItem

```typescript
interface BudgetPlanningItem {
  id: string;
  sapId: string;
  glAccount?: string;
  glAccountName?: string;
  companyCode?: string;
  companyCodeName?: string;
  costCenter?: string;
  costCenterName?: string;
  profitCenter?: string;
  profitCenterName?: string;
  ledgerFiscalYear?: string;
  fiscalPeriod?: string;
  transactionCurrency?: string;
  amountInTransactionCurrency?: number;
  companyCodeCurrency?: string;
  amountInCompanyCodeCurrency?: number;
  managementType: ManagementType;
  managementTypeName: string;
  versionId: string;
  isActive: boolean;
  isTemp: boolean;
  tempSaveDate?: string;
  syncDate: string;
  createdAt: string;
  updatedAt: string;
}
```

#### BudgetAvailability (미구현)

```typescript
interface BudgetAvailability {
  available: boolean;
  availableAmount: number;
  plannedAmount: number;
  executedAmount: number;
  reservedAmount: number;
  executionRate: number;
  exceedsPolicy: boolean;
  approvalRequired: boolean;
  policyMessages: string[];
  recommendedActions: string[];
}
```

## Error Handling

### Error Types

```typescript
enum BudgetErrorCode {
  CLASSIFICATION_NOT_FOUND = "CLASSIFICATION_NOT_FOUND",
  DUPLICATE_CODE = "DUPLICATE_CODE",
  INVALID_HIERARCHY = "INVALID_HIERARCHY",
  BUDGET_EXCEEDED = "BUDGET_EXCEEDED",
  SYNC_FAILED = "SYNC_FAILED",
  VALIDATION_ERROR = "VALIDATION_ERROR",
  PERMISSION_DENIED = "PERMISSION_DENIED",
}

interface BudgetError {
  code: BudgetErrorCode;
  message: string;
  details?: any;
}
```

### Error Handling Strategy

1. **Frontend Error Handling**
   - Toast 메시지로 사용자에게 즉시 피드백
   - 에러 로그를 콘솔에 기록
   - 재시도 가능한 작업은 재시도 버튼 제공

2. **API Error Handling**
   - 표준 HTTP 상태 코드 사용
   - 에러 응답에 code, message, details 포함
   - 트랜잭션 실패 시 자동 롤백

3. **Database Error Handling**
   - 제약조건 위반 시 명확한 메시지 반환
   - 데드락 발생 시 자동 재시도
   - 데이터 무결성 검증

## Testing Strategy

### Unit Tests

```typescript
// 예산 분류 검증 테스트
describe("BudgetClassification Validation", () => {
  it("should validate level between 1 and 4", () => {
    expect(() => validateLevel(0)).toThrow();
    expect(() => validateLevel(5)).toThrow();
    expect(() => validateLevel(2)).not.toThrow();
  });

  it("should require parent_id for level > 1", () => {
    expect(() => validateParentId(2, null)).toThrow();
    expect(() => validateParentId(1, null)).not.toThrow();
  });

  it("should prevent duplicate codes", async () => {
    await expect(createClassification({ code: "DUP" })).rejects.toThrow();
  });
});
```

### Integration Tests

```typescript
// 예산 편성 플로우 테스트
describe("Budget Planning Flow", () => {
  it("should sync data from SAP", async () => {
    const result = await syncBudgetPlanningItems();
    expect(result.syncedCount).toBeGreaterThan(0);
  });

  it("should save temporary data", async () => {
    const items = [{ id: "1", amount: 1000000 }];
    const result = await tempSaveBudgetPlanningItems(items);
    expect(result.success).toBe(true);
  });

  it("should finalize budget planning", async () => {
    const items = [{ id: "1", amount: 1000000 }];
    const result = await finalSaveBudgetPlanningItems(items);
    expect(result.success).toBe(true);
  });
});
```

### E2E Tests

```typescript
// 예산 분류 관리 E2E 테스트
describe("Budget Classifications E2E", () => {
  it("should create 4-level hierarchy", async () => {
    await page.goto("/budget/classifications");

    // Level 1 생성
    await page.click('[data-testid="add-classification"]');
    await page.fill('[name="code"]', "100");
    await page.fill('[name="name"]', "인건비");
    await page.click('[data-testid="save"]');

    // Level 2 생성
    await page.click('[data-testid="add-classification"]');
    await page.fill('[name="code"]', "100-01");
    await page.fill('[name="name"]', "급여");
    await page.selectOption('[name="parent_id"]', "100");
    await page.click('[data-testid="save"]');

    // 검증
    await expect(page.locator("text=100-01")).toBeVisible();
  });
});
```

## Performance Optimization

### Caching Strategy

```typescript
// 3단계 캐싱 전략
class BudgetCache {
  // Level 1: 메모리 캐시 (1ms)
  private memoryCache = new Map<string, any>();

  // Level 2: Redis 캐시 (5ms)
  private async getFromRedis(key: string): Promise<any> {
    return await redis.get(`budget:${key}`);
  }

  // Level 3: 데이터베이스 (50ms)
  private async getFromDatabase(key: string): Promise<any> {
    return await supabase.from("bud_classifications").select("*");
  }

  async get(key: string): Promise<any> {
    // 메모리 캐시 확인
    if (this.memoryCache.has(key)) {
      return this.memoryCache.get(key);
    }

    // Redis 캐시 확인
    const redisData = await this.getFromRedis(key);
    if (redisData) {
      this.memoryCache.set(key, redisData);
      return redisData;
    }

    // 데이터베이스 조회
    const dbData = await this.getFromDatabase(key);
    await this.setCache(key, dbData);
    return dbData;
  }
}
```

### Query Optimization

```sql
-- 계층형 쿼리 최적화 (Recursive CTE)
WITH RECURSIVE classification_tree AS (
  -- 최상위 레벨 (관)
  SELECT
    id, level, code, name, parent_id,
    ARRAY[code] as path,
    code as hierarchy_path
  FROM bud_classifications
  WHERE level = 1 AND is_active = true

  UNION ALL

  -- 하위 레벨 재귀 조회
  SELECT
    c.id, c.level, c.code, c.name, c.parent_id,
    ct.path || c.code,
    ct.hierarchy_path || ' > ' || c.code
  FROM bud_classifications c
  INNER JOIN classification_tree ct ON c.parent_id = ct.id
  WHERE c.is_active = true
)
SELECT * FROM classification_tree
ORDER BY path;
```

### Batch Processing

```typescript
// 대량 데이터 배치 처리
async function processBatchInsert(
  rows: BudgetPlanningItem[],
  batchSize: number = 1000
): Promise<BatchResult> {
  const batches = chunk(rows, batchSize);
  const results = [];

  for (const batch of batches) {
    const result = await supabase
      .from("bud_planning_items_master")
      .insert(batch);
    results.push(result);
  }

  return {
    totalCount: rows.length,
    successCount: results.filter((r) => !r.error).length,
    failedCount: results.filter((r) => r.error).length,
  };
}
```

## Security Considerations

### Row Level Security (RLS)

```sql
-- 예산 분류 조회 권한
CREATE POLICY "budget_classification_select" ON bud_classifications
  FOR SELECT
  USING (
    is_active = true
    OR auth.uid() IN (
      SELECT user_id FROM user_roles
      WHERE role_code = 'BUDGET_ADMIN'
    )
  );

-- 예산 편성 수정 권한
CREATE POLICY "budget_planning_update" ON bud_planning_items_master
  FOR UPDATE
  USING (
    auth.uid() IN (
      SELECT user_id FROM user_roles
      WHERE role_code IN ('BUDGET_PREPARER', 'BUDGET_ADMIN')
    )
  );
```

### Input Validation

```typescript
// Zod 스키마 검증
const budgetClassificationSchema = z.object({
  level: z.number().int().min(1).max(4),
  code: z.string().min(1).max(20),
  name: z.string().min(1).max(100),
  parent_id: z.string().uuid().nullable(),
  gl_account: z.string().max(20).nullable(),
  is_active: z.boolean(),
});

// XSS 방지
function sanitizeInput(input: string): string {
  return DOMPurify.sanitize(input);
}
```

## Integration Points

### Approval Module Integration

```typescript
// 전자결재 프로세스 시작
async function startBudgetApprovalWorkflow(
  requestType: "BUDGET_INCREASE" | "BUDGET_USE" | "PAYMENT_REQUEST",
  requestData: any
): Promise<string> {
  const response = await fetch("/api/approval/workflow/start", {
    method: "POST",
    body: JSON.stringify({
      requestType,
      requestData,
      approvalLine: await getApprovalLine(requestType),
    }),
  });

  const { workflowId } = await response.json();
  return workflowId;
}
```

### Authority Module Integration

```typescript
// 권한 검증
async function checkBudgetPermission(
  userId: string,
  action: "create" | "update" | "delete",
  resourceId: string
): Promise<boolean> {
  const response = await fetch("/api/authority/check", {
    method: "POST",
    body: JSON.stringify({
      userId,
      resource: "budget",
      action,
      resourceId,
    }),
  });

  const { hasPermission } = await response.json();
  return hasPermission;
}
```

### Organization Module Integration

```typescript
// 조직 기반 예산 할당
async function allocateBudgetByOrganization(
  organizationId: string,
  amount: number
): Promise<void> {
  const departments = await fetch(
    `/api/organization/departments?parentId=${organizationId}`
  );
  const { data } = await departments.json();

  // 부서별 예산 배분 로직
  for (const dept of data) {
    await createBudgetPlan({
      organizationId: dept.id,
      amount: amount / data.length,
    });
  }
}
```

## Authentication & Authorization

### 사용자 인증 시스템

본 시스템은 Supabase Auth 대신 별도의 사용자 테이블과 역할 시스템을 사용합니다.

**사용자 관련 테이블:**

- `app_users`: 사용자 기본 정보
- `app_user_profiles`: 사용자 프로필
- `app_user_identities`: 사용자 인증 정보
- `app_user_roles`: 사용자 역할 매핑

### 권한 검증 로직

```typescript
// 사용자 권한 확인
async function checkBudgetPermission(
  userId: string,
  action: "create" | "update" | "delete" | "view",
  resourceType: "classification" | "planning" | "execution"
): Promise<boolean> {
  const { data: userRoles } = await supabase
    .from("app_user_roles")
    .select("role_code")
    .eq("user_id", userId)
    .eq("is_active", true);

  const allowedRoles = {
    classification: {
      create: ["BUDGET_ADMIN", "BUDGET_PREPARER"],
      update: ["BUDGET_ADMIN", "BUDGET_PREPARER"],
      delete: ["BUDGET_ADMIN"],
      view: ["BUDGET_ADMIN", "BUDGET_PREPARER", "BUDGET_VIEWER"],
    },
    planning: {
      create: ["BUDGET_ADMIN", "BUDGET_PREPARER"],
      update: ["BUDGET_ADMIN", "BUDGET_PREPARER"],
      delete: ["BUDGET_ADMIN"],
      view: ["BUDGET_ADMIN", "BUDGET_PREPARER", "BUDGET_VIEWER"],
    },
    execution: {
      create: ["BUDGET_ADMIN", "BUDGET_CONTROLLER"],
      update: ["BUDGET_ADMIN", "BUDGET_CONTROLLER"],
      delete: ["BUDGET_ADMIN"],
      view: ["BUDGET_ADMIN", "BUDGET_CONTROLLER", "BUDGET_VIEWER"],
    },
  };

  const requiredRoles = allowedRoles[resourceType][action];
  return userRoles.some((ur) => requiredRoles.includes(ur.role_code));
}
```

### Row Level Security (RLS) 정책

```sql
-- 현재 사용자 ID 조회 함수
CREATE OR REPLACE FUNCTION current_user_id()
RETURNS UUID AS $$
BEGIN
  RETURN current_setting('app.current_user_id', true)::UUID;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 예산 분류 조회 권한
CREATE POLICY "budget_classification_select" ON bud_classifications
  FOR SELECT
  USING (
    is_active = true
    OR EXISTS (
      SELECT 1 FROM app_user_roles ur
      WHERE ur.user_id = current_user_id()
      AND ur.role_code = 'BUDGET_ADMIN'
      AND ur.is_active = true
    )
  );

-- 예산 편성 수정 권한
CREATE POLICY "budget_planning_update" ON bud_planning_items_master
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM app_user_roles ur
      WHERE ur.user_id = current_user_id()
      AND ur.role_code IN ('BUDGET_PREPARER', 'BUDGET_ADMIN')
      AND ur.is_active = true
    )
  );

-- 예산 집행 생성 권한
CREATE POLICY "budget_execution_insert" ON bud_executions
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM app_user_roles ur
      WHERE ur.user_id = current_user_id()
      AND ur.role_code IN ('BUDGET_CONTROLLER', 'BUDGET_ADMIN')
      AND ur.is_active = true
    )
  );
```

## Common Templates

본 시스템은 공통 템플릿을 활용하여 일관된 UI/UX를 제공합니다.

### 사용 가능한 템플릿

1. **BasePage**: 기본 페이지 레이아웃
   - 헤더, 푸터, 사이드바 포함
   - 기본 스타일링 적용

2. **BaseTable**: 기본 테이블 컴포넌트
   - CRUD 작업 지원
   - 필터링, 정렬, 페이지네이션
   - Excel 업로드/다운로드

3. **BasePageWithTree**: 트리 구조를 포함한 페이지 레이아웃
   - 계층형 데이터 표시
   - 트리 노드 확장/축소
   - 드래그앤드롭 지원

### 템플릿 사용 원칙

**기본 원칙:**

- 가능한 한 공통 템플릿을 사용하여 일관성 유지
- 템플릿의 props를 통해 커스터마이징

**신규 템플릿 생성 시기:**

- 공통 템플릿이 너무 복잡해질 때
- 이미 수정한 템플릿이 다른 프로그램에 영향을 줄 때
- 특수한 요구사항이 있을 때

**신규 템플릿 생성 방법:**

1. 기존 템플릿 복사
2. 파일명 변경 (예: `BasePageWithTree` → `BudgetClassificationPage`)
3. 필요한 부분만 수정
4. 독립적으로 관리

### 예산 모듈에서의 템플릿 사용

#### BudgetClassificationsPage

```typescript
// BasePageWithTree 템플릿 사용
<BasePageWithTree
  title="예산 분류체계 관리"
  data={tableData}
  columns={columns}
  onSave={handleBatchSave}
  onDelete={handleDelete}
  filterFields={allFilterFields}
  comboboxOptions={comboboxOptions}
  uploadTemplateConfig={uploadTemplateConfig}
  isFieldEditable={isFieldEditable}
  renderReadonlyField={renderReadonlyField}
  onValueHelpOpen={handleValueHelpOpen}
/>
```

#### BudgetPlanningPage

```typescript
// NTable 커스텀 컴포넌트 사용 (BaseTable 기반)
<NTable
  data={allItems}
  columns={columns}
  onSave={handleFinalSave}
  onTempSave={handleTempSave}
  onFinalSave={handleFinalSave}
  enableInfiniteScroll={true}
  hasNextPage={hasNextPage}
  fetchNextPage={fetchNextPage}
  zodSchema={budgetPlanningItemSchema}
/>
```
