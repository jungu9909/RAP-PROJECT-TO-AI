# Dashboard 모듈 설계 문서

## Overview

Dashboard 모듈은 예산관리시스템의 분석 및 시각화 모듈로, 예산/결재/자금 데이터를 실시간으로 통합하여
사용자별 맞춤형 의사결정을 지원합니다. 개인 담당자, 부서 책임자, CFO/경영층 3개 페르소나를 위한
KPI 카드, 차트, Drill-down 분석 기능을 제공합니다.

본 설계는 Requirements 문서를 기반으로 작성되었으며, Supabase PostgreSQL, Next.js 14, shadcn/ui, Recharts를 활용합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │Personal      │  │Department    │  │Executive     │      │
│  │Dashboard     │  │Dashboard     │  │Dashboard     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                   ┌────────▼────────┐                        │
│                   │  Widget Layer   │                        │
│                   │  (KPI, Chart,   │                        │
│                   │   Drill-down)   │                        │
│                   └────────┬────────┘                        │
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
│  │/api/dashboard│  │/api/dashboard│  │/api/dashboard│       │
│  │/kpi          │  │/drill-down   │  │/variance     │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐                         │
│  │/api/dashboard│  │/api/dashboard│                         │
│  │/fund-daily   │  │/top5         │                         │
│  └──────────────┘  └──────────────┘                         │
│                            │                                 │
│                   ┌────────▼────────┐                        │
│                   │ Cache Layer     │                        │
│                   │ (Redis/Memory)  │                        │
│                   └────────┬────────┘                        │
└────────────────────────────┼──────────────────────────────────┘
                             │
┌────────────────────────────┼──────────────────────────────────┐
│                   Database Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │dash_kpi_     │  │dash_drill_   │  │dash_variance_│       │
│  │cache         │  │down_cache    │  │cache         │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │dash_         │  │dash_fund_    │  │dash_user_    │       │
│  │notifications │  │daily_report  │  │preferences   │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐                                            │
│  │Materialized  │  (예산/결재/자금 데이터 집계)              │
│  │Views         │                                            │
│  └──────────────┘                                            │
└───────────────────────────────────────────────────────────────┘
```

### Data Flow

```
1. 개인 대시보드 플로우:
   User → Personal Dashboard → KPI API → Cache Check → Materialized View → Response

2. 부서별 Drill-down 플로우:
   User → Department Dashboard → Drill-down API → Recursive Query → Response

3. 경영층 대시보드 플로우:
   User → Executive Dashboard → Multiple APIs (병렬) → Aggregation → Response

4. 실시간 알림 플로우:
   Event → Supabase Realtime → WebSocket → Frontend → Notification Widget

5. 자금일보 플로우:
   Scheduler → Fund Daily Report API → Calculation → DB → Cache → User
```

## Components and Interfaces

### Frontend Components

#### 1. PersonalDashboardPage

**위치:** `app/dashboard/personal/page.tsx`
**목적:** 개인 담당자 대시보드

**주요 기능:**

- 3개 KPI 카드 (예산 집행률, 승인 대기 건수, 가용 잔액)
- 품의/결의 현황 테이블
- 예산 잔액 추세 차트 (최근 6개월)
- 실시간 알림 위젯

**State:**

```typescript
interface PersonalDashboardState {
  kpiData: {
    executionRate: KPICardData;
    pendingApprovals: KPICardData;
    availableBalance: KPICardData;
  };
  approvalStatus: ApprovalStatusItem[];
  balanceTrend: BalanceTrendData[];
  notifications: NotificationItem[];
  isLoading: boolean;
  error: Error | null;
}
```

#### 2. DepartmentDashboardPage

**위치:** `app/dashboard/department/page.tsx`
**목적:** 부서별 대시보드

**주요 기능:**

- 부서별 예산 현황 KPI
- 파이 차트 (품의/결의 진행 단계별 분포)
- 라인/막대 복합 차트 (전월 대비 추세)
- Drill-down 테이블 (부서 → 팀 → 담당자)
- 조직 필터

**State:**

```typescript
interface DepartmentDashboardState {
  departmentKPI: DepartmentKPIData;
  approvalDistribution: ApprovalDistributionData[];
  monthlyTrend: MonthlyTrendData[];
  drillDownData: DrillDownNode[];
  expandedRows: Set<string>;
  selectedOrganization: string;
  isLoading: boolean;
  error: Error | null;
}
```

#### 3. ExecutiveDashboardPage

**위치:** `app/dashboard/executive/page.tsx`
**목적:** 경영층 대시보드

**주요 기능:**

- 전사/부서별 예산 집행률 TOP5
- 초과 집행 알림 위젯
- 자금일보 위젯
- Variance 분석 차트
- 제조 KPI (LOT별 재고충당금, 제조/매출원가)

**State:**

```typescript
interface ExecutiveDashboardState {
  top5Execution: Top5ExecutionData[];
  overBudgetAlerts: AlertItem[];
  fundDaily: FundDailyData;
  varianceAnalysis: VarianceData[];
  manufacturingKPI: ManufacturingKPIData;
  isLoading: boolean;
  error: Error | null;
}
```

#### 4. KPICard Component

**위치:** `components/dashboard/KPICard.tsx`
**목적:** 재사용 가능한 KPI 카드 컴포넌트

**Props:**

```typescript
interface KPICardProps {
  title: string;
  value: number | string;
  unit?: string;
  trend?: {
    value: number;
    direction: "up" | "down" | "neutral";
  };
  icon?: React.ReactNode;
  onClick?: () => void;
  isLoading?: boolean;
  error?: Error | null;
}
```

#### 5. DrillDownTable Component

**위치:** `components/dashboard/DrillDownTable.tsx`
**목적:** 계층형 Drill-down 테이블

**Props:**

```typescript
interface DrillDownTableProps {
  data: DrillDownNode[];
  columns: DrillDownColumn[];
  onExpand: (nodeId: string) => void;
  expandedRows: Set<string>;
  onFilter: (filters: FilterCriteria) => void;
  onExport: () => void;
}

interface DrillDownNode {
  id: string;
  level: "department" | "team" | "user";
  name: string;
  plannedAmount: number;
  executedAmount: number;
  executionRate: number;
  children?: DrillDownNode[];
  hasChildren: boolean;
}
```

#### 6. ChartWidget Component

**위치:** `components/dashboard/ChartWidget.tsx`
**목적:** 재사용 가능한 차트 위젯

**Props:**

```typescript
interface ChartWidgetProps {
  title: string;
  type: "line" | "bar" | "pie" | "composed";
  data: any[];
  config: ChartConfig;
  isLoading?: boolean;
  error?: Error | null;
  onLegendClick?: (dataKey: string) => void;
}

interface ChartConfig {
  xAxisKey?: string;
  yAxisKey?: string;
  dataKeys: string[];
  colors: string[];
  showLegend: boolean;
  showTooltip: boolean;
  showGrid: boolean;
}
```

#### 7. NotificationWidget Component

**위치:** `components/dashboard/NotificationWidget.tsx`
**목적:** 실시간 알림 위젯

**Props:**

```typescript
interface NotificationWidgetProps {
  notifications: NotificationItem[];
  onNotificationClick: (id: string) => void;
  onMarkAsRead: (id: string) => void;
  onLoadMore: () => void;
  hasMore: boolean;
}

interface NotificationItem {
  id: string;
  type: "approval_pending" | "budget_exceeded" | "deadline_approaching";
  title: string;
  message: string;
  priority: "high" | "medium" | "low";
  isRead: boolean;
  createdAt: string;
  link?: string;
}
```

### API Endpoints

#### 1. KPI API

**Endpoint:** `/api/dashboard/kpi`

**GET - KPI 데이터 조회**

```typescript
// Request
GET /api/dashboard/kpi?userId=uuid&type=personal&fiscalYear=2025

// Response
{
  success: true,
  data: {
    executionRate: {
      value: 65.5,
      previousValue: 60.2,
      trend: 5.3,
      direction: 'up'
    },
    pendingApprovals: {
      value: 12,
      previousValue: 15,
      trend: -3,
      direction: 'down'
    },
    availableBalance: {
      value: 5000000,
      previousValue: 6000000,
      trend: -16.7,
      direction: 'down'
    }
  },
  cachedAt: '2025-01-15T10:30:00Z',
  ttl: 60
}
```

#### 2. Drill-down API

**Endpoint:** `/api/dashboard/drill-down`

**GET - Drill-down 데이터 조회**

```typescript
// Request
GET /api/dashboard/drill-down?organizationId=uuid&level=department&fiscalYear=2025

// Response
{
  success: true,
  data: [
    {
      id: 'dept-1',
      level: 'department',
      name: '영업부',
      plannedAmount: 100000000,
      executedAmount: 65000000,
      executionRate: 65.0,
      hasChildren: true,
      children: []
    }
  ],
  summary: {
    totalPlanned: 500000000,
    totalExecuted: 325000000,
    averageExecutionRate: 65.0
  }
}
```

**POST - Drill-down 확장**

```typescript
// Request
POST /api/dashboard/drill-down/expand
{
  nodeId: 'dept-1',
  level: 'team',
  filters: {
    fiscalYear: 2025,
    startDate: '2025-01-01',
    endDate: '2025-12-31'
  }
}

// Response
{
  success: true,
  data: [
    {
      id: 'team-1',
      level: 'team',
      name: '영업1팀',
      plannedAmount: 50000000,
      executedAmount: 32500000,
      executionRate: 65.0,
      hasChildren: true
    }
  ]
}
```

#### 3. Variance Analysis API

**Endpoint:** `/api/dashboard/variance`

**GET - Variance 분석 조회**

```typescript
// Request
GET /api/dashboard/variance?organizationId=uuid&fiscalYear=2025&period=monthly

// Response
{
  success: true,
  data: [
    {
      period: '2025-01',
      planned: 10000000,
      actual: 11500000,
      variance: 1500000,
      varianceRate: 15.0,
      status: 'over'
    }
  ],
  summary: {
    totalPlanned: 120000000,
    totalActual: 130000000,
    totalVariance: 10000000,
    averageVarianceRate: 8.3
  }
}
```

#### 4. Fund Daily Report API

**Endpoint:** `/api/dashboard/fund-daily`

**GET - 자금일보 조회**

```typescript
// Request
GET /api/dashboard/fund-daily?date=2025-01-15

// Response
{
  success: true,
  data: {
    date: '2025-01-15',
    previousBalance: 50000000,
    todayInflow: 10000000,
    todayOutflow: 8000000,
    currentBalance: 52000000,
    forecast: [
      {
        date: '2025-01-16',
        expectedBalance: 51000000,
        riskLevel: 'low'
      }
    ]
  }
}
```

#### 5. TOP5 Ranking API

**Endpoint:** `/api/dashboard/top5`

**GET - TOP5 랭킹 조회**

```typescript
// Request
GET /api/dashboard/top5?fiscalYear=2025&metric=executionRate

// Response
{
  success: true,
  data: [
    {
      rank: 1,
      organizationId: 'dept-1',
      organizationName: '영업부',
      executionRate: 85.5,
      executedAmount: 85500000,
      plannedAmount: 100000000
    }
  ]
}
```

#### 6. Notification API

**Endpoint:** `/api/dashboard/notifications`

**GET - 알림 조회**

```typescript
// Request
GET /api/dashboard/notifications?userId=uuid&isRead=false&limit=10

// Response
{
  success: true,
  data: [
    {
      id: 'notif-1',
      type: 'approval_pending',
      title: '결재 대기',
      message: '예산 증액 신청 1건이 결재 대기 중입니다.',
      priority: 'high',
      isRead: false,
      createdAt: '2025-01-15T10:30:00Z',
      link: '/approval/requests/123'
    }
  ],
  unreadCount: 5
}
```

**PUT - 알림 읽음 처리**

```typescript
// Request
PUT /api/dashboard/notifications/:id/read

// Response
{
  success: true,
  data: {
    id: 'notif-1',
    isRead: true
  }
}
```

### Database Schema

#### 1. dash_kpi_cache

```sql
CREATE TABLE dash_kpi_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES app_users(id),
    organization_id UUID,
    kpi_type VARCHAR(50) NOT NULL,
    kpi_data JSONB NOT NULL,
    fiscal_year INTEGER NOT NULL,
    cached_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, organization_id, kpi_type, fiscal_year)
);

-- 인덱스
CREATE INDEX idx_dash_kpi_cache_user ON dash_kpi_cache(user_id);
CREATE INDEX idx_dash_kpi_cache_org ON dash_kpi_cache(organization_id);
CREATE INDEX idx_dash_kpi_cache_expires ON dash_kpi_cache(expires_at);
```

#### 2. dash_drill_down_cache

```sql
CREATE TABLE dash_drill_down_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    level VARCHAR(20) NOT NULL CHECK (level IN ('department', 'team', 'user')),
    drill_down_data JSONB NOT NULL,
    fiscal_year INTEGER NOT NULL,
    filters JSONB,
    cached_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(organization_id, level, fiscal_year)
);

-- 인덱스
CREATE INDEX idx_dash_drill_down_org ON dash_drill_down_cache(organization_id);
CREATE INDEX idx_dash_drill_down_level ON dash_drill_down_cache(level);
CREATE INDEX idx_dash_drill_down_expires ON dash_drill_down_cache(expires_at);
```

#### 3. dash_variance_cache

```sql
CREATE TABLE dash_variance_cache (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL,
    fiscal_year INTEGER NOT NULL,
    period VARCHAR(20) NOT NULL,
    variance_data JSONB NOT NULL,
    cached_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(organization_id, fiscal_year, period)
);

-- 인덱스
CREATE INDEX idx_dash_variance_org ON dash_variance_cache(organization_id);
CREATE INDEX idx_dash_variance_year ON dash_variance_cache(fiscal_year);
CREATE INDEX idx_dash_variance_expires ON dash_variance_cache(expires_at);
```

#### 4. dash_notifications

```sql
CREATE TABLE dash_notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES app_users(id),
    notification_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('high', 'medium', 'low')),
    is_read BOOLEAN DEFAULT false,
    link VARCHAR(500),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    read_at TIMESTAMPTZ
);

-- 인덱스
CREATE INDEX idx_dash_notifications_user ON dash_notifications(user_id);
CREATE INDEX idx_dash_notifications_type ON dash_notifications(notification_type);
CREATE INDEX idx_dash_notifications_read ON dash_notifications(is_read);
CREATE INDEX idx_dash_notifications_created ON dash_notifications(created_at DESC);
```

#### 5. dash_fund_daily_report

```sql
CREATE TABLE dash_fund_daily_report (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_date DATE UNIQUE NOT NULL,
    previous_balance DECIMAL(15,2) NOT NULL,
    today_inflow DECIMAL(15,2) NOT NULL,
    today_outflow DECIMAL(15,2) NOT NULL,
    current_balance DECIMAL(15,2) NOT NULL,
    forecast_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_dash_fund_daily_date ON dash_fund_daily_report(report_date DESC);
```

#### 6. dash_user_preferences

```sql
CREATE TABLE dash_user_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE REFERENCES app_users(id),
    default_dashboard VARCHAR(50) DEFAULT 'personal',
    widget_layout JSONB,
    favorite_widgets TEXT[],
    theme VARCHAR(20) DEFAULT 'light',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_dash_user_prefs_user ON dash_user_preferences(user_id);
```

#### 7. Materialized Views

**예산 집행 현황 집계 뷰**

```sql
CREATE MATERIALIZED VIEW mv_budget_execution_summary AS
SELECT
    bp.organization_id,
    bp.fiscal_year,
    SUM(bp.planned_amount) as total_planned,
    SUM(be.executed_amount) as total_executed,
    ROUND((SUM(be.executed_amount) / NULLIF(SUM(bp.planned_amount), 0)) * 100, 2) as execution_rate,
    COUNT(DISTINCT be.id) as execution_count
FROM bud_plans bp
LEFT JOIN bud_executions be ON bp.id = be.plan_id
WHERE bp.is_active = true
GROUP BY bp.organization_id, bp.fiscal_year;

-- 인덱스
CREATE UNIQUE INDEX idx_mv_budget_exec_org_year
ON mv_budget_execution_summary(organization_id, fiscal_year);

-- 자동 갱신 (매시간)
CREATE OR REPLACE FUNCTION refresh_budget_execution_summary()
RETURNS void AS $
BEGIN
  REFRESH MATERIALIZED VIEW CONCURRENTLY mv_budget_execution_summary;
END;
$ LANGUAGE plpgsql;
```

**부서별 Drill-down 집계 뷰**

```sql
CREATE MATERIALIZED VIEW mv_department_drill_down AS
WITH RECURSIVE org_hierarchy AS (
  SELECT
    id,
    parent_id,
    org_code,
    org_name,
    org_level,
    ARRAY[id] as path
  FROM org_organizations
  WHERE org_level = 'DEPARTMENT'

  UNION ALL

  SELECT
    o.id,
    o.parent_id,
    o.org_code,
    o.org_name,
    o.org_level,
    oh.path || o.id
  FROM org_organizations o
  INNER JOIN org_hierarchy oh ON o.parent_id = oh.id
)
SELECT
    oh.id as organization_id,
    oh.org_code,
    oh.org_name,
    oh.org_level,
    oh.path,
    bp.fiscal_year,
    SUM(bp.planned_amount) as planned_amount,
    SUM(be.executed_amount) as executed_amount,
    ROUND((SUM(be.executed_amount) / NULLIF(SUM(bp.planned_amount), 0)) * 100, 2) as execution_rate
FROM org_hierarchy oh
LEFT JOIN bud_plans bp ON oh.id = bp.organization_id
LEFT JOIN bud_executions be ON bp.id = be.plan_id
WHERE bp.is_active = true
GROUP BY oh.id, oh.org_code, oh.org_name, oh.org_level, oh.path, bp.fiscal_year;

-- 인덱스
CREATE UNIQUE INDEX idx_mv_dept_drill_org_year
ON mv_department_drill_down(organization_id, fiscal_year);
```

## Data Models

### TypeScript Interfaces

#### KPICardData

```typescript
interface KPICardData {
  value: number | string;
  previousValue?: number | string;
  trend?: number;
  direction?: "up" | "down" | "neutral";
  unit?: string;
  label?: string;
}
```

#### DepartmentKPIData

```typescript
interface DepartmentKPIData {
  organizationId: string;
  organizationName: string;
  totalPlanned: number;
  totalExecuted: number;
  availableBalance: number;
  executionRate: number;
  fiscalYear: number;
}
```

#### ApprovalDistributionData

```typescript
interface ApprovalDistributionData {
  status: string;
  statusName: string;
  count: number;
  amount: number;
  percentage: number;
  color: string;
}
```

#### MonthlyTrendData

```typescript
interface MonthlyTrendData {
  period: string;
  planned: number;
  executed: number;
  variance: number;
  varianceRate: number;
}
```

#### DrillDownNode

```typescript
interface DrillDownNode {
  id: string;
  level: "department" | "team" | "user";
  code: string;
  name: string;
  plannedAmount: number;
  executedAmount: number;
  availableBalance: number;
  executionRate: number;
  hasChildren: boolean;
  children?: DrillDownNode[];
  parentId?: string;
}
```

#### VarianceData

```typescript
interface VarianceData {
  period: string;
  planned: number;
  actual: number;
  variance: number;
  varianceRate: number;
  status: "over" | "under" | "on-track";
}
```

#### FundDailyData

```typescript
interface FundDailyData {
  date: string;
  previousBalance: number;
  todayInflow: number;
  todayOutflow: number;
  currentBalance: number;
  forecast: FundForecastItem[];
}

interface FundForecastItem {
  date: string;
  expectedBalance: number;
  riskLevel: "high" | "medium" | "low";
}
```

#### Top5ExecutionData

```typescript
interface Top5ExecutionData {
  rank: number;
  organizationId: string;
  organizationCode: string;
  organizationName: string;
  executionRate: number;
  executedAmount: number;
  plannedAmount: number;
  badge?: "gold" | "silver" | "bronze";
}
```

#### ManufacturingKPIData

```typescript
interface ManufacturingKPIData {
  lotInventoryProvision: LotInventoryItem[];
  manufacturingCost: CostTrendItem[];
  salesCost: CostTrendItem[];
}

interface LotInventoryItem {
  lotNumber: string;
  inventoryAmount: number;
  provisionAmount: number;
  provisionRate: number;
}

interface CostTrendItem {
  period: string;
  amount: number;
  variance: number;
}
```

## Error Handling

### Error Types

```typescript
enum DashboardErrorCode {
  KPI_CALCULATION_FAILED = "KPI_CALCULATION_FAILED",
  DRILL_DOWN_FAILED = "DRILL_DOWN_FAILED",
  VARIANCE_CALCULATION_FAILED = "VARIANCE_CALCULATION_FAILED",
  FUND_REPORT_NOT_FOUND = "FUND_REPORT_NOT_FOUND",
  NOTIFICATION_SEND_FAILED = "NOTIFICATION_SEND_FAILED",
  CACHE_EXPIRED = "CACHE_EXPIRED",
  REALTIME_CONNECTION_FAILED = "REALTIME_CONNECTION_FAILED",
  PERMISSION_DENIED = "PERMISSION_DENIED",
  INVALID_ORGANIZATION = "INVALID_ORGANIZATION",
  DATA_NOT_AVAILABLE = "DATA_NOT_AVAILABLE",
}

interface DashboardError {
  code: DashboardErrorCode;
  message: string;
  details?: any;
}
```

### Error Handling Strategy

1. **Frontend Error Handling**
   - 스켈레톤 UI로 로딩 상태 표시
   - 에러 발생 시 에러 메시지와 재시도 버튼 표시
   - 부분 실패 시 성공한 위젯만 표시
   - 에러 로그를 콘솔에 기록

2. **API Error Handling**
   - 표준 HTTP 상태 코드 사용
   - 에러 응답에 code, message, details 포함
   - 캐시 만료 시 자동 재계산
   - Realtime 연결 끊김 시 자동 재연결

3. **Database Error Handling**
   - Materialized View 갱신 실패 시 알림
   - 쿼리 타임아웃 시 캐시 데이터 반환
   - 데이터 무결성 검증

## Testing Strategy

### Unit Tests

```typescript
// KPI 계산 테스트
describe("KPI Calculation", () => {
  it("should calculate execution rate correctly", () => {
    const result = calculateExecutionRate(65000000, 100000000);
    expect(result).toBe(65.0);
  });

  it("should handle zero planned amount", () => {
    const result = calculateExecutionRate(0, 0);
    expect(result).toBe(0);
  });

  it("should calculate trend correctly", () => {
    const result = calculateTrend(65.5, 60.2);
    expect(result).toEqual({
      value: 5.3,
      direction: "up",
    });
  });
});

// Drill-down 테스트
describe("Drill-down Logic", () => {
  it("should build hierarchy correctly", () => {
    const nodes = buildDrillDownHierarchy(mockData);
    expect(nodes).toHaveLength(3);
    expect(nodes[0].children).toBeDefined();
  });

  it("should validate sum of children equals parent", () => {
    const isValid = validateDrillDownSum(mockNode);
    expect(isValid).toBe(true);
  });
});
```

### Integration Tests

```typescript
// 대시보드 API 통합 테스트
describe("Dashboard API Integration", () => {
  it("should fetch KPI data", async () => {
    const response = await fetch("/api/dashboard/kpi?userId=test-user");
    const data = await response.json();
    expect(data.success).toBe(true);
    expect(data.data).toHaveProperty("executionRate");
  });

  it("should fetch drill-down data", async () => {
    const response = await fetch(
      "/api/dashboard/drill-down?organizationId=dept-1"
    );
    const data = await response.json();
    expect(data.success).toBe(true);
    expect(data.data).toBeInstanceOf(Array);
  });

  it("should handle cache correctly", async () => {
    const response1 = await fetch("/api/dashboard/kpi?userId=test-user");
    const data1 = await response1.json();

    const response2 = await fetch("/api/dashboard/kpi?userId=test-user");
    const data2 = await response2.json();

    expect(data1.cachedAt).toBe(data2.cachedAt);
  });
});
```

### E2E Tests

```typescript
// 대시보드 E2E 테스트
describe("Dashboard E2E", () => {
  it("should display personal dashboard", async () => {
    await page.goto("/dashboard/personal");

    // KPI 카드 확인
    await expect(
      page.locator('[data-testid="kpi-execution-rate"]')
    ).toBeVisible();
    await expect(
      page.locator('[data-testid="kpi-pending-approvals"]')
    ).toBeVisible();
    await expect(
      page.locator('[data-testid="kpi-available-balance"]')
    ).toBeVisible();

    // 차트 확인
    await expect(
      page.locator('[data-testid="balance-trend-chart"]')
    ).toBeVisible();
  });

  it("should expand drill-down rows", async () => {
    await page.goto("/dashboard/department");

    // 부서 행 클릭
    await page.click('[data-testid="drill-down-row-dept-1"]');

    // 팀 레벨 확인
    await expect(
      page.locator('[data-testid="drill-down-row-team-1"]')
    ).toBeVisible();

    // 팀 행 클릭
    await page.click('[data-testid="drill-down-row-team-1"]');

    // 담당자 레벨 확인
    await expect(
      page.locator('[data-testid="drill-down-row-user-1"]')
    ).toBeVisible();
  });

  it("should receive real-time notifications", async () => {
    await page.goto("/dashboard/personal");

    // 알림 위젯 확인
    const notificationCount = await page
      .locator('[data-testid="notification-count"]')
      .textContent();

    // 새 알림 발생 시뮬레이션
    await triggerNotification();

    // 알림 카운트 증가 확인
    await expect(page.locator('[data-testid="notification-count"]')).toHaveText(
      String(Number(notificationCount) + 1)
    );
  });
});
```

## Performance Optimization

### Caching Strategy

```typescript
// 3단계 캐싱 전략
class DashboardCache {
  private memoryCache = new Map<string, any>();
  private ttl = {
    kpi: 60 * 1000, // 1분
    drillDown: 5 * 60 * 1000, // 5분
    variance: 10 * 60 * 1000, // 10분
    fundDaily: 30 * 60 * 1000, // 30분
  };

  async getKPI(userId: string, fiscalYear: number): Promise<KPIData> {
    const cacheKey = `kpi:${userId}:${fiscalYear}`;

    // Level 1: 메모리 캐시
    if (this.memoryCache.has(cacheKey)) {
      return this.memoryCache.get(cacheKey);
    }

    // Level 2: 데이터베이스 캐시
    const { data: cached } = await supabase
      .from("dash_kpi_cache")
      .select("*")
      .eq("user_id", userId)
      .eq("fiscal_year", fiscalYear)
      .gt("expires_at", new Date().toISOString())
      .single();

    if (cached) {
      this.memoryCache.set(cacheKey, cached.kpi_data);
      return cached.kpi_data;
    }

    // Level 3: 실시간 계산
    const kpiData = await this.calculateKPI(userId, fiscalYear);
    await this.setCache(cacheKey, kpiData, this.ttl.kpi);
    return kpiData;
  }

  private async setCache(key: string, data: any, ttl: number): Promise<void> {
    // 메모리 캐시
    this.memoryCache.set(key, data);
    setTimeout(() => this.memoryCache.delete(key), ttl);

    // 데이터베이스 캐시
    const [type, userId, fiscalYear] = key.split(":");
    await supabase.from("dash_kpi_cache").upsert({
      user_id: userId,
      fiscal_year: Number(fiscalYear),
      kpi_type: type,
      kpi_data: data,
      expires_at: new Date(Date.now() + ttl).toISOString(),
    });
  }
}
```

### Query Optimization

```sql
-- Drill-down 쿼리 최적화 (Recursive CTE + Materialized View)
WITH RECURSIVE org_drill_down AS (
  -- 최상위 레벨 (부서)
  SELECT
    id,
    org_code,
    org_name,
    'department' as level,
    planned_amount,
    executed_amount,
    execution_rate,
    ARRAY[id] as path
  FROM mv_department_drill_down
  WHERE parent_id IS NULL
    AND fiscal_year = $1

  UNION ALL

  -- 하위 레벨 재귀 조회
  SELECT
    d.id,
    d.org_code,
    d.org_name,
    CASE
      WHEN d.org_level = 'TEAM' THEN 'team'
      ELSE 'user'
    END as level,
    d.planned_amount,
    d.executed_amount,
    d.execution_rate,
    od.path || d.id
  FROM mv_department_drill_down d
  INNER JOIN org_drill_down od ON d.parent_id = od.id
  WHERE d.fiscal_year = $1
)
SELECT * FROM org_drill_down
ORDER BY path;
```

### Lazy Loading & Code Splitting

```typescript
// 위젯 Lazy Loading
const KPICard = lazy(() => import('@/components/dashboard/KPICard'));
const ChartWidget = lazy(() => import('@/components/dashboard/ChartWidget'));
const DrillDownTable = lazy(() => import('@/components/dashboard/DrillDownTable'));

// 대시보드 페이지
export default function PersonalDashboardPage() {
  return (
    <Suspense fallback={<DashboardSkeleton />}>
      <div className="grid grid-cols-3 gap-4">
        <Suspense fallback={<KPICardSkeleton />}>
          <KPICard {...kpiProps} />
        </Suspense>
        <Suspense fallback={<ChartSkeleton />}>
          <ChartWidget {...chartProps} />
        </Suspense>
      </div>
    </Suspense>
  );
}
```

### Virtual Scrolling

```typescript
// Drill-down 테이블 가상 스크롤링
import { useVirtualizer } from '@tanstack/react-virtual';

function DrillDownTable({ data }: { data: DrillDownNode[] }) {
  const parentRef = useRef<HTMLDivElement>(null);

  const virtualizer = useVirtualizer({
    count: data.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 50,
    overscan: 10
  });

  return (
    <div ref={parentRef} style={{ height: '600px', overflow: 'auto' }}>
      <div style={{ height: `${virtualizer.getTotalSize()}px` }}>
        {virtualizer.getVirtualItems().map(virtualRow => (
          <div
            key={virtualRow.index}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: `${virtualRow.size}px`,
              transform: `translateY(${virtualRow.start}px)`
            }}
          >
            <DrillDownRow data={data[virtualRow.index]} />
          </div>
        ))}
      </div>
    </div>
  );
}
```

## Security Considerations

### Row Level Security (RLS)

```sql
-- 현재 사용자 ID 조회 함수
CREATE OR REPLACE FUNCTION current_user_id()
RETURNS UUID AS $
BEGIN
  RETURN current_setting('app.current_user_id', true)::UUID;
END;
$ LANGUAGE plpgsql SECURITY DEFINER;

-- KPI 캐시 조회 권한
CREATE POLICY "dashboard_kpi_select" ON dash_kpi_cache
  FOR SELECT
  USING (
    user_id = current_user_id()
    OR EXISTS (
      SELECT 1 FROM app_user_roles ur
      WHERE ur.user_id = current_user_id()
      AND ur.role_code IN ('DASHBOARD_ADMIN', 'EXECUTIVE')
      AND ur.is_active = true
    )
  );

-- Drill-down 데이터 조회 권한 (조직 범위 기반)
CREATE POLICY "dashboard_drill_down_select" ON dash_drill_down_cache
  FOR SELECT
  USING (
    organization_id IN (
      SELECT organization_id
      FROM app_user_organizations
      WHERE user_id = current_user_id()
      AND is_active = true
    )
    OR EXISTS (
      SELECT 1 FROM app_user_roles ur
      WHERE ur.user_id = current_user_id()
      AND ur.role_code IN ('DASHBOARD_ADMIN', 'EXECUTIVE')
      AND ur.is_active = true
    )
  );

-- 알림 조회 권한
CREATE POLICY "dashboard_notification_select" ON dash_notifications
  FOR SELECT
  USING (user_id = current_user_id());
```

### Input Validation

```typescript
// Zod 스키마 검증
const kpiRequestSchema = z.object({
  userId: z.string().uuid(),
  fiscalYear: z.number().int().min(2020).max(2100),
  type: z.enum(["personal", "department", "executive"]),
});

const drillDownRequestSchema = z.object({
  organizationId: z.string().uuid(),
  level: z.enum(["department", "team", "user"]),
  fiscalYear: z.number().int().min(2020).max(2100),
  filters: z
    .object({
      startDate: z.string().optional(),
      endDate: z.string().optional(),
    })
    .optional(),
});

// API 핸들러에서 검증
export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);

  const validatedParams = kpiRequestSchema.parse({
    userId: searchParams.get("userId"),
    fiscalYear: Number(searchParams.get("fiscalYear")),
    type: searchParams.get("type"),
  });

  // ... 로직 처리
}
```

### Data Filtering by Organization

```typescript
// 조직 범위 기반 데이터 필터링
async function getAuthorizedOrganizations(userId: string): Promise<string[]> {
  const { data: userOrgs } = await supabase
    .from("app_user_organizations")
    .select("organization_id")
    .eq("user_id", userId)
    .eq("is_active", true);

  return userOrgs?.map((o) => o.organization_id) || [];
}

async function getDrillDownData(
  organizationId: string,
  userId: string
): Promise<DrillDownNode[]> {
  const authorizedOrgs = await getAuthorizedOrganizations(userId);

  if (!authorizedOrgs.includes(organizationId)) {
    throw new Error("PERMISSION_DENIED");
  }

  // 데이터 조회
  const { data } = await supabase
    .from("mv_department_drill_down")
    .select("*")
    .eq("organization_id", organizationId);

  return data;
}
```
