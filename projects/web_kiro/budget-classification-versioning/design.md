# Design Document

## Overview

예산분류 체계 통합 변경 이력 관리 시스템은 기존 bud_classifications 테이블을 기반으로 통합된 저장 방식의 변경 이력 추적 기능을 구현합니다. 이 시스템은 사용자가 테이블에서 직접 데이터를 수정하거나 엑셀 파일을 업로드할 때 모든 변경사항을 임시 상태로 관리하고, 단일 저장 버튼을 통해 모든 변경사항을 메인 테이블에 적용하면서 변경 이력을 로그 테이블에 기록하는 통합된 워크플로우를 제공합니다.

**핵심 설계 원칙:**

- **통합된 저장 경험**: 모든 변경사항(수동 편집, 엑셀 업로드, 추가, 삭제)을 하나의 저장 플로우로 통합
- **임시 상태 관리**: 저장 전까지 모든 변경사항을 임시 상태로 관리하여 검토 및 수정 기회 제공
- **변경 이력 추적**: 모든 변경사항을 로그 테이블에 기록하여 데이터 추적성 보장
- **사용자 친화성**: 상세한 변경 정보를 보여주는 저장 확인 팝업으로 투명성 제공
- **데이터 일관성**: 메인 테이블과 이력 테이블 간 트랜잭션 일관성 유지

## Architecture

### Database Schema Design

#### 1. 변경 이력 로그 테이블 (bud_classifications_history)

```sql
CREATE TABLE bud_classifications_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    classification_id UUID, -- 원본 분류 ID (삭제된 경우 NULL일 수 있음)
    batch_id UUID NOT NULL, -- 동일한 저장 작업으로 묶인 변경사항들의 그룹 ID
    operation_type VARCHAR(10) NOT NULL CHECK (operation_type IN ('CREATE', 'UPDATE', 'DELETE')),

    -- 변경 전 데이터 (UPDATE, DELETE 시)
    old_level INTEGER,
    old_code VARCHAR(20),
    old_name VARCHAR(100),
    old_name_en VARCHAR(100),
    old_parent_id UUID,
    old_gl_account VARCHAR(20),
    old_gl_group_id VARCHAR(40),
    old_is_active BOOLEAN,

    -- 변경 후 데이터 (CREATE, UPDATE 시)
    new_level INTEGER,
    new_code VARCHAR(20),
    new_name VARCHAR(100),
    new_name_en VARCHAR(100),
    new_parent_id UUID,
    new_gl_account VARCHAR(20),
    new_gl_group_id VARCHAR(40),
    new_is_active BOOLEAN,

    -- 메타데이터
    change_reason TEXT, -- 변경 사유 (엑셀 업로드, 수동 편집 등)
    excel_upload_id UUID REFERENCES bud_excel_uploads(id),
    created_by UUID REFERENCES app_users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

#### 2. 메인 테이블 정리

기존 bud_classifications 테이블에서 version_id 컬럼 제거:

```sql
ALTER TABLE bud_classifications DROP COLUMN IF EXISTS version_id;
```

### Component Architecture

#### 1. 통합 저장 버튼 컴포넌트

- **위치**: BasePageWithTree 컴포넌트 내 헤더 영역
- **상태 관리**: 수동 편집 + 엑셀 업로드 + 추가 + 삭제 변경사항 통합 추적
- **저장 확인 팝업**: 저장 전 상세 변경 정보를 textarea에 표시하는 팝업 레이어
- **진행 상태 표시**: 통합 CRUD 프로세스 진행 상황을 프로그래스바로 표시

#### 2. 임시 상태 관리 시스템

- **Temporary State**: 저장 전까지 모든 변경사항을 editingRecords에 임시 저장
- **Excel Integration**: 엑셀 업로드 데이터를 임시 행으로 테이블에 추가
- **Add/Delete Tracking**: 분류 추가/삭제를 임시 상태로 관리하여 저장 버튼으로 일괄 처리
- **Change Tracking**: 수동 편집, 엑셀 업로드, 추가, 삭제 변경사항을 통합 추적
- **State Reset**: 저장 완료 시 모든 임시 상태 초기화

#### 3. 저장 확인 팝업 컴포넌트

- **변경 요약**: 추가, 수정, 삭제 건수를 각각 표시
- **상세 정보**: 각 변경사항의 구체적인 내용을 textarea에 표시
- **진행 상태**: 저장 프로세스 진행 상황을 실시간으로 표시
- **자동 닫기**: 저장 완료 시 팝업 자동 닫기

#### 4. 분류 추가/삭제 통합 관리

- **Add Node**: 분류추가 버튼 클릭 시 트리에 새 노드 추가 후 편집 모드로 전환
- **Delete Marking**: 삭제 시 즉시 DB에서 제거하지 않고 삭제 예정으로 마킹
- **Batch Processing**: 모든 추가/삭제 작업을 저장 버튼을 통해 일괄 처리
- **Edit State**: 새로 추가된 노드는 자동으로 편집 상태로 설정

#### 5. 엑셀 업로드 통합

- **Temporary Loading**: 업로드된 데이터를 임시 행으로 테이블에 로드
- **Validation**: 파일 업로드 시 유효성 검증 후 수정 가능한 상태로 표시
- **Edit Support**: 업로드된 데이터를 저장 전에 편집 가능
- **Unified Save**: 엑셀 데이터와 수동 편집을 함께 저장

## Components and Interfaces

### 1. SaveButton Component

```typescript
interface SaveButtonProps {
  modifiedCount: number;
  onSave: (rows: BudgetClassificationTableRow[]) => Promise<SaveResult>;
  disabled?: boolean;
}
```

### 2. SaveConfirmationPopup Component

```typescript
interface SaveConfirmationPopupProps {
  changes: ChangesSummary;
  onConfirm: () => Promise<void>;
  onCancel: () => void;
  isVisible: boolean;
  progress?: SaveProgress;
}

interface ChangesSummary {
  additions: ChangeDetail[];
  modifications: ChangeDetail[];
  deletions: ChangeDetail[];
  totalCount: number;
}

interface ChangeDetail {
  id?: string;
  code: string;
  name: string;
  operation: "CREATE" | "UPDATE" | "DELETE";
  changes?: string; // 변경 내용 설명
}

interface SaveProgress {
  current: number;
  total: number;
  currentOperation: string;
  isComplete: boolean;
}
```

### 3. ChangeHistoryLogger Component

```typescript
interface ChangeHistoryLoggerProps {
  batchId: string;
  changes: HistoryLogEntry[];
  onLogComplete: (success: boolean) => void;
}

interface HistoryLogEntry {
  classification_id?: string;
  operation_type: "CREATE" | "UPDATE" | "DELETE";
  old_data?: Partial<BudgetClassificationItem>;
  new_data?: Partial<BudgetClassificationItem>;
  change_reason: string;
  excel_upload_id?: string;
}
```

### 4. Enhanced Excel Upload

```typescript
interface ExcelUploadResult {
  success: boolean;
  uploadId: string;
  temporaryRows: BudgetClassificationTableRow[];
  validationErrors?: ValidationError[];
}
```

## Data Models

### 1. Classification History Model

```typescript
interface BudgetClassificationHistory {
  id: string;
  classification_id?: string;
  batch_id: string;
  operation_type: "CREATE" | "UPDATE" | "DELETE";

  // 변경 전 데이터
  old_level?: number;
  old_code?: string;
  old_name?: string;
  old_name_en?: string;
  old_parent_id?: string;
  old_gl_account?: string;
  old_gl_group_id?: string;
  old_is_active?: boolean;

  // 변경 후 데이터
  new_level?: number;
  new_code?: string;
  new_name?: string;
  new_name_en?: string;
  new_parent_id?: string;
  new_gl_account?: string;
  new_gl_group_id?: string;
  new_is_active?: boolean;

  change_reason: string;
  excel_upload_id?: string;
  created_by: string;
  created_at: string;
}
```

### 2. Simplified Classification Model

```typescript
interface BudgetClassificationItem {
  id: string;
  level: number;
  code: string;
  name: string;
  name_en?: string;
  parent_id?: string;
  gl_account?: string;
  gl_group_id?: string;
  is_active: boolean;
  created_by: string;
  updated_by: string;
  created_at: string;
  updated_at: string;
  // version_id 제거됨
}
```

### 3. Unified Save Operation Model

```typescript
interface UnifiedSaveOperation {
  modifiedRows: BudgetClassificationTableRow[];
  changesSummary: {
    additions: number;
    modifications: number;
    deletions: number;
    totalChanges: number;
  };
  batchId: string; // 변경 이력 그룹핑용 ID
  excelUploadId?: string; // 엑셀 업로드가 포함된 경우
}

interface TemporaryChangeState {
  editingRecords: Record<string, Partial<BudgetClassificationTableRow>>;
  excelRows: BudgetClassificationTableRow[]; // 엑셀에서 업로드된 임시 행들
  pendingDeletions: string[]; // 삭제 예정 행들의 ID
  hasUnsavedChanges: boolean;
}

interface SaveResult {
  success: boolean;
  batchId: string;
  totalCount: number;
  successCount: number;
  failedCount: number;
  historyEntries: HistoryLogEntry[];
}
```

## Error Handling

### 1. 저장 오류 처리

- **유효성 검증 실패**: 필드별 오류 메시지 표시
- **메인 테이블 저장 실패**: 트랜잭션 롤백 및 오류 알림
- **이력 로그 저장 실패**: 메인 저장은 유지하되 로그 오류 기록
- **부분 저장 실패**: 성공/실패 건수 분리 표시

### 2. 변경 이력 관리 오류 처리

- **이력 로그 실패**: 메인 데이터는 저장하되 이력 오류 로깅
- **배치 ID 생성 실패**: 새로운 배치 ID로 재시도
- **동시성 충돌**: 최신 데이터 확인 후 재시도 안내

### 3. 엑셀 업로드 오류 처리

- **파일 형식 오류**: 지원 형식 안내 (.xlsx, .xls만 허용)
- **파일 크기 제한**: 최대 10MB 제한
- **필수 컬럼 검증**: 필수 컬럼 누락 시 오류 표시
- **데이터 타입 검증**: 숫자/텍스트/불린 타입 검증
- **중복 데이터 검증**: 동일 레벨 내 코드 중복 검사
- **계층 구조 검증**: 상위-하위 관계 유효성 검사
- **GL 계정 검증**: 존재하는 GL 계정인지 확인
- **코드 형식 검증**: 레벨별 코드 형식 규칙 적용
- **행별 오류 상세**: 오류 발생 행과 구체적 오류 내용 표시

### 4. 추가/삭제 오류 처리

- **계층 구조 위반**: 하위 분류가 있는 상위 분류 삭제 시 오류
- **참조 무결성 오류**: 다른 테이블에서 참조 중인 분류 삭제 시 오류
- **중복 코드 오류**: 동일 레벨에서 코드 중복 시 오류
- **필수 필드 누락**: 새 분류 추가 시 필수 필드 검증

## Validation Rules

### 1. 엑셀 업로드 유효성 검사 기준

#### 파일 검증

- **파일 형식**: .xlsx, .xls 확장자만 허용
- **파일 크기**: 최대 10MB
- **시트 구조**: 첫 번째 시트만 처리, 헤더 행 필수

#### 데이터 검증

- **필수 컬럼**: level1_code, level1_name은 모든 행에 필수
- **코드 형식**:
  - Level 1: 3자리 숫자 (예: 100, 200)
  - Level 2: 6자리 숫자 (예: 100-01, 100-02)
  - Level 3: 9자리 숫자 (예: 100-01-01, 100-01-02)
  - Level 4: 12자리 숫자 (예: 100-01-01-01, 100-01-01-02)
- **명칭 길이**: 각 레벨 명칭은 1-100자 제한
- **사용여부**: true/false 또는 Y/N 또는 1/0 형식만 허용

#### 계층 구조 검증

- **상위 분류 존재**: 하위 레벨 입력 시 상위 레벨 필수 존재
- **순환 참조 방지**: 자기 자신을 상위로 참조하는 경우 방지
- **레벨 일관성**: 상위 레벨이 없는데 하위 레벨만 있는 경우 방지

#### 중복 검증

- **코드 중복**: 동일 레벨 내에서 코드 중복 방지
- **명칭 중복**: 동일 상위 분류 하에서 명칭 중복 경고

#### GL 계정 검증

- **GL 계정 형식**: 8자리 숫자 형식 (예: 60010000)
- **GL 계정 존재**: 시스템에 등록된 GL 계정인지 확인
- **GL 그룹 연동**: GL 계정에 해당하는 GL 그룹 자동 매핑

## Testing Strategy

### 1. Unit Tests

- 버전 생성 로직 테스트
- 데이터 유효성 검증 테스트
- 상태 관리 로직 테스트

### 2. Integration Tests

- 저장 → 버전 생성 플로우 테스트
- 엑셀 업로드 → 버전 생성 플로우 테스트
- 버전 전환 플로우 테스트

### 3. E2E Tests

- 전체 버전 관리 워크플로우 테스트
- 다중 사용자 동시 작업 시나리오 테스트
- 대용량 데이터 처리 테스트

## Implementation Flow

### 1. 통합 저장 플로우

```mermaid
graph TD
    A[행 수정/추가/삭제 또는 엑셀 업로드] --> B[임시 상태에 변경사항 저장]
    B --> C[저장 버튼 활성화]
    C --> D[저장 버튼 클릭]
    D --> E[저장 확인 팝업 표시<br/>추가/수정/삭제 건수와 상세정보]
    E --> F[사용자 확인]
    F --> G[배치 ID 생성]
    G --> H[프로그래스 표시 시작]
    H --> I[메인 테이블에 변경사항 적용]
    I --> J[변경 이력을 로그 테이블에 저장]
    J --> K[임시 상태 초기화]
    K --> L[팝업 자동 닫기]
    L --> M[테이블 새로고침]
```

### 2. 분류 추가 플로우

```mermaid
graph TD
    A[분류추가 버튼 클릭] --> B[트리에 새 노드 추가]
    B --> C[새 행을 편집 모드로 설정]
    C --> D[임시 상태에 추가 작업 기록]
    D --> E[저장 버튼 활성화]
    E --> F[사용자가 데이터 입력]
    F --> G[저장 버튼 클릭]
    G --> H[통합 저장 플로우 진행]
```

### 3. 분류 삭제 플로우

```mermaid
graph TD
    A[삭제 버튼 클릭] --> B[삭제 예정으로 마킹]
    B --> C[임시 상태에 삭제 작업 기록]
    C --> D[저장 버튼 활성화]
    D --> E[저장 버튼 클릭]
    E --> F[통합 저장 플로우 진행]
```

### 4. 엑셀 업로드 통합 플로우

```mermaid
graph TD
    A[엑셀 파일 선택] --> B[파일 유효성 검증]
    B --> C[데이터 파싱]
    C --> D[임시 행으로 테이블에 추가]
    D --> E[저장 버튼 활성화]
    E --> F[사용자가 추가 편집 가능]
    F --> G[저장 버튼 클릭]
    G --> H[통합 저장 플로우 진행]
```

## Performance Considerations

### 1. 데이터 로딩 최적화

- 메인 테이블 데이터만 기본 로드 (이력 데이터는 필요시에만)
- 페이지네이션 및 가상 스크롤링 활용
- 인덱스 최적화로 빠른 조회 성능 확보

### 2. 저장 성능 최적화

- 배치 처리를 통한 대량 데이터 저장
- 메인 테이블과 이력 테이블 저장을 단일 트랜잭션으로 처리
- 이력 로그는 비동기 처리로 메인 저장 성능에 영향 최소화

### 3. 메모리 관리

- 대용량 엑셀 파일 스트리밍 처리
- 임시 상태 데이터 최적화
- 컴포넌트 언마운트 시 리소스 해제

### 4. 이력 데이터 관리

- 이력 테이블 파티셔닝으로 성능 최적화
- 오래된 이력 데이터 아카이빙 전략
- 배치 ID 인덱싱으로 관련 변경사항 빠른 조회

## Security Considerations

### 1. 접근 권한 관리

- 분류 데이터 수정 권한 검증
- 사용자별 데이터 접근 제어
- 변경 이력 조회 권한 관리

### 2. 데이터 무결성

- 메인 테이블과 이력 테이블 간 트랜잭션 일관성 보장
- 동시 수정 방지 메커니즘
- 백업 및 복구 전략

### 3. 입력 데이터 검증

- SQL 인젝션 방지
- XSS 공격 방지
- 파일 업로드 보안 검증

### 4. 감사 추적

- 모든 변경사항을 이력 테이블에 기록
- 사용자 식별 정보와 타임스탬프 기록
- 변경 사유 및 소스 추적 (수동 편집 vs 엑셀 업로드)
