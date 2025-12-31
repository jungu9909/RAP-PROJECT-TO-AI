# Implementation Plan

- [ ] 1. 데이터베이스 스키마 및 마이그레이션 설정
  - Supabase에 마스터 데이터 테이블 생성 (company_codes, cost_centers, gl_accounts, profit_centers, wbs_elements)
  - 각 테이블에 필요한 인덱스 생성 (코드, 상태, 동기화일시 등)
  - Row Level Security (RLS) 정책 설정
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1_

- [ ] 2. 데이터 모델 및 타입 정의
  - TypeScript 인터페이스 정의 (CompanyCode, CostCenter, GlAccount, ProfitCenter, WbsElement)
  - Zod 스키마 생성 및 검증 로직 구현
  - 공통 타입 정의 (FilterCondition, SyncResult, ODataQueryParams 등)
  - _Requirements: 1.4, 2.3, 3.2, 4.2, 5.3_

- [ ] 3. SAP OData 클라이언트 구현
- [ ] 3.1 SAP 연결 및 인증 설정
  - SAP Cloud SDK 설정 및 OData 클라이언트 초기화
  - 인증 헤더 및 연결 관리 로직 구현
  - _Requirements: 7.1, 7.7_

- [ ] 3.2 OData 쿼리 빌더 구현
  - OData 필터, 정렬, 페이징 쿼리 생성 로직
  - 배치 요청 처리 로직
  - _Requirements: 7.6, 7.4_

- [ ] 3.3 재시도 및 에러 핸들링 로직
  - 네트워크 타임아웃 및 재시도 로직 구현
  - SAP 에러 응답 파싱 및 로깅
  - _Requirements: 7.3, 7.5, 7.7_

- [ ]\* 3.4 SAP 클라이언트 단위 테스트
  - OData 쿼리 생성 테스트
  - 재시도 로직 테스트
  - 에러 핸들링 테스트
  - _Requirements: 7.1, 7.3, 7.5_

- [ ] 4. 마스터 데이터 서비스 레이어 구현
- [ ] 4.1 회사코드 동기화 서비스
  - SAP에서 회사코드 데이터 조회 로직
  - 데이터 변환 및 검증 (Zod 스키마)
  - Supabase upsert 로직 (배치 처리)
  - _Requirements: 1.2, 1.3, 7.2, 7.4_

- [ ] 4.2 코스트센터 동기화 서비스
  - SAP에서 코스트센터 데이터 조회 로직
  - 회사코드 필터링 지원
  - 데이터 변환 및 Supabase 저장
  - _Requirements: 2.2, 2.8_

- [ ] 4.3 GL계정 동기화 서비스
  - SAP에서 GL계정 데이터 조회 로직
  - 계정과목표 필터링 지원
  - 대차대조표/손익계산서 플래그 처리
  - _Requirements: 3.1, 3.9_

- [ ] 4.4 프로핏센터 동기화 서비스
  - SAP에서 프로핏센터 데이터 조회 로직
  - 관리영역 및 세그먼트 데이터 처리
  - _Requirements: 4.1, 4.6, 4.7_

- [ ] 4.5 WBS 계층구조 동기화 서비스
  - SAP에서 WBS 요소 및 계층 관계 조회
  - 부모-자식 관계 처리 및 레벨 계산
  - 계층 경로(path) 생성 로직
  - _Requirements: 5.2, 5.3, 5.4_

- [ ]\* 4.6 서비스 레이어 단위 테스트
  - 각 동기화 서비스 테스트
  - 데이터 변환 로직 테스트
  - 에러 핸들링 테스트
  - _Requirements: 7.2, 7.5_

- [ ] 5. API Routes 구현
- [ ] 5.1 회사코드 API 엔드포인트
  - GET /api/masterdata/company-codes (조회, 필터링, 페이징)
  - POST /api/masterdata/company-codes/sync (동기화)
  - _Requirements: 1.1, 1.2, 1.5, 1.8_

- [ ] 5.2 코스트센터 API 엔드포인트
  - GET /api/masterdata/cost-centers (조회, 필터링, 페이징)
  - POST /api/masterdata/cost-centers/sync (동기화)
  - _Requirements: 2.1, 2.2, 2.4, 2.5, 2.7_

- [ ] 5.3 GL계정 API 엔드포인트
  - GET /api/masterdata/gl-accounts (조회, 필터링, 페이징)
  - POST /api/masterdata/gl-accounts/sync (동기화)
  - _Requirements: 3.1, 3.5, 3.6_

- [ ] 5.4 프로핏센터 API 엔드포인트
  - GET /api/masterdata/profit-centers (조회, 필터링, 페이징)
  - POST /api/masterdata/profit-centers/sync (동기화)
  - _Requirements: 4.1, 4.3, 4.4, 4.6_

- [ ] 5.5 WBS 계층구조 API 엔드포인트
  - GET /api/masterdata/wbs-elements (조회, 계층 구조)
  - POST /api/masterdata/wbs-elements/sync (동기화)
  - _Requirements: 5.1, 5.2, 5.5_

- [ ] 5.6 API 미들웨어 구현
  - 인증 미들웨어
  - 에러 핸들링 미들웨어
  - 로깅 미들웨어
  - _Requirements: 7.5, 7.8_

- [ ]\* 5.7 API 통합 테스트
  - 각 엔드포인트 테스트
  - 필터링 및 페이징 테스트
  - 에러 응답 테스트
  - _Requirements: 1.5, 2.4, 3.5, 4.3_

- [ ] 6. Custom Hooks 구현
- [ ] 6.1 useCompanyCodes Hook
  - TanStack Query 기반 무한 스크롤 구현
  - 필터링 및 검색 지원
  - 캐싱 설정
  - _Requirements: 1.1, 1.5, 1.6, 1.8, 10.1, 10.2_

- [ ] 6.2 useCostCenters Hook
  - 무한 스크롤 및 필터링 구현
  - 회사코드 기반 필터링 지원
  - _Requirements: 2.1, 2.4, 2.5, 2.7_

- [ ] 6.3 useGlAccounts Hook
  - 무한 스크롤 및 필터링 구현
  - 계정 유형별 필터링 지원
  - _Requirements: 3.1, 3.5, 3.6_

- [ ] 6.4 useProfitCenters Hook
  - 무한 스크롤 및 필터링 구현
  - 관리영역 및 세그먼트 필터링 지원
  - _Requirements: 4.1, 4.3, 4.4_

- [ ] 6.5 useMasterDataSync Hook
  - 동기화 상태 관리
  - 성공/실패 콜백 처리
  - 마지막 동기화 시간 조회
  - _Requirements: 1.2, 1.3, 2.2, 2.8, 7.8_

- [ ]\* 6.6 Hooks 단위 테스트
  - 각 Hook의 데이터 페칭 테스트
  - 필터링 로직 테스트
  - 캐싱 동작 테스트
  - _Requirements: 10.1, 10.2, 10.6_

- [ ] 7. BasePage 템플릿 컴포넌트 구현
- [ ] 7.1 BasePage 컴포넌트 구조
  - 공통 레이아웃 및 헤더 구현
  - 데이터 테이블 통합
  - 로딩 및 에러 상태 처리
  - _Requirements: 1.1, 2.1, 3.1, 4.1_

- [ ] 7.2 필터링 및 검색 UI
  - FilterBar 컴포넌트 통합
  - 기본 필터 및 고급 필터 지원
  - 검색 입력 및 디바운싱
  - _Requirements: 1.5, 1.6, 2.4, 2.5, 3.5, 4.3, 4.4, 10.6_

- [ ] 7.3 동기화 섹션 UI
  - 동기화 버튼 및 진행 상태 표시
  - 마지막 동기화 시간 표시
  - 성공/실패 메시지 토스트
  - _Requirements: 1.2, 1.3, 2.2, 2.8, 7.8_

- [ ] 7.4 무한 스크롤 통합
  - IntersectionObserver 기반 무한 스크롤
  - 로딩 인디케이터 표시
  - _Requirements: 1.8, 2.7, 10.4_

- [ ] 7.5 읽기 전용 모드 처리
  - 추가/수정/삭제 버튼 숨김 처리
  - 읽기 전용 배지 표시
  - _Requirements: 1.7_

- [ ]\* 7.6 BasePage 컴포넌트 테스트
  - 렌더링 테스트
  - 필터링 및 검색 동작 테스트
  - 동기화 버튼 클릭 테스트
  - _Requirements: 1.1, 1.5, 1.6, 2.4_

- [ ] 8. 개별 페이지 컴포넌트 구현
- [ ] 8.1 회사코드 페이지
  - BasePage 템플릿 활용
  - 회사코드 전용 컬럼 정의
  - 상태 배지 렌더링
  - _Requirements: 1.1, 1.4, 1.5, 1.6_

- [ ] 8.2 코스트센터 페이지
  - BasePage 템플릿 활용
  - 코스트센터 전용 컬럼 정의
  - 유효기간 표시 및 필터링
  - _Requirements: 2.1, 2.3, 2.4, 2.5, 2.6_

- [ ] 8.3 GL계정 페이지
  - BasePage 템플릿 활용
  - GL계정 전용 컬럼 정의
  - 대차대조표/손익계산서 배지 표시
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.7, 3.8_

- [ ] 8.4 프로핏센터 페이지
  - BasePage 템플릿 활용
  - 프로핏센터 전용 컬럼 정의
  - 담당자 정보 표시
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.8_

- [ ] 8.5 WBS 계층구조 페이지
  - 트리 구조 컴포넌트 구현
  - 확장/축소 기능
  - 상세 정보 패널
  - _Requirements: 5.1, 5.4, 5.5_

- [ ]\* 8.6 페이지 E2E 테스트
  - 각 페이지 렌더링 테스트
  - 동기화 버튼 클릭 테스트
  - 필터링 및 검색 테스트
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1_

- [ ] 9. ValueHelp 팝업 컴포넌트 구현
- [ ] 9.1 ValueHelp 기본 구조
  - Dialog 기반 팝업 컴포넌트
  - 검색 입력 및 데이터 테이블
  - 단일/다중 선택 모드 지원
  - _Requirements: 6.1, 6.2, 6.5_

- [ ] 9.2 ValueHelp 데이터 로딩
  - 각 엔티티별 데이터 페칭
  - 실시간 검색 필터링
  - 로딩 인디케이터 표시
  - _Requirements: 6.2, 6.3, 6.7_

- [ ] 9.3 ValueHelp 선택 처리
  - 선택된 값 부모 컴포넌트 전달
  - 선택 상태 유지
  - 팝업 닫기 처리
  - _Requirements: 6.4, 6.6_

- [ ]\* 9.4 ValueHelp 컴포넌트 테스트
  - 렌더링 및 검색 테스트
  - 선택 동작 테스트
  - 다중 선택 테스트
  - _Requirements: 6.1, 6.2, 6.4, 6.5_

- [ ] 10. 마스터 데이터 대시보드 구현
- [ ] 10.1 대시보드 레이아웃
  - 엔티티별 카드 레이아웃
  - 레코드 수 및 동기화 시간 표시
  - 경고 표시 로직
  - _Requirements: 8.1, 8.2, 8.4_

- [ ] 10.2 전체 동기화 기능
  - 전체 동기화 버튼 구현
  - 순차적 동기화 로직
  - 진행률 바 표시
  - _Requirements: 8.5, 8.6_

- [ ] 10.3 대시보드 네비게이션
  - 엔티티 카드 클릭 시 상세 페이지 이동
  - 오류 발생 엔티티 강조 표시
  - _Requirements: 8.3, 8.7_

- [ ]\* 10.4 대시보드 테스트
  - 렌더링 테스트
  - 전체 동기화 테스트
  - 네비게이션 테스트
  - _Requirements: 8.1, 8.5, 8.3_

- [ ] 11. 데이터 내보내기 기능 구현
- [ ] 11.1 Excel 내보내기 로직
  - 현재 필터링된 데이터 수집
  - Excel 파일 생성 (xlsx 라이브러리 사용)
  - 파일명 생성 로직
  - _Requirements: 9.1, 9.2, 9.6_

- [ ] 11.2 내보내기 UI
  - 내보내기 버튼 추가
  - 대용량 데이터 경고 메시지
  - 다운로드 진행 상태 표시
  - _Requirements: 9.1, 9.5, 9.4_

- [ ] 11.3 컬럼 선택 처리
  - 숨겨진 컬럼 제외 로직
  - 표시된 컬럼만 내보내기
  - _Requirements: 9.2, 9.3_

- [ ]\* 11.4 내보내기 기능 테스트
  - Excel 파일 생성 테스트
  - 필터링된 데이터 내보내기 테스트
  - 파일명 형식 테스트
  - _Requirements: 9.1, 9.2, 9.6_

- [ ] 12. 성능 최적화 구현
- [ ] 12.1 TanStack Query 캐싱 설정
  - 캐시 시간 및 stale 시간 설정
  - 백그라운드 갱신 로직
  - _Requirements: 10.1, 10.2, 10.3_

- [ ] 12.2 가상 스크롤링 구현
  - @tanstack/react-virtual 통합
  - 대용량 데이터 렌더링 최적화
  - _Requirements: 10.4_

- [ ] 12.3 React 최적화
  - React.memo를 사용한 컴포넌트 메모이제이션
  - useMemo를 사용한 계산 최적화
  - 디바운싱 적용
  - _Requirements: 10.5, 10.6_

- [ ] 12.4 로딩 스켈레톤 구현
  - 데이터 로딩 중 스켈레톤 UI 표시
  - 사용자 경험 개선
  - _Requirements: 10.7_

- [ ]\* 12.5 성능 테스트
  - 대용량 데이터 렌더링 성능 측정
  - 캐싱 동작 검증
  - 메모리 사용량 모니터링
  - _Requirements: 10.1, 10.4, 10.5_

- [ ] 13. 에러 핸들링 및 로깅
- [ ] 13.1 에러 클래스 정의
  - MasterDataError, SapIntegrationError, SyncError, ValidationError 클래스 구현
  - 에러 코드 및 상태 코드 정의
  - _Requirements: 7.5, 7.7_

- [ ] 13.2 API 에러 핸들러
  - API Route 에러 핸들링 미들웨어
  - 에러 응답 표준화
  - _Requirements: 2.8, 5.6, 7.5_

- [ ] 13.3 프론트엔드 에러 핸들링
  - React Query 에러 핸들링
  - 토스트 메시지 표시
  - 재시도 로직
  - _Requirements: 1.3, 2.8, 7.5_

- [ ] 13.4 로깅 시스템
  - 동기화 로그 기록
  - 에러 로그 저장
  - _Requirements: 5.6, 7.5_

- [ ]\* 13.5 에러 핸들링 테스트
  - 각 에러 타입 테스트
  - 재시도 로직 테스트
  - 에러 메시지 표시 테스트
  - _Requirements: 7.3, 7.5, 7.7_

- [ ] 14. 통합 및 최종 검증
- [ ] 14.1 전체 기능 통합 테스트
  - 모든 엔티티 동기화 테스트
  - 페이지 간 네비게이션 테스트
  - ValueHelp 통합 테스트
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1, 6.1_

- [ ] 14.2 성능 및 부하 테스트
  - 대용량 데이터 동기화 테스트
  - 동시 사용자 시뮬레이션
  - _Requirements: 10.1, 10.4_

- [ ] 14.3 문서화
  - API 문서 작성
  - 컴포넌트 사용 가이드 작성
  - 동기화 프로세스 문서화
  - _Requirements: 모든 요구사항_

- [ ] 14.4 배포 준비
  - 환경 변수 설정 검증
  - SAP 연결 설정 확인
  - Supabase 마이그레이션 실행
  - _Requirements: 7.1, 7.2_
