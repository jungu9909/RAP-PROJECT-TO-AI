# Common 모듈 구현 계획

## 구현 완료 항목

### ✅ 완료된 기능

- [x] 공통코드 관리 (CRUD)
- [x] 시스템 설정 관리 (CRUD)
- [x] 배치 작업 처리 API
- [x] BasePage 템플릿
- [x] BaseTable 템플릿
- [x] BasePageWithTree 템플릿
- [x] Zod 스키마 검증
- [x] XSS 방지 (sanitizeString)
- [x] 프로그레스 오버레이
- [x] Excel 템플릿 다운로드
- [x] 무한 스크롤

## 미구현 항목 (우선순위 순)

- [ ] 1. ValueHelp 팝업 시스템
  - 표준화된 검색/선택 다이얼로그
  - 동적 데이터소스 연결
  - 단일/다중 선택 모드
  - 실시간 검색 (debounce)
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 3.10_

- [ ] 2. 첨부파일 관리 시스템
  - 파일 업로드/다운로드
  - Supabase Storage 연동
  - 파일 타입 및 크기 검증
  - 바이러스 스캔
  - 파일 버전 관리
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 4.10_

- [ ] 3. 통합 로그 관리 시스템
  - 시스템 로그 수집
  - 사용자 활동 추적
  - 보안 이벤트 로그
  - 로그 조회 및 필터링
  - 자동 아카이빙
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 5.10_

- [ ] 4. 회계연도 관리 시스템
  - 회계연도 CRUD
  - 현재 연도 설정
  - 연도 상태 관리 (OPEN/CLOSED)
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_

- [ ] 5. 공통코드 계층 구조 개선
  - 계층형 트리 뷰
  - 드래그앤드롭 정렬
  - 계층 경로 표시
  - _Requirements: 1.5, 1.6_

- [ ] 6. 시스템 설정 고급 기능
  - JSON 설정 에디터
  - 설정 변경 이력 조회
  - 설정 그룹 관리
  - _Requirements: 2.6, 2.9_

## 구현 태스크 상세

### Task 1: ValueHelp 팝업 시스템

- [ ] 1.1 ValueHelp 컴포넌트 구조 설계
  - ValueHelpDialog 컴포넌트 생성
  - ValueHelpConfig 인터페이스 정의
  - ValueHelpColumn 타입 정의
  - _Requirements: 3.1_

- [ ] 1.2 ValueHelp API 엔드포인트 구현
  - `/api/common/valuehelp` GET 엔드포인트
  - 동적 엔티티 타입 처리
  - 검색 및 필터링 로직
  - 페이지네이션 구현
  - _Requirements: 3.2, 3.6_

- [ ] 1.3 ValueHelp UI 구현
  - 다이얼로그 레이아웃
  - 검색 입력 필드 (debounce 300ms)
  - 데이터 테이블 표시
  - 단일/다중 선택 모드
  - _Requirements: 3.2, 3.3, 3.4, 3.5_

- [ ] 1.4 ValueHelp 정렬 및 필터 기능
  - 컬럼 정렬 기능
  - 필터 조건 적용
  - 필터 초기화
  - _Requirements: 3.7, 3.8_

- [ ] 1.5 ValueHelp 성능 최적화
  - 로딩 인디케이터 (2초 초과 시)
  - 결과 캐싱
  - 가상 스크롤링 (대량 데이터)
  - _Requirements: 3.9_

- [ ] 1.6 ValueHelp 권한 연동
  - 사용자 권한 기반 데이터 필터링
  - 조직 범위 제한
  - _Requirements: 3.10_

- [ ]\* 1.7 단위 테스트 작성
  - ValueHelp 컴포넌트 테스트
  - API 엔드포인트 테스트
  - 검색 및 필터링 테스트
  - _Requirements: 3.1, 3.2, 3.3_

### Task 2: 첨부파일 관리 시스템

- [ ] 2.1 데이터베이스 스키마 생성
  - `cmn_attachments` 테이블 생성
  - 인덱스 및 RLS 정책 설정
  - _Requirements: 4.3_

- [ ] 2.2 파일 업로드 API 구현
  - `/api/common/files/upload` POST 엔드포인트
  - 파일 크기 검증 (최대 10MB)
  - 파일 타입 검증 (PDF, DOC, DOCX, XLS, XLSX, JPG, PNG)
  - Supabase Storage 업로드
  - 메타데이터 DB 저장
  - _Requirements: 4.1, 4.2, 4.3_

- [ ] 2.3 파일 다운로드 API 구현
  - `/api/common/files/download` GET 엔드포인트
  - 접근 권한 검증
  - Supabase Storage에서 파일 조회
  - _Requirements: 4.5_

- [ ] 2.4 파일 삭제 API 구현
  - `/api/common/files/delete` DELETE 엔드포인트
  - Storage 및 DB에서 삭제
  - _Requirements: 4.6_

- [ ] 2.5 파일 업로드 UI 컴포넌트
  - FileUploader 컴포넌트 생성
  - 드래그앤드롭 지원
  - 업로드 진행률 표시
  - 다중 파일 업로드
  - _Requirements: 4.9, 4.10_

- [ ] 2.6 파일 버전 관리
  - 동일 파일의 여러 버전 저장
  - 버전 이력 조회
  - _Requirements: 4.8_

- [ ] 2.7 바이러스 스캔 연동
  - 파일 업로드 시 바이러스 스캔
  - 스캔 결과 기록
  - _Requirements: 4.4_

- [ ] 2.8 파일 엔티티 연결
  - 파일과 엔티티 연결 정보 저장
  - 엔티티별 파일 목록 조회
  - _Requirements: 4.7_

- [ ]\* 2.9 통합 테스트 작성
  - 파일 업로드 플로우 테스트
  - 파일 다운로드 테스트
  - 파일 삭제 테스트
  - _Requirements: 4.1, 4.2, 4.3, 4.5, 4.6_

### Task 3: 통합 로그 관리 시스템

- [ ] 3.1 데이터베이스 스키마 생성
  - `cmn_system_logs` 테이블 생성 (파티셔닝)
  - 월별 파티션 생성
  - 인덱스 설정
  - _Requirements: 5.1_

- [ ] 3.2 로그 수집 API 구현
  - `/api/common/logs` POST 엔드포인트
  - 로그 레벨별 분류 (ERROR, WARN, INFO, DEBUG)
  - 로그 타입별 분류 (SYSTEM, USER_ACTIVITY, SECURITY)
  - _Requirements: 5.1, 5.2, 5.3_

- [ ] 3.3 로그 조회 API 구현
  - `/api/common/logs` GET 엔드포인트
  - 로그 레벨 필터링
  - 날짜 범위 필터링
  - 사용자별 필터링
  - 모듈별 필터링
  - _Requirements: 5.4, 5.5, 5.6, 5.7_

- [ ] 3.4 로그 자동 아카이빙
  - 90일 이상 로그 아카이빙 배치
  - 아카이브 테이블 생성
  - _Requirements: 5.8_

- [ ] 3.5 개인정보 마스킹
  - 로그 조회 시 PII 자동 마스킹
  - 마스킹 규칙 설정
  - _Requirements: 5.9_

- [ ] 3.6 로그 조회 UI 구현
  - LogViewer 컴포넌트 생성
  - 필터 UI
  - 로그 상세 조회
  - _Requirements: 5.4, 5.5, 5.6, 5.7_

- [ ] 3.7 로그 읽기 전용 정책
  - RLS 정책 설정
  - 수정/삭제 차단
  - _Requirements: 5.10_

- [ ]\* 3.8 통합 테스트 작성
  - 로그 수집 테스트
  - 로그 조회 테스트
  - 필터링 테스트
  - _Requirements: 5.1, 5.2, 5.3, 5.4_

### Task 4: 회계연도 관리 시스템

- [ ] 4.1 데이터베이스 스키마 확인
  - `cmn_fiscal_years` 테이블 확인
  - 인덱스 및 RLS 정책 확인
  - _Requirements: 6.1_

- [ ] 4.2 회계연도 CRUD API 구현
  - `/api/common/fiscal-years` 엔드포인트
  - 생성, 조회, 수정, 삭제
  - 연도 중복 검증
  - 날짜 유효성 검증
  - _Requirements: 6.1, 6.2, 6.3_

- [ ] 4.3 현재 회계연도 설정
  - 현재 연도 설정 로직
  - 기존 현재 연도 자동 해제
  - _Requirements: 6.4_

- [ ] 4.4 회계연도 상태 관리
  - 연도 종료 시 자동 CLOSED 처리
  - 배치 작업 구현
  - _Requirements: 6.5_

- [ ] 4.5 회계연도 관리 UI
  - FiscalYearsPage 컴포넌트 생성
  - CRUD 작업 UI
  - 현재 연도 표시
  - _Requirements: 6.6_

- [ ]\* 4.6 단위 테스트 작성
  - 회계연도 생성 테스트
  - 중복 검증 테스트
  - 날짜 유효성 테스트
  - _Requirements: 6.1, 6.2, 6.3_

### Task 5: 공통코드 계층 구조 개선

- [ ] 5.1 계층형 트리 뷰 구현
  - BasePageWithTree 템플릿 활용
  - 계층 구조 표시
  - 확장/축소 기능
  - _Requirements: 1.5_

- [ ] 5.2 드래그앤드롭 정렬
  - 드래그앤드롭 라이브러리 연동
  - 정렬 순서 저장
  - _Requirements: 1.6_

- [ ] 5.3 계층 경로 표시
  - 계층 경로 자동 계산
  - Breadcrumb 표시
  - _Requirements: 1.5_

- [ ]\* 5.4 E2E 테스트 작성
  - 트리 뷰 테스트
  - 드래그앤드롭 테스트
  - _Requirements: 1.5, 1.6_

### Task 6: 시스템 설정 고급 기능

- [ ] 6.1 JSON 설정 에디터
  - JSON 타입 설정 전용 에디터
  - JSON 유효성 검증
  - 포맷팅 기능
  - _Requirements: 2.6_

- [ ] 6.2 설정 변경 이력 조회
  - 설정 변경 이력 테이블 생성
  - 변경 이력 조회 API
  - 변경 이력 UI
  - _Requirements: 2.9_

- [ ] 6.3 설정 그룹 관리
  - 카테고리별 그룹화 개선
  - 그룹 접기/펼치기
  - _Requirements: 2.1_

- [ ]\* 6.4 통합 테스트 작성
  - JSON 에디터 테스트
  - 변경 이력 테스트
  - _Requirements: 2.6, 2.9_

## 구현 우선순위

### Phase 1: 핵심 기능 (2주)

1. ValueHelp 팝업 시스템
2. 회계연도 관리 시스템

### Phase 2: 파일 및 로그 (2주)

3. 첨부파일 관리 시스템
4. 통합 로그 관리 시스템

### Phase 3: 개선 기능 (1주)

5. 공통코드 계층 구조 개선
6. 시스템 설정 고급 기능

## 기술 스택

- **Frontend**: Next.js 14, shadcn/ui, TanStack Query, Zustand
- **Backend**: Next.js API Routes, Supabase
- **Database**: PostgreSQL (Supabase)
- **Storage**: Supabase Storage
- **Validation**: Zod, DOMPurify
- **Testing**: Jest, React Testing Library, Playwright

## 성공 기준

- [ ] 모든 요구사항의 Acceptance Criteria 충족
- [ ] API 응답시간 < 200ms
- [ ] 페이지 로딩 < 2초
- [ ] Excel 처리 속도 1만행/분 이상
- [ ] 테스트 커버리지 > 80%
- [ ] 모든 E2E 테스트 통과
- [ ] RLS 정책 적용 완료
- [ ] 에러 처리 및 로깅 완료
- [ ] XSS 및 SQL Injection 방지 완료
