# 결재정보 페이지 샘플 검토 결과

## 발견된 Gap 분석

### 1. 결재선 구성 방식

#### 현재 설계

- 정책 기반 자동 생성만 지원
- `ApprovalLineService.generate()` 메서드

#### 샘플 화면 요구사항

- **자동 생성** + **수동 선택** 두 가지 방식 모두 지원
- 조직 트리에서 결재자 직접 선택
- 순서 조정 (위/아래 이동)

#### 개선 방안

```typescript
interface ApprovalLineService {
  // 기존: 자동 생성
  generate(docId: string): Promise<ApprovalLine[]>;

  // 추가: 수동 생성
  createManual(
    docId: string,
    approvers: ManualApprover[]
  ): Promise<ApprovalLine[]>;

  // 추가: 순서 변경
  reorder(
    docId: string,
    lineId: string,
    newStepNo: number
  ): Promise<ApprovalLine[]>;

  // 추가: 결재자 추가/삭제
  addApprover(
    docId: string,
    approver: ManualApprover,
    stepNo: number
  ): Promise<ApprovalLine>;
  removeApprover(docId: string, lineId: string): Promise<void>;
}

interface ManualApprover {
  approverId: string;
  approvalType: "APPROVAL" | "AGREEMENT"; // 결재/합의
  stepNo: number;
}
```

### 2. 결재 유형 (결재/합의)

#### 현재 설계

- 결재 유형 구분 없음
- 모든 결재가 순차 처리

#### 샘플 화면 요구사항

- **결재(APPROVAL)**: 순차 처리, 필수 승인
- **합의(AGREEMENT)**: 병렬 처리 가능, 참고/의견 제시

#### 개선 방안

**데이터베이스 스키마 수정:**

```sql
ALTER TABLE apr_approval_line
ADD COLUMN approval_type TEXT NOT NULL DEFAULT 'APPROVAL'
CHECK (approval_type IN ('APPROVAL', 'AGREEMENT'));

-- 합의는 같은 step_no를 가질 수 있음
DROP CONSTRAINT apr_approval_line_doc_id_step_no_key;

-- 새로운 유니크 제약: doc_id + step_no + approval_type + approver_id
ALTER TABLE apr_approval_line
ADD CONSTRAINT apr_approval_line_unique
UNIQUE (doc_id, step_no, approval_type, approver_id);
```

**워크플로우 로직 수정:**

```typescript
class WorkflowService {
  async processApproval(
    docId: string,
    lineId: string,
    action: "APPROVE" | "REJECT"
  ): Promise<void> {
    const line = await this.getApprovalLine(lineId);

    // 결재 처리
    await this.updateLineStatus(lineId, action);

    if (action === "APPROVE") {
      // 현재 단계의 모든 결재/합의 확인
      const currentStepLines = await this.getLinesByStep(docId, line.stepNo);

      // 결재 유형별 처리
      const approvals = currentStepLines.filter(
        (l) => l.approvalType === "APPROVAL"
      );
      const agreements = currentStepLines.filter(
        (l) => l.approvalType === "AGREEMENT"
      );

      // 결재는 모두 승인되어야 함
      const allApprovalsCompleted = approvals.every(
        (l) => l.status === "APPROVED"
      );

      // 합의는 선택적 (설정에 따라)
      const agreementsCompleted =
        agreements.length === 0 ||
        agreements.some((l) => l.status === "APPROVED");

      if (allApprovalsCompleted && agreementsCompleted) {
        // 다음 단계로 진행
        await this.advanceToNextStep(docId);
      }
    }
  }
}
```

### 3. 회람 기능

#### 현재 설계

- 회람 기능 없음

#### 샘플 화면 요구사항

- 별도 "회람" 탭
- 결재와 독립적으로 참조자에게 문서 공유
- 회람자는 승인 권한 없이 열람만 가능

#### 개선 방안

**새 테이블 추가:**

```sql
CREATE TABLE apr_circulation (
  circulation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  doc_id UUID NOT NULL REFERENCES apr_doc_hdr(doc_id) ON DELETE CASCADE,
  recipient_id UUID NOT NULL REFERENCES auth.users(id),
  recipient_name VARCHAR(100) NOT NULL,
  recipient_position VARCHAR(100),
  recipient_department VARCHAR(100),
  read_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(doc_id, recipient_id)
);

CREATE INDEX idx_apr_circulation_doc ON apr_circulation(doc_id);
CREATE INDEX idx_apr_circulation_recipient ON apr_circulation(recipient_id);

COMMENT ON TABLE apr_circulation IS '문서 회람 정보';
COMMENT ON COLUMN apr_circulation.read_at IS '열람 시각';
```

**서비스 추가:**

```typescript
interface CirculationService {
  // 회람자 추가
  addRecipients(docId: string, recipientIds: string[]): Promise<Circulation[]>;

  // 회람자 제거
  removeRecipient(docId: string, recipientId: string): Promise<void>;

  // 회람 목록 조회
  listByDocument(docId: string): Promise<Circulation[]>;

  // 열람 처리
  markAsRead(docId: string, recipientId: string): Promise<void>;

  // 미열람자 조회
  getUnreadRecipients(docId: string): Promise<Circulation[]>;
}
```

### 4. 결재선 편집 UI

#### 현재 설계

- 결재선 조회만 가능
- 편집 기능 없음

#### 샘플 화면 요구사항

- 조직 트리에서 선택
- 순서 조정 (위/아래 화살표)
- 결재/합의 유형 선택
- 실시간 미리보기

#### 개선 방안

**컴포넌트 추가:**

```typescript
// components/approval/line/ApprovalLineEditor.tsx
interface ApprovalLineEditorProps {
  docId: string;
  mode: "auto" | "manual"; // 자동/수동 모드
  onSave: (lines: ApprovalLine[]) => void;
}

// components/approval/line/OrganizationTreeSelector.tsx
// 조직도에서 결재자 선택

// components/approval/line/ApprovalLineOrderEditor.tsx
// 순서 조정 (Drag & Drop 또는 화살표)

// components/approval/circulation/CirculationEditor.tsx
// 회람자 선택 및 관리
```

### 5. 결재 상태 표시

#### 샘플 화면

- 결재상태: 대기/진행/완료
- 시각적 구분 (색상, 아이콘)

#### 현재 설계

- PENDING, APPROVED, REJECTED, SKIPPED
- 진행 중 상태 구분 없음

#### 개선 방안

```typescript
// 결재선 상태를 더 세분화
type ApprovalLineStatus =
  | "PENDING" // 대기
  | "IN_PROGRESS" // 진행 중 (현재 결재자)
  | "APPROVED" // 완료
  | "REJECTED" // 반려
  | "SKIPPED"; // 건너뜀

// 현재 결재자 표시 로직
function getCurrentApprover(lines: ApprovalLine[]): ApprovalLine | null {
  // 가장 낮은 step_no 중 PENDING 상태인 결재 찾기
  const pendingLines = lines
    .filter((l) => l.status === "PENDING")
    .sort((a, b) => a.stepNo - b.stepNo);

  return pendingLines[0] || null;
}
```

## 우선순위별 구현 계획

### Phase 1 (필수)

1. ✅ 결재 유형 (결재/합의) 추가
2. ✅ 수동 결재선 생성 기능
3. ✅ 결재선 순서 조정 기능

### Phase 2 (중요)

4. ✅ 회람 기능 추가
5. ✅ 결재선 편집 UI
6. ✅ 조직 트리 선택 컴포넌트

### Phase 3 (개선)

7. 결재 상태 세분화
8. 실시간 알림
9. 모바일 최적화

## 요구사항 문서 업데이트 필요

다음 요구사항을 추가해야 합니다:

### 신규 FR-APR-010: 결재선 수동 구성

**User Story:** 작성자로서, 정책 기반 자동 생성 외에 조직도에서 직접 결재자를 선택하여 결재선을 구성하고 싶다.

**Acceptance Criteria:**

1. WHEN 작성자가 "수동 선택" 모드를 선택하면 THEN 조직 트리가 표시되어야 한다
2. WHEN 조직 트리에서 결재자를 선택하면 THEN 결재선 목록에 추가되어야 한다
3. WHEN 결재자의 순서를 변경하면 THEN step_no가 자동으로 재배정되어야 한다
4. WHEN 결재선을 저장하면 THEN 최소 1명 이상의 결재자가 있어야 한다

### 신규 FR-APR-011: 결재 유형 구분

**User Story:** 작성자로서, 각 결재자를 "결재" 또는 "합의"로 지정하여 처리 방식을 다르게 하고 싶다.

**Acceptance Criteria:**

1. WHEN 결재자를 추가할 때 THEN 결재 유형(결재/합의)을 선택할 수 있어야 한다
2. WHEN 결재 유형이 "결재"이면 THEN 해당 단계의 모든 결재가 완료되어야 다음 단계로 진행된다
3. WHEN 결재 유형이 "합의"이면 THEN 선택적으로 처리되며 다음 단계 진행을 차단하지 않는다
4. WHEN 같은 단계에 여러 합의자가 있으면 THEN 병렬로 처리될 수 있다

### 신규 FR-APR-012: 문서 회람

**User Story:** 작성자로서, 결재와 별도로 참조가 필요한 사람들에게 문서를 회람하고 싶다.

**Acceptance Criteria:**

1. WHEN 작성자가 회람자를 추가하면 THEN 해당 사용자에게 알림이 발송되어야 한다
2. WHEN 회람자가 문서를 열람하면 THEN 열람 시각이 기록되어야 한다
3. WHEN 작성자가 회람 현황을 조회하면 THEN 각 회람자의 열람 여부가 표시되어야 한다
4. WHEN 회람자는 문서를 열람할 수 있지만 THEN 승인/반려 권한은 없어야 한다

## 설계 문서 업데이트 필요 사항

1. ERD에 `apr_circulation` 테이블 추가
2. `apr_approval_line` 테이블에 `approval_type` 컬럼 추가
3. `ApprovalLineService`에 수동 생성 메서드 추가
4. `CirculationService` 신규 추가
5. API 엔드포인트 추가:
   - `POST /api/approval/line/manual` - 수동 결재선 생성
   - `PUT /api/approval/line/reorder` - 순서 변경
   - `POST /api/approval/circulation` - 회람자 추가
   - `GET /api/approval/circulation/{docId}` - 회람 현황 조회
6. UI 컴포넌트 추가:
   - `ApprovalLineEditor` - 결재선 편집기
   - `OrganizationTreeSelector` - 조직도 선택기
   - `CirculationEditor` - 회람자 관리
   - `CirculationStatus` - 회람 현황 표시

## 다음 단계

1. 요구사항 문서(requirements.md)에 FR-APR-010, 011, 012 추가
2. 설계 문서(design.md)에 위 개선사항 반영
3. 작업 계획(tasks.md)에 신규 작업 추가
4. 사용자 승인 후 구현 시작
