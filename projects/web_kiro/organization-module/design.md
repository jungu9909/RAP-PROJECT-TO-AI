# 조직모듈 설계 문서

## 개요

조직모듈은 예산관리시스템의 핵심 기반 모듈로, 회사-부서-직원의 3계층 조직 구조를 관리합니다. 이 모듈은 계층적 권한 관리, PII 보호, 실시간 조직도 생성, 변경 승인 프로세스를 지원하며, 기존 공통 컴포넌트를 최대한 활용하여 일관성을 유지합니다.

## 아키텍처

### 시스템 아키텍처

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[BasePage Components] --> B[Organization Pages]
        C[BaseTable Components] --> D[Organization Tables]
        E[TablePageWithTree] --> F[Department Hierarchy]
        G[TableFilterBar] --> H[Organization Filters]
    end

    subgraph "API Layer"
        I[Next.js API Routes]
        J[Authentication Middleware]
        K[Authorization Middleware]
        L[PII Masking Service]
    end

    subgraph "Database Layer"
        M[Supabase PostgreSQL]
        N[Row Level Security]
        O[Audit Triggers]
        P[Hierarchy Functions]
    end

    B --> I
    D --> I
    F --> I
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    M --> O
    M --> P
```

### 데이터 플로우

```mermaid
sequenceDiagram
    participant U as User
    participant C as Component
    participant A as API
    participant S as Security
    participant D as Database

    U->>C: 조직 정보 요청
    C->>A: API 호출
    A->>S: 인증/권한 검증
    S->>A: 권한 확인 완료
    A->>D: 데이터 조회 (RLS 적용)
    D->>A: 원본 데이터 반환
    A->>S: PII 마스킹 적용
    S->>A: 마스킹된 데이터
    A->>C: 응답 데이터
    C->>U: UI 렌더링
```

## 컴포넌트 및 인터페이스

### 페이지 컴포넌트 구조

#### 1. 회사 관리 페이지

```typescript
// app/organization/companies/page.tsx
interface CompanyManagementPageProps {
  searchParams: {
    page?: string;
    search?: string;
    security_level?: string;
  };
}

// BasePage를 활용한 구조
const CompanyManagementPage: React.FC<CompanyManagementPageProps> = ({ searchParams }) => {
  return (
    <BasePage
      title="회사 관리"
      breadcrumbs={[
        { label: "조직 관리", href: "/organization" },
        { label: "회사 관리", href: "/organization/companies" }
      ]}
    >
      <CompanyManager searchParams={searchParams} />
    </BasePage>
  );
};
```

#### 2. 부서 관리 페이지 (계층 구조)

```typescript
// app/organization/departments/page.tsx
const DepartmentManagementPage: React.FC = () => {
  return (
    <BasePage
      title="부서 관리"
      breadcrumbs={[
        { label: "조직 관리", href: "/organization" },
        { label: "부서 관리", href: "/organization/departments" }
      ]}
    >
      <DepartmentTreeManager />
    </BasePage>
  );
};
```

### 테이블 컴포넌트 구조

#### 1. 회사 관리 테이블

```typescript
// components/organization/CompanyManager.tsx
interface CompanyManagerProps {
  searchParams: {
    page?: string;
    search?: string;
    security_level?: string;
  };
}

const CompanyManager: React.FC<CompanyManagerProps> = ({ searchParams }) => {
  const { data: companies, isLoading } = useCompanies(searchParams);
  const createCompany = useCreateCompany();
  const updateCompany = useUpdateCompany();
  const deleteCompany = useDeleteCompany();

  const columns: ColumnDef<Company>[] = [
    {
      id: "company_code",
      header: "회사 코드",
      accessorKey: "company_code",
      cell: ({ row }) => (
        <Badge variant="outline">{row.getValue("company_code")}</Badge>
      )
    },
    {
      id: "company_name",
      header: "회사명",
      accessorKey: "company_name"
    },
    {
      id: "security_level",
      header: "보안 레벨",
      accessorKey: "security_level",
      cell: ({ row }) => (
        <SecurityLevelBadge level={row.getValue("security_level")} />
      )
    },
    {
      id: "is_active",
      header: "상태",
      accessorKey: "is_active",
      cell: ({ row }) => (
        <StatusIndicator status={row.getValue("is_active")} />
      )
    }
  ];

  const filterConfig = {
    search: {
      placeholder: "회사명 또는 코드 검색",
      fields: ["company_name", "company_code"]
    },
    filters: [
      {
        key: "security_level",
        label: "보안 레벨",
        type: "select" as const,
        options: [
          { label: "공개", value: "PUBLIC" },
          { label: "내부", value: "INTERNAL" },
          { label: "기밀", value: "CONFIDENTIAL" }
        ]
      }
    ]
  };

  return (
    <div className="space-y-4">
      <TableFilterBar
        searchConfig={filterConfig.search}
        filters={filterConfig.filters}
        onFiltersChange={(filters) => {
          // URL 파라미터 업데이트
        }}
      />

      <BaseTable
        data={companies || []}
        columns={columns}
        loading={isLoading}
        onRowClick={(company) => {
          // 상세 페이지로 이동
        }}
        actions={{
          create: {
            label: "회사 추가",
            onClick: () => {
              // 생성 모달 열기
            }
          },
          edit: {
            label: "수정",
            onClick: (company) => {
              // 수정 모달 열기
            }
          },
          delete: {
            label: "삭제",
            onClick: (company) => {
              // 삭제 확인 다이얼로그
            }
          }
        }}
      />
    </div>
  );
};
```

#### 2. 부서 계층 관리 컴포넌트

```typescript
// components/organization/DepartmentTreeManager.tsx
const DepartmentTreeManager: React.FC = () => {
  const [selectedCompany, setSelectedCompany] = useState<Company | null>(null);
  const { data: departments, isLoading } = useDepartmentTree(selectedCompany?.id);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* 회사 선택 사이드바 */}
      <div className="lg:col-span-1">
        <CompanySelector
          onCompanySelect={setSelectedCompany}
          selectedCompany={selectedCompany}
        />
      </div>

      {/* 부서 트리 메인 영역 */}
      <div className="lg:col-span-2">
        {selectedCompany ? (
          <TablePageWithTree
            title={`${selectedCompany.company_name} 부서 구조`}
            treeData={departments}
            loading={isLoading}
            onNodeSelect={(department) => {
              // 부서 선택 처리
            }}
            onNodeMove={(sourceId, targetId) => {
              // 부서 이동 처리
            }}
            actions={{
              addChild: {
                label: "하위 부서 추가",
                onClick: (parentDepartment) => {
                  // 하위 부서 생성 모달
                }
              },
              edit: {
                label: "부서 수정",
                onClick: (department) => {
                  // 부서 수정 모달
                }
              },
              delete: {
                label: "부서 삭제",
                onClick: (department) => {
                  // 삭제 확인 다이얼로그
                }
              }
            }}
          />
        ) : (
          <div className="flex items-center justify-center h-64 text-muted-foreground">
            회사를 선택하여 부서 구조를 확인하세요
          </div>
        )}
      </div>
    </div>
  );
};
```

### 새로운 공통 컴포넌트

#### 1. SecurityLevelBadge 컴포넌트

```typescript
// components/ui/SecurityLevelBadge.tsx
interface SecurityLevelBadgeProps {
  level: 'PUBLIC' | 'INTERNAL' | 'CONFIDENTIAL';
  size?: 'sm' | 'md' | 'lg';
}

const SecurityLevelBadge: React.FC<SecurityLevelBadgeProps> = ({ level, size = 'md' }) => {
  const variants = {
    PUBLIC: { variant: 'secondary' as const, label: '공개', icon: Globe },
    INTERNAL: { variant: 'default' as const, label: '내부', icon: Building },
    CONFIDENTIAL: { variant: 'destructive' as const, label: '기밀', icon: Lock }
  };

  const config = variants[level];
  const Icon = config.icon;

  return (
    <Badge variant={config.variant} className={cn(
      size === 'sm' && 'text-xs px-2 py-1',
      size === 'lg' && 'text-sm px-3 py-2'
    )}>
      <Icon className="w-3 h-3 mr-1" />
      {config.label}
    </Badge>
  );
};
```

#### 2. OrganizationChart 컴포넌트

```typescript
// components/organization/OrganizationChart.tsx
interface OrganizationChartProps {
  companyId: string;
  options?: {
    includeEmployees?: boolean;
    maxLevel?: number;
    layout?: 'tree' | 'radial' | 'force';
  };
  onNodeClick?: (node: ChartNode) => void;
}

const OrganizationChart: React.FC<OrganizationChartProps> = ({
  companyId,
  options = {},
  onNodeClick
}) => {
  const { data: chartData, isLoading } = useOrganizationChart(companyId, options);
  const [zoomLevel, setZoomLevel] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');

  return (
    <div className="relative w-full h-full">
      {/* 차트 컨트롤 */}
      <div className="absolute top-4 left-4 z-10 flex gap-2">
        <div className="flex items-center gap-2 bg-background/80 backdrop-blur-sm rounded-lg p-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setZoomLevel(prev => Math.max(0.5, prev - 0.1))}
          >
            <ZoomOut className="w-4 h-4" />
          </Button>
          <span className="text-sm font-medium">{Math.round(zoomLevel * 100)}%</span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setZoomLevel(prev => Math.min(2, prev + 0.1))}
          >
            <ZoomIn className="w-4 h-4" />
          </Button>
        </div>

        <div className="bg-background/80 backdrop-blur-sm rounded-lg p-2">
          <Input
            placeholder="부서 또는 직원 검색"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-48"
          />
        </div>
      </div>

      {/* 차트 영역 */}
      <div className="w-full h-full overflow-hidden">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <Loader2 className="w-8 h-8 animate-spin" />
          </div>
        ) : (
          <SVGChart
            data={chartData}
            zoomLevel={zoomLevel}
            searchQuery={searchQuery}
            onNodeClick={onNodeClick}
          />
        )}
      </div>
    </div>
  );
};
```

## 데이터 모델

### 데이터베이스 스키마

#### 1. 회사 테이블 (org_companies)

```sql
CREATE TABLE org_companies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_code VARCHAR(10) UNIQUE NOT NULL,
    company_name VARCHAR(100) NOT NULL,
    company_name_en VARCHAR(100),
    business_number VARCHAR(12) UNIQUE,
    ceo_name VARCHAR(50),
    address TEXT,
    phone VARCHAR(20),
    security_level VARCHAR(20) DEFAULT 'INTERNAL'
        CHECK (security_level IN ('PUBLIC', 'INTERNAL', 'CONFIDENTIAL')),
    data_classification VARCHAR(20) DEFAULT 'NORMAL'
        CHECK (data_classification IN ('NORMAL', 'SENSITIVE', 'RESTRICTED')),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID NOT NULL REFERENCES auth.users(id),
    updated_by UUID NOT NULL REFERENCES auth.users(id)
);
```

#### 2. 부서 테이블 (org_departments)

```sql
CREATE TABLE org_departments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL REFERENCES org_companies(id) ON DELETE RESTRICT,
    dept_code VARCHAR(20) NOT NULL,
    dept_name VARCHAR(100) NOT NULL,
    dept_name_en VARCHAR(100),
    parent_id UUID REFERENCES org_departments(id) ON DELETE RESTRICT,
    dept_level INTEGER NOT NULL DEFAULT 1 CHECK (dept_level >= 1 AND dept_level <= 10),
    dept_path TEXT, -- 예: '/ROOT/A001/A001001'
    sort_order INTEGER DEFAULT 0,
    manager_id UUID REFERENCES auth.users(id),
    security_level VARCHAR(20) DEFAULT 'INTERNAL',
    budget_responsible BOOLEAN DEFAULT false,
    approval_authority DECIMAL(15,2) DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID NOT NULL REFERENCES auth.users(id),
    updated_by UUID NOT NULL REFERENCES auth.users(id),

    UNIQUE(company_id, dept_code),
    CONSTRAINT ck_org_departments_no_self_parent CHECK (id != parent_id)
);
```

#### 3. 직원 테이블 (org_employees)

```sql
CREATE TABLE org_employees (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE RESTRICT,
    employee_code VARCHAR(20) UNIQUE,
    employee_name VARCHAR(50) NOT NULL, -- PII
    employee_name_en VARCHAR(50), -- PII
    email VARCHAR(100) UNIQUE NOT NULL, -- PII
    phone VARCHAR(20), -- PII
    hire_date DATE NOT NULL,
    resign_date DATE,
    position_code VARCHAR(20),
    job_title VARCHAR(50),
    pii_encrypted BOOLEAN DEFAULT true,
    access_level VARCHAR(20) DEFAULT 'INTERNAL',
    last_login_at TIMESTAMPTZ,
    login_failure_count INTEGER DEFAULT 0,
    account_locked_until TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID NOT NULL REFERENCES auth.users(id),
    updated_by UUID NOT NULL REFERENCES auth.users(id),

    CONSTRAINT ck_org_employees_resign_after_hire
        CHECK (resign_date IS NULL OR resign_date > hire_date),
    CONSTRAINT ck_org_employees_phone_format
        CHECK (phone IS NULL OR phone ~ '^01\d-\d{4}-\d{4}$')
);
```

### TypeScript 타입 정의

```typescript
// lib/types/organization.ts
export interface Company {
  id: string;
  company_code: string;
  company_name: string;
  company_name_en?: string;
  business_number?: string;
  ceo_name?: string;
  address?: string;
  phone?: string;
  security_level: "PUBLIC" | "INTERNAL" | "CONFIDENTIAL";
  data_classification: "NORMAL" | "SENSITIVE" | "RESTRICTED";
  is_active: boolean;
  created_at: string;
  updated_at: string;
  created_by: string;
  updated_by: string;
}

export interface Department {
  id: string;
  company_id: string;
  dept_code: string;
  dept_name: string;
  dept_name_en?: string;
  parent_id?: string;
  dept_level: number;
  dept_path?: string;
  sort_order: number;
  manager_id?: string;
  security_level: "PUBLIC" | "INTERNAL" | "CONFIDENTIAL";
  budget_responsible: boolean;
  approval_authority: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  created_by: string;
  updated_by: string;

  // 관계 데이터
  company?: Company;
  parent?: Department;
  children?: Department[];
  manager?: Employee;
}

export interface Employee {
  id: string;
  employee_code?: string;
  employee_name: string; // PII
  employee_name_en?: string; // PII
  email: string; // PII
  phone?: string; // PII
  hire_date: string;
  resign_date?: string;
  position_code?: string;
  job_title?: string;
  pii_encrypted: boolean;
  access_level: "PUBLIC" | "INTERNAL" | "CONFIDENTIAL";
  last_login_at?: string;
  login_failure_count: number;
  account_locked_until?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  created_by: string;
  updated_by: string;
}
```

## 에러 핸들링

### API 에러 응답 표준화

```typescript
// lib/types/api.ts
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: {
    message: string;
    code?: string;
    details?: any;
  };
  pagination?: {
    page: number;
    limit: number;
    total: number;
    totalPages: number;
  };
}

export interface ApiError {
  message: string;
  code: string;
  statusCode: number;
  details?: any;
}
```

### 에러 처리 패턴

```typescript
// lib/organization/error-handler.ts
export class OrganizationError extends Error {
  constructor(
    message: string,
    public code: string,
    public statusCode: number = 400,
    public details?: any
  ) {
    super(message);
    this.name = "OrganizationError";
  }
}

export const organizationErrorCodes = {
  COMPANY_CODE_DUPLICATE: "ORG_001",
  DEPARTMENT_CIRCULAR_REFERENCE: "ORG_002",
  DEPARTMENT_MAX_LEVEL_EXCEEDED: "ORG_003",
  EMPLOYEE_DUPLICATE_PRIMARY_DEPARTMENT: "ORG_004",
  INSUFFICIENT_PERMISSIONS: "ORG_005",
  PII_ACCESS_DENIED: "ORG_006",
} as const;

export function handleOrganizationError(error: unknown): ApiResponse<never> {
  if (error instanceof OrganizationError) {
    return {
      success: false,
      error: {
        message: error.message,
        code: error.code,
        details: error.details,
      },
    };
  }

  if (error instanceof z.ZodError) {
    return {
      success: false,
      error: {
        message: "입력 데이터 검증 실패",
        code: "VALIDATION_ERROR",
        details: error.errors,
      },
    };
  }

  // 기타 에러
  return {
    success: false,
    error: {
      message: "서버 내부 오류가 발생했습니다",
      code: "INTERNAL_ERROR",
    },
  };
}
```

## 테스트 전략

### 단위 테스트 구조

```typescript
// __tests__/organization/company.service.test.ts
describe("CompanyService", () => {
  beforeEach(() => {
    // 테스트 데이터 초기화
  });

  describe("createCompany", () => {
    it("should create company with valid data", async () => {
      const companyData = {
        company_code: "TEST001",
        company_name: "테스트 회사",
        security_level: "INTERNAL" as const,
      };

      const result = await companyService.createCompany(companyData);

      expect(result.success).toBe(true);
      expect(result.data?.company_code).toBe("TEST001");
    });

    it("should reject duplicate company code", async () => {
      // 중복 코드 테스트
    });

    it("should validate business number format", async () => {
      // 사업자등록번호 형식 검증 테스트
    });
  });
});
```

### 통합 테스트 구조

```typescript
// __tests__/integration/organization-api.test.ts
describe("Organization API Integration", () => {
  let testUser: User;
  let testCompany: Company;

  beforeEach(async () => {
    testUser = await createTestUser("ORG_ADMIN");
    testCompany = await createTestCompany();
  });

  describe("Department Hierarchy", () => {
    it("should create department hierarchy correctly", async () => {
      // 계층 구조 생성 테스트
    });

    it("should prevent circular reference", async () => {
      // 순환 참조 방지 테스트
    });
  });
});
```

이 설계 문서는 조직모듈의 전체적인 아키텍처와 구현 방향을 제시하며, 기존 공통 컴포넌트를 최대한 활용하면서도 필요한 새로운 컴포넌트들을 정의했습니다.
