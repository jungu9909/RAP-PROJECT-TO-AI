# Requirements Document

## Introduction

이 문서는 SAP OData 서비스 `C_FINWBSELEMENTHIERARCHYNODE_SRV`를 활용한 WBS(Work Breakdown Structure) 계층 노드 동기화 및 활용 기능에 대한 요구사항을 정의합니다.

WBS 계층 구조는 프로젝트성 예산 관리의 핵심 마스터 데이터로, SAP에서 관리되는 재무 WBS 계층을 Supabase로 동기화하여 예산 편성, 분석, 가용성 검증 등에 활용합니다. 본 기능은 **읽기 전용 동기화**로 구현되며, SAP를 단일 진실 공급원(Single Source of Truth)으로 유지합니다.

## Requirements

### Requirement 1: SAP WBS 계층 데이터 동기화

**User Story:** 시스템 관리자로서, SAP의 WBS 계층 구조를 자동으로 동기화하여 최신 프로젝트 구조를 예산 시스템에서 활용하고 싶습니다.

#### Acceptance Criteria

1. WHEN 일배치 스케줄러가 실행되면 THEN 시스템은 SAP OData 서비스 `C_FINWBSELEMENTHIERARCHYNODE_SRV`에서 WBS 계층 데이터를 조회해야 합니다.
2. WHEN SAP 데이터를 조회할 때 THEN 시스템은 `C_FinWbsElementHierarchyNode`(구조 정보)와 `C_FinWbsElementHierarchyNodeT`(언어별 텍스트)를 함께 조회해야 합니다.
3. WHEN 최초 동기화를 수행할 때 THEN 시스템은 전체 WBS 계층 데이터를 페이지네이션(최대 1000건)으로 조회하여 적재해야 합니다.
4. WHEN 증분 동기화를 수행할 때 THEN 시스템은 `ValidityStartDate`/`ValidityEndDate`와 `LastChangeDateTime` 기반으로 변경분만 조회해야 합니다.
5. WHEN 동기화가 완료되면 THEN 시스템은 `sync_version`으로 스냅샷을 관리하고 마지막 동기화 시간을 기록해야 합니다.
6. WHEN 동기화 중 오류가 발생하면 THEN 시스템은 재시도 큐에 등록하고 마지막 성공 버전으로 롤백할 수 있어야 합니다.
7. WHEN 유효기간이 만료된 노드(`ValidityEndDate < today`)를 발견하면 THEN 시스템은 `is_active=false`로 처리해야 합니다.

### Requirement 2: WBS 계층 마스터 데이터 저장

**User Story:** 개발자로서, WBS 계층 데이터를 효율적으로 저장하고 조회할 수 있는 데이터베이스 구조를 원합니다.

#### Acceptance Criteria

1. WHEN WBS 계층 데이터를 저장할 때 THEN 시스템은 `wbs_hierarchy_master` 테이블에 다음 필드를 포함해야 합니다: `id`, `sap_hierarchy_id`, `hierarchy_node`, `parent_node`, `wbs_element_external_id`, `wbs_element`, `node_type`, `validity_start_date`, `validity_end_date`, `language`, `hierarchy_node_text`, `level`, `is_leaf`, `sync_version`, `is_active`, `created_at`, `updated_at`.
2. WHEN 계층 구조를 저장할 때 THEN 시스템은 `level`(계층 깊이)과 `is_leaf`(하위 노드 존재 여부)를 자동 계산하여 저장해야 합니다.
3. WHEN 다국어 텍스트를 저장할 때 THEN 시스템은 `wbs_hierarchy_texts` 보조 테이블에 `hierarchy_node`+`language` 복합키로 저장해야 합니다.
4. WHEN 데이터를 upsert할 때 THEN 시스템은 `hierarchy_node`와 `validity_end_date`를 키로 사용하여 중복을 방지해야 합니다.
5. WHEN 예산 계획 항목과 연계할 때 THEN 시스템은 `bud_planning_items_master`의 `wbs_element`, `wbs_element_description` 컬럼과 1:1 매핑을 지원해야 합니다.

### Requirement 3: WBS 계층 조회 API 제공

**User Story:** 프론트엔드 개발자로서, WBS 계층 데이터를 트리 구조로 조회할 수 있는 API가 필요합니다.

#### Acceptance Criteria

1. WHEN `/api/masterdata/wbs-hierarchy` 엔드포인트를 호출하면 THEN 시스템은 WBS 계층 데이터를 트리 구조로 반환해야 합니다.
2. WHEN API를 호출할 때 THEN 시스템은 OData 호환 쿼리 파라미터(`$top`, `$skip`, `$filter`)를 지원해야 합니다.
3. WHEN 트리 데이터를 반환할 때 THEN 시스템은 다음 구조를 포함해야 합니다: `nodeId`, `parentId`, `code`, `name`, `path`, `level`, `isLeaf`, `children`.
4. WHEN 대량 데이터를 조회할 때 THEN 시스템은 Redis 또는 Supabase 뷰를 이용해 최상위 트리를 프리로드하여 성능을 최적화해야 합니다.
5. WHEN API 응답을 반환할 때 THEN 시스템은 `data`, `totalCount`, `lastSyncTime`, `hasNextPage`를 포함해야 합니다.

### Requirement 4: Value Help 기능 제공

**User Story:** 예산 담당자로서, 예산 편성 시 WBS 요소를 쉽게 검색하고 선택할 수 있는 Value Help 기능이 필요합니다.

#### Acceptance Criteria

1. WHEN `/api/masterdata/wbs-hierarchy/value-help` 엔드포인트를 호출하면 THEN 시스템은 평탄화된 WBS 목록을 반환해야 합니다.
2. WHEN `term` 파라미터로 검색할 때 THEN 시스템은 WBS 코드, 이름, 경로에서 부분 일치 검색을 수행해야 합니다.
3. WHEN 검색 결과를 반환할 때 THEN 시스템은 노드 경로 문자열(예: "PJT-1001 > 공사 > 하부공정")을 함께 제공해야 합니다.
4. WHEN Value Help를 표시할 때 THEN 시스템은 `WBSElement`가 없는 집계용 노드는 선택 불가로 표시해야 합니다.
5. WHEN 유효기간이 경과한 노드를 발견하면 THEN 시스템은 경고 표시와 함께 선택을 제한해야 합니다.

### Requirement 5: 예산 화면 UI 통합 - 수행 하지 않습니다.

**User Story:** 예산 담당자로서, 예산 편성 화면에서 WBS 계층을 트리 형태로 보고 필터링할 수 있어야 합니다.

#### Acceptance Criteria

1. WHEN 예산 편성 화면을 열면 THEN 시스템은 TreeTable 컴포넌트를 사용하여 WBS 계층을 표시해야 합니다.
2. WHEN WBS 트리를 표시할 때 THEN 시스템은 읽기 전용 모드로 표시하고 편집을 방지해야 합니다.
3. WHEN 사용자가 노드를 클릭하면 THEN 시스템은 하위 노드를 확장/축소할 수 있어야 합니다.
4. WHEN 필터를 적용할 때 THEN 시스템은 WBS 코드, 이름, 프로젝트 유형으로 필터링을 지원해야 합니다.
5. WHEN 예산 항목에 WBS를 연결할 때 THEN 시스템은 Value Help 다이얼로그를 통해 선택할 수 있어야 합니다.
6. WHEN WBS 데이터가 동기화 중일 때 THEN 시스템은 로딩 상태를 표시하고 사용자 입력을 차단해야 합니다.

### Requirement 6: 동기화 모니터링 및 로깅 - 수행 하지 않습니다.

**User Story:** 시스템 관리자로서, WBS 동기화 상태를 모니터링하고 문제를 추적할 수 있어야 합니다.

#### Acceptance Criteria

1. WHEN 동기화가 실행되면 THEN 시스템은 `system_sync_logs` 테이블에 동기화 이력을 기록해야 합니다.
2. WHEN 동기화 로그를 기록할 때 THEN 시스템은 `sap_hierarchy_id`, 동기화 건수, 소요 시간, 성공/실패 상태를 포함해야 합니다.
3. WHEN 동기화가 실패하면 THEN 시스템은 오류 메시지와 스택 트레이스를 로그에 기록해야 합니다.
4. WHEN 유효기간이 경과한 노드가 예산 항목에 연결되어 있으면 THEN 시스템은 경고 리포트를 생성하고 관리자에게 알림을 발송해야 합니다.
5. WHEN 모니터링 대시보드를 조회하면 THEN 시스템은 최근 동기화 상태, 성공률, 평균 소요 시간을 표시해야 합니다.

### Requirement 7: 데이터 무결성 및 검증

**User Story:** 시스템 관리자로서, WBS 데이터의 무결성을 보장하고 이상 데이터를 감지할 수 있어야 합니다.

#### Acceptance Criteria

1. WHEN WBS 데이터를 저장할 때 THEN 시스템은 필수 필드(`hierarchy_node`, `wbs_element_hierarchy`, `node_type`)의 존재를 검증해야 합니다.
2. WHEN 계층 구조를 검증할 때 THEN 시스템은 순환 참조(circular reference)를 감지하고 거부해야 합니다.
3. WHEN `WBSElement`가 없는 노드를 발견하면 THEN 시스템은 집계용 노드로 분류하고 예산 항목 연결에서 제외해야 합니다.
4. WHEN 중복된 `hierarchy_node`를 발견하면 THEN 시스템은 `validity_end_date`를 기준으로 최신 버전만 활성화해야 합니다.
5. WHEN 부모 노드가 존재하지 않는 노드를 발견하면 THEN 시스템은 경고를 로그에 기록하고 동기화를 계속 진행해야 합니다.

### Requirement 8: 성능 최적화

**User Story:** 개발자로서, 대량의 WBS 데이터를 효율적으로 처리하고 조회할 수 있어야 합니다.

#### Acceptance Criteria

1. WHEN 전체 WBS 트리를 조회할 때 THEN 시스템은 5초 이내에 응답해야 합니다.
2. WHEN 동기화를 수행할 때 THEN 시스템은 배치 upsert(1000건 단위)를 사용하여 성능을 최적화해야 합니다.
3. WHEN 자주 조회되는 트리 구조를 캐싱할 때 THEN 시스템은 Redis를 사용하여 TTL 1시간으로 캐싱해야 합니다.
4. WHEN 데이터베이스 인덱스를 생성할 때 THEN 시스템은 `hierarchy_node`, `parent_node`, `wbs_element`, `is_active` 컬럼에 인덱스를 생성해야 합니다.
5. WHEN Value Help 검색을 수행할 때 THEN 시스템은 전문 검색(full-text search) 인덱스를 활용하여 1초 이내에 응답해야 합니다.
