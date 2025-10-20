# Implementation Plan

## Task List

- [x] 1. Supabase 데이터베이스 스키마 생성
  - `wbs_hierarchy_master`, `wbs_hierarchy_texts`, `system_sync_logs` 테이블 생성
  - 필요한 인덱스 및 제약조건 추가
  - 마이그레이션 스크립트 작성 및 실행
  - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [x] 2. SAP OData 클라이언트 타입 정의 및 인터페이스 구현
  - `SapWbsNode`, `SapWbsNodeText` 인터페이스 정의
  - `WbsHierarchyNode`, `WbsTreeNode` 인터페이스 정의
  - `SyncResult`, `FetchOptions` 인터페이스 정의
  - _Requirements: 1.1, 1.2_

- [x] 3. sapWbsHierarchyService 핵심 로직 구현
  - [x] 3.1 SAP OData 데이터 조회 함수 구현
    - `fetchHierarchyFromSap()` 메서드 구현
    - SAP SDK를 사용한 `C_FinWbsElementHierarchyNode` 조회
    - `expand('toText')` 옵션으로 다국어 텍스트 동시 조회
    - 페이지네이션 처리 (최대 1000건)
    - _Requirements: 1.1, 1.2_

  - [x] 3.2 SAP 데이터 변환 로직 구현
    - `transformSapData()` 메서드 구현
    - SAP 형식을 Supabase 형식으로 변환
    - `level` 계산 (부모-자식 관계 기반)
    - `is_leaf` 계산 (하위 노드 존재 여부)
    - 유효기간 검증 및 `is_active` 설정
    - _Requirements: 1.7, 2.2_

  - [x] 3.3 Supabase 저장 로직 구현
    - `syncToSupabase()` 메서드 구현
    - 배치 upsert (1000건 단위)
    - 트랜잭션 처리로 원자성 보장
    - 중복 키 처리 (`hierarchy_node`, `validity_end_date`)
    - _Requirements: 1.5, 2.4_

  - [x] 3.4 트리 구조 빌드 로직 구현
    - `buildTree()` 메서드 구현
    - 평탄화된 데이터를 계층 구조로 변환
    - 순환 참조 감지 및 처리
    - 필터링 지원 (companyCode, controllingArea)
    - _Requirements: 3.3, 7.2_

- [x] 4. WBS Hierarchy API 엔드포인트 구현
  - [x] 4.1 트리 조회 API 구현
    - `GET /api/masterdata/wbs-hierarchy` 라우트 생성
    - 쿼리 파라미터 파싱 ($top, $skip, $filter)
    - Supabase 조회 및 트리 구조 변환
    - Redis 캐싱 적용 (TTL 1시간)
    - 응답 형식: `WbsHierarchyApiResponse`
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 4.2 Value Help API 구현
    - `GET /api/masterdata/wbs-hierarchy/value-help` 라우트 생성
    - 검색어 기반 필터링 (코드, 이름, 경로)
    - 전문 검색 인덱스 활용
    - 페이지네이션 지원 (50건 단위)
    - 경로 문자열 생성 로직
    - _Requirements: 4.1, 4.2, 4.3_

  - [x] 4.3 오류 처리 및 검증 추가
    - 쿼리 파라미터 검증 (Zod 스키마)
    - 오류 응답 표준화 (`ApiErrorResponse`)
    - 인증 미들웨어 적용
    - _Requirements: 7.1_

- [x] 5. WBS 계층 관리 페이지 구현
  - [x] 5.1 페이지 기본 구조 생성
    - `app/masterdata/wbs-hierarchy/page.tsx` 파일 생성
    - BasePage 또는 BasePageWithTree 템플릿 활용
    - 페이지 레이아웃 및 헤더 구성
    - _Requirements: 5.1_

  - [x] 5.2 WBS 데이터 조회 훅 구현
    - `hooks/use-wbs-hierarchy.ts` 파일 생성
    - API 호출 및 상태 관리
    - 로딩, 오류 상태 처리
    - 캐싱 및 재조회 로직
    - _Requirements: 3.1, 5.1_

  - [x] 5.3 TreeTable 컴포넌트 통합
    - TreeTable에 WBS 데이터 연결
    - 컬럼 정의 (코드, 명칭, 노드 유형, 유효기간, 상태)
    - 읽기 전용 모드 설정
    - 트리 확장/축소 기능 활성화
    - _Requirements: 5.1, 5.2, 5.3_

  - [x] 5.4 수동 동기화 버튼 구현
    - "SAP 동기화" 버튼 추가
    - 동기화 API 호출 (`POST /api/masterdata/wbs-hierarchy/sync`)
    - 진행 상태 표시 (프로그레스 바)
    - 완료 알림 (토스트 메시지)
    - _Requirements: 1.1, 5.6_

  - [x] 5.5 필터링 기능 구현
    - TableFilterBar 통합
    - 기본 필터 (코드, 이름, 노드 유형)
    - 고급 필터 (회사 코드, 관리 영역, 유효기간)
    - _Requirements: 5.4_

- [x] 6. Value Help Dialog 컴포넌트 구현
  - [x] 6.1 WbsHierarchyValueHelp 컴포넌트 생성
    - `components/value-help/WbsHierarchyValueHelp.tsx` 파일 생성
    - ValueHelpDialog 기반 구조 구현
    - Props 인터페이스 정의
    - _Requirements: 4.1_

  - [x] 6.2 검색 및 선택 기능 구현
    - 검색어 입력 및 debounce 처리 (300ms)
    - Value Help API 호출
    - 검색 결과 테이블 표시
    - 단일/다중 선택 지원
    - _Requirements: 4.2, 4.3_

  - [x] 6.3 계층 경로 표시 및 검증
    - 노드 경로 문자열 표시
    - 집계용 노드 선택 불가 처리
    - 유효기간 경과 노드 경고 표시
    - _Requirements: 4.3, 4.4, 4.5_

- [ ] 7. 예산 편성 화면 WBS 연동
  - [ ] 7.1 예산 편성 페이지에 WBS 필드 추가
    - `bud_planning_items_master` 테이블 컬럼 확인
    - WBS 요소 입력 필드 추가
    - Value Help 버튼 연결
    - _Requirements: 5.5_

  - [ ] 7.2 WBS Value Help 통합
    - WbsHierarchyValueHelp 다이얼로그 연결
    - 선택된 WBS 값 반영
    - WBS 코드 및 설명 자동 입력
    - _Requirements: 5.5_

- [ ] 8. 동기화 로깅 및 모니터링 구현
  - [ ] 8.1 동기화 로그 기록 로직 추가
    - `system_sync_logs` 테이블에 로그 저장
    - 동기화 시작/완료 시간 기록
    - 성공/실패 건수 집계
    - 오류 메시지 및 스택 트레이스 저장
    - _Requirements: 6.1, 6.2, 6.3_

  - [ ] 8.2 동기화 상태 조회 API 구현
    - `GET /api/masterdata/wbs-hierarchy/sync-status` 라우트 생성
    - 최근 동기화 이력 조회
    - 성공률 및 평균 소요 시간 계산
    - _Requirements: 6.5_

  - [ ] 8.3 경고 알림 로직 구현
    - 유효기간 경과 노드 감지
    - 예산 항목 연결 여부 확인
    - 경고 리포트 생성
    - _Requirements: 6.4_

- [ ] 9. 데이터 무결성 검증 로직 구현
  - 필수 필드 검증 (hierarchy_node, wbs_element_hierarchy, node_type)
  - 순환 참조 감지 알고리즘 구현
  - 집계용 노드 분류 로직
  - 중복 노드 처리 (validity_end_date 기준)
  - 부모 노드 존재 여부 검증
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ] 10. 성능 최적화 적용
  - [ ] 10.1 Redis 캐싱 구현
    - Redis 클라이언트 설정
    - 캐시 키 전략 정의
    - TTL 설정 (1시간)
    - 캐시 무효화 로직 (동기화 완료 시)
    - _Requirements: 8.3_

  - [ ] 10.2 데이터베이스 쿼리 최적화
    - 재귀 CTE를 사용한 트리 조회 쿼리 작성
    - 인덱스 활용 확인
    - 쿼리 실행 계획 분석
    - _Requirements: 8.1, 8.4_

  - [ ] 10.3 프론트엔드 최적화
    - useMemo를 사용한 트리 구조 캐싱
    - 컬럼 정의 메모이제이션
    - 지연 로딩 구현 (레벨 2까지 초기 로드)
    - _Requirements: 8.1, 8.5_

- [ ] 11. 오류 처리 및 사용자 피드백 개선
  - SAP 연결 오류 처리 및 메시지 표시
  - 데이터 변환 오류 처리 (건너뛰기)
  - Supabase 저장 오류 처리 (롤백)
  - 로딩 실패 시 재시도 버튼 제공
  - 동기화 실패 시 로그 다운로드 기능
  - _Requirements: 1.6_

- [ ] 12. 통합 테스트 및 검증
  - [ ] 12.1 SAP 연동 테스트
    - SAP OData 서비스 호출 테스트 (Mock)
    - 데이터 변환 정확성 검증
    - 오류 시나리오 테스트
    - _Requirements: 1.1, 1.2_

  - [ ] 12.2 API 엔드포인트 테스트
    - 트리 조회 API 테스트
    - Value Help API 테스트
    - 캐싱 동작 검증
    - _Requirements: 3.1, 4.1_

  - [ ] 12.3 UI 통합 테스트
    - TreeTable 렌더링 테스트
    - Value Help Dialog 검색 테스트
    - 동기화 버튼 동작 테스트
    - _Requirements: 5.1, 5.5_

- [ ] 13. 문서화 및 배포 준비
  - API 문서 작성 (엔드포인트, 파라미터, 응답 형식)
  - 사용자 가이드 작성 (동기화 방법, Value Help 사용법)
  - 환경 변수 설정 가이드
  - 데이터베이스 마이그레이션 가이드
  - _Requirements: 모든 요구사항_
