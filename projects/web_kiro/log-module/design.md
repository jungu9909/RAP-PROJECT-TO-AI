# Design Document

## Overview

로그 모듈은 Next.js 14 App Router 기반의 풀스택 애플리케이션으로, Supabase PostgreSQL을 데이터베이스로 사용하여 시스템 전반의 로그를 통합 관리합니다. 기존 BasePage와 BaseTable 공통 컴포넌트를 활용하여 일관된 UI/UX를 제공하며, 실시간 모니터링, 고급 검색, 시각화 대시보드 기능을 포함합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Layer (Next.js)                   │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Log List     │  │ Dashboard    │  │ Real-time    │      │
│  │ Page         │  │ Page         │  │ Monitor      │      │
│  │ (BasePage)   │  │              │  │ Page         │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
├─────────────────────────────────────────────────────────────┤
│                     API Layer (Route Handlers)               │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ /api/logs    │  │ /api/logs/   │  │ /api/logs/   │      │
│  │ /search      │  │ statistics   │  │ stream       │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
├─────────────────────────────────────────────────────────────┤
│                     Service Layer                            │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ LogService   │  │ AlertService │  │ Analytics    │      │
│  │              │  │              │  │ Service      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
├─────────────────────────────────────────────────────────────┤
│                     Data Layer (Supabase)                    │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ error_logs   │  │ user_        │  │ api_call_    │      │
│  │              │  │ activity_    │  │ logs         │      │
│  │              │  │ logs         │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Frontend**: Next.js 14 (App Router), React 18, TypeScript
- **UI Components**: BasePage, BaseTable, shadcn/ui
- **State Management**: React Hooks, TanStack Query
- **Database**: Supabase PostgreSQL
- **Real-time**: Supabase Realtime / WebSocket
- **Charts**: Recharts
- **Styling**: Tailwind CSS

## Components and Interfaces

### 1. Frontend Components

#### 1.1 LogListPage (BasePage 활용)

```typescript
// app/(main)/logs/page.tsx
interface LogListPageProps {
  searchParams: {
    startDate?: string;
    endDate?: string;
    logLevel?: string;
    serviceName?: string;
    keyword?: string;
  };
}

// BasePage를 활용한 로그 목록 화면
// - 필터링: 시간 범위, 로그 레벨, 서비스명, 키워드
// - 무한 스크롤: enableInfiniteScroll=true
// - 엑셀 다운로드: showDataDownload=true
```

#### 1.2 LogDashboardPage

```typescript
// app/(main)/logs/dashboard/page.tsx
interface DashboardMetrics {
  totalLogs: number;
  errorRate: number;
  avgResponseTime: number;
  activeUsers: number;
}

interface ChartData {
  timeSeriesData: Array<{ time: string; count: number }>;
  logLevelDistribution: Array<{ level: string; count: number }>;
  serviceDistribution: Array<{ service: string; count: number }>;
}
```

#### 1.3 RealTimeMonitorPage

```typescript
// app/(main)/logs/monitor/page.tsx
interface RealTimeMonitorProps {
  filters?: {
    logLevel?: string[];
    serviceName?: string[];
  };
}

// WebSocket을 통한 실시간 로그 스트림
// - 자동 스크롤
// - 일시정지/재개
// - 실시간 필터링
```

#### 1.4 LogDetailDialog

```typescript
// components/logs/LogDetailDialog.tsx
interface LogDetailDialogProps {
  logId: string;
  open: boolean;
  onClose: () => void;
}

// 로그 상세 정보 표시
// - 기본 정보 (시간, 레벨, 서비스)
// - 요청/응답 데이터 (JSON 뷰어)
// - 스택 트레이스 (오류 시)
// - 연관 로그 (동일 trace_id)
```

### 2. API Routes

#### 2.1 로그 검색 API

```typescript
// app/api/logs/search/route.ts
interface LogSearchRequest {
  startDate?: string;
  endDate?: string;
  logLevel?: string[];
  serviceName?: string[];
  userId?: string;
  keyword?: string;
  page?: number;
  limit?: number;
}

interface LogSearchResponse {
  data: ErrorLog[];
  totalCount: number;
  page: number;
  limit: number;
}

export async function GET(request: Request): Promise<Response>;
```

#### 2.2 로그 통계 API

```typescript
// app/api/logs/statistics/route.ts
interface StatisticsRequest {
  period: "hour" | "day" | "week" | "month";
  startDate: string;
  endDate: string;
}

interface StatisticsResponse {
  metrics: DashboardMetrics;
  charts: ChartData;
}

export async function GET(request: Request): Promise<Response>;
```

#### 2.3 실시간 로그 스트림 API

```typescript
// app/api/logs/stream/route.ts
export async function GET(request: Request): Promise<Response> {
  // Server-Sent Events (SSE) 또는 WebSocket 사용
  // Supabase Realtime 구독
}
```

#### 2.4 알림 규칙 관리 API

```typescript
// app/api/logs/alerts/route.ts
interface AlertRule {
  alertName: string;
  logType: string;
  condition: Record<string, any>;
  thresholdValue?: number;
  thresholdOperator?: ">" | ">=" | "<" | "<=" | "=" | "!=";
  timeWindowMinutes?: number;
  notificationChannels: string[];
  recipientList: string[];
}

export async function POST(request: Request): Promise<Response>;
export async function PUT(request: Request): Promise<Response>;
export async function DELETE(request: Request): Promise<Response>;
```

### 3. Service Layer

#### 3.1 LogService

```typescript
// lib/services/log-service.ts
export class LogService {
  // 로그 검색
  static async searchLogs(params: LogSearchRequest): Promise<LogSearchResponse>;

  // 로그 상세 조회
  static async getLogDetail(logId: string): Promise<ErrorLog>;

  // 연관 로그 조회 (동일 trace_id)
  static async getRelatedLogs(traceId: string): Promise<ErrorLog[]>;

  // 로그 생성 (내부 사용)
  static async createLog(log: Partial<ErrorLog>): Promise<ErrorLog>;

  // 민감 정보 마스킹
  static maskSensitiveData(data: any): any;
}
```

#### 3.2 AlertService

```typescript
// lib/services/alert-service.ts
export class AlertService {
  // 알림 규칙 생성
  static async createAlertRule(rule: AlertRule): Promise<void>;

  // 알림 규칙 조회
  static async getAlertRules(): Promise<AlertRule[]>;

  // 알림 규칙 업데이트
  static async updateAlertRule(
    id: number,
    rule: Partial<AlertRule>
  ): Promise<void>;

  // 알림 규칙 삭제
  static async deleteAlertRule(id: number): Promise<void>;

  // 알림 발송
  static async sendAlert(alert: {
    level: string;
    message: string;
    channels: string[];
    recipients: string[];
  }): Promise<void>;

  // 알림 이력 조회
  static async getAlertHistory(params: {
    startDate?: string;
    endDate?: string;
    alertLevel?: string;
  }): Promise<any[]>;
}
```

#### 3.3 AnalyticsService

```typescript
// lib/services/analytics-service.ts
export class AnalyticsService {
  // 대시보드 메트릭 계산
  static async getDashboardMetrics(params: {
    startDate: string;
    endDate: string;
  }): Promise<DashboardMetrics>;

  // 시계열 데이터 생성
  static async getTimeSeriesData(params: {
    period: "hour" | "day" | "week" | "month";
    startDate: string;
    endDate: string;
  }): Promise<Array<{ time: string; count: number }>>;

  // 로그 레벨별 분포
  static async getLogLevelDistribution(params: {
    startDate: string;
    endDate: string;
  }): Promise<Array<{ level: string; count: number }>>;

  // 서비스별 분포
  static async getServiceDistribution(params: {
    startDate: string;
    endDate: string;
  }): Promise<Array<{ service: string; count: number }>>;

  // 느린 API 순위
  static async getSlowApiRanking(params: {
    startDate: string;
    endDate: string;
    limit?: number;
  }): Promise<Array<{ endpoint: string; avgDuration: number; count: number }>>;

  // 자주 발생하는 오류 TOP 10
  static async getTopErrors(params: {
    startDate: string;
    endDate: string;
    limit?: number;
  }): Promise<
    Array<{ errorCode: string; errorMessage: string; count: number }>
  >;
}
```

### 4. Middleware

#### 4.1 LoggingMiddleware

```typescript
// middleware/logging.ts
export async function loggingMiddleware(
  request: Request,
  context: any
): Promise<Response> {
  const startTime = Date.now();
  const traceId = generateTraceId();

  try {
    const response = await context.next();
    const duration = Date.now() - startTime;

    // API 호출 로그 기록
    await LogService.createLog({
      timestamp: new Date(),
      logLevel: "INFO",
      serviceName: "API",
      traceId,
      httpMethod: request.method,
      endpointUrl: request.url,
      responseStatus: response.status,
      durationMs: duration,
      success: response.ok,
    });

    return response;
  } catch (error) {
    const duration = Date.now() - startTime;

    // 오류 로그 기록
    await LogService.createLog({
      timestamp: new Date(),
      logLevel: "ERROR",
      serviceName: "API",
      traceId,
      httpMethod: request.method,
      endpointUrl: request.url,
      durationMs: duration,
      success: false,
      errorMessage: error.message,
      stackTrace: error.stack,
    });

    throw error;
  }
}
```

## Data Models

### 1. ErrorLog (error_logs 테이블)

```typescript
interface ErrorLog {
  id: bigint;
  timestamp: Date;
  errorType:
    | "SYSTEM_ERROR"
    | "APPLICATION_ERROR"
    | "DATABASE_ERROR"
    | "NETWORK_ERROR"
    | "VALIDATION_ERROR"
    | "AUTHENTICATION_ERROR"
    | "AUTHORIZATION_ERROR";
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  serviceName: string;
  errorCode?: string;
  errorMessage: string;
  stackTrace?: string;
  userId?: string;
  sessionId?: string;
  requestData?: Record<string, any>;
  environmentInfo?: Record<string, any>;
  resolutionStatus: "OPEN" | "IN_PROGRESS" | "RESOLVED" | "CLOSED";
  resolvedAt?: Date;
  resolvedBy?: string;
  createdAt: Date;
}
```

### 2. UserActivityLog (user_activity_logs 테이블)

```typescript
interface UserActivityLog {
  id: bigint;
  timestamp: Date;
  userId: string;
  orgId?: string;
  activityType:
    | "LOGIN"
    | "LOGOUT"
    | "CREATE"
    | "READ"
    | "UPDATE"
    | "DELETE"
    | "APPROVE"
    | "REJECT"
    | "EXPORT"
    | "IMPORT";
  resourceType?: string;
  resourceId?: string;
  action: string;
  description?: string;
  ipAddress?: string;
  userAgent?: string;
  sessionId?: string;
  beforeData?: Record<string, any>;
  afterData?: Record<string, any>;
  success: boolean;
  createdAt: Date;
}
```

### 3. ApiCallLog (api_call_logs 테이블)

```typescript
interface ApiCallLog {
  id: bigint;
  timestamp: Date;
  method: string;
  endpoint: string;
  userId?: string;
  ipAddress?: string;
  userAgent?: string;
  requestHeaders?: Record<string, any>;
  requestBody?: Record<string, any>;
  responseStatus?: number;
  responseHeaders?: Record<string, any>;
  responseBody?: Record<string, any>;
  durationMs?: number;
  success: boolean;
  traceId?: string;
  createdAt: Date;
}
```

### 4. AlertRule (log_alert_config 테이블)

```typescript
interface AlertRule {
  id: number;
  alertName: string;
  logType: string;
  conditionJson: Record<string, any>;
  thresholdValue?: number;
  thresholdOperator?: ">" | ">=" | "<" | "<=" | "=" | "!=";
  timeWindowMinutes: number;
  notificationChannels: string[];
  recipientList: string[];
  isActive: boolean;
  createdBy?: string;
  createdAt: Date;
  updatedAt: Date;
}
```

## Error Handling

### 1. API Error Responses

```typescript
interface ApiErrorResponse {
  error: {
    code: string;
    message: string;
    details?: any;
  };
  timestamp: string;
  path: string;
}

// 표준 에러 코드
enum ErrorCode {
  INVALID_REQUEST = "INVALID_REQUEST",
  UNAUTHORIZED = "UNAUTHORIZED",
  FORBIDDEN = "FORBIDDEN",
  NOT_FOUND = "NOT_FOUND",
  INTERNAL_ERROR = "INTERNAL_ERROR",
  DATABASE_ERROR = "DATABASE_ERROR",
}
```

### 2. Error Handling Strategy

- API 레벨: try-catch로 에러 캡처 후 표준 형식으로 응답
- Service 레벨: 비즈니스 로직 에러를 커스텀 에러 클래스로 처리
- Frontend: React Error Boundary로 UI 에러 처리
- 모든 에러는 error_logs 테이블에 자동 기록

## Testing Strategy

### 1. Unit Tests

```typescript
// lib/services/__tests__/log-service.test.ts
describe("LogService", () => {
  describe("searchLogs", () => {
    it("should return logs matching search criteria", async () => {
      // Test implementation
    });

    it("should apply date range filter correctly", async () => {
      // Test implementation
    });

    it("should mask sensitive data in response", async () => {
      // Test implementation
    });
  });

  describe("maskSensitiveData", () => {
    it("should mask password fields", () => {
      // Test implementation
    });

    it("should mask token fields", () => {
      // Test implementation
    });
  });
});
```

### 2. Integration Tests

```typescript
// app/api/logs/__tests__/search.test.ts
describe("GET /api/logs/search", () => {
  it("should return 200 with valid search params", async () => {
    // Test implementation
  });

  it("should return 400 with invalid date format", async () => {
    // Test implementation
  });

  it("should return 401 without authentication", async () => {
    // Test implementation
  });
});
```

### 3. E2E Tests

```typescript
// e2e/logs.spec.ts
describe("Log Management", () => {
  it("should display log list page", async () => {
    // Test implementation
  });

  it("should filter logs by date range", async () => {
    // Test implementation
  });

  it("should show log detail dialog on row click", async () => {
    // Test implementation
  });

  it("should export logs to Excel", async () => {
    // Test implementation
  });
});
```

## Performance Considerations

### 1. Database Optimization

- **인덱스**: timestamp, user_id, service_name, trace_id, log_level 컬럼에 인덱스 생성
- **파티셔닝**: 월별 테이블 파티셔닝으로 쿼리 성능 향상
- **복합 인덱스**: (service_name, timestamp), (user_id, timestamp) 등 자주 사용되는 조합에 복합 인덱스 생성

### 2. Query Optimization

```sql
-- 효율적인 로그 검색 쿼리
SELECT * FROM error_logs
WHERE timestamp >= $1 AND timestamp < $2
  AND service_name = $3
  AND log_level = ANY($4)
ORDER BY timestamp DESC
LIMIT 20;

-- 인덱스 활용을 위한 쿼리 최적화
CREATE INDEX idx_error_logs_search
ON error_logs(service_name, timestamp DESC, log_level);
```

### 3. Caching Strategy

- 대시보드 메트릭: Redis 캐시 (5분 TTL)
- 통계 데이터: 메모리 캐시 (1분 TTL)
- 자주 조회되는 로그: LRU 캐시

### 4. Pagination & Infinite Scroll

- BaseTable의 무한 스크롤 기능 활용
- 페이지당 20건씩 로드
- 스크롤 하단 200px 도달 시 다음 페이지 자동 로드

## Security Considerations

### 1. Authentication & Authorization

```typescript
// lib/auth/log-permissions.ts
export function canViewLogs(user: User): boolean {
  return user.role === "ADMIN" || user.role === "SYSTEM_MANAGER";
}

export function canViewSensitiveLogs(user: User): boolean {
  return user.role === "ADMIN";
}

export function canManageAlerts(user: User): boolean {
  return user.role === "ADMIN" || user.role === "SYSTEM_MANAGER";
}
```

### 2. Data Masking

```typescript
// lib/utils/data-masking.ts
const SENSITIVE_FIELDS = [
  "password",
  "token",
  "apiKey",
  "secret",
  "authorization",
  "cookie",
];

export function maskSensitiveData(data: any): any {
  if (typeof data !== "object" || data === null) {
    return data;
  }

  const masked = { ...data };

  for (const key in masked) {
    if (
      SENSITIVE_FIELDS.some((field) =>
        key.toLowerCase().includes(field.toLowerCase())
      )
    ) {
      masked[key] = "***MASKED***";
    } else if (typeof masked[key] === "object") {
      masked[key] = maskSensitiveData(masked[key]);
    }
  }

  return masked;
}
```

### 3. Audit Logging

- 모든 로그 조회 활동을 user_activity_logs에 기록
- 로그 내보내기 활동 기록
- 알림 규칙 변경 이력 기록

## Deployment Strategy

### 1. Database Migration

```sql
-- migrations/001_create_log_tables.sql
-- error_logs, user_activity_logs, api_call_logs 테이블 생성
-- 인덱스 생성
-- 파티션 생성 함수 정의
```

### 2. Environment Variables

```env
# .env.local
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# 알림 설정
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your_email
SMTP_PASSWORD=your_password

SLACK_WEBHOOK_URL=your_slack_webhook_url
```

### 3. Monitoring

- Supabase Dashboard로 데이터베이스 성능 모니터링
- Next.js Analytics로 프론트엔드 성능 모니터링
- 로그 모듈 자체의 오류도 error_logs에 기록
