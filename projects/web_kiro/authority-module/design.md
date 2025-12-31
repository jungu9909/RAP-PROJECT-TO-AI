# 권한 모듈 설계 문서

## 개요

본 문서는 GSITM 예산 관리 시스템의 권한 모듈(Authority Module) 설계를 정의합니다. 기존 조직 모듈의 쿠키 기반 세션 인증 시스템을 기반으로 체계적인 RBAC, SOD, 동적 메뉴, 감사 기능을 구현합니다.

### 설계 원칙

1. **기존 시스템 통합**: 조직 모듈의 세션 인증(`lib/auth/session.ts`) 활용
2. **성능 최적화**: 다층 캐싱으로 50ms 이내 권한 검증
3. **보안 우선**: SOD 자동 검증, 완전한 감사 추적
4. **확장성**: 100,000명 사용자, 100개 역할, 10,000개 권한 객체 지원
5. **사용자 경험**: 직관적인 UI, 실시간 피드백

## 아키텍처

### 시스템 아키텍처 다이어그램

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[React UI Components]
        RoleUI[역할 관리 UI]
        PermUI[권한 매트릭스 UI]
        MenuUI[메뉴 관리 UI]
        AuditUI[감사 로그 UI]
    end

    subgraph "API Layer"
        AuthAPI[인증 API]
        RoleAPI[역할 관리 API]
        PermAPI[권한 관리 API]
        MenuAPI[메뉴 API]
        AuditAPI[감사 API]
    end

    subgraph "Service Layer"
        SessionSvc[세션 서비스<br/>lib/auth/session.ts]
        PermEngine[권한 검증 엔진<br/>< 50ms]
        SODEngine[SOD 검증 엔진]
        MenuEngine[메뉴 필터링 엔진]
        AuditEngine[감사 로깅 엔진]
        CacheSvc[캐시 서비스<br/>5분 TTL]
    end

    subgraph "Data Layer"
        AuthDB[(auth_roles<br/>auth_user_roles<br/>auth_role_permissions)]
        PermDB[(auth_permission_objects<br/>auth_permission_actions)]
        SODDB[(auth_sod_matrix)]
        MenuDB[(auth_menus<br/>auth_menu_permissions)]
        AuditDB[(auth_permission_logs<br/>auth_audit_logs)]
        PolicyDB[(auth_permission_policies)]
        OrgDB[(org_employees<br/>org_user_scopes)]
    end

    UI --> AuthAPI
    RoleUI --> RoleAPI
    PermUI --> PermAPI
    MenuUI --> MenuAPI
    AuditUI --> AuditAPI

    AuthAPI --> SessionSvc
    RoleAPI --> PermEngine
    PermAPI --> PermEngine
    MenuAPI --> MenuEngine
    AuditAPI --> AuditEngine

    PermEngine --> SODEngine
    PermEngine --> CacheSvc
    MenuEngine --> PermEngine

    SessionSvc --> OrgDB
    PermEngine --> AuthDB
    PermEngine --> PermDB
    SODEngine --> SODDB
    MenuEngine --> MenuDB
    AuditEngine --> AuditDB
    CacheSvc --> PolicyDB
```

### 기술 스택

```typescript
const TechStack = {
  frontend: {
    framework: "Next.js 14 (App Router)",
    ui: "shadcn/ui + TailwindCSS",
    state: "TanStack Query + Zustand",
    forms: "React Hook Form + Zod",
    language: "TypeScript",
  },
  backend: {
    database: "Supabase PostgreSQL",
    auth: "Cookie-based Session (기존)",
    api: "Next.js API Routes",
    validation: "Zod",
    caching: "In-Memory Map (향후 Redis)",
  },
  security: {
    authentication: "Session Token (24h)",
    authorization: "RBAC + SOD + Scope-Based",
    audit: "Complete Audit Trail",
    encryption: "HTTPS + Field-level",
  },
};
```

## 데이터베이스 설계

### ER 다이어그램

```mermaid
erDiagram
    auth_roles ||--o{ auth_user_roles : "assigns"
    auth_users ||--o{ auth_user_roles : "has"
    auth_roles ||--o{ auth_role_permissions : "grants"
    auth_permission_objects ||--o{ auth_role_permissions : "controls"
    auth_permission_actions ||--o{ auth_role_permissions : "defines"
    auth_roles ||--o{ auth_sod_matrix : "conflicts_with"
    auth_permission_logs }o--|| auth_users : "tracks"
    auth_audit_logs }o--|| auth_users : "audits"
    auth_menus ||--o{ auth_menu_permissions : "requires"
    auth_roles ||--o{ auth_menu_permissions : "allows"

    org_employees ||--|| auth_users : "maps_to"
    org_companies ||--o{ auth_user_organization_scopes : "scopes"
    org_departments ||--o{ auth_user_organization_scopes : "scopes"

    auth_roles {
        uuid id PK
        varchar role_code UK
        varchar role_name
        varchar role_type
        varchar sod_group
        uuid parent_role_id FK
        int role_level
        text role_path
        jsonb domain_scope
        varchar organization_scope
        int max_session_hours
        boolean require_mfa
        jsonb ip_restrictions
        jsonb time_restrictions
        boolean is_system_role
        boolean is_active
    }

    auth_user_roles {
        uuid id PK
        uuid user_id FK
        uuid role_id FK
        uuid granted_by FK
        timestamptz granted_at
        timestamptz expires_at
        text assignment_reason
        jsonb scope_restrictions
        jsonb conditions
        boolean is_active
        boolean is_emergency_grant
        varchar approval_status
    }

    auth_permission_objects {
        uuid id PK
        varchar object_code UK
        varchar object_name
        varchar domain
        varchar object_type
        varchar module_name
        uuid parent_object_id FK
        varchar security_classification
        varchar pii_level
        boolean is_active
    }

    auth_permission_actions {
        uuid id PK
        uuid object_id FK
        varchar action_code
        varchar action_type
        varchar risk_level
        int rate_limit_per_hour
        boolean requires_approval
        boolean requires_mfa
        varchar audit_level
    }

    auth_role_permissions {
        uuid id PK
        uuid role_id FK
        uuid object_id FK
        uuid action_id FK
        jsonb permission_conditions
        int rate_limit_override
        int max_records_per_query
        boolean inherited_from_parent
        boolean can_delegate
    }

    auth_sod_matrix {
        uuid id PK
        uuid role1_id FK
        uuid role2_id FK
        varchar separation_type
        text violation_reason
        boolean auto_block
        boolean require_approval
        interval max_override_duration
        boolean is_active
    }

    auth_menus {
        uuid id PK
        varchar menu_code UK
        varchar menu_name_ko
        varchar menu_name_en
        varchar icon
        varchar url
        uuid parent_menu_id FK
        int sort_order
        varchar menu_type
        varchar status
        boolean is_active
    }

    auth_menu_permissions {
        uuid id PK
        uuid menu_id FK
        uuid role_id FK
        varchar permission_mode
    }

    auth_permission_logs {
        uuid id PK
        varchar request_id
        uuid user_id FK
        text[] user_roles
        varchar domain
        varchar object_code
        varchar action_code
        varchar result
        text denial_reason
        int processing_time_ms
        jsonb context
        int risk_score
        jsonb anomaly_flags
        timestamptz created_at
    }

    auth_audit_logs {
        uuid id PK
        varchar change_type
        varchar target_type
        uuid target_id
        jsonb old_data
        jsonb new_data
        jsonb change_delta
        uuid changed_by FK
        text change_reason
        boolean requires_approval
        uuid approved_by FK
        timestamptz approved_at
        timestamptz created_at
    }

    auth_permission_policies {
        uuid id PK
        varchar policy_key UK
        text policy_value
        varchar policy_type
        varchar category
        text[] applies_to_roles
        text[] applies_to_domains
        boolean is_system_policy
    }
```

### 테이블 스키마 상세

#### 1. auth_roles (역할 테이블)

```sql
CREATE TABLE auth_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_code VARCHAR(20) UNIQUE NOT NULL,
    role_name VARCHAR(100) NOT NULL,
    role_description TEXT,

    -- 역할 분류
    role_type VARCHAR(20) DEFAULT 'BUSINESS'
        CHECK (role_type IN ('SYSTEM', 'BUSINESS')),
    sod_group VARCHAR(20) NOT NULL
        CHECK (sod_group IN ('VIEWER', 'PREPARER', 'CONTROLLER', 'APPROVER',
                             'ACCOUNTANT', 'ADMIN', 'AUDITOR', 'PROJECT')),

    -- 계층 구조
    parent_role_id UUID REFERENCES auth_roles(id),
    role_level INTEGER DEFAULT 1 CHECK (role_level >= 1 AND role_level <= 5),
    role_path TEXT, -- Materialized Path: 'ADMIN/ORG_ADMIN'

    -- 도메인 및 범위
    domain_scope JSONB NOT NULL, -- {"domains": ["BUD", "ORG"], "access_type": "read_write"}
    organization_scope VARCHAR(20) DEFAULT 'DEPARTMENT'
        CHECK (organization_scope IN ('GLOBAL', 'COMPANY', 'DEPARTMENT', 'PROJECT', 'SELF')),

    -- 보안 설정
    max_session_hours INTEGER DEFAULT 8,
    require_mfa BOOLEAN DEFAULT false,
    ip_restrictions JSONB, -- {"allowed_networks": [], "blocked_countries": []}
    time_restrictions JSONB, -- {"business_hours": true, "allowed_days": [1,2,3,4,5]}

    -- 메타데이터
    is_system_role BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,
    updated_by UUID,

    CONSTRAINT ck_auth_roles_no_self_parent CHECK (id != parent_role_id)
);

-- 인덱스
CREATE INDEX idx_auth_roles_code ON auth_roles(role_code);
CREATE INDEX idx_auth_roles_sod_group ON auth_roles(sod_group, is_active);
CREATE INDEX idx_auth_roles_hierarchy ON auth_roles USING gin(string_to_array(role_path, '/'));
CREATE INDEX idx_auth_roles_domain_scope ON auth_roles USING gin(domain_scope);

-- 계층구조 자동 업데이트 트리거
CREATE OR REPLACE FUNCTION update_role_hierarchy() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.parent_role_id IS NULL THEN
        NEW.role_path = NEW.role_code;
        NEW.role_level = 1;
    ELSE
        SELECT role_path || '/' || NEW.role_code, role_level + 1
        INTO NEW.role_path, NEW.role_level
        FROM auth_roles
        WHERE id = NEW.parent_role_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tr_auth_roles_hierarchy
    BEFORE INSERT OR UPDATE ON auth_roles
    FOR EACH ROW EXECUTE FUNCTION update_role_hierarchy();
```

#### 2. auth_user_roles (사용자-역할 할당)

```sql
CREATE TABLE auth_user_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL, -- org_employees.id 참조
    role_id UUID NOT NULL REFERENCES auth_roles(id),

    -- 할당 정보
    granted_by UUID NOT NULL,
    granted_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    assignment_reason TEXT NOT NULL,

    -- 조직 범위 제한 (조직모듈 연동)
    scope_restrictions JSONB, -- {
    --   "organization_ids": ["uuid1", "uuid2"],
    --   "department_ids": ["uuid1", "uuid2"],
    --   "project_codes": ["PROJ001"],
    --   "data_filters": {"budget_year": [2024, 2025]}
    -- }

    -- 조건부 활성화
    conditions JSONB, -- {"time_based": {...}, "ip_based": {...}}

    -- 상태 관리
    is_active BOOLEAN DEFAULT true,
    is_emergency_grant BOOLEAN DEFAULT false,
    auto_revoke_at TIMESTAMPTZ,

    -- 승인 워크플로우
    approval_status VARCHAR(20) DEFAULT 'APPROVED'
        CHECK (approval_status IN ('PENDING', 'APPROVED', 'REJECTED', 'EXPIRED')),
    approved_by UUID,
    approved_at TIMESTAMPTZ,

    UNIQUE(user_id, role_id)
);

-- 인덱스
CREATE INDEX idx_auth_user_roles_user ON auth_user_roles(user_id, is_active);
CREATE INDEX idx_auth_user_roles_expiry ON auth_user_roles(expires_at)
    WHERE expires_at IS NOT NULL;
CREATE INDEX idx_auth_user_roles_scope ON auth_user_roles USING gin(scope_restrictions);

-- 만료된 권한 자동 비활성화
CREATE OR REPLACE FUNCTION auto_expire_user_roles() RETURNS void AS $$
BEGIN
    UPDATE auth_user_roles
    SET is_active = false, updated_at = NOW()
    WHERE (expires_at < NOW() OR auto_revoke_at < NOW())
    AND is_active = true;
END;
$$ LANGUAGE plpgsql;
```

#### 3. auth_permission_objects (권한 객체)

```sql
CREATE TABLE auth_permission_objects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    object_code VARCHAR(50) UNIQUE NOT NULL,
    object_name VARCHAR(100) NOT NULL,
    object_description TEXT,

    -- 분류
    domain VARCHAR(20) NOT NULL
        CHECK (domain IN ('ORG', 'BUD', 'VCH', 'CRD', 'CMN', 'SEC', 'DOC', 'REF', 'REPORT')),
    object_type VARCHAR(20) DEFAULT 'API'
        CHECK (object_type IN ('API', 'SCREEN', 'DATA', 'FUNCTION', 'REPORT')),
    module_name VARCHAR(20) NOT NULL,

    -- 계층 구조
    parent_object_id UUID REFERENCES auth_permission_objects(id),
    object_level INTEGER DEFAULT 1,
    object_path TEXT,

    -- 보안 분류
    security_classification VARCHAR(20) DEFAULT 'INTERNAL'
        CHECK (security_classification IN ('PUBLIC', 'INTERNAL', 'CONFIDENTIAL', 'RESTRICTED')),
    pii_level VARCHAR(20) DEFAULT 'NONE'
        CHECK (pii_level IN ('NONE', 'LOW', 'MEDIUM', 'HIGH')),

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_auth_permission_objects_domain ON auth_permission_objects(domain, is_active);
CREATE INDEX idx_auth_permission_objects_module ON auth_permission_objects(module_name);
```

#### 4. auth_permission_actions (권한 작업)

```sql
CREATE TABLE auth_permission_actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    object_id UUID NOT NULL REFERENCES auth_permission_objects(id) ON DELETE CASCADE,
    action_code VARCHAR(20) NOT NULL,
    action_name VARCHAR(50) NOT NULL,
    action_description TEXT,

    -- 작업 분류
    action_type VARCHAR(20) DEFAULT 'read'
        CHECK (action_type IN ('read', 'write', 'delete', 'approve', 'execute', 'admin')),

    -- 리스크 평가
    risk_level VARCHAR(20) DEFAULT 'LOW'
        CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),

    -- 제한 사항
    rate_limit_per_hour INTEGER DEFAULT 1000,
    requires_approval BOOLEAN DEFAULT false,
    requires_mfa BOOLEAN DEFAULT false,
    audit_level VARCHAR(20) DEFAULT 'BASIC'
        CHECK (audit_level IN ('NONE', 'BASIC', 'DETAILED', 'FULL')),

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(object_id, action_code)
);

-- 인덱스
CREATE INDEX idx_auth_permission_actions_object ON auth_permission_actions(object_id, is_active);
CREATE INDEX idx_auth_permission_actions_risk ON auth_permission_actions(risk_level);
```

#### 5. auth_role_permissions (역할-권한 매핑)

```sql
CREATE TABLE auth_role_permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_id UUID NOT NULL REFERENCES auth_roles(id) ON DELETE CASCADE,
    object_id UUID NOT NULL REFERENCES auth_permission_objects(id) ON DELETE CASCADE,
    action_id UUID NOT NULL REFERENCES auth_permission_actions(id) ON DELETE CASCADE,

    -- 권한 조건
    permission_conditions JSONB, -- {
    --   "data_scope": "own_organization",
    --   "time_restrictions": {"business_hours": true},
    --   "approval_required": false,
    --   "delegation_allowed": true
    -- }

    -- 권한 제한
    rate_limit_override INTEGER,
    max_records_per_query INTEGER,

    -- 상속 제어
    inherited_from_parent BOOLEAN DEFAULT false,
    can_delegate BOOLEAN DEFAULT false,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by UUID,

    UNIQUE(role_id, object_id, action_id)
);

-- 인덱스
CREATE INDEX idx_auth_role_permissions_role_object ON auth_role_permissions(role_id, object_id);
CREATE INDEX idx_auth_role_permissions_lookup ON auth_role_permissions(role_id, object_id, action_id);
```

#### 6. auth_sod_matrix (SOD 분리 매트릭스)

```sql
CREATE TABLE auth_sod_matrix (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role1_id UUID NOT NULL REFERENCES auth_roles(id),
    role2_id UUID NOT NULL REFERENCES auth_roles(id),

    -- 분리 정책
    separation_type VARCHAR(20) DEFAULT 'CRITICAL'
        CHECK (separation_type IN ('CRITICAL', 'WARNING', 'INFORMATIONAL')),
    violation_reason TEXT NOT NULL,
    business_justification TEXT,

    -- 자동 처리 설정
    auto_block BOOLEAN DEFAULT true,
    require_approval BOOLEAN DEFAULT true,
    max_override_duration INTERVAL DEFAULT '30 days',

    -- 예외 규칙
    exception_conditions JSONB,
    emergency_override BOOLEAN DEFAULT false,

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(role1_id, role2_id),
    CONSTRAINT ck_auth_sod_no_self_conflict CHECK (role1_id != role2_id)
);

-- 인덱스
CREATE INDEX idx_auth_sod_matrix_roles ON auth_sod_matrix(role1_id, role2_id);
CREATE INDEX idx_auth_sod_matrix_type ON auth_sod_matrix(separation_type, is_active);

-- SOD 검증 함수
CREATE OR REPLACE FUNCTION check_sod_violation(
    p_user_id UUID,
    p_new_role_id UUID
) RETURNS TABLE(
    violation_type VARCHAR,
    conflicting_role_id UUID,
    conflicting_role_name VARCHAR,
    reason TEXT,
    auto_block BOOLEAN
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        sm.separation_type,
        ur.role_id,
        r.role_name,
        sm.violation_reason,
        sm.auto_block
    FROM auth_user_roles ur
    JOIN auth_roles r ON ur.role_id = r.id
    JOIN auth_sod_matrix sm ON (
        (sm.role1_id = ur.role_id AND sm.role2_id = p_new_role_id) OR
        (sm.role1_id = p_new_role_id AND sm.role2_id = ur.role_id)
    )
    WHERE ur.user_id = p_user_id
    AND ur.is_active = true
    AND sm.is_active = true;
END;
$$ LANGUAGE plpgsql;
```

#### 7. auth_menus (메뉴 테이블)

```sql
CREATE TABLE auth_menus (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    menu_code VARCHAR(50) UNIQUE NOT NULL,
    menu_name_ko VARCHAR(100) NOT NULL,
    menu_name_en VARCHAR(100),
    icon VARCHAR(50),
    url VARCHAR(200),

    -- 계층 구조
    parent_menu_id UUID REFERENCES auth_menus(id),
    menu_level INTEGER DEFAULT 1,
    menu_path TEXT,
    sort_order INTEGER DEFAULT 0,

    -- 메뉴 타입
    menu_type VARCHAR(20) DEFAULT 'MENU'
        CHECK (menu_type IN ('MENU', 'MENU_GROUP', 'EXTERNAL_LINK')),

    -- 상태
    status VARCHAR(20) DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'DEVELOPMENT', 'DEPRECATED')),
    is_active BOOLEAN DEFAULT true,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_auth_menus_parent ON auth_menus(parent_menu_id);
CREATE INDEX idx_auth_menus_sort ON auth_menus(parent_menu_id, sort_order);

-- 메뉴 계층 자동 업데이트
CREATE OR REPLACE FUNCTION update_menu_hierarchy() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.parent_menu_id IS NULL THEN
        NEW.menu_path = NEW.menu_code;
        NEW.menu_level = 1;
    ELSE
        SELECT menu_path || '/' || NEW.menu_code, menu_level + 1
        INTO NEW.menu_path, NEW.menu_level
        FROM auth_menus
        WHERE id = NEW.parent_menu_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tr_auth_menus_hierarchy
    BEFORE INSERT OR UPDATE ON auth_menus
    FOR EACH ROW EXECUTE FUNCTION update_menu_hierarchy();
```

#### 8. auth_menu_permissions (메뉴-권한 매핑)

```sql
CREATE TABLE auth_menu_permissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    menu_id UUID NOT NULL REFERENCES auth_menus(id) ON DELETE CASCADE,
    role_id UUID REFERENCES auth_roles(id) ON DELETE CASCADE,
    object_id UUID REFERENCES auth_permission_objects(id),
    action_id UUID REFERENCES auth_permission_actions(id),

    -- 권한 검증 모드
    permission_mode VARCHAR(10) DEFAULT 'ANY'
        CHECK (permission_mode IN ('ANY', 'ALL')),

    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_auth_menu_permissions_menu ON auth_menu_permissions(menu_id);
CREATE INDEX idx_auth_menu_permissions_role ON auth_menu_permissions(role_id);
```

#### 9. auth_permission_logs (권한 검증 로그)

```sql
CREATE TABLE auth_permission_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- 요청 정보
    request_id VARCHAR(50) NOT NULL,
    user_id UUID,
    user_roles TEXT[],

    -- 권한 검증 상세
    domain VARCHAR(20) NOT NULL,
    object_code VARCHAR(50) NOT NULL,
    action_code VARCHAR(20) NOT NULL,

    -- 검증 결과
    result VARCHAR(20) NOT NULL CHECK (result IN ('GRANTED', 'DENIED', 'ERROR')),
    denial_reason TEXT,
    processing_time_ms INTEGER,

    -- 컨텍스트 정보
    context JSONB, -- {
    --   "ip_address": "192.168.1.1",
    --   "user_agent": "...",
    --   "session_id": "...",
    --   "organization_id": "uuid",
    --   "department_id": "uuid",
    --   "project_code": "PROJ001"
    -- }

    -- 보안 분석
    risk_score INTEGER DEFAULT 0 CHECK (risk_score >= 0 AND risk_score <= 100),
    anomaly_flags JSONB,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_auth_permission_logs_user_time ON auth_permission_logs(user_id, created_at DESC);
CREATE INDEX idx_auth_permission_logs_domain_result ON auth_permission_logs(domain, result, created_at DESC);
CREATE INDEX idx_auth_permission_logs_context ON auth_permission_logs USING gin(context);

-- 파티셔닝 (월별)
-- CREATE TABLE auth_permission_logs_y2025m01 PARTITION OF auth_permission_logs
--     FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');
```

#### 10. auth_audit_logs (감사 로그)

```sql
CREATE TABLE auth_audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- 변경 정보
    change_type VARCHAR(30) NOT NULL CHECK (change_type IN (
        'ROLE_ASSIGN', 'ROLE_REVOKE', 'ROLE_UPDATE',
        'PERMISSION_GRANT', 'PERMISSION_REVOKE', 'PERMISSION_UPDATE',
        'SOD_OVERRIDE', 'EMERGENCY_ACCESS',
        'POLICY_CHANGE', 'SYSTEM_CONFIG'
    )),

    -- 대상 정보
    target_type VARCHAR(20) NOT NULL CHECK (target_type IN (
        'USER', 'ROLE', 'PERMISSION', 'SOD_RULE', 'SYSTEM_CONFIG'
    )),
    target_id UUID NOT NULL,

    -- 변경 상세
    old_data JSONB,
    new_data JSONB,
    change_delta JSONB,

    -- 변경 주체
    changed_by UUID NOT NULL,
    change_reason TEXT NOT NULL,
    business_justification TEXT,

    -- 승인 워크플로우
    requires_approval BOOLEAN DEFAULT false,
    approved_by UUID,
    approved_at TIMESTAMPTZ,
    approval_reason TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_auth_audit_logs_type_target ON auth_audit_logs(change_type, target_type, created_at DESC);
CREATE INDEX idx_auth_audit_logs_changed_by ON auth_audit_logs(changed_by, created_at DESC);
```

#### 11. auth_permission_policies (권한 정책)

```sql
CREATE TABLE auth_permission_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    policy_key VARCHAR(50) UNIQUE NOT NULL,
    policy_value TEXT NOT NULL,
    policy_type VARCHAR(20) DEFAULT 'STRING'
        CHECK (policy_type IN ('STRING', 'INTEGER', 'BOOLEAN', 'JSON')),
    policy_description TEXT,

    -- 정책 분류
    category VARCHAR(20) NOT NULL CHECK (category IN (
        'SESSION', 'SECURITY', 'SOD', 'AUDIT', 'PERFORMANCE'
    )),

    -- 적용 범위
    applies_to_roles TEXT[],
    applies_to_domains TEXT[],

    -- 변경 제어
    is_system_policy BOOLEAN DEFAULT false,
    requires_approval BOOLEAN DEFAULT false,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    updated_by UUID
);

-- 기본 정책 시드 데이터
INSERT INTO auth_permission_policies (policy_key, policy_value, policy_type, category, policy_description) VALUES
('MAX_ROLES_PER_USER', '2', 'INTEGER', 'SOD', '사용자당 최대 보유 가능한 역할 수'),
('SESSION_TIMEOUT_MINUTES', '30', 'INTEGER', 'SESSION', '세션 타임아웃 (분)'),
('MAX_LOGIN_ATTEMPTS', '5', 'INTEGER', 'SECURITY', '최대 로그인 시도 횟수'),
('PERMISSION_CACHE_TTL_SECONDS', '300', 'INTEGER', 'PERFORMANCE', '권한 캐시 TTL (초)'),
('SOD_VALIDATION_ENABLED', 'true', 'BOOLEAN', 'SOD', 'SOD 검증 활성화 여부'),
('AUDIT_LOG_RETENTION_DAYS', '2555', 'INTEGER', 'AUDIT', '감사 로그 보관 기간 (7년)'),
('EMERGENCY_ACCESS_MAX_HOURS', '4', 'INTEGER', 'SECURITY', '긴급 접근 최대 시간'),
('MFA_REQUIRED_FOR_ADMIN', 'true', 'BOOLEAN', 'SECURITY', '관리자 역할 MFA 필수 여부')
ON CONFLICT (policy_key) DO NOTHING;
```

## 컴포넌트 및 인터페이스

### 1. 권한 검증 엔진 (Permission Verification Engine)

```typescript
// lib/authority/permission-engine.service.ts

interface PermissionCheckRequest {
  userId: string;
  domain: string;
  resource: string;
  action: string;
  context?: PermissionContext;
  environment?: PermissionEnvironment;
}

interface PermissionContext {
  organizationId?: string;
  departmentId?: string;
  projectCode?: string;
  dataClassification?: "PUBLIC" | "INTERNAL" | "CONFIDENTIAL" | "RESTRICTED";
  additionalData?: Record<string, any>;
}

interface PermissionEnvironment {
  ipAddress?: string;
  userAgent?: string;
  sessionId?: string;
  timestamp?: Date;
}

interface PermissionResult {
  granted: boolean;
  reason: string;
  processingTimeMs: number;
  cachedResult?: boolean;
}

class PermissionVerificationEngine {
  private cache: Map<string, PermissionCacheEntry> = new Map();
  private static readonly CACHE_TTL = 5 * 60 * 1000; // 5분

  /**
   * 권한 검증 메인 메서드
   * 목표: 50ms 이내 응답
   */
  async checkPermission(
    request: PermissionCheckRequest
  ): Promise<PermissionResult> {
    const startTime = performance.now();

    try {
      // 1. 캐시 확인 (5ms 목표)
      const cacheKey = this.buildCacheKey(request);
      const cached = this.cache.get(cacheKey);
      if (cached && !this.isCacheExpired(cached)) {
        return this.buildResult(
          cached.granted,
          cached.reason,
          performance.now() - startTime,
          true
        );
      }

      // 2. 사용자 활성화 상태 확인 (5ms 목표)
      const userStatus = await this.checkUserStatus(request.userId);
      if (!userStatus.active) {
        return this.buildResult(
          false,
          "USER_INACTIVE",
          performance.now() - startTime
        );
      }

      // 3. 역할 기반 권한 확인 (15ms 목표)
      const userRoles = await this.getUserRoles(request.userId);
      const hasBasicPermission = await this.checkDomainPermission(
        userRoles,
        request.domain,
        request.resource,
        request.action
      );

      if (!hasBasicPermission) {
        return this.buildResult(
          false,
          "INSUFFICIENT_PERMISSIONS",
          performance.now() - startTime
        );
      }

      // 4. 컨텍스트 기반 제한 확인 (15ms 목표)
      const contextValid = await this.validateContext(
        request.userId,
        userRoles,
        request.context
      );

      if (!contextValid.valid) {
        return this.buildResult(
          false,
          contextValid.reason,
          performance.now() - startTime
        );
      }

      // 5. 환경 제한 확인 (5ms 목표)
      const environmentValid = await this.validateEnvironment(
        request.userId,
        userRoles,
        request.environment
      );

      const granted = environmentValid.valid;
      const reason = granted ? "PERMISSION_GRANTED" : environmentValid.reason;

      const result = this.buildResult(
        granted,
        reason,
        performance.now() - startTime
      );
      this.cacheResult(cacheKey, result);

      return result;
    } catch (error) {
      console.error("Permission check error:", error);
      return this.buildResult(
        false,
        "SYSTEM_ERROR",
        performance.now() - startTime
      );
    }
  }

  /**
   * 도메인 권한 확인
   */
  private async checkDomainPermission(
    userRoles: UserRole[],
    domain: string,
    resource: string,
    action: string
  ): Promise<boolean> {
    const { data } = await supabase
      .from("auth_role_permissions")
      .select(
        `
        id,
        permission_conditions,
        auth_permission_objects!inner(domain, object_code),
        auth_permission_actions!inner(action_code)
      `
      )
      .in(
        "role_id",
        userRoles.map((r) => r.id)
      )
      .eq("auth_permission_objects.domain", domain)
      .eq("auth_permission_objects.object_code", resource)
      .eq("auth_permission_actions.action_code", action);

    return data && data.length > 0;
  }

  /**
   * 컨텍스트 검증 (조직 범위, 프로젝트 범위 등)
   */
  private async validateContext(
    userId: string,
    userRoles: UserRole[],
    context?: PermissionContext
  ): Promise<{ valid: boolean; reason?: string }> {
    if (!context) return { valid: true };

    // 조직 범위 검증
    if (context.organizationId) {
      const hasOrgAccess = await this.checkOrganizationAccess(
        userId,
        context.organizationId
      );
      if (!hasOrgAccess) {
        return { valid: false, reason: "ORGANIZATION_ACCESS_DENIED" };
      }
    }

    // 프로젝트 범위 검증
    if (context.projectCode) {
      const hasProjectAccess = await this.checkProjectAccess(
        userId,
        context.projectCode
      );
      if (!hasProjectAccess) {
        return { valid: false, reason: "PROJECT_ACCESS_DENIED" };
      }
    }

    // 데이터 분류 레벨 검증
    if (context.dataClassification) {
      const hasDataAccess = this.checkDataClassificationAccess(
        userRoles,
        context.dataClassification
      );
      if (!hasDataAccess) {
        return { valid: false, reason: "DATA_CLASSIFICATION_DENIED" };
      }
    }

    return { valid: true };
  }

  /**
   * 조직 접근 권한 확인 (조직모듈 연동)
   */
  private async checkOrganizationAccess(
    userId: string,
    organizationId: string
  ): Promise<boolean> {
    const { data } = await supabase
      .from("auth_user_roles")
      .select("scope_restrictions")
      .eq("user_id", userId)
      .eq("is_active", true);

    return (
      data?.some((role) => {
        const restrictions = role.scope_restrictions as any;
        return (
          restrictions?.organization_ids?.includes(organizationId) ||
          restrictions?.department_ids?.includes(organizationId)
        );
      }) || false
    );
  }

  /**
   * 캐시 키 생성
   */
  private buildCacheKey(request: PermissionCheckRequest): string {
    return `${request.userId}:${request.domain}:${request.resource}:${request.action}:${JSON.stringify(request.context || {})}`;
  }

  /**
   * 캐시 무효화
   */
  invalidateCache(userId?: string, domain?: string): void {
    if (!userId && !domain) {
      this.cache.clear();
      return;
    }

    const keysToDelete: string[] = [];
    for (const key of this.cache.keys()) {
      if (
        (userId && key.startsWith(userId)) ||
        (domain && key.includes(`:${domain}:`))
      ) {
        keysToDelete.push(key);
      }
    }

    keysToDelete.forEach((key) => this.cache.delete(key));
  }
}

export const permissionEngine = new PermissionVerificationEngine();
```

### 2. SOD 검증 엔진 (SOD Validation Engine)

```typescript
// lib/authority/sod-engine.service.ts

interface SODValidationResult {
  valid: boolean;
  violation?:
    | "MAX_ROLES_EXCEEDED"
    | "CRITICAL_SOD_VIOLATION"
    | "WARNING_COMBINATION";
  conflictingRoles?: string[];
  warnings?: string[];
  message?: string;
  requiresApproval?: boolean;
}

class SODEngineService {
  /**
   * 역할 할당 시 SOD 검증
   */
  async validateRoleAssignment(
    userId: string,
    newRoleCode: string
  ): Promise<SODValidationResult> {
    // 1. 현재 사용자 역할 조회
    const currentRoles = await this.getCurrentUserRoles(userId);
    const allRoles = [...currentRoles.map((r) => r.role_code), newRoleCode];

    // 2. 최대 역할 수 검증
    const maxRoles = await this.getPolicy("MAX_ROLES_PER_USER");
    if (allRoles.length > parseInt(maxRoles)) {
      return {
        valid: false,
        violation: "MAX_ROLES_EXCEEDED",
        message: `최대 ${maxRoles}개 역할만 보유 가능합니다.`,
      };
    }

    // 3. SOD 매트릭스 검증
    const violations = await this.checkSODMatrix(userId, newRoleCode);

    // CRITICAL 위반
    const criticalViolations = violations.filter(
      (v) => v.separation_type === "CRITICAL"
    );
    if (criticalViolations.length > 0) {
      return {
        valid: false,
        violation: "CRITICAL_SOD_VIOLATION",
        conflictingRoles: criticalViolations.map(
          (v) => v.conflicting_role_name
        ),
        message: `SOD 위반: ${criticalViolations.map((v) => v.conflicting_role_name).join(", ")}와 동시 보유 불가`,
        requiresApproval: false,
      };
    }

    // WARNING 위반
    const warningViolations = violations.filter(
      (v) => v.separation_type === "WARNING"
    );
    if (warningViolations.length > 0) {
      return {
        valid: true,
        violation: "WARNING_COMBINATION",
        warnings: warningViolations.map((v) => v.conflicting_role_name),
        message: "주의가 필요한 역할 조합입니다. 승인 필요.",
        requiresApproval: true,
      };
    }

    return { valid: true };
  }

  /**
   * SOD 매트릭스 검증
   */
  private async checkSODMatrix(
    userId: string,
    newRoleCode: string
  ): Promise<any[]> {
    const { data } = await supabase.rpc("check_sod_violation", {
      p_user_id: userId,
      p_new_role_id: await this.getRoleIdByCode(newRoleCode),
    });

    return data || [];
  }

  /**
   * 실시간 SOD 모니터링
   */
  async monitorSODCompliance(): Promise<SODComplianceReport> {
    const violations = await this.detectSODViolations();
    const totalUsers = await this.getTotalActiveUsers();
    const riskScore = this.calculateOrganizationSODRisk(violations);

    return {
      totalUsers,
      violatingUsers: violations.length,
      complianceRate: 1 - violations.length / totalUsers,
      riskScore,
      violations: violations.map((v) => ({
        userId: v.userId,
        conflictingRoles: v.roles,
        severity: v.severity,
        detectedAt: v.detectedAt,
      })),
    };
  }

  /**
   * SOD 위반 탐지
   */
  private async detectSODViolations(): Promise<any[]> {
    const { data } = await supabase
      .from("auth_user_roles")
      .select(
        `
        user_id,
        role:auth_roles(role_code, role_name)
      `
      )
      .eq("is_active", true);

    // 사용자별로 그룹화하여 SOD 검증
    const userRoles = new Map<string, any[]>();
    data?.forEach((ur) => {
      if (!userRoles.has(ur.user_id)) {
        userRoles.set(ur.user_id, []);
      }
      userRoles.get(ur.user_id)!.push(ur.role);
    });

    const violations: any[] = [];
    for (const [userId, roles] of userRoles.entries()) {
      const userViolations = await this.checkUserSODViolations(userId, roles);
      if (userViolations.length > 0) {
        violations.push({
          userId,
          roles: roles.map((r) => r.role_code),
          severity: userViolations[0].separation_type,
          detectedAt: new Date(),
        });
      }
    }

    return violations;
  }
}

export const sodEngine = new SODEngineService();
```

### 3. 메뉴 필터링 엔진 (Menu Filtering Engine)

```typescript
// lib/authority/menu-engine.service.ts

interface MenuItem {
  id: string;
  menu_code: string;
  menu_name_ko: string;
  menu_name_en: string;
  icon: string;
  url: string;
  parent_menu_id: string | null;
  menu_type: "MENU" | "MENU_GROUP" | "EXTERNAL_LINK";
  status: "ACTIVE" | "DEVELOPMENT" | "DEPRECATED";
  children?: MenuItem[];
}

class MenuEngineService {
  /**
   * 사용자 권한에 따른 메뉴 필터링
   */
  async getUserMenus(userId: string): Promise<MenuItem[]> {
    // 1. 사용자 역할 조회
    const userRoles = await this.getUserRoles(userId);

    // 2. 전체 메뉴 조회
    const { data: allMenus } = await supabase
      .from("auth_menus")
      .select("*")
      .eq("is_active", true)
      .order("sort_order");

    if (!allMenus) return [];

    // 3. 메뉴별 권한 확인
    const accessibleMenus: MenuItem[] = [];
    for (const menu of allMenus) {
      const hasAccess = await this.checkMenuAccess(menu.id, userRoles);
      if (hasAccess) {
        accessibleMenus.push(menu);
      }
    }

    // 4. 계층 구조 구축
    return this.buildMenuTree(accessibleMenus);
  }

  /**
   * 메뉴 접근 권한 확인
   */
  private async checkMenuAccess(
    menuId: string,
    userRoles: UserRole[]
  ): Promise<boolean> {
    const { data: menuPermissions } = await supabase
      .from("auth_menu_permissions")
      .select(
        `
        permission_mode,
        role_id,
        object_id,
        action_id
      `
      )
      .eq("menu_id", menuId);

    if (!menuPermissions || menuPermissions.length === 0) {
      // 권한 설정이 없으면 모두 접근 가능
      return true;
    }

    // 역할 기반 권한 확인
    const roleBasedAccess = menuPermissions.some(
      (mp) => mp.role_id && userRoles.some((ur) => ur.id === mp.role_id)
    );

    // 객체-작업 기반 권한 확인
    const permissionBasedAccess = await this.checkMenuPermissions(
      menuPermissions,
      userRoles
    );

    // permission_mode에 따라 ANY 또는 ALL 검증
    const mode = menuPermissions[0]?.permission_mode || "ANY";
    return mode === "ANY"
      ? roleBasedAccess || permissionBasedAccess
      : roleBasedAccess && permissionBasedAccess;
  }

  /**
   * 메뉴 트리 구축
   */
  private buildMenuTree(menus: MenuItem[]): MenuItem[] {
    const menuMap = new Map<string, MenuItem>();
    const rootMenus: MenuItem[] = [];

    // 1. 맵 생성
    menus.forEach((menu) => {
      menuMap.set(menu.id, { ...menu, children: [] });
    });

    // 2. 계층 구조 구축
    menus.forEach((menu) => {
      const menuItem = menuMap.get(menu.id)!;
      if (menu.parent_menu_id) {
        const parent = menuMap.get(menu.parent_menu_id);
        if (parent) {
          parent.children!.push(menuItem);
        }
      } else {
        rootMenus.push(menuItem);
      }
    });

    // 3. 하위 메뉴가 없는 메뉴 그룹 제거
    return this.filterEmptyMenuGroups(rootMenus);
  }

  /**
   * 빈 메뉴 그룹 제거
   */
  private filterEmptyMenuGroups(menus: MenuItem[]): MenuItem[] {
    return menus.filter((menu) => {
      if (menu.menu_type === "MENU_GROUP") {
        menu.children = this.filterEmptyMenuGroups(menu.children || []);
        return menu.children.length > 0;
      }
      return true;
    });
  }
}

export const menuEngine = new MenuEngineService();
```

### 4. 감사 로깅 엔진 (Audit Logging Engine)

```typescript
// lib/authority/audit-engine.service.ts

interface PermissionAuditData {
  requestId: string;
  userId: string;
  userRoles: string[];
  domain: string;
  resource: string;
  action: string;
  result: "GRANTED" | "DENIED" | "ERROR";
  denialReason?: string;
  context?: any;
  processingTimeMs: number;
}

interface AuditChangeData {
  changeType: string;
  targetType: string;
  targetId: string;
  oldData?: any;
  newData?: any;
  changedBy: string;
  changeReason: string;
  businessJustification?: string;
}

class AuditEngineService {
  private logQueue: any[] = [];
  private batchSize = 100;
  private flushInterval = 5000; // 5초

  constructor() {
    this.startBatchProcessor();
  }

  /**
   * 권한 검증 로그 기록
   */
  async logPermissionCheck(data: PermissionAuditData): Promise<void> {
    const logEntry = {
      request_id: data.requestId,
      user_id: data.userId,
      user_roles: data.userRoles,
      domain: data.domain,
      object_code: data.resource,
      action_code: data.action,
      result: data.result,
      denial_reason: data.denialReason,
      processing_time_ms: data.processingTimeMs,
      context: data.context,
      risk_score: this.calculateRiskScore(data),
      anomaly_flags: await this.detectAnomalies(data),
      created_at: new Date(),
    };

    this.logQueue.push({ table: "auth_permission_logs", data: logEntry });

    if (this.logQueue.length >= this.batchSize) {
      await this.flushLogs();
    }
  }

  /**
   * 권한 변경 감사 로그 기록
   */
  async logAuditChange(data: AuditChangeData): Promise<void> {
    const changeDelta = this.calculateChangeDelta(data.oldData, data.newData);

    const { error } = await supabase.from("auth_audit_logs").insert({
      change_type: data.changeType,
      target_type: data.targetType,
      target_id: data.targetId,
      old_data: data.oldData,
      new_data: data.newData,
      change_delta: changeDelta,
      changed_by: data.changedBy,
      change_reason: data.changeReason,
      business_justification: data.businessJustification,
      created_at: new Date(),
    });

    if (error) {
      console.error("Audit log error:", error);
    }
  }

  /**
   * 리스크 점수 계산
   */
  private calculateRiskScore(data: PermissionAuditData): number {
    let score = 0;

    // 거부된 요청
    if (data.result === "DENIED") {
      score += 20;
    }

    // 고위험 도메인
    const highRiskDomains = ["SEC", "VCH", "CRD"];
    if (highRiskDomains.includes(data.domain)) {
      score += 15;
    }

    // 비정상 시간대 (업무 시간 외)
    const hour = new Date().getHours();
    if (hour < 8 || hour > 18) {
      score += 10;
    }

    // 관리자 작업
    if (data.action === "admin" || data.action === "delete") {
      score += 15;
    }

    return Math.min(score, 100);
  }

  /**
   * 이상 행위 탐지
   */
  private async detectAnomalies(data: PermissionAuditData): Promise<any> {
    const anomalies: any = {};

    // 1. 반복적인 거부 (5분 내 5회 이상)
    if (data.result === "DENIED") {
      const recentDenials = await this.getRecentDenials(data.userId, 5);
      if (recentDenials >= 5) {
        anomalies.repeated_denial = {
          count: recentDenials,
          severity: "HIGH",
        };
      }
    }

    // 2. 비정상 시간대 접근
    const hour = new Date().getHours();
    if (hour < 6 || hour > 22) {
      anomalies.unusual_time = {
        hour,
        severity: "MEDIUM",
      };
    }

    // 3. 권한 상승 시도
    if (
      data.result === "DENIED" &&
      data.denialReason === "INSUFFICIENT_PERMISSIONS"
    ) {
      anomalies.privilege_escalation = {
        attempted_action: data.action,
        severity: "HIGH",
      };
    }

    return Object.keys(anomalies).length > 0 ? anomalies : null;
  }

  /**
   * 배치 로그 처리
   */
  private startBatchProcessor(): void {
    setInterval(async () => {
      if (this.logQueue.length > 0) {
        await this.flushLogs();
      }
    }, this.flushInterval);
  }

  /**
   * 로그 플러시
   */
  private async flushLogs(): Promise<void> {
    if (this.logQueue.length === 0) return;

    const logsToFlush = this.logQueue.splice(0, this.batchSize);
    const permissionLogs = logsToFlush
      .filter((l) => l.table === "auth_permission_logs")
      .map((l) => l.data);

    if (permissionLogs.length > 0) {
      const { error } = await supabase
        .from("auth_permission_logs")
        .insert(permissionLogs);

      if (error) {
        console.error("Batch log insert error:", error);
        // 실패한 로그는 다시 큐에 추가
        this.logQueue.unshift(...logsToFlush);
      }
    }
  }

  /**
   * 변경 델타 계산
   */
  private calculateChangeDelta(oldData: any, newData: any): any {
    if (!oldData || !newData) return null;

    const delta: any = {};
    const allKeys = new Set([...Object.keys(oldData), ...Object.keys(newData)]);

    for (const key of allKeys) {
      if (JSON.stringify(oldData[key]) !== JSON.stringify(newData[key])) {
        delta[key] = {
          old: oldData[key],
          new: newData[key],
        };
      }
    }

    return delta;
  }
}

export const auditEngine = new AuditEngineService();
```

## 데이터 모델

### TypeScript 인터페이스

```typescript
// types/authority.ts

export interface Role {
  id: string;
  role_code: string;
  role_name: string;
  role_description?: string;
  role_type: "SYSTEM" | "BUSINESS";
  sod_group:
    | "VIEWER"
    | "PREPARER"
    | "CONTROLLER"
    | "APPROVER"
    | "ACCOUNTANT"
    | "ADMIN"
    | "AUDITOR"
    | "PROJECT";
  parent_role_id?: string;
  role_level: number;
  role_path: string;
  domain_scope: {
    domains: string[];
    access_type: "read_only" | "read_write" | "full_control";
  };
  organization_scope: "GLOBAL" | "COMPANY" | "DEPARTMENT" | "PROJECT" | "SELF";
  max_session_hours: number;
  require_mfa: boolean;
  ip_restrictions?: {
    allowed_networks?: string[];
    blocked_countries?: string[];
  };
  time_restrictions?: {
    business_hours?: boolean;
    allowed_days?: number[];
  };
  is_system_role: boolean;
  is_active: boolean;
  created_at: Date;
  updated_at: Date;
}

export interface UserRole {
  id: string;
  user_id: string;
  role_id: string;
  granted_by: string;
  granted_at: Date;
  expires_at?: Date;
  assignment_reason: string;
  scope_restrictions?: {
    organization_ids?: string[];
    department_ids?: string[];
    project_codes?: string[];
    data_filters?: Record<string, any>;
  };
  conditions?: any;
  is_active: boolean;
  is_emergency_grant: boolean;
  auto_revoke_at?: Date;
  approval_status: "PENDING" | "APPROVED" | "REJECTED" | "EXPIRED";
  approved_by?: string;
  approved_at?: Date;
}

export interface PermissionObject {
  id: string;
  object_code: string;
  object_name: string;
  object_description?: string;
  domain:
    | "ORG"
    | "BUD"
    | "VCH"
    | "CRD"
    | "CMN"
    | "SEC"
    | "DOC"
    | "REF"
    | "REPORT";
  object_type: "API" | "SCREEN" | "DATA" | "FUNCTION" | "REPORT";
  module_name: string;
  parent_object_id?: string;
  object_level: number;
  object_path: string;
  security_classification:
    | "PUBLIC"
    | "INTERNAL"
    | "CONFIDENTIAL"
    | "RESTRICTED";
  pii_level: "NONE" | "LOW" | "MEDIUM" | "HIGH";
  is_active: boolean;
}

export interface PermissionAction {
  id: string;
  object_id: string;
  action_code: string;
  action_name: string;
  action_description?: string;
  action_type: "read" | "write" | "delete" | "approve" | "execute" | "admin";
  risk_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  rate_limit_per_hour: number;
  requires_approval: boolean;
  requires_mfa: boolean;
  audit_level: "NONE" | "BASIC" | "DETAILED" | "FULL";
  is_active: boolean;
}

export interface RolePermission {
  id: string;
  role_id: string;
  object_id: string;
  action_id: string;
  permission_conditions?: {
    data_scope?: string;
    time_restrictions?: any;
    approval_required?: boolean;
    delegation_allowed?: boolean;
  };
  rate_limit_override?: number;
  max_records_per_query?: number;
  inherited_from_parent: boolean;
  can_delegate: boolean;
}

export interface SODRule {
  id: string;
  role1_id: string;
  role2_id: string;
  separation_type: "CRITICAL" | "WARNING" | "INFORMATIONAL";
  violation_reason: string;
  business_justification?: string;
  auto_block: boolean;
  require_approval: boolean;
  max_override_duration: string;
  exception_conditions?: any;
  emergency_override: boolean;
  is_active: boolean;
}

export interface Menu {
  id: string;
  menu_code: string;
  menu_name_ko: string;
  menu_name_en: string;
  icon: string;
  url: string;
  parent_menu_id?: string;
  menu_level: number;
  menu_path: string;
  sort_order: number;
  menu_type: "MENU" | "MENU_GROUP" | "EXTERNAL_LINK";
  status: "ACTIVE" | "DEVELOPMENT" | "DEPRECATED";
  is_active: boolean;
  children?: Menu[];
}
```

## 에러 처리

### 에러 코드 정의

```typescript
// lib/authority/error-codes.ts

export const authorityErrorCodes = {
  // 인증 오류
  AUTHENTICATION_REQUIRED: "AUTH_001",
  SESSION_EXPIRED: "AUTH_002",
  INVALID_SESSION: "AUTH_003",

  // 권한 오류
  INSUFFICIENT_PERMISSIONS: "PERM_001",
  ORGANIZATION_ACCESS_DENIED: "PERM_002",
  PROJECT_ACCESS_DENIED: "PERM_003",
  DATA_CLASSIFICATION_DENIED: "PERM_004",
  TIME_RESTRICTION_VIOLATED: "PERM_005",
  IP_RESTRICTION_VIOLATED: "PERM_006",
  RATE_LIMIT_EXCEEDED: "PERM_007",

  // SOD 오류
  SOD_VIOLATION: "SOD_001",
  MAX_ROLES_EXCEEDED: "SOD_002",
  CRITICAL_SOD_CONFLICT: "SOD_003",

  // 역할 관리 오류
  ROLE_NOT_FOUND: "ROLE_001",
  ROLE_CODE_DUPLICATE: "ROLE_002",
  SYSTEM_ROLE_IMMUTABLE: "ROLE_003",
  ROLE_HIERARCHY_CYCLE: "ROLE_004",

  // 메뉴 오류
  MENU_NOT_FOUND: "MENU_001",
  MENU_ACCESS_DENIED: "MENU_002",

  // 시스템 오류
  SYSTEM_ERROR: "SYS_001",
  DATABASE_ERROR: "SYS_002",
  CACHE_ERROR: "SYS_003",
} as const;

export class AuthorityError extends Error {
  constructor(
    message: string,
    public code: string,
    public statusCode: number = 500,
    public details?: any
  ) {
    super(message);
    this.name = "AuthorityError";
  }
}
```

### 에러 핸들러

```typescript
// lib/authority/error-handler.ts

import { NextResponse } from "next/server";
import { AuthorityError } from "./error-codes";

export function handleAuthorityError(error: unknown): NextResponse {
  if (error instanceof AuthorityError) {
    return NextResponse.json(
      {
        success: false,
        error: {
          message: error.message,
          code: error.code,
          details: error.details,
        },
      },
      { status: error.statusCode }
    );
  }

  console.error("Unexpected error:", error);
  return NextResponse.json(
    {
      success: false,
      error: {
        message: "시스템 오류가 발생했습니다",
        code: "SYS_001",
      },
    },
    { status: 500 }
  );
}
```

## 테스트 전략

### 1. 단위 테스트

```typescript
// __tests__/lib/authority/permission-engine.test.ts

describe("PermissionVerificationEngine", () => {
  describe("checkPermission", () => {
    it("should grant permission for valid user with correct role", async () => {
      const result = await permissionEngine.checkPermission({
        userId: "user-123",
        domain: "BUD",
        resource: "budget-plans",
        action: "read",
      });

      expect(result.granted).toBe(true);
      expect(result.reason).toBe("PERMISSION_GRANTED");
      expect(result.processingTimeMs).toBeLessThan(50);
    });

    it("should deny permission for insufficient permissions", async () => {
      const result = await permissionEngine.checkPermission({
        userId: "user-456",
        domain: "SEC",
        resource: "admin-panel",
        action: "admin",
      });

      expect(result.granted).toBe(false);
      expect(result.reason).toBe("INSUFFICIENT_PERMISSIONS");
    });

    it("should deny permission for organization scope violation", async () => {
      const result = await permissionEngine.checkPermission({
        userId: "user-789",
        domain: "ORG",
        resource: "employees",
        action: "read",
        context: {
          organizationId: "org-999",
        },
      });

      expect(result.granted).toBe(false);
      expect(result.reason).toBe("ORGANIZATION_ACCESS_DENIED");
    });

    it("should use cache for repeated requests", async () => {
      const request = {
        userId: "user-123",
        domain: "BUD",
        resource: "budget-plans",
        action: "read",
      };

      const result1 = await permissionEngine.checkPermission(request);
      const result2 = await permissionEngine.checkPermission(request);

      expect(result2.cachedResult).toBe(true);
      expect(result2.processingTimeMs).toBeLessThan(10);
    });
  });
});

describe("SODEngineService", () => {
  describe("validateRoleAssignment", () => {
    it("should block critical SOD violation", async () => {
      const result = await sodEngine.validateRoleAssignment(
        "user-with-preparer",
        "APPR_EXECUTIVE"
      );

      expect(result.valid).toBe(false);
      expect(result.violation).toBe("CRITICAL_SOD_VIOLATION");
    });

    it("should require approval for warning combination", async () => {
      const result = await sodEngine.validateRoleAssignment(
        "user-with-viewer",
        "BUD_PREPARER"
      );

      expect(result.valid).toBe(true);
      expect(result.requiresApproval).toBe(true);
    });

    it("should block max roles exceeded", async () => {
      const result = await sodEngine.validateRoleAssignment(
        "user-with-two-roles",
        "THIRD_ROLE"
      );

      expect(result.valid).toBe(false);
      expect(result.violation).toBe("MAX_ROLES_EXCEEDED");
    });
  });
});
```

### 2. 통합 테스트

```typescript
// __tests__/integration/authority-flow.test.ts

describe("Authority Module Integration", () => {
  it("should complete full role assignment flow", async () => {
    // 1. 역할 할당
    const assignResult = await assignRoleToUser({
      userId: "test-user",
      roleCode: "BUD_PREPARER",
      grantedBy: "admin-user",
      assignmentReason: "Test assignment",
    });

    expect(assignResult.success).toBe(true);

    // 2. 권한 검증
    const permResult = await permissionEngine.checkPermission({
      userId: "test-user",
      domain: "BUD",
      resource: "budget-plans",
      action: "write",
    });

    expect(permResult.granted).toBe(true);

    // 3. 메뉴 조회
    const menus = await menuEngine.getUserMenus("test-user");
    expect(menus.some((m) => m.menu_code === "budget-planning")).toBe(true);

    // 4. 감사 로그 확인
    const auditLogs = await getAuditLogs({
      targetType: "USER",
      targetId: "test-user",
      changeType: "ROLE_ASSIGN",
    });

    expect(auditLogs.length).toBeGreaterThan(0);
  });
});
```

### 3. 성능 테스트

```typescript
// __tests__/performance/permission-check.test.ts

describe("Permission Check Performance", () => {
  it("should handle 10,000 concurrent requests under 50ms average", async () => {
    const requests = Array.from({ length: 10000 }, (_, i) => ({
      userId: `user-${i % 100}`,
      domain: "BUD",
      resource: "budget-plans",
      action: "read",
    }));

    const startTime = performance.now();
    const results = await Promise.all(
      requests.map((req) => permissionEngine.checkPermission(req))
    );
    const endTime = performance.now();

    const avgTime = (endTime - startTime) / requests.length;
    expect(avgTime).toBeLessThan(50);

    const grantedCount = results.filter((r) => r.granted).length;
    expect(grantedCount).toBeGreaterThan(0);
  });
});
```

## 보안 고려사항

### 1. 데이터 암호화

- **전송 중 암호화**: HTTPS 강제 사용
- **저장 시 암호화**: 민감한 JSONB 필드 (scope_restrictions, permission_conditions) 암호화
- **세션 토큰**: HttpOnly, Secure 쿠키 사용

### 2. SQL 인젝션 방지

- Supabase 파라미터화된 쿼리 사용
- RLS (Row Level Security) 정책 적용
- 입력 검증 (Zod 스키마)

### 3. XSS 방지

- React의 자동 이스케이프 활용
- DOMPurify로 사용자 입력 정제
- CSP (Content Security Policy) 헤더 설정

### 4. CSRF 방지

- SameSite 쿠키 속성 사용
- CSRF 토큰 검증 (POST/PUT/DELETE 요청)

### 5. 레이트 리미팅

- 사용자별, 역할별 레이트 리미트 적용
- 429 Too Many Requests 응답
- 이상 행위 탐지 및 자동 차단

## 배포 전략

### 1. 데이터베이스 마이그레이션

```bash
# 1. 테이블 생성
supabase migration new create_authority_tables

# 2. 기본 데이터 시드
supabase migration new seed_authority_data

# 3. RLS 정책 적용
supabase migration new apply_authority_rls

# 4. 마이그레이션 실행
supabase db push
```

### 2. 단계별 배포

**Phase 1: 기본 RBAC (2주)**

- 역할 관리 테이블 및 API
- 사용자 역할 할당
- 기본 권한 검증

**Phase 2: SOD 및 메뉴 (2주)**

- SOD 매트릭스 및 검증
- 동적 메뉴 시스템
- 메뉴 권한 필터링

**Phase 3: 감사 및 정책 (1주)**

- 권한 감사 로깅
- 정책 관리
- 이상 행위 탐지

**Phase 4: UI 및 최적화 (2주)**

- 관리 UI 구현
- 성능 최적화
- 모니터링 대시보드

### 3. 롤백 계획

- 각 마이그레이션에 대한 롤백 스크립트 준비
- 데이터 백업 자동화
- 블루-그린 배포 전략

---

**작성일:** 2025-01-14  
**작성자:** Kiro AI Assistant  
**버전:** 1.0.0
