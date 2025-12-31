# Design Document

## Overview

마스터 데이터 모듈은 SAP 시스템의 기준정보를 Next.js 기반 예산관리 시스템과 동기화하고 관리하는 핵심 모듈입니다. 이 모듈은 회사코드, 코스트센터, GL계정, 프로핏센터, WBS 계층구조 등의 마스터 데이터를 SAP OData API를 통해 가져와 Supabase PostgreSQL 데이터베이스에 저장하고, 사용자에게 조회 및 검색 기능을 제공합니다.

### 핵심 설계 원칙

1. **SAP as Single Source of Truth**: SAP를 유일한 진실 공급원으로 사용하며, 로컬 데이터는 읽기 전용 캐시로 활용
2. **Incremental Sync**: 전체 동기화 대신 변경된 데이터만 동기화하여 성능 최적화
3. **Resilient Integration**: SAP API 장애 시에도 캐시된 데이터로 서비스 지속
4. **Performance First**: 무한 스크롤, 가상화, 캐싱을 통한 대용량 데이터 처리
5. **Type Safety**: TypeScript와 Zod를 활용한 엔드투엔드 타입 안전성

### 기술 스택

- **Frontend**: Next.js 14 (App Router), React 18, TypeScript
- **UI Components**: shadcn/ui, TailwindCSS, Radix UI
- **State Management**: TanStack Query (React Query), Zustand
- **Data Validation**: Zod
- **Backend**: Next.js API Routes, Supabase PostgreSQL
- **SAP Integration**: SAP Cloud SDK, OData V2/V4
- **Testing**: Jest, React Testing Library

## Architecture

### 시스템 아키텍처

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[UI Components]
        Pages[Page Components]
        Hooks[Custom Hooks]
    end

    subgraph "State Management"
        TQ[TanStack Query]
        Cache[Query Cache]
    end

    subgraph "API Layer"
        API[Next.js API Routes]
        Middleware[Middleware]
    end

    subgraph "Service Layer"
        MDS[Master Data Service]
        SAP[SAP Client]
        Mapper[Data Mapper]
    end

    subgraph "Data Layer"
        Supabase[(Supabase PostgreSQL)]
        SAPDB[(SAP System)]
    end

    UI --> Hooks
    Pages --> Hooks
    Hooks --> TQ
    TQ --> Cache
    TQ --> API
    API --> Middleware
    Middleware --> MDS
    MDS --> SAP
    MDS --> Mapper
    SAP --> SAPDB
    Mapper --> Supabase

    style Frontend Layer fill:#e1f5ff
    style State Management fill:#fff4e1
    style API Layer fill:#f0e1ff
    style Service Layer fill:#e1ffe1
    style Data Layer fill:#ffe1e1
```

### 데이터 흐름

#### 1. 동기화 프로세스 (SAP → Supabase)

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant API
    participant Service
    participant SAP
    participant DB

    User->>UI: 동기화 버튼 클릭
    UI->>API: POST /api/masterdata/{entity}/sync
    API->>Service: syncMasterData(entity)
    Service->>SAP: OData Query
    SAP-->>Service: SAP Data
    Service->>Service: Transform & Validate
    Service->>DB: Upsert Records
    DB-->>Service: Success
    Service-->>API: Sync Result
    API-->>UI: Response
    UI->>User: 성공 메시지 표시
```

#### 2. 조회 프로세스 (Supabase → UI)

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Hook
    participant Cache
    participant API
    participant DB

    User->>UI: 페이지 접근
    UI->>Hook: useCompanyCodes()
    Hook->>Cache: Check Cache
    alt Cache Hit
        Cache-->>Hook: Cached Data
    else Cache Miss
        Hook->>API: GET /api/masterdata/company-codes
        API->>DB: Query with Filters
        DB-->>API: Data
        API-->>Hook: Response
        Hook->>Cache: Update Cache
    end
    Hook-->>UI: Data
    UI->>User: 데이터 표시
```

### 레이어 아키텍처

#### Presentation Layer (UI)

- **Page Components**: 각 마스터 데이터 엔티티별 페이지 (`app/masterdata/*/page.tsx`)
- **BasePage Template**: 공통 UI 패턴을 제공하는 재사용 가능한 템플릿
- **ValueHelp Components**: 마스터 데이터 선택을 위한 팝업 컴포넌트

#### State Management Layer

- **TanStack Query**: 서버 상태 관리 및 캐싱
- **Infinite Query**: 무한 스크롤 구현
- **Query Invalidation**: 동기화 후 캐시 무효화

#### API Layer

- **REST API Routes**: `/api/masterdata/{entity}` 엔드포인트
- **Sync Endpoints**: `/api/masterdata/{entity}/sync` 동기화 엔드포인트
- **Middleware**: 인증, 로깅, 에러 핸들링

#### Service Layer

- **Master Data Service**: SAP 데이터 조회 및 변환 로직
- **SAP Client**: SAP Cloud SDK 기반 OData 클라이언트
- **Data Mapper**: SAP 데이터 구조를 내부 모델로 변환
- **Validation Service**: Zod 스키마 기반 데이터 검증

#### Data Layer

- **Supabase PostgreSQL**: 마스터 데이터 저장소
- **Row Level Security**: 사용자별 데이터 접근 제어
- **Indexes**: 성능 최적화를 위한 인덱스 설계

## Components and Interfaces

### 1. Frontend Components

#### BasePage Component

```typescript
interface BasePageProps<TData> {
  // 페이지 메타데이터
  title: string;
  description?: string;
  icon?: React.ComponentType;

  // 데이터
  data: TData[];
  columns: ColumnDef<TData>[];
  totalCount?: number;

  // 상태
  isLoading?: boolean;
  error?: Error | null;

  // 무한 스크롤
  enableInfiniteScroll?: boolean;
  hasNextPage?: boolean;
  isFetchingNextPage?: boolean;
  fetchNextPage?: () => void;

  // 필터링
  enableTableFilterBar?: boolean;
  filterBarBasicFields?: FilterField[];
  filterBarAllFields?: FilterField[];
  onTableFiltersChange?: (filters: FilterCondition[]) => void;
  onTableSearch?: (searchText: string) => void;

  // 동기화
  showSyncSection?: boolean;
  lastSyncTime?: Date | null;
  onSync?: () => Promise<void>;
  syncInProgress?: boolean;

  // 읽기 전용 설정
  readOnly?: boolean;
  hideAddButton?: boolean;
  hideSaveButton?: boolean;
  hideDeleteButton?: boolean;
}
```

#### ValueHelp Component

```typescript
interface ValueHelpProps<T> {
  // 데이터 소스
  entityType: "company-code" | "cost-center" | "gl-account" | "profit-center";

  // 선택 모드
  multiSelect?: boolean;
  selectedValues?: T[];
  onSelect: (values: T[]) => void;

  // 필터링
  filters?: FilterCondition[];
  searchPlaceholder?: string;

  // 표시 설정
  displayFields: string[];
  keyField: string;

  // UI 설정
  trigger?: React.ReactNode;
  title?: string;
}
```

### 2. Custom Hooks

#### useCompanyCodes Hook

```typescript
interface UseCompanyCodesParams {
  pageSize?: number;
  filters?: FilterCondition[];
}

interface CompanyCodesResponse {
  items: CompanyCode[];
  totalApprox: number;
  hasNextPage: boolean;
}

function useCompanyCodes(
  params: UseCompanyCodesParams
): UseInfiniteQueryResult<CompanyCodesResponse>;
```

#### useMasterDataSync Hook

```typescript
interface UseMasterDataSyncParams {
  entityType: MasterDataEntity;
  onSuccess?: (result: SyncResult) => void;
  onError?: (error: Error) => void;
}

interface SyncResult {
  totalRecords: number;
  successCount: number;
  failedCount: number;
  duration: number;
}

function useMasterDataSync(params: UseMasterDataSyncParams): {
  sync: () => Promise<void>;
  isLoading: boolean;
  error: Error | null;
  lastSyncTime: Date | null;
};
```

### 3. API Interfaces

#### GET /api/masterdata/{entity}

```typescript
// Request Query Parameters
interface MasterDataQueryParams {
  $top?: number; // 페이지 크기
  $skip?: number; // 오프셋
  $count?: boolean; // 총 개수 포함 여부
  $filter?: string; // OData 필터 표현식
  $orderby?: string; // 정렬 필드
}

// Response
interface MasterDataResponse<T> {
  success: boolean;
  data: T[];
  totalCount?: number;
  error?: {
    code: string;
    message: string;
  };
}
```

#### POST /api/masterdata/{entity}/sync

```typescript
// Request Body
interface SyncRequest {
  fullSync?: boolean; // 전체 동기화 여부
  filters?: Record<string, any>; // SAP 필터 조건
}

// Response
interface SyncResponse {
  success: boolean;
  data: {
    totalRecords: number;
    successCount: number;
    failedCount: number;
    duration: number;
    errors?: Array<{
      record: any;
      error: string;
    }>;
  };
  error?: {
    code: string;
    message: string;
  };
}
```

### 4. Service Layer Interfaces

#### Master Data Service

```typescript
interface MasterDataService {
  // 동기화
  syncCompanyCodes(): Promise<SyncResult>;
  syncCostCenters(companyCode?: string): Promise<SyncResult>;
  syncGlAccounts(chartOfAccounts?: string): Promise<SyncResult>;
  syncProfitCenters(companyCode?: string): Promise<SyncResult>;
  syncWbsHierarchy(): Promise<SyncResult>;
  syncAll(): Promise<Record<string, SyncResult>>;

  // 조회
  fetchCompanyCodes(filters?: ODataFilter): Promise<CompanyCode[]>;
  fetchCostCenters(filters?: ODataFilter): Promise<CostCenter[]>;
  fetchGlAccounts(filters?: ODataFilter): Promise<GlAccount[]>;
  fetchProfitCenters(filters?: ODataFilter): Promise<ProfitCenter[]>;

  // 유틸리티
  getLastSyncTime(entity: MasterDataEntity): Promise<Date | null>;
  validateSyncData<T>(data: T[], schema: z.ZodSchema<T>): ValidationResult;
}
```

#### SAP Client Interface

```typescript
interface SapClient {
  // OData 조회
  query<T>(options: ODataQueryOptions): Promise<ODataResponse<T>>;

  // 배치 요청
  batch(requests: ODataRequest[]): Promise<ODataBatchResponse>;

  // 메타데이터
  getMetadata(serviceName: string): Promise<EdmxMetadata>;

  // 연결 관리
  testConnection(): Promise<boolean>;
  getConnectionStatus(): ConnectionStatus;
}

interface ODataQueryOptions {
  entitySet: string;
  select?: string[];
  filter?: string;
  orderBy?: string;
  top?: number;
  skip?: number;
  expand?: string[];
  count?: boolean;
}
```

## Data Models

### 1. Company Code (회사코드)

```typescript
interface CompanyCode {
  id: string; // UUID (Primary Key)
  code: string; // 회사코드 (SAP Key)
  name: string; // 회사명
  currency: string; // 통화 코드
  country: string; // 국가 코드
  city: string; // 도시
  address: string; // 주소
  status: "active" | "inactive"; // 상태
  syncDate: string; // 동기화 일시
  lastModified: string; // SAP 최종 수정일
  created_at: string; // 생성일시
  updated_at: string; // 수정일시
}

// Zod Schema
const companyCodeSchema = z.object({
  id: z.string().uuid(),
  code: z.string().min(1).max(4),
  name: z.string().min(1).max(100),
  currency: z.string().length(3),
  country: z.string().length(2),
  city: z.string().max(50),
  address: z.string().max(200),
  status: z.enum(["active", "inactive"]),
  syncDate: z.string().datetime(),
  lastModified: z.string().datetime(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
});
```

### 2. Cost Center (코스트센터)

```typescript
interface CostCenter {
  id: string; // UUID (Primary Key)
  code: string; // 코스트센터 코드 (SAP Key)
  name: string; // 코스트센터명
  companyCode: string; // 회사코드 (Foreign Key)
  companyName: string; // 회사명 (비정규화)
  controllingArea: string; // 관리영역
  validFrom: string; // 유효시작일
  validTo: string; // 유효종료일
  status: "active" | "inactive"; // 상태
  responsible: string; // 담당자
  description: string; // 설명
  syncDate: string; // 동기화 일시
  lastModified: string; // SAP 최종 수정일
  created_at: string; // 생성일시
  updated_at: string; // 수정일시
}

const costCenterSchema = z.object({
  id: z.string().uuid(),
  code: z.string().min(1).max(10),
  name: z.string().min(1).max(100),
  companyCode: z.string().min(1).max(4),
  companyName: z.string().max(100),
  controllingArea: z.string().max(4),
  validFrom: z.string().date(),
  validTo: z.string().date(),
  status: z.enum(["active", "inactive"]),
  responsible: z.string().max(50),
  description: z.string().max(500),
  syncDate: z.string().datetime(),
  lastModified: z.string().datetime(),
  created_at: z.string().datetime(),
  updated_at: z.string().datetime(),
});
```

### 3. GL Account (GL계정)

```typescript
interface GlAccount {
  id: string; // UUID (Primary Key)
  code: string; // GL계정 코드 (SAP Key)
  name: string; // 계정명
  chartOfAccounts: string; // 계정과목표
  glAccountGroup: string; // 계정그룹
  corporateGroupAccount: string; // 그룹계정
  isBalanceSheetAccount: boolean; // 대차대조표 계정 여부
  isProfitLossAccount: boolean; // 손익계산서 계정 여부
  profitLossAccountType: string; // 손익계정 유형
  sampleGlAccount: string; // 샘플 계정
  isMarkedForDeletion: boolean; // 삭제 표시
  isBlockedForCreation: boolean; // 생성 차단
  isBlockedForPosting: boolean; // 전기 차단
  isBlockedForPlanning: boolean; // 계획 차단
  functionalArea: string; // 기능영역
  partnerCompany: string; // 파트너 회사
  createdByUser: string; // 생성자
  creationDate: string; // 생성일
  lastChangeDateTime: string; // 최종 변경일시
  glAccountType: string; // 계정 유형
  glAccountExternal: string; // 외부 계정
  status: "active" | "blocked" | "deleted"; // 상태
  description: string; // 설명
  syncDate: string; // 동기화 일시
  lastModified: string; // SAP 최종 수정일
  created_at: string; // 생성일시
  updated_at: string; // 수정일시
  version_id: string; // 버전 ID
  row_no: number; // 행 번호
}
```

### 4. Profit Center (프로핏센터)

```typescript
interface ProfitCenter {
  id: string; // UUID (Primary Key)
  code: string; // 프로핏센터 코드 (SAP Key)
  name: string; // 프로핏센터명
  companyCode: string; // 회사코드 (Foreign Key)
  companyName: string; // 회사명 (비정규화)
  controllingArea: string; // 관리영역
  validFrom: string; // 유효시작일
  validTo: string; // 유효종료일
  status: "active" | "inactive"; // 상태
  responsible: string; // 담당자
  department: string; // 부서
  segment: string; // 세그먼트
  description: string; // 설명
  syncDate: string; // 동기화 일시
  lastModified: string; // SAP 최종 수정일
  created_at: string; // 생성일시
  updated_at: string; // 수정일시
}
```

### 5. WBS Element (WBS 요소)

```typescript
interface WbsElement {
  id: string; // UUID (Primary Key)
  wbsElement: string; // WBS 요소 코드 (SAP Key)
  wbsElementInternalId: string; // 내부 ID
  wbsElementExternalId: string; // 외부 ID
  projectInternalId: string; // 프로젝트 내부 ID
  projectExternalId: string; // 프로젝트 외부 ID
  wbsDescription: string; // WBS 설명
  parentWbsElement: string | null; // 상위 WBS 요소
  level: number; // 계층 레벨
  path: string; // 계층 경로
  companyCode: string; // 회사코드
  controllingArea: string; // 관리영역
  profitCenter: string; // 프로핏센터
  functionalArea: string; // 기능영역
  responsibleCostCenter: string; // 책임 코스트센터
  applicantName: string; // 신청자
  plant: string; // 플랜트
  projectType: string; // 프로젝트 유형
  wbsIsStatisticalWbsElement: boolean; // 통계 WBS 여부
  wbsElementIsBillingElement: boolean; // 청구 요소 여부
  status: "active" | "inactive"; // 상태
  syncDate: string; // 동기화 일시
  created_at: string; // 생성일시
  updated_at: string; // 수정일시
}
```

## Error Handling

### 에러 계층 구조

```typescript
// Base Error
class MasterDataError extends Error {
  code: string;
  statusCode: number;
  details?: any;
}

// SAP 연동 에러
class SapIntegrationError extends MasterDataError {
  sapErrorCode?: string;
  sapErrorMessage?: string;
}

// 동기화 에러
class SyncError extends MasterDataError {
  entity: MasterDataEntity;
  failedRecords: number;
  partialSuccess: boolean;
}

// 검증 에러
class ValidationError extends MasterDataError {
  validationErrors: z.ZodError;
}
```

### 에러 처리 전략

#### 1. API Layer Error Handling

```typescript
// API Route Error Handler
async function handleApiError(error: unknown, res: NextApiResponse) {
  if (error instanceof MasterDataError) {
    return res.status(error.statusCode).json({
      success: false,
      error: {
        code: error.code,
        message: error.message,
        details: error.details,
      },
    });
  }

  // Unknown errors
  console.error("Unexpected error:", error);
  return res.status(500).json({
    success: false,
    error: {
      code: "INTERNAL_ERROR",
      message: "An unexpected error occurred",
    },
  });
}
```

#### 2. Service Layer Error Handling

```typescript
// Retry Logic for SAP Calls
async function withRetry<T>(
  fn: () => Promise<T>,
  options: RetryOptions = {}
): Promise<T> {
  const { maxRetries = 3, delay = 1000, backoff = 2 } = options;

  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      if (attempt === maxRetries) throw error;

      const waitTime = delay * Math.pow(backoff, attempt - 1);
      await new Promise((resolve) => setTimeout(resolve, waitTime));
    }
  }

  throw new Error("Max retries exceeded");
}
```

#### 3. Frontend Error Handling

```typescript
// React Query Error Handling
function useMasterDataWithErrorHandling<T>(
  queryFn: () => Promise<T>,
  options?: UseQueryOptions<T>
) {
  return useQuery({
    ...options,
    queryFn,
    onError: (error) => {
      if (error instanceof SapIntegrationError) {
        toast.error(`SAP 연동 오류: ${error.message}`);
      } else if (error instanceof ValidationError) {
        toast.error(`데이터 검증 오류: ${error.message}`);
      } else {
        toast.error("알 수 없는 오류가 발생했습니다.");
      }
    },
    retry: (failureCount, error) => {
      // SAP 연동 오류는 재시도
      if (error instanceof SapIntegrationError) {
        return failureCount < 3;
      }
      return false;
    },
  });
}
```

## Testing Strategy

### 1. Unit Tests

#### Service Layer Tests

```typescript
describe("MasterDataService", () => {
  describe("syncCompanyCodes", () => {
    it("should sync company codes from SAP", async () => {
      // Arrange
      const mockSapData = [
        /* mock data */
      ];
      jest.spyOn(sapClient, "query").mockResolvedValue(mockSapData);

      // Act
      const result = await masterDataService.syncCompanyCodes();

      // Assert
      expect(result.successCount).toBe(mockSapData.length);
      expect(result.failedCount).toBe(0);
    });

    it("should handle SAP API errors gracefully", async () => {
      // Arrange
      jest
        .spyOn(sapClient, "query")
        .mockRejectedValue(new SapIntegrationError("Connection timeout"));

      // Act & Assert
      await expect(masterDataService.syncCompanyCodes()).rejects.toThrow(
        SapIntegrationError
      );
    });
  });
});
```

#### Hook Tests

```typescript
describe("useCompanyCodes", () => {
  it("should fetch company codes with pagination", async () => {
    // Arrange
    const { result } = renderHook(() => useCompanyCodes({ pageSize: 30 }));

    // Act
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    // Assert
    expect(result.current.data?.pages[0].items).toHaveLength(30);
  });

  it("should apply filters correctly", async () => {
    // Arrange
    const filters = [{ field: "status", op: "eq", value: "active" }];
    const { result } = renderHook(() => useCompanyCodes({ filters }));

    // Act
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    // Assert
    const allItems = result.current.data?.pages.flatMap((p) => p.items) || [];
    expect(allItems.every((item) => item.status === "active")).toBe(true);
  });
});
```

### 2. Integration Tests

#### API Route Tests

```typescript
describe("GET /api/masterdata/company-codes", () => {
  it("should return paginated company codes", async () => {
    // Arrange
    const req = createMockRequest({
      query: { $top: "10", $skip: "0" },
    });
    const res = createMockResponse();

    // Act
    await handler(req, res);

    // Assert
    expect(res.statusCode).toBe(200);
    expect(res._getJSONData().success).toBe(true);
    expect(res._getJSONData().data).toHaveLength(10);
  });
});

describe("POST /api/masterdata/company-codes/sync", () => {
  it("should sync company codes from SAP", async () => {
    // Arrange
    const req = createMockRequest({ method: "POST" });
    const res = createMockResponse();

    // Act
    await handler(req, res);

    // Assert
    expect(res.statusCode).toBe(200);
    expect(res._getJSONData().success).toBe(true);
    expect(res._getJSONData().data.totalRecords).toBeGreaterThan(0);
  });
});
```

### 3. E2E Tests

#### Page Tests

```typescript
describe('Company Codes Page', () => {
  it('should display company codes list', async () => {
    // Arrange
    render(<CompanyCodesPage />);

    // Act
    await waitFor(() => {
      expect(screen.getByText('회사코드 데이터')).toBeInTheDocument();
    });

    // Assert
    expect(screen.getAllByRole('row')).toHaveLength(31); // 30 data + 1 header
  });

  it('should sync data when sync button is clicked', async () => {
    // Arrange
    render(<CompanyCodesPage />);
    const syncButton = screen.getByText('동기화');

    // Act
    fireEvent.click(syncButton);

    // Assert
    await waitFor(() => {
      expect(screen.getByText(/동기화 완료/)).toBeInTheDocument();
    });
  });
});
```

## Performance Optimization

### 1. Database Optimization

#### Indexes

```sql
-- Company Codes
CREATE INDEX idx_company_codes_code ON company_codes(code);
CREATE INDEX idx_company_codes_status ON company_codes(status);
CREATE INDEX idx_company_codes_sync_date ON company_codes(sync_date);

-- Cost Centers
CREATE INDEX idx_cost_centers_code ON cost_centers(code);
CREATE INDEX idx_cost_centers_company_code ON cost_centers(company_code);
CREATE INDEX idx_cost_centers_status ON cost_centers(status);
CREATE INDEX idx_cost_centers_valid_from_to ON cost_centers(valid_from, valid_to);

-- GL Accounts
CREATE INDEX idx_gl_accounts_code ON gl_accounts(code);
CREATE INDEX idx_gl_accounts_chart ON gl_accounts(chart_of_accounts);
CREATE INDEX idx_gl_accounts_status ON gl_accounts(status);
CREATE INDEX idx_gl_accounts_type ON gl_accounts(gl_account_type);

-- Profit Centers
CREATE INDEX idx_profit_centers_code ON profit_centers(code);
CREATE INDEX idx_profit_centers_company_code ON profit_centers(company_code);
CREATE INDEX idx_profit_centers_status ON profit_centers(status);

-- WBS Elements
CREATE INDEX idx_wbs_elements_code ON wbs_elements(wbs_element);
CREATE INDEX idx_wbs_elements_parent ON wbs_elements(parent_wbs_element);
CREATE INDEX idx_wbs_elements_level ON wbs_elements(level);
CREATE INDEX idx_wbs_elements_path ON wbs_elements(path);
```

#### Materialized Views

```sql
-- 회사코드별 코스트센터 통계
CREATE MATERIALIZED VIEW mv_cost_center_stats AS
SELECT
  company_code,
  COUNT(*) as total_count,
  COUNT(CASE WHEN status = 'active' THEN 1 END) as active_count,
  MAX(sync_date) as last_sync_date
FROM cost_centers
GROUP BY company_code;

-- 계정과목표별 GL계정 통계
CREATE MATERIALIZED VIEW mv_gl_account_stats AS
SELECT
  chart_of_accounts,
  COUNT(*) as total_count,
  COUNT(CASE WHEN is_balance_sheet_account THEN 1 END) as bs_count,
  COUNT(CASE WHEN is_profit_loss_account THEN 1 END) as pl_count,
  MAX(sync_date) as last_sync_date
FROM gl_accounts
GROUP BY chart_of_accounts;
```

### 2. Caching Strategy

#### TanStack Query Configuration

```typescript
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5분
      cacheTime: 30 * 60 * 1000, // 30분
      refetchOnWindowFocus: false,
      refetchOnReconnect: true,
      retry: 3,
      retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
    },
  },
});
```

#### Redis Caching (Optional)

```typescript
// API Route with Redis Cache
async function getCachedMasterData<T>(
  cacheKey: string,
  fetchFn: () => Promise<T>,
  ttl: number = 300 // 5분
): Promise<T> {
  // Check cache
  const cached = await redis.get(cacheKey);
  if (cached) {
    return JSON.parse(cached);
  }

  // Fetch from database
  const data = await fetchFn();

  // Store in cache
  await redis.setex(cacheKey, ttl, JSON.stringify(data));

  return data;
}
```

### 3. Frontend Optimization

#### Virtual Scrolling

```typescript
// Using @tanstack/react-virtual for large lists
function VirtualizedMasterDataTable<T>({ data }: { data: T[] }) {
  const parentRef = useRef<HTMLDivElement>(null);

  const rowVirtualizer = useVirtualizer({
    count: data.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 50, // 행 높이
    overscan: 10, // 버퍼 행 수
  });

  return (
    <div ref={parentRef} style={{ height: '600px', overflow: 'auto' }}>
      <div style={{ height: `${rowVirtualizer.getTotalSize()}px` }}>
        {rowVirtualizer.getVirtualItems().map((virtualRow) => (
          <div
            key={virtualRow.index}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: `${virtualRow.size}px`,
              transform: `translateY(${virtualRow.start}px)`,
            }}
          >
            {/* Row content */}
          </div>
        ))}
      </div>
    </div>
  );
}
```

#### Debounced Search

```typescript
function useDebouncedSearch(delay: number = 300) {
  const [searchTerm, setSearchTerm] = useState("");
  const [debouncedTerm, setDebouncedTerm] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedTerm(searchTerm);
    }, delay);

    return () => clearTimeout(timer);
  }, [searchTerm, delay]);

  return [debouncedTerm, setSearchTerm] as const;
}
```

#### Memoization

```typescript
// Memoize expensive computations
const filteredData = useMemo(() => {
  return data.filter((item) => {
    return filters.every((filter) => {
      const value = item[filter.field];
      return applyFilter(value, filter.operator, filter.value);
    });
  });
}, [data, filters]);

// Memoize components
const MemoizedTableRow = React.memo(TableRow, (prev, next) => {
  return (
    prev.data.id === next.data.id &&
    prev.data.updated_at === next.data.updated_at
  );
});
```

### 4. Batch Processing

#### Batch Sync Strategy

```typescript
async function batchSyncMasterData(
  entity: MasterDataEntity,
  batchSize: number = 1000
): Promise<SyncResult> {
  const sapData = await fetchFromSap(entity);
  const batches = chunk(sapData, batchSize);

  let successCount = 0;
  let failedCount = 0;
  const errors: any[] = [];

  for (const batch of batches) {
    try {
      await upsertBatch(entity, batch);
      successCount += batch.length;
    } catch (error) {
      failedCount += batch.length;
      errors.push({ batch, error });
    }
  }

  return {
    totalRecords: sapData.length,
    successCount,
    failedCount,
    errors,
  };
}
```
