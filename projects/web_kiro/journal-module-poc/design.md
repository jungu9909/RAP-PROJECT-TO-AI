# Design Document - POC

## Overview

전표 모듈 POC는 SAP SOAP 서비스 연동을 검증하기 위한 최소 기능 구현입니다. 복잡한 인증, 재처리, 감사 로그 없이 핵심 기능만 구현하여 빠르게 검증합니다.

## Architecture

### Simple Architecture

```mermaid
flowchart TB
    UI[POC UI<br/>BasePage/BaseTable]
    UPLOAD[Excel Upload]
    API[API Routes]
    PARSER[Excel Parser]
    VALIDATOR[Data Validator]
    SOAP[SOAP Client]
    DB[(Supabase<br/>Basic Tables)]
    SAP[SAP Public Cloud<br/>SOAP Service]

    UI --> UPLOAD
    UPLOAD --> API
    API --> PARSER
    PARSER --> VALIDATOR
    VALIDATOR --> DB
    API --> SOAP
    SOAP --> SAP
    SAP --> SOAP
    SOAP --> API
    API --> UI
    UI --> DB
```

## Components and Interfaces

### 1. API Endpoints

#### POST `/api/poc/journal/upload`

```typescript
interface UploadRequest {
  file: File; // Excel file
}

interface UploadResponse {
  success: boolean;
  journalId?: string;
  totalRows: number;
  validRows: number;
  errors?: ValidationError[];
}
```

#### POST `/api/poc/journal/send-to-sap`

```typescript
interface SendToSAPRequest {
  journalId: string;
}

interface SendToSAPResponse {
  success: boolean;
  sapDocumentNumber?: string;
  message: string;
  soapResponse?: any;
}
```

#### GET `/api/poc/journal/list`

```typescript
interface ListRequest {
  page?: number;
  pageSize?: number;
}

interface ListResponse {
  journals: JournalSummary[];
  total: number;
}
```

#### GET `/api/poc/journal/[id]`

```typescript
interface DetailResponse {
  header: JournalHeader;
  lines: JournalLine[];
}
```

### 2. Data Models

#### POC_JOURNAL_HDR (전표 헤더)

```sql
CREATE TABLE poc_journal_hdr (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  증빙일자 DATE,
  전기일자 DATE NOT NULL,
  통화키 CHAR(3) NOT NULL,
  환율 NUMERIC(18,6),
  지급조건 TEXT,
  지급방법 TEXT,
  지급예정일 DATE,
  부가세사업장 TEXT,
  국가 TEXT,
  참조1 TEXT,
  참조2 TEXT,
  참조3 TEXT,
  총차변금액 NUMERIC(18,2),
  총대변금액 NUMERIC(18,2),
  sap_document_number TEXT,
  sap_sent_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### POC_JOURNAL_LINE (전표 라인)

```sql
CREATE TABLE poc_journal_line (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES poc_journal_hdr(id) ON DELETE CASCADE,
  line_no INT NOT NULL,
  차대구분 CHAR(1) NOT NULL CHECK (차대구분 IN ('S', 'H')),
  계정코드 TEXT NOT NULL,
  코스트센터 TEXT,
  WBS TEXT,
  활동 TEXT,
  사원코드 TEXT,
  적요 TEXT,
  전표통화금액 NUMERIC(18,2) NOT NULL,
  현지금액 NUMERIC(18,2),
  과세표준액 NUMERIC(18,2),
  세금코드 TEXT,
  BP유형 TEXT,
  BP코드 TEXT,
  참조1 TEXT,
  참조2 TEXT,
  참조3 TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_poc_journal_line_journal ON poc_journal_line(journal_id);
```

### 3. Service Components

#### Excel Parser

```typescript
class ExcelParser {
  // 엑셀 파일 파싱 (6행=헤더, 7행부터=데이터)
  parseExcelFile(file: File): Promise<ParsedData>;

  // 컬럼 매핑 (A~Y 컬럼을 필드명으로 변환)
  mapColumns(row: any[]): ExcelJournalRow;

  // 데이터 타입 변환 (날짜, 숫자, 문자)
  convertDataTypes(row: ExcelJournalRow): ConvertedRow;
}

interface ExcelJournalRow {
  증빙일자: string; // Col A
  전기일자: string; // Col B
  차대구분: string; // Col C
  코스트센터: string; // Col D
  계정코드: string; // Col E
  적요: string; // Col F
  통화키: string; // Col G
  환율: number; // Col H
  전표통화금액: number; // Col I
  현지금액: number; // Col J
  과세표준액: number; // Col K
  BP유형: string; // Col L
  BP코드: string; // Col M
  부가세사업장: string; // Col N
  세금코드: string; // Col O
  지급조건: string; // Col P
  지급방법: string; // Col Q
  지급예정일: string; // Col R
  국가: string; // Col S
  WBS: string; // Col T
  활동: string; // Col U
  사원코드: string; // Col V
  참조1: string; // Col W
  참조2: string; // Col X
  참조3: string; // Col Y
}
```

#### Data Validator

```typescript
class DataValidator {
  // 필수 필드 검증
  validateRequiredFields(row: ExcelJournalRow): ValidationResult;

  // 차변/대변 균형 검증
  validateBalance(lines: JournalLine[]): ValidationResult;

  // 금액 계산 검증 (전표통화금액 × 환율 = 현지금액)
  validateAmountCalculation(
    docAmount: number,
    rate: number,
    localAmount: number
  ): ValidationResult;

  // 날짜 형식 검증
  validateDateFormat(date: string): ValidationResult;
}

interface ValidationResult {
  valid: boolean;
  errors: string[];
}
```

#### SOAP Client

```typescript
class SAPSoapClient {
  // SOAP 클라이언트 초기화
  initialize(wsdlUrl: string): Promise<void>;

  // 전표 조회
  getJournal(documentNumber: string): Promise<SAPJournalResponse>;

  // 전표 저장
  postJournal(journal: JournalDTO): Promise<SAPPostResponse>;

  // SOAP 오류 처리
  handleSoapError(error: any): SoapError;
}

interface SAPJournalResponse {
  success: boolean;
  documentNumber?: string;
  header?: any;
  lines?: any[];
  message?: string;
}

interface SAPPostResponse {
  success: boolean;
  documentNumber?: string;
  message: string;
  errors?: string[];
}
```

### 4. UI Components (공통 템플릿 활용)

POC에서는 `BasePageWithTree` 템플릿을 활용하여 빠르게 UI를 구현합니다.

#### 전표 목록 페이지 (BasePageWithTree)

```typescript
// app/poc/journal/list/page.tsx
export default function JournalListPage() {
  const { data: journals, isLoading } = useQuery({
    queryKey: ["poc-journals"],
    queryFn: fetchJournals,
    refetchInterval: 30000 // 30초 폴링
  });

  return (
    <BasePageWithTree
      title="전표 목록 (POC)"
      description="엑셀 업로드 및 SAP 전송 테스트"
      icon={FileText}
      data={journals}
      columns={journalColumns}
      isLoading={isLoading}
      showExcelUpload={true}
      showDataDownload={true}
      enableTableFilterBar={true}
      filterBarBasicFields={[
        { name: "전기일자", label: "전기일자", type: "daterange" },
        { name: "통화키", label: "통화", type: "select" }
      ]}
      onExcelSave={handleExcelUpload}
      readOnly={false}
      hideAddButton={true}
      templateFileName="전표업로드템플릿.xlsx"
      templateConfig={excelTemplateConfig}
    />
  );
}

const journalColumns: ColumnDef<JournalHeader>[] = [
  { accessorKey: "id", header: "전표 ID" },
  { accessorKey: "전기일자", header: "전기일자" },
  { accessorKey: "통화키", header: "통화" },
  { accessorKey: "총차변금액", header: "차변 합계" },
  { accessorKey: "총대변금액", header: "대변 합계" },
  { accessorKey: "sap_document_number", header: "SAP 문서번호" },
  {
    id: "actions",
    header: "액션",
    cell: ({ row }) => (
      <Button
        size="sm"
        onClick={() => handleSendToSAP(row.original.id)}
        disabled={!!row.original.sap_document_number}
      >
        {row.original.sap_document_number ? "전송완료" : "SAP 전송"}
      </Button>
    )
  }
];
```

#### 전표 상세 페이지 (BasePageWithTree - 라인 표시)

```typescript
// app/poc/journal/[id]/page.tsx
export default function JournalDetailPage({ params }: { params: { id: string } }) {
  const { data: detail, isLoading } = useQuery({
    queryKey: ["poc-journal", params.id],
    queryFn: () => fetchJournalDetail(params.id)
  });

  return (
    <div className="space-y-6">
      {/* 헤더 정보 카드 */}
      <Card>
        <CardHeader>
          <CardTitle>전표 헤더 정보</CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-3 gap-4">
            <div>
              <dt className="font-medium">전기일자</dt>
              <dd>{detail?.header.전기일자}</dd>
            </div>
            <div>
              <dt className="font-medium">통화</dt>
              <dd>{detail?.header.통화키}</dd>
            </div>
            <div>
              <dt className="font-medium">환율</dt>
              <dd>{detail?.header.환율}</dd>
            </div>
            <div>
              <dt className="font-medium">SAP 문서번호</dt>
              <dd>{detail?.header.sap_document_number || "-"}</dd>
            </div>
          </dl>
        </CardContent>
      </Card>

      {/* 라인 정보 테이블 */}
      <BasePageWithTree
        title="전표 라인"
        description="차변/대변 상세 내역"
        icon={List}
        data={detail?.lines || []}
        columns={lineColumns}
        isLoading={isLoading}
        readOnly={true}
        hideAddButton={true}
        hideSaveButton={true}
        hideDeleteButton={true}
        showDataDownload={true}
      />

      {/* SAP 전송 버튼 */}
      {!detail?.header.sap_document_number && (
        <Card>
          <CardContent className="pt-6">
            <Button
              onClick={() => handleSendToSAP(params.id)}
              className="w-full"
            >
              SAP 전송
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

const lineColumns: ColumnDef<JournalLine>[] = [
  { accessorKey: "line_no", header: "행번호" },
  { accessorKey: "차대구분", header: "차대" },
  { accessorKey: "계정코드", header: "계정" },
  { accessorKey: "코스트센터", header: "코스트센터" },
  { accessorKey: "전표통화금액", header: "금액" },
  { accessorKey: "적요", header: "적요" }
];
```

#### 엑셀 템플릿 설정

```typescript
const excelTemplateConfig = {
  sheets: [
    {
      name: "전표데이터",
      headers: [
        { key: "증빙일자", label: "증빙일자", width: 12 },
        { key: "전기일자", label: "전기일자", width: 12 },
        { key: "차대구분", label: "차대구분", width: 10 },
        { key: "코스트센터", label: "코스트센터", width: 15 },
        { key: "계정코드", label: "계정코드", width: 12 },
        { key: "적요", label: "적요", width: 30 },
        { key: "통화키", label: "통화키", width: 10 },
        { key: "환율", label: "환율", width: 12 },
        { key: "전표통화금액", label: "전표통화금액", width: 15 },
        { key: "현지금액", label: "현지금액", width: 15 },
        { key: "과세표준액", label: "과세표준액", width: 15 },
        { key: "BP유형", label: "BP유형", width: 10 },
        { key: "BP코드", label: "BP코드", width: 15 },
        { key: "부가세사업장", label: "부가세사업장", width: 15 },
        { key: "세금코드", label: "세금코드", width: 12 },
        { key: "지급조건", label: "지급조건", width: 12 },
        { key: "지급방법", label: "지급방법", width: 12 },
        { key: "지급예정일", label: "지급예정일", width: 12 },
        { key: "국가", label: "국가", width: 10 },
        { key: "WBS", label: "WBS", width: 15 },
        { key: "활동", label: "활동", width: 15 },
        { key: "사원코드", label: "사원코드", width: 12 },
        { key: "참조1", label: "참조1", width: 20 },
        { key: "참조2", label: "참조2", width: 20 },
        { key: "참조3", label: "참조3", width: 20 },
      ],
      headerRow: 6, // 6행이 헤더
      dataStartRow: 7, // 7행부터 데이터
    },
  ],
};
```

#### 공통 컴포넌트

**ValidationResultsCard**

```typescript
interface ValidationResultsCardProps {
  totalRows: number;
  validRows: number;
  errors: ValidationError[];
}

// 검증 결과를 카드 형태로 표시
function ValidationResultsCard({ totalRows, validRows, errors }: ValidationResultsCardProps) {
  const errorRate = ((totalRows - validRows) / totalRows * 100).toFixed(1);

  return (
    <Card>
      <CardHeader>
        <CardTitle>검증 결과</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-4">
            <div>
              <div className="text-sm text-gray-500">전체 행</div>
              <div className="text-2xl font-bold">{totalRows}</div>
            </div>
            <div>
              <div className="text-sm text-gray-500">유효 행</div>
              <div className="text-2xl font-bold text-green-600">{validRows}</div>
            </div>
            <div>
              <div className="text-sm text-gray-500">오류 행</div>
              <div className="text-2xl font-bold text-red-600">{totalRows - validRows}</div>
            </div>
          </div>

          {errors.length > 0 && (
            <div>
              <h4 className="font-medium mb-2">오류 목록</h4>
              <ul className="space-y-1">
                {errors.map((error, index) => (
                  <li key={index} className="text-sm text-red-600">
                    행 {error.row}: {error.message}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
```

## Data Flow

### 1. 엑셀 업로드 플로우

```
사용자 → 파일 선택 → Upload API
  ↓
Excel Parser → 6행 헤더 확인 → 7행부터 데이터 추출
  ↓
Data Validator → 필수 필드 검증 → 차변/대변 균형 확인
  ↓
DB 저장 (poc_journal_hdr + poc_journal_line)
  ↓
결과 반환 (성공/실패 건수, 오류 목록)
```

### 2. SAP 전송 플로우

```
사용자 → 전표 선택 → SAP 전송 버튼
  ↓
DB에서 전표 조회 (헤더 + 라인)
  ↓
SOAP Client → 전표 DTO 변환 → SOAP 요청 생성
  ↓
SAP Public Cloud → SOAP 응답 수신
  ↓
응답 파싱 → 성공 시 SAP 문서번호 저장
  ↓
결과 표시 (성공/실패 메시지)
```

## Error Handling

### Validation Errors

- 필수 필드 누락: "필수 필드가 누락되었습니다: {필드명}"
- 차변/대변 불일치: "차변 합계({금액})와 대변 합계({금액})가 일치하지 않습니다"
- 금액 계산 오류: "금액 계산이 일치하지 않습니다: {전표통화금액} × {환율} ≠ {현지금액}"
- 날짜 형식 오류: "날짜 형식이 올바르지 않습니다: {값}"

### SOAP Errors

- 연결 실패: "SAP 서비스에 연결할 수 없습니다"
- 인증 실패: "SAP 인증에 실패했습니다"
- 타임아웃: "SAP 응답 시간이 초과되었습니다"
- 비즈니스 오류: "SAP 오류: {오류 메시지}"

## Testing Strategy

### Unit Tests

- Excel Parser: 컬럼 매핑, 데이터 타입 변환
- Data Validator: 필수 필드, 차변/대변 균형, 금액 계산
- SOAP Client: 요청 생성, 응답 파싱 (mock)

### Integration Tests

- 엑셀 업로드 → 파싱 → 검증 → DB 저장
- DB 조회 → SOAP 전송 → 응답 처리

### Manual Tests

- 실제 엑셀 파일 업로드
- SAP Public Cloud 연동 테스트
- UI 플로우 전체 테스트

## Deployment

### Environment Variables

```env
# SAP SOAP
SAP_SOAP_WSDL_URL=https://sap-public-cloud.example.com/service?wsdl
SAP_SOAP_ENDPOINT=https://sap-public-cloud.example.com/service
SAP_SOAP_TIMEOUT=30000

# Database
DATABASE_URL=postgresql://...
```

### Database Setup

```sql
-- POC 테이블 생성
\i supabase/migrations/poc_001_journal_tables.sql
```

## Success Metrics

POC 성공 기준:

1. ✅ 엑셀 파일 업로드 및 파싱 성공률 100%
2. ✅ 데이터 검증 정확도 100%
3. ✅ SAP SOAP 통신 성공 (조회/저장)
4. ✅ 전표모듈필수요소.md의 모든 필드 처리
5. ✅ 기본 UI에서 전체 플로우 테스트 완료

## Next Steps (POC 이후)

POC 성공 후 전체 모듈 구현 시 추가할 기능:

- 사용자 인증/권한 (app_users, app_user_roles)
- 결재 모듈 연동
- 실패 재처리 큐
- 환율 스냅샷
- 감사 로그
- 운영 모니터링
- 예산 모듈 연동
