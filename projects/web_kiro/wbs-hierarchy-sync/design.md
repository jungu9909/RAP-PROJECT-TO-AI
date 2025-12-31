# Design Document

## Overview

본 설계는 SAP OData 서비스 `C_FINWBSELEMENTHIERARCHYNODE_SRV`를 활용하여 WBS(Work Breakdown Structure) 계층 노드를 Supabase로 동기화하고, 예산 시스템에서 활용할 수 있도록 하는 기능을 정의합니다.

### 핵심 설계 원칙

1. **읽기 전용 동기화**: SAP를 단일 진실 공급원(Single Source of Truth)으로 유지하며, Supabase는 읽기 전용 복제본으로 운영
2. **증분 동기화**: 전체 동기화 부담을 줄이기 위해 변경분만 동기화 - 현재 구성하지 않음.
3. **계층 구조 최적화**: 트리 구조 조회 성능을 위한 `level`, `is_leaf` 등 계산 필드 사전 저장
4. **다국어 지원**: 한국어/영어 등 다국어 텍스트를 별도 테이블로 관리
5. **캐싱 전략**: Redis를 활용한 트리 구조 캐싱으로 조회 성능 최적화

### 주요 컴포넌트

- **sapWbsHierarchyService**: SAP OData 호출 및 데이터 변환 담당
- **WBS Hierarchy API**: Next.js API 라우트 (`/api/masterdata/wbs-hierarchy`)
- **TreeTable UI**: 계층 구조 표시 컴포넌트 (읽기 전용)
- **Value Help Dialog**: WBS 선택 다이얼로그
- **Batch Sync Scheduler**: 일배치 동기화 스케줄러

## Architecture

### System Architecture Diagram

```mermaid
graph TB
    subgraph "SAP System"
        SAP[SAP OData Service<br/>C_FINWBSELEMENTHIERARCHYNODE_SRV]
    end

    subgraph "Next.js Application"
        Scheduler[Batch Scheduler]
        Service[sapWbsHierarchyService]
        API[WBS Hierarchy API<br/>/api/masterdata/wbs-hierarchy]
        Cache[Redis Cache]
    end

    subgraph "Frontend"
        TreeTable[TreeTable Component]
        ValueHelp[Value Help Dialog]
        BudgetPage[Budget Planning Page]
    end

    subgraph "Supabase"
        Master[wbs_hierarchy_master]
        Texts[wbs_hierarchy_texts]
        Logs[system_sync_logs]
    end

    Scheduler -->|Trigger| Service
    Service -->|Fetch| SAP
    Service -->|Transform & Upsert| Master
    Service -->|Store Texts| Texts
    Service -->|Log| Logs

    API -->|Query| Master
    API -->|Cache| Cache
    Cache -->|TTL 1h| API

    TreeTable -->|HTTP GET| API
    ValueHelp -->|Search| API
    BudgetPage -->|Use| TreeTable
    BudgetPage -->|Use| ValueHelp
```

### Data Flow

1. **동기화 플로우**
   - Scheduler → sapWbsHierarchyService → SAP OData → Transform → Supabase
   - 일배치 실행 (매일 새벽 2시)
   - 증분 동기화: 전날 변경분만 조회

2. **조회 플로우**
   - UI → API → Redis Cache (hit) → Response
   - UI → API → Redis Cache (miss) → Supabase → Build Tree → Cache → Response

3. **Value Help 플로우**
   - UI → Value Help Dialog → API (search) → Supabase → Flatten Tree → Response

## Components and Interfaces

### 1. sapWbsHierarchyService

**책임**: SAP OData 호출, 데이터 변환, Supabase 저장

**주요 메서드**:

```typescript
interface SapWbsHierarchyService {
  /**
   * SAP에서 WBS 계층 데이터 조회
   * @param options - 조회 옵션 (hierarchyId, lastSync, version)
   * @returns SAP WBS 노드 배열
   */
  fetchHierarchyFromSap(options: FetchOptions): Promise<SapWbsNode[]>;

  /**
   * SAP 데이터를 Supabase 형식으로 변환
   * @param sapNodes - SAP WBS 노드 배열
   * @returns 변환된 WBS 노드 배열
   */
  transformSapData(sapNodes: SapWbsNode[]): Promise<WbsHierarchyNode[]>;

  /**
   * Supabase에 WBS 데이터 저장 (upsert)
   * @param nodes - WBS 노드 배열
   * @returns 저장 결과
   */
  syncToSupabase(nodes: WbsHierarchyNode[]): Promise<SyncResult>;

  /**
   * 트리 구조 빌드 (UI 전달용)
   * @param filters - 필터 조건 (companyCode, controllingArea)
   * @returns 트리 구조 노드 배열
   */
  buildTree(filters: TreeFilters): Promise<WbsTreeNode[]>;

  /**
   * 증분 동기화 실행
   * @param lastSyncTime - 마지막 동기화 시간
   * @returns 동기화 결과
   */
  performIncrementalSync(lastSyncTime: Date): Promise<SyncResult>;
}
```

**인터페이스 정의**:

```typescript
interface SapWbsNode {
  WBSElementHierarchy: string;
  HierarchyNode: string;
  ParentNode: string | null;
  WBSElement: string | null;
  WBSElementExternalId: string | null;
  NodeType: string;
  ValidityStartDate: string;
  ValidityEndDate: string;
  LastChangeDateTime: string;
  toText?: SapWbsNodeText[];
}

interface SapWbsNodeText {
  Language: string;
  HierarchyNodeText: string;
}

interface WbsHierarchyNode {
  id: string;
  sap_hierarchy_id: string;
  hierarchy_node: string;
  parent_node: string | null;
  wbs_element: string | null;
  wbs_element_external_id: string | null;
  node_type: string;
  validity_start_date: string;
  validity_end_date: string;
  language: string;
  hierarchy_node_text: string;
  level: number;
  is_leaf: boolean;
  sync_version: string;
  is_active: boolean;
}

interface WbsTreeNode {
  nodeId: string;
  parentId: string | null;
  code: string;
  name: string;
  path: string[];
  level: number;
  isLeaf: boolean;
  children: WbsTreeNode[];
}

interface SyncResult {
  success: boolean;
  totalCount: number;
  insertedCount: number;
  updatedCount: number;
  deactivatedCount: number;
  errors: SyncError[];
  syncVersion: string;
  duration: number;
}
```

### 2. WBS Hierarchy API

**엔드포인트**: `GET /api/masterdata/wbs-hierarchy`

**쿼리 파라미터**:

- `$top`: 페이지 크기 (기본값: 1000)
- `$skip`: 건너뛸 레코드 수
- `$filter`: OData 필터 (예: `nodeType eq 'N'`)
- `companyCode`: 회사 코드 필터
- `controllingArea`: 관리 영역 필터
- `includeInactive`: 비활성 노드 포함 여부 (기본값: false)

**응답 형식**:

```typescript
interface WbsHierarchyApiResponse {
  data: WbsTreeNode[];
  totalCount: number;
  lastSyncTime: string;
  hasNextPage: boolean;
  syncVersion: string;
}
```

**엔드포인트**: `GET /api/masterdata/wbs-hierarchy/value-help`

**쿼리 파라미터**:

- `term`: 검색어 (WBS 코드, 이름, 경로에서 검색)
- `$top`: 페이지 크기 (기본값: 50)
- `$skip`: 건너뛸 레코드 수
- `onlyLeaf`: 말단 노드만 반환 (기본값: true)

**응답 형식**:

```typescript
interface WbsValueHelpResponse {
  items: WbsValueHelpItem[];
  totalCount: number;
  hasNextPage: boolean;
}

interface WbsValueHelpItem {
  nodeId: string;
  code: string;
  name: string;
  path: string; // "PJT-1001 > 공사 > 하부공정"
  level: number;
  isLeaf: boolean;
  isActive: boolean;
  validityEndDate: string;
}
```

### 3. TreeTable Component Integration

**컴포넌트**: `components/tables/TreeTable.tsx` (기존 컴포넌트 활용)

**Props 설정**:

```typescript
<TreeTable
  data={wbsHierarchyData}
  columns={wbsColumns}
  treeOptions={{
    idField: "nodeId",
    parentIdField: "parentId",
    levelField: "level",
    codeField: "code",
    defaultExpanded: false,
    defaultExpandLevel: 2, // 레벨 2까지 기본 확장
  }}
  readOnly={true} // 읽기 전용 모드
  hideCheckboxColumn={true}
  hideActionColumn={true}
  hideActionButtons={true}
  enablePagination={false}
  enableInfiniteScroll={true}
  onDataReload={handleRefresh}
/>
```

**컬럼 정의**:

```typescript
const wbsColumns: ColumnDef<WbsTreeNode>[] = [
  {
    id: "code",
    accessorKey: "code",
    header: "WBS 코드",
    size: 200,
  },
  {
    id: "name",
    accessorKey: "name",
    header: "WBS 명칭",
    size: 300,
  },
  {
    id: "nodeType",
    accessorKey: "nodeType",
    header: "노드 유형",
    size: 100,
    cell: ({ getValue }) => {
      const type = getValue() as string;
      return type === "N" ? "집계" : "단위";
    },
  },
  {
    id: "validityEndDate",
    accessorKey: "validityEndDate",
    header: "유효기간",
    size: 120,
    cell: ({ getValue }) => {
      const date = getValue() as string;
      return formatDate(date);
    },
  },
  {
    id: "isActive",
    accessorKey: "isActive",
    header: "상태",
    size: 80,
    cell: ({ getValue }) => {
      const isActive = getValue() as boolean;
      return (
        <Badge variant={isActive ? "outline" : "secondary"}>
          {isActive ? "활성" : "비활성"}
        </Badge>
      );
    },
  },
];
```

### 4. Value Help Dialog

**컴포넌트**: `components/value-help/WbsHierarchyValueHelp.tsx` (신규 생성)

**Props**:

```typescript
interface WbsHierarchyValueHelpProps {
  open: boolean;
  onClose: () => void;
  onSelect: (selectedItems: WbsValueHelpItem[]) => void;
  multiSelect?: boolean;
  initialValue?: string;
  filterOptions?: {
    companyCode?: string;
    controllingArea?: string;
    onlyLeaf?: boolean;
  };
}
```

**기능**:

- 검색어 입력 시 실시간 검색 (debounce 300ms)
- 계층 경로 표시 (예: "PJT-1001 > 공사 > 하부공정")
- 집계용 노드 선택 불가 표시
- 유효기간 경과 노드 경고 표시
- 페이지네이션 지원 (50건씩)

## Data Models

### Supabase Schema

#### wbs_hierarchy_master 테이블

```sql
CREATE TABLE wbs_hierarchy_master (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  sap_hierarchy_id VARCHAR(20) NOT NULL,
  hierarchy_node VARCHAR(50) NOT NULL,
  parent_node VARCHAR(50),
  wbs_element VARCHAR(24),
  wbs_element_external_id VARCHAR(24),
  node_type VARCHAR(10) NOT NULL,
  validity_start_date DATE NOT NULL,
  validity_end_date DATE NOT NULL DEFAULT '9999-12-31',
  language VARCHAR(2) DEFAULT 'KO',
  hierarchy_node_text VARCHAR(200),
  level INTEGER NOT NULL,
  is_leaf BOOLEAN DEFAULT false,
  sync_version VARCHAR(50) NOT NULL,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),

  CONSTRAINT wbs_hierarchy_master_unique
    UNIQUE (hierarchy_node, validity_end_date)
);

-- 인덱스
CREATE INDEX idx_wbs_hierarchy_node ON wbs_hierarchy_master(hierarchy_node);
CREATE INDEX idx_wbs_parent_node ON wbs_hierarchy_master(parent_node);
CREATE INDEX idx_wbs_element ON wbs_hierarchy_master(wbs_element);
CREATE INDEX idx_wbs_is_active ON wbs_hierarchy_master(is_active);
CREATE INDEX idx_wbs_sap_hierarchy_id ON wbs_hierarchy_master(sap_hierarchy_id);
CREATE INDEX idx_wbs_validity_dates ON wbs_hierarchy_master(validity_start_date, validity_end_date);

-- 전문 검색 인덱스
CREATE INDEX idx_wbs_text_search ON wbs_hierarchy_master
  USING gin(to_tsvector('simple', hierarchy_node_text || ' ' || wbs_element));
```

#### wbs_hierarchy_texts 테이블 (다국어 지원)

```sql
CREATE TABLE wbs_hierarchy_texts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  hierarchy_node VARCHAR(50) NOT NULL,
  language VARCHAR(2) NOT NULL,
  hierarchy_node_text VARCHAR(200) NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),

  CONSTRAINT wbs_hierarchy_texts_unique
    UNIQUE (hierarchy_node, language),

  CONSTRAINT fk_wbs_hierarchy_node
    FOREIGN KEY (hierarchy_node)
    REFERENCES wbs_hierarchy_master(hierarchy_node)
    ON DELETE CASCADE
);

CREATE INDEX idx_wbs_texts_node ON wbs_hierarchy_texts(hierarchy_node);
CREATE INDEX idx_wbs_texts_language ON wbs_hierarchy_texts(language);
```

#### system_sync_logs 테이블 (동기화 로그)

```sql
CREATE TABLE IF NOT EXISTS system_sync_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  sync_type VARCHAR(50) NOT NULL, -- 'WBS_HIERARCHY'
  sync_version VARCHAR(50) NOT NULL,
  sap_hierarchy_id VARCHAR(20),
  total_count INTEGER DEFAULT 0,
  inserted_count INTEGER DEFAULT 0,
  updated_count INTEGER DEFAULT 0,
  deactivated_count INTEGER DEFAULT 0,
  failed_count INTEGER DEFAULT 0,
  duration_ms INTEGER,
  status VARCHAR(20) NOT NULL, -- 'SUCCESS', 'PARTIAL', 'FAILED'
  error_message TEXT,
  error_stack TEXT,
  started_at TIMESTAMPTZ NOT NULL,
  completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_sync_logs_type ON system_sync_logs(sync_type);
CREATE INDEX idx_sync_logs_status ON system_sync_logs(status);
CREATE INDEX idx_sync_logs_started_at ON system_sync_logs(started_at);
```

### 동기화 전략 (수동 실행)

배치 스케줄러와 증분 동기화는 구현하지 않습니다. 대신 관리자가 필요 시 수동으로 동기화를 실행할 수 있는 UI를 제공합니다.

**수동 동기화 버튼**:

- 위치: WBS 계층 관리 페이지 상단
- 기능: "SAP 동기화" 버튼 클릭 시 전체 데이터 동기화 실행
- 상태 표시: 동기화 진행 중 프로그레스 바 표시
- 완료 알림: 동기화 완료 시 성공/실패 건수 토스트 메시지

## Error Handling

### 동기화 오류 처리

1. **SAP 연결 오류**
   - 오류 메시지: "SAP 시스템에 연결할 수 없습니다."
   - 처리: 재시도 없이 즉시 실패 처리, 로그 기록

2. **데이터 변환 오류**
   - 오류 메시지: "SAP 데이터 변환 중 오류가 발생했습니다."
   - 처리: 해당 레코드 건너뛰고 계속 진행, 실패 건수 집계

3. **Supabase 저장 오류**
   - 오류 메시지: "데이터베이스 저장 중 오류가 발생했습니다."
   - 처리: 트랜잭션 롤백, 전체 동기화 실패 처리

4. **순환 참조 감지**
   - 오류 메시지: "계층 구조에 순환 참조가 감지되었습니다."
   - 처리: 해당 노드 제외, 경고 로그 기록

### API 오류 처리

```typescript
interface ApiErrorResponse {
  error: {
    code: string;
    message: string;
    details?: any;
  };
}

// 오류 코드
enum WbsErrorCode {
  SAP_CONNECTION_ERROR = "SAP_CONNECTION_ERROR",
  DATA_TRANSFORM_ERROR = "DATA_TRANSFORM_ERROR",
  DATABASE_ERROR = "DATABASE_ERROR",
  CIRCULAR_REFERENCE = "CIRCULAR_REFERENCE",
  INVALID_HIERARCHY = "INVALID_HIERARCHY",
  NOT_FOUND = "NOT_FOUND",
}
```

### UI 오류 처리

- **로딩 실패**: 스켈레톤 UI 대신 오류 메시지와 재시도 버튼 표시
- **검색 실패**: 검색 결과 영역에 오류 메시지 표시
- **동기화 실패**: 상세 오류 메시지와 함께 로그 다운로드 버튼 제공

## Testing Strategy

### Unit Tests

1. **sapWbsHierarchyService 테스트**
   - SAP 데이터 변환 로직 테스트
   - 트리 구조 빌드 로직 테스트
   - 순환 참조 감지 테스트
   - level, is_leaf 계산 로직 테스트

2. **API 라우트 테스트**
   - 쿼리 파라미터 파싱 테스트
   - 필터링 로직 테스트
   - 페이지네이션 테스트
   - 오류 응답 테스트

3. **트리 헬퍼 함수 테스트**
   - buildTree 함수 테스트
   - flattenTree 함수 테스트
   - getCodePath 함수 테스트

### Integration Tests

1. **SAP 연동 테스트**
   - SAP OData 서비스 호출 테스트 (Mock 사용)
   - 데이터 변환 및 저장 플로우 테스트

2. **API 엔드포인트 테스트**
   - GET /api/masterdata/wbs-hierarchy 테스트
   - GET /api/masterdata/wbs-hierarchy/value-help 테스트
   - 캐싱 동작 테스트

3. **UI 컴포넌트 테스트**
   - TreeTable 렌더링 테스트
   - Value Help Dialog 검색 테스트
   - 동기화 버튼 동작 테스트

### E2E Tests (선택적)

1. **동기화 플로우**
   - 관리자가 동기화 버튼 클릭 → SAP 데이터 조회 → Supabase 저장 → 성공 메시지 표시

2. **조회 플로우**
   - WBS 계층 페이지 접근 → 트리 구조 표시 → 노드 확장/축소

3. **Value Help 플로우**
   - 예산 편성 페이지 → WBS 선택 버튼 클릭 → Value Help 다이얼로그 → 검색 → 선택 → 값 반영

## Performance Considerations

### 캐싱 전략

1. **Redis 캐싱**
   - 키: `wbs:tree:{companyCode}:{controllingArea}`
   - TTL: 1시간
   - 캐시 무효화: 동기화 완료 시 자동 삭제

2. **브라우저 캐싱**
   - API 응답에 `Cache-Control: public, max-age=3600` 헤더 추가
   - ETag 지원으로 조건부 요청 최적화

### 데이터베이스 최적화

1. **인덱스 전략**
   - 조회 쿼리에 사용되는 모든 컬럼에 인덱스 생성
   - 복합 인덱스: (sap_hierarchy_id, is_active, level)

2. **쿼리 최적화**
   - 트리 구조 조회 시 재귀 CTE 사용
   - 페이지네이션으로 대량 데이터 조회 부담 감소

3. **배치 처리**
   - Supabase upsert 시 1000건씩 배치 처리
   - 트랜잭션 크기 제한으로 메모리 사용량 최적화

### 프론트엔드 최적화

1. **가상 스크롤링**
   - TreeTable에서 대량 노드 렌더링 시 가상 스크롤링 적용
   - 화면에 보이는 노드만 렌더링

2. **지연 로딩**
   - 트리 노드 확장 시 하위 노드를 필요할 때만 로드
   - 초기 로딩 시 레벨 2까지만 로드

3. **메모이제이션**
   - 트리 구조 계산 결과를 useMemo로 캐싱
   - 컬럼 정의를 useMemo로 캐싱

## Security Considerations

1. **인증 및 권한**
   - WBS 동기화 기능은 관리자 권한만 접근 가능
   - API 엔드포인트에 인증 미들웨어 적용

2. **입력 검증**
   - 쿼리 파라미터 검증 (Zod 스키마 사용)
   - SQL Injection 방지 (Supabase 파라미터화된 쿼리 사용)

3. **오류 메시지**
   - 프로덕션 환경에서 상세 오류 스택 노출 금지
   - 사용자에게는 일반적인 오류 메시지만 표시

## Deployment Considerations

1. **데이터베이스 마이그레이션**
   - Supabase 마이그레이션 스크립트 작성
   - 인덱스 생성 시간 고려 (대량 데이터 시 시간 소요)

2. **환경 변수**
   - SAP OData 서비스 URL 및 인증 정보
   - Redis 연결 정보
   - 동기화 설정 (페이지 크기, 타임아웃 등)

3. **모니터링**
   - 동기화 성공/실패 로그 모니터링
   - API 응답 시간 모니터링
   - 캐시 히트율 모니터링
