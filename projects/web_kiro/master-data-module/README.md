# Master Data Module (마스터 데이터 모듈)

## 📋 개요

Master Data Module은 SAP 시스템과 연동하여 예산관리 시스템의 핵심 기준정보를 동기화하고 관리하는 모듈입니다. 회사코드, 코스트센터, GL계정, 프로핏센터, WBS 계층구조 등의 마스터 데이터를 SAP OData API를 통해 가져와 Supabase에 저장하고, 사용자에게 조회 및 검색 기능을 제공합니다.

## 🎯 핵심 기능

### 1. 마스터 데이터 엔티티 관리

- **회사코드 (Company Code)**: 법인 및 회사 정보 관리
- **코스트센터 (Cost Center)**: 비용 발생 조직 단위 관리
- **GL계정 (GL Account)**: 총계정원장 계정 관리
- **프로핏센터 (Profit Center)**: 수익 책임 조직 단위 관리
- **WBS 요소 (WBS Element)**: 프로젝트 작업 분해 구조 관리

### 2. SAP 연동 기능

- SAP OData API를 통한 실시간 데이터 동기화
- 배치 처리를 통한 대용량 데이터 처리
- 재시도 로직 및 에러 핸들링
- 동기화 상태 및 진행률 표시

### 3. 데이터 조회 및 검색

- 무한 스크롤 기반 페이징
- 다중 필터링 (기본 필터 + 고급 필터)
- 실시간 검색 (디바운싱 적용)
- 정렬 및 컬럼 커스터마이징

### 4. 성능 최적화

- TanStack Query 기반 캐싱
- 가상 스크롤링 (대용량 데이터)
- React.memo를 통한 리렌더링 최적화
- 데이터베이스 인덱스 최적화

### 5. 사용자 경험

- ValueHelp 팝업 (마스터 데이터 선택)
- Excel 내보내기
- 로딩 스켈레톤
- 상태 배지 및 시각적 표시

## 📁 문서 구조

```
.kiro/specs/master-data-module/
├── README.md           # 이 파일 - 모듈 개요 및 가이드
├── requirements.md     # 요구사항 정의 (10개 요구사항, EARS 형식)
├── design.md          # 설계 문서 (아키텍처, API, DB 스키마)
└── tasks.md           # 구현 계획 (14개 작업 그룹, 60개+ 태스크)
```

## 🏗️ 아키텍처

### 레이어 구조

```
┌─────────────────────────────────────┐
│     Presentation Layer (UI)         │
│  - Page Components                  │
│  - BasePage Template                │
│  - ValueHelp Components             │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│   State Management Layer            │
│  - TanStack Query                   │
│  - Query Cache                      │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│        API Layer                    │
│  - Next.js API Routes               │
│  - Middleware                       │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│      Service Layer                  │
│  - Master Data Service              │
│  - SAP Client                       │
│  - Data Mapper                      │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│        Data Layer                   │
│  - Supabase PostgreSQL              │
│  - SAP System (via OData)           │
└─────────────────────────────────────┘
```

### 데이터 흐름

#### 동기화 프로세스 (SAP → Supabase)

1. 사용자가 동기화 버튼 클릭
2. API Route가 Service Layer 호출
3. Service Layer가 SAP OData API 조회
4. 데이터 변환 및 검증 (Zod)
5. Supabase에 Upsert (배치 처리)
6. 동기화 결과 반환 및 UI 업데이트

#### 조회 프로세스 (Supabase → UI)

1. 사용자가 페이지 접근
2. Custom Hook이 TanStack Query 호출
3. 캐시 확인 (Cache Hit 시 즉시 반환)
4. Cache Miss 시 API Route 호출
5. Supabase 쿼리 실행 (필터링, 페이징)
6. 데이터 반환 및 캐시 업데이트
7. UI 렌더링

## 🗄️ 데이터베이스 스키마

### 주요 테이블

1. **company_codes** - 회사코드
2. **cost_centers** - 코스트센터
3. **gl_accounts** - GL계정
4. **profit_centers** - 프로핏센터
5. **wbs_elements** - WBS 요소

각 테이블은 다음 공통 필드를 포함:

- `id` (UUID, Primary Key)
- `code` (SAP Key)
- `name` (명칭)
- `status` (상태)
- `sync_date` (동기화 일시)
- `created_at`, `updated_at` (타임스탬프)

### 인덱스 전략

- 코드 필드 인덱스 (빠른 조회)
- 상태 필드 인덱스 (필터링)
- 동기화 일시 인덱스 (최신 데이터 확인)
- 복합 인덱스 (회사코드 + 상태 등)

## 🔌 API 엔드포인트

### 조회 API

```
GET /api/masterdata/company-codes
GET /api/masterdata/cost-centers
GET /api/masterdata/gl-accounts
GET /api/masterdata/profit-centers
GET /api/masterdata/wbs-elements
```

**Query Parameters:**

- `$top`: 페이지 크기 (기본값: 30)
- `$skip`: 오프셋
- `$filter`: OData 필터 표현식
- `$orderby`: 정렬 필드
- `$count`: 총 개수 포함 여부

### 동기화 API

```
POST /api/masterdata/company-codes/sync
POST /api/masterdata/cost-centers/sync
POST /api/masterdata/gl-accounts/sync
POST /api/masterdata/profit-centers/sync
POST /api/masterdata/wbs-elements/sync
```

**Request Body:**

```json
{
  "fullSync": false,
  "filters": {}
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "totalRecords": 100,
    "successCount": 98,
    "failedCount": 2,
    "duration": 5000,
    "errors": []
  }
}
```

## 🛠️ 기술 스택

### Frontend

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **UI Library**: React 18
- **UI Components**: shadcn/ui, Radix UI
- **Styling**: TailwindCSS
- **State Management**: TanStack Query, Zustand
- **Validation**: Zod

### Backend

- **API**: Next.js API Routes
- **Database**: Supabase PostgreSQL
- **SAP Integration**: SAP Cloud SDK, OData V2/V4
- **Authentication**: Supabase Auth

### Testing (선택사항)

- **Unit Tests**: Jest
- **Component Tests**: React Testing Library
- **E2E Tests**: Playwright (선택)

## 📊 구현 현황

### ✅ 완료된 기능 (70%)

1. **데이터베이스 스키마** - 5개 엔티티 테이블 생성 완료
2. **데이터 모델** - TypeScript 인터페이스 및 Zod 스키마
3. **SAP OData 클라이언트** - 연결, 인증, 쿼리 빌더
4. **서비스 레이어** - 5개 엔티티 동기화 서비스
5. **API Routes** - 조회 및 동기화 엔드포인트
6. **Custom Hooks** - TanStack Query 기반 데이터 페칭
7. **BasePage 템플릿** - 공통 UI 패턴
8. **개별 페이지** - 5개 엔티티 페이지
9. **필터링 및 검색** - 다중 필터, 실시간 검색
10. **무한 스크롤** - IntersectionObserver 기반
11. **기본 에러 핸들링** - 에러 클래스 및 토스트

### ❌ 미구현 기능 (30%)

1. **ValueHelp 팝업** - 마스터 데이터 선택 컴포넌트
2. **마스터 데이터 대시보드** - 전체 동기화 상태 모니터링
3. **Excel 내보내기** - 필터링된 데이터 다운로드
4. **가상 스크롤링** - 대용량 데이터 최적화 (부분 구현)
5. **고급 캐싱** - Redis 캐싱 (선택사항)
6. **단위/통합/E2E 테스트** - 테스트 코드 (선택사항)

## 🚀 시작하기

### 1. 스펙 문서 검토

먼저 다음 문서들을 순서대로 읽어보세요:

1. **requirements.md** - 무엇을 만들어야 하는지 이해
2. **design.md** - 어떻게 만들어야 하는지 이해
3. **tasks.md** - 어떤 순서로 만들어야 하는지 이해

### 2. 구현 시작

`tasks.md` 파일을 열고 다음 순서로 작업을 진행하세요:

#### Phase 1: 기반 구축 (완료)

- ✅ Task 1: 데이터베이스 스키마
- ✅ Task 2: 데이터 모델 및 타입
- ✅ Task 3: SAP OData 클라이언트

#### Phase 2: 서비스 및 API (완료)

- ✅ Task 4: 마스터 데이터 서비스
- ✅ Task 5: API Routes
- ✅ Task 6: Custom Hooks

#### Phase 3: UI 컴포넌트 (완료)

- ✅ Task 7: BasePage 템플릿
- ✅ Task 8: 개별 페이지

#### Phase 4: 고급 기능 (진행 중)

- ❌ Task 9: ValueHelp 팝업
- ❌ Task 10: 마스터 데이터 대시보드
- ❌ Task 11: Excel 내보내기

#### Phase 5: 최적화 및 검증 (진행 중)

- ⚠️ Task 12: 성능 최적화
- ⚠️ Task 13: 에러 핸들링
- ❌ Task 14: 통합 및 검증

### 3. 작업 실행

각 작업을 시작하려면:

1. `tasks.md` 파일을 엽니다
2. 작업 항목 옆의 "Start task" 버튼을 클릭합니다
3. Kiro AI가 작업을 안내합니다

## 📖 주요 개념

### SAP as Single Source of Truth

- SAP 시스템을 유일한 진실 공급원으로 사용
- 로컬 데이터는 읽기 전용 캐시
- 사용자는 데이터를 조회만 가능 (수정 불가)
- 동기화를 통해 SAP 데이터를 최신 상태로 유지

### Incremental Sync

- 전체 동기화 대신 변경된 데이터만 동기화
- `lastModified` 필드를 기준으로 변경 감지
- 배치 처리를 통한 성능 최적화
- 동기화 실패 시 부분 성공 처리

### Resilient Integration

- SAP API 장애 시에도 캐시된 데이터로 서비스 지속
- 재시도 로직 (최대 3회, 지수 백오프)
- 타임아웃 처리 (30초)
- 에러 로깅 및 사용자 알림

### Performance First

- TanStack Query 캐싱 (5분 stale time)
- 무한 스크롤 (페이지당 30~500건)
- 가상 스크롤링 (대용량 데이터)
- 디바운싱 (검색 300ms)
- React.memo (불필요한 리렌더링 방지)

## 🔒 보안 고려사항

### 인증 및 권한

- Supabase Auth 기반 사용자 인증
- Row Level Security (RLS) 정책
- API 미들웨어를 통한 권한 검증

### 데이터 보호

- SAP 인증 정보는 환경 변수로 관리
- HTTPS 통신 강제
- SQL Injection 방지 (Parameterized Query)
- XSS 방지 (입력 검증 및 이스케이핑)

## 🐛 문제 해결

### SAP 연결 오류

**증상**: "SAP 연동 오류: Connection timeout"

**해결방법**:

1. SAP 시스템 상태 확인
2. 네트워크 연결 확인
3. 환경 변수 확인 (SAP_URL, SAP_USERNAME, SAP_PASSWORD)
4. 재시도 로직 확인 (최대 3회)

### 동기화 실패

**증상**: "동기화 중 오류가 발생했습니다"

**해결방법**:

1. 에러 로그 확인
2. SAP 데이터 형식 검증
3. Zod 스키마 검증 오류 확인
4. 데이터베이스 제약 조건 확인

### 성능 저하

**증상**: 페이지 로딩이 느림

**해결방법**:

1. TanStack Query 캐시 확인
2. 데이터베이스 인덱스 확인
3. 페이지 크기 조정 (기본값: 30)
4. 가상 스크롤링 활성화

## 📚 참고 자료

### 내부 문서

- [Requirements](./requirements.md) - 요구사항 정의
- [Design](./design.md) - 설계 문서
- [Tasks](./tasks.md) - 구현 계획

### 외부 문서

- [SAP Cloud SDK](https://sap.github.io/cloud-sdk/)
- [OData V2 Protocol](https://www.odata.org/documentation/odata-version-2-0/)
- [TanStack Query](https://tanstack.com/query/latest)
- [Supabase](https://supabase.com/docs)
- [Next.js](https://nextjs.org/docs)

## 🤝 기여 가이드

### 코드 스타일

- TypeScript strict mode 사용
- ESLint 및 Prettier 규칙 준수
- 컴포넌트는 함수형으로 작성
- Custom Hook은 `use` 접두사 사용

### 커밋 메시지

```
feat: 새로운 기능 추가
fix: 버그 수정
docs: 문서 수정
style: 코드 포맷팅
refactor: 코드 리팩토링
test: 테스트 추가
chore: 빌드 설정 등
```

### Pull Request

1. Feature 브랜치 생성
2. 작업 완료 후 PR 생성
3. 코드 리뷰 요청
4. 승인 후 Merge

## 📞 문의

Master Data Module 관련 문의사항이 있으시면 Kiro AI Assistant에게 요청해주세요.

---

**최종 업데이트:** 2025-01-16  
**작성자:** Kiro AI Assistant  
**버전:** 1.0.0
