# 문서 분류 및 기타 옵션 설계

## 개요

전자결재 문서의 분류, 보안, 보존, 공개 정책을 관리하는 기능입니다. 문서 작성 시 "기타옵션" 탭에서 설정할 수 있습니다.

## 데이터 모델

### apr_doc_hdr 테이블 추가 컬럼

```sql
-- 문서 분류 정보
classification_code VARCHAR(50),        -- 분류코드 (공통코드 참조)
security_level SMALLINT DEFAULT 3,      -- 보안등급 (1~5)
retention_period VARCHAR(20) DEFAULT '3Y', -- 보존기간
is_public BOOLEAN DEFAULT TRUE,         -- 공개여부
is_urgent BOOLEAN DEFAULT FALSE,        -- 긴급결재 여부
keywords TEXT[],                        -- 검색 키워드 배열
```

### 인덱스 추가

```sql
CREATE INDEX idx_apr_doc_hdr_classification ON apr_doc_hdr(classification_code);
CREATE INDEX idx_apr_doc_hdr_security_level ON apr_doc_hdr(security_level);
CREATE INDEX idx_apr_doc_hdr_is_urgent ON apr_doc_hdr(is_urgent) WHERE is_urgent = TRUE;
CREATE INDEX idx_apr_doc_hdr_keywords ON apr_doc_hdr USING GIN(keywords);
```

## 필드 상세 설명

### 1. 분류코드 (classification_code)

**목적:** 문서를 체계적으로 분류하여 검색 및 관리 효율성 향상

**데이터 타입:** VARCHAR(50)

**값 예시:**

- `DOC_PURCHASE` - 구매 관련
- `DOC_HR` - 인사 관련
- `DOC_FINANCE` - 재무 관련
- `DOC_GENERAL` - 일반 문서

**공통코드 테이블 연동:**

```sql
-- 공통코드에서 문서 분류 코드 관리
SELECT code_value, code_name
FROM org_common_codes
WHERE category = 'DOC_CLASSIFICATION'
  AND is_active = TRUE
ORDER BY sort_order;
```

### 2. 보안등급 (security_level)

**목적:** 문서의 민감도에 따른 접근 제어

**데이터 타입:** SMALLINT (1~5)

**등급 정의:**

- **1등급 (최고 기밀)**: 임원급만 열람 가능
- **2등급 (대외비)**: 부서장급 이상 열람 가능
- **3등급 (일반)**: 결재선 및 부서원 열람 가능 (기본값)
- **4등급 (공개)**: 전 직원 열람 가능
- **5등급 (외부 공개)**: 외부 공개 가능

**접근 제어 로직:**

```typescript
function canAccessDocument(doc: Document, user: User): boolean {
  // 작성자는 항상 접근 가능
  if (doc.createdBy === user.id) return true;

  // 결재선에 포함된 경우 접근 가능
  if (isInApprovalLine(doc.docId, user.id)) return true;

  // 보안등급에 따른 접근 제어
  switch (doc.securityLevel) {
    case 1: // 최고 기밀
      return user.role === "EXECUTIVE";
    case 2: // 대외비
      return user.role === "EXECUTIVE" || user.role === "DEPARTMENT_HEAD";
    case 3: // 일반
      return doc.isPublic
        ? user.organizationId === doc.organizationId
        : isInApprovalLine(doc.docId, user.id);
    case 4: // 공개
      return true;
    case 5: // 외부 공개
      return true;
    default:
      return false;
  }
}
```

### 3. 보존기간 (retention_period)

**목적:** 문서의 법적/업무적 보존 기간 관리

**데이터 타입:** VARCHAR(20)

**허용 값:**

- `1Y` - 1년
- `2Y` - 2년
- `3Y` - 3년 (기본값)
- `5Y` - 5년
- `10Y` - 10년
- `SEMI_PERMANENT` - 준영구 (30년)
- `PERMANENT` - 영구

**자동 아카이브 로직:**

```typescript
interface RetentionPolicy {
  period: string;
  archiveAfterYears: number;
  deleteAfterYears: number | null; // null = 영구 보존
}

const RETENTION_POLICIES: Record<string, RetentionPolicy> = {
  "1Y": { period: "1Y", archiveAfterYears: 1, deleteAfterYears: 2 },
  "2Y": { period: "2Y", archiveAfterYears: 2, deleteAfterYears: 3 },
  "3Y": { period: "3Y", archiveAfterYears: 3, deleteAfterYears: 5 },
  "5Y": { period: "5Y", archiveAfterYears: 5, deleteAfterYears: 7 },
  "10Y": { period: "10Y", archiveAfterYears: 10, deleteAfterYears: 12 },
  SEMI_PERMANENT: {
    period: "SEMI_PERMANENT",
    archiveAfterYears: 5,
    deleteAfterYears: 30,
  },
  PERMANENT: {
    period: "PERMANENT",
    archiveAfterYears: 10,
    deleteAfterYears: null,
  },
};

// 배치 작업: 보존기간 만료 문서 아카이브
async function archiveExpiredDocuments() {
  const now = new Date();

  for (const [period, policy] of Object.entries(RETENTION_POLICIES)) {
    const archiveDate = new Date();
    archiveDate.setFullYear(
      archiveDate.getFullYear() - policy.archiveAfterYears
    );

    // 아카이브 대상 문서 조회
    const documents = await supabase
      .from("apr_doc_hdr")
      .select("*")
      .eq("retention_period", period)
      .eq("status", "SETTLED")
      .lt("updated_at", archiveDate.toISOString())
      .is("archived_at", null);

    // 아카이브 처리
    for (const doc of documents.data || []) {
      await archiveDocument(doc.doc_id);
    }
  }
}
```

### 4. 공개여부 (is_public)

**목적:** 부서 내 문서 공유 범위 설정

**데이터 타입:** BOOLEAN

**값 정의:**

- `TRUE` (공개): 부서원 모두 열람 가능
- `FALSE` (비공개): 결재선에 포함된 사용자만 열람 가능

**RLS 정책:**

```sql
-- 공개 문서: 같은 부서원 모두 접근 가능
CREATE POLICY apr_doc_hdr_public_access ON apr_doc_hdr
  FOR SELECT
  USING (
    is_public = TRUE
    AND organization_id IN (
      SELECT department_id
      FROM org_employee_departments
      WHERE employee_id = auth.uid()
        AND is_primary = TRUE
    )
  );

-- 비공개 문서: 결재선 참여자만 접근 가능
CREATE POLICY apr_doc_hdr_private_access ON apr_doc_hdr
  FOR SELECT
  USING (
    is_public = FALSE
    AND (
      created_by = auth.uid()
      OR doc_id IN (
        SELECT doc_id FROM apr_approval_line
        WHERE approver_id = auth.uid() OR delegate_id = auth.uid()
      )
      OR doc_id IN (
        SELECT doc_id FROM apr_circulation
        WHERE recipient_id = auth.uid()
      )
    )
  );
```

### 5. 긴급결재 (is_urgent)

**목적:** 긴급 문서의 우선 처리 및 알림 강화

**데이터 타입:** BOOLEAN

**기능:**

1. 결재 대기함에서 긴급 문서 상단 표시
2. 결재자에게 긴급 알림 발송 (이메일 + 슬랙)
3. 결재 SLA 단축 (일반: 3일 → 긴급: 1일)

**UI 표시:**

```typescript
// 긴급 배지 컴포넌트
function UrgentBadge({ isUrgent }: { isUrgent: boolean }) {
  if (!isUrgent) return null;

  return (
    <Badge variant="destructive" className="animate-pulse">
      <AlertCircle className="w-3 h-3 mr-1" />
      긴급
    </Badge>
  );
}

// 결재 대기함 정렬
const sortedDocuments = documents.sort((a, b) => {
  // 긴급 문서 우선
  if (a.isUrgent && !b.isUrgent) return -1;
  if (!a.isUrgent && b.isUrgent) return 1;

  // 그 다음 생성일 기준
  return new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime();
});
```

**알림 강화:**

```typescript
async function notifyUrgentApproval(doc: Document, approver: User) {
  // 이메일 알림
  await emailService.send({
    to: approver.email,
    subject: `[긴급] 결재 요청: ${doc.title}`,
    template: "urgent-approval-request",
    data: { doc, approver },
    priority: "high",
  });

  // 슬랙 알림
  await slackService.send({
    channel: approver.slackId,
    text: `🚨 긴급 결재 요청\n문서: ${doc.title}\n작성자: ${doc.createdBy}`,
    blocks: [
      {
        type: "section",
        text: { type: "mrkdwn", text: `*긴급 결재 요청*\n${doc.title}` },
      },
      {
        type: "actions",
        elements: [
          {
            type: "button",
            text: "승인",
            url: `/approval/documents/${doc.docId}`,
          },
        ],
      },
    ],
  });

  // 인앱 알림 (실시간)
  await realtimeService.publish("approval-notifications", {
    type: "URGENT_APPROVAL_REQUEST",
    recipientId: approver.id,
    docId: doc.docId,
    title: doc.title,
  });
}
```

### 6. 키워드 (keywords)

**목적:** 문서 검색 및 분류 효율성 향상

**데이터 타입:** TEXT[] (배열)

**사용 예시:**

```typescript
// 키워드 입력
const keywords = ["구매", "노트북", "IT장비", "긴급"];

// 문서 생성 시 키워드 저장
await supabase.from("apr_doc_hdr").insert({
  title: "노트북 구매 품의",
  keywords: keywords,
  // ... 기타 필드
});

// 키워드 기반 검색
const { data } = await supabase
  .from("apr_doc_hdr")
  .select("*")
  .contains("keywords", ["노트북"]); // 배열에 '노트북' 포함

// 전체 텍스트 검색 (제목 + 키워드)
const { data } = await supabase
  .from("apr_doc_hdr")
  .select("*")
  .or(`title.ilike.%${searchTerm}%,keywords.cs.{${searchTerm}}`);
```

**자동 키워드 추출 (선택적):**

```typescript
// AI 기반 키워드 자동 추출
async function extractKeywords(
  title: string,
  content: string
): Promise<string[]> {
  // 형태소 분석 또는 TF-IDF 알고리즘 사용
  const text = `${title} ${content}`;

  // 불용어 제거
  const stopWords = ["의", "가", "이", "은", "는", "을", "를", "에", "에서"];
  const words = text.split(/\s+/).filter((w) => !stopWords.includes(w));

  // 빈도수 계산
  const frequency = words.reduce(
    (acc, word) => {
      acc[word] = (acc[word] || 0) + 1;
      return acc;
    },
    {} as Record<string, number>
  );

  // 상위 5개 키워드 반환
  return Object.entries(frequency)
    .sort(([, a], [, b]) => b - a)
    .slice(0, 5)
    .map(([word]) => word);
}
```

## TypeScript 타입 정의

```typescript
// 문서 분류 정보
interface DocumentClassification {
  classificationCode?: string;
  securityLevel: 1 | 2 | 3 | 4 | 5;
  retentionPeriod:
    | "1Y"
    | "2Y"
    | "3Y"
    | "5Y"
    | "10Y"
    | "SEMI_PERMANENT"
    | "PERMANENT";
  isPublic: boolean;
  isUrgent: boolean;
  keywords: string[];
}

// 문서 생성 입력
interface CreateDocumentInput {
  // ... 기존 필드
  classification?: DocumentClassification;
}

// Zod 스키마
const DocumentClassificationSchema = z.object({
  classificationCode: z.string().max(50).optional(),
  securityLevel: z.number().int().min(1).max(5).default(3),
  retentionPeriod: z
    .enum(["1Y", "2Y", "3Y", "5Y", "10Y", "SEMI_PERMANENT", "PERMANENT"])
    .default("3Y"),
  isPublic: z.boolean().default(true),
  isUrgent: z.boolean().default(false),
  keywords: z.array(z.string().max(50)).max(10).default([]),
});
```

## UI 컴포넌트

### 기타옵션 탭 컴포넌트

```typescript
// components/approval/forms/DocumentClassificationForm.tsx
interface DocumentClassificationFormProps {
  value: DocumentClassification;
  onChange: (value: DocumentClassification) => void;
}

export function DocumentClassificationForm({ value, onChange }: DocumentClassificationFormProps) {
  return (
    <div className="space-y-6">
      {/* 분류코드 */}
      <FormField
        label="분류코드"
        description="문서 음성 설정"
      >
        <Select
          value={value.classificationCode}
          onValueChange={(code) => onChange({ ...value, classificationCode: code })}
        >
          <SelectTrigger>
            <SelectValue placeholder="분류 선택" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="DOC_PURCHASE">구매</SelectItem>
            <SelectItem value="DOC_HR">인사</SelectItem>
            <SelectItem value="DOC_FINANCE">재무</SelectItem>
            <SelectItem value="DOC_GENERAL">일반</SelectItem>
          </SelectContent>
        </Select>
      </FormField>

      {/* 보안등급 */}
      <FormField label="보안등급">
        <RadioGroup
          value={value.securityLevel.toString()}
          onValueChange={(level) => onChange({ ...value, securityLevel: parseInt(level) as any })}
        >
          <div className="flex gap-4">
            {[1, 2, 3, 4, 5].map((level) => (
              <div key={level} className="flex items-center space-x-2">
                <RadioGroupItem value={level.toString()} id={`level-${level}`} />
                <Label htmlFor={`level-${level}`}>{level}등급</Label>
              </div>
            ))}
          </div>
        </RadioGroup>
      </FormField>

      {/* 보존기간 */}
      <FormField label="보존기간">
        <RadioGroup
          value={value.retentionPeriod}
          onValueChange={(period) => onChange({ ...value, retentionPeriod: period as any })}
        >
          <div className="flex flex-wrap gap-4">
            <RadioItem value="1Y" label="1년" />
            <RadioItem value="2Y" label="2년" />
            <RadioItem value="3Y" label="3년" />
            <RadioItem value="5Y" label="5년" />
            <RadioItem value="10Y" label="10년" />
            <RadioItem value="SEMI_PERMANENT" label="준영구" />
            <RadioItem value="PERMANENT" label="영구" />
          </div>
        </RadioGroup>
      </FormField>

      {/* 공개여부 */}
      <FormField label="공개여부">
        <RadioGroup
          value={value.isPublic ? 'public' : 'private'}
          onValueChange={(v) => onChange({ ...value, isPublic: v === 'public' })}
        >
          <RadioItem value="public" label="공개 (부서원 열람 가능)" />
          <RadioItem value="private" label="비공개 (결재선의 포함된 사용자만 열람 가능)" />
        </RadioGroup>
      </FormField>

      {/* 긴급결재 */}
      <FormField label="긴급결재">
        <div className="flex items-center space-x-2">
          <Checkbox
            id="urgent"
            checked={value.isUrgent}
            onCheckedChange={(checked) => onChange({ ...value, isUrgent: !!checked })}
          />
          <Label htmlFor="urgent">
            슬랙리스트에서 상위 결재자에게 결재문서의 긴급을 표시
          </Label>
        </div>
      </FormField>

      {/* 키워드 */}
      <FormField label="키워드">
        <TagInput
          value={value.keywords}
          onChange={(keywords) => onChange({ ...value, keywords })}
          placeholder="키워드 입력 후 Enter"
          maxTags={10}
        />
      </FormField>
    </div>
  );
}
```

## API 엔드포인트

### 분류코드 조회

```typescript
// GET /api/approval/classifications
export async function GET() {
  const { data } = await supabase
    .from("org_common_codes")
    .select("code_value, code_name, description")
    .eq("category", "DOC_CLASSIFICATION")
    .eq("is_active", true)
    .order("sort_order");

  return NextResponse.json(data);
}
```

### 키워드 자동완성

```typescript
// GET /api/approval/keywords/suggestions?q=구매
export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const query = searchParams.get("q");

  if (!query || query.length < 2) {
    return NextResponse.json([]);
  }

  // 기존 문서에서 사용된 키워드 중 매칭되는 것 조회
  const { data } = await supabase.rpc("search_keywords", {
    search_term: query,
  });

  return NextResponse.json(data);
}
```

```sql
-- 키워드 검색 함수
CREATE OR REPLACE FUNCTION search_keywords(search_term TEXT)
RETURNS TABLE(keyword TEXT, count BIGINT) AS $$
BEGIN
  RETURN QUERY
  SELECT
    UNNEST(keywords) AS keyword,
    COUNT(*) AS count
  FROM apr_doc_hdr
  WHERE UNNEST(keywords) ILIKE search_term || '%'
  GROUP BY keyword
  ORDER BY count DESC
  LIMIT 10;
END;
$$ LANGUAGE plpgsql;
```

## 테스트 시나리오

### 1. 보안등급 접근 제어 테스트

```typescript
describe("Document Security Level Access Control", () => {
  it("1등급 문서는 임원만 접근 가능", async () => {
    const doc = await createDocument({ securityLevel: 1 });

    const executive = await createUser({ role: "EXECUTIVE" });
    const manager = await createUser({ role: "DEPARTMENT_HEAD" });
    const employee = await createUser({ role: "EMPLOYEE" });

    expect(await canAccessDocument(doc, executive)).toBe(true);
    expect(await canAccessDocument(doc, manager)).toBe(false);
    expect(await canAccessDocument(doc, employee)).toBe(false);
  });
});
```

### 2. 긴급결재 알림 테스트

```typescript
describe("Urgent Approval Notification", () => {
  it("긴급 문서 상신 시 강화된 알림 발송", async () => {
    const doc = await createDocument({ isUrgent: true });
    await submitDocument(doc.docId);

    expect(emailService.send).toHaveBeenCalledWith(
      expect.objectContaining({ priority: "high" })
    );
    expect(slackService.send).toHaveBeenCalled();
  });
});
```

### 3. 보존기간 아카이브 테스트

```typescript
describe("Document Retention Policy", () => {
  it("보존기간 만료 문서 자동 아카이브", async () => {
    const doc = await createDocument({
      retentionPeriod: "1Y",
      status: "SETTLED",
      updatedAt: new Date("2022-01-01"),
    });

    await archiveExpiredDocuments();

    const archived = await getDocument(doc.docId);
    expect(archived.archivedAt).toBeDefined();
  });
});
```

## 마이그레이션

```sql
-- 기존 문서에 기본값 설정
UPDATE apr_doc_hdr
SET
  security_level = 3,
  retention_period = '3Y',
  is_public = TRUE,
  is_urgent = FALSE,
  keywords = '{}'
WHERE security_level IS NULL;
```
