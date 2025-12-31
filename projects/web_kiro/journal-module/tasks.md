# Implementation Plan

- [ ] 1. 데이터베이스 스키마 및 RLS 정책 설정
  - 전표 헤더, 라인, 실패 큐, 환율 스냅샷, 이력 테이블 생성
  - RLS 정책으로 권한 기반 접근 제어 구현
  - 인덱스 및 제약 조건 설정
  - _Requirements: F-JRN-001, F-JRN-002, F-JRN-003, F-JRN-006_

- [ ] 1.1 전표 테이블 스키마 생성
  - `VCH_JOURNAL_HDR`, `VCH_JOURNAL_LINE` 테이블 생성
  - 상태 체크 제약 조건 및 인덱스 추가
  - _Requirements: F-JRN-001_

- [ ] 1.2 실패 큐 및 환율 테이블 생성
  - `VCH_FAILED_QUEUE`, `VCH_EXCHANGE_RATE` 테이블 생성
  - 재시도 관련 인덱스 및 제약 조건 설정
  - _Requirements: F-JRN-003, F-JRN-005_

- [ ] 1.3 이력 테이블 및 감사 로그 설정
  - `VCH_JOURNAL_HISTORY` 테이블 생성 (Append Only)
  - 이력 기록 트리거 함수 작성
  - _Requirements: F-JRN-006_

- [ ] 1.4 RLS 정책 구현
  - 전표 헤더/라인 조회 권한 정책
  - 실패 큐 운영자 전용 정책
  - 이력 조회 전용 정책
  - _Requirements: F-JRN-006, N-JRN-003_

- [ ] 2. 핵심 서비스 레이어 구현
  - 매핑, 멱등성, SAP 어댑터, 재시도 큐, 감사 퍼블리셔 서비스 개발
  - 각 서비스의 단위 테스트 작성
  - _Requirements: F-JRN-001, F-JRN-002, F-JRN-004, F-JRN-005, F-JRN-006_

- [ ] 2.1 Mapper Service 구현
  - 결재 데이터 → 전표 DTO 변환 로직
  - 차변/대변 검증 함수
  - 프로젝트/코스트센터 매핑 규칙
  - _Requirements: F-JRN-001_

- [ ] 2.2 Idempotency Service 구현
  - 멱등키 생성 및 검증 로직
  - Redis 락 획득/해제 메커니즘
  - DB unique 제약과 이중 검증
  - _Requirements: F-JRN-002_

- [ ] 2.3 SAP Adapter 구현
  - OData $batch 전송 로직
  - SOAP WS-Security 인증 및 전송
  - 토큰 관리 및 갱신
  - Exponential backoff 재시도 전략
  - _Requirements: F-JRN-004, N-JRN-002_

- [ ] 2.4 Retry Queue Service 구현
  - 실패 큐 enqueue/dequeue 로직
  - 재시도 대상 조회 및 스케줄링
  - Redis + DB 이중 저장 메커니즘
  - _Requirements: F-JRN-005_

- [ ] 2.5 Audit Publisher 구현
  - 이력 기록 함수
  - 감사 이벤트 발행
  - 민감 데이터 마스킹 유틸리티
  - _Requirements: F-JRN-006_

- [ ] 3. API 엔드포인트 구현
  - 전표 생성, 재시도, SAP 콜백, 환율 조회 API 개발
  - 입력 검증 및 오류 처리
  - _Requirements: F-JRN-001, F-JRN-003, F-JRN-004, F-JRN-005_

- [ ] 3.1 POST /api/journal/create 구현
  - 입력 검증 (Zod 스키마)
  - 멱등키 검사 및 락 획득
  - 전표 헤더/라인 저장
  - SAP Adapter 비동기 호출
  - _Requirements: F-JRN-001, F-JRN-002_

- [ ] 3.2 POST /api/journal/retry 구현
  - 운영자 권한 검증
  - 큐 항목 조회 및 재처리 실행
  - 재시도 결과 반환
  - _Requirements: F-JRN-005_

- [ ] 3.3 POST /api/journal/sap-callback 구현
  - WS-Security 서명 검증
  - SAP 응답 파싱 및 상태 업데이트
  - 성공 시 예산 이벤트 발행
  - 실패 시 큐 적재
  - _Requirements: F-JRN-004, F-JRN-005, F-JRN-007_

- [ ] 3.4 GET /api/journal/list 구현
  - 필터링 및 페이지네이션
  - RLS 기반 권한 필터링
  - 상태별 집계 정보 제공
  - _Requirements: F-JRN-008_

- [ ] 3.5 GET /api/journal/failures 구현
  - 실패 큐 조회 및 필터링
  - 재시도 예정 시각 계산
  - 실패 코드별 그룹화
  - _Requirements: F-JRN-008_

- [ ] 3.6 POST /api/journal/rates 구현
  - 환율 서비스 호출
  - 스냅샷 저장
  - Fallback 환율 처리
  - _Requirements: F-JRN-003_

- [ ] 3.7 POST /api/journal/upload 구현
  - 엑셀 파일 업로드 및 파싱 (xlsx 라이브러리 사용)
  - 헤더(6행) 및 데이터(7행 이후) 추출
  - 필수 컬럼 검증 (전기일자, 차대 구분, 계정 코드, 전표통화금액, 통화키)
  - 금액 계산 검증 (전표통화금액 × 환율 = 현지금액)
  - 차변/대변 균형 검증
  - 배치 전표 생성 및 행별 성공/실패 결과 반환
  - _Requirements: F-JRN-009_

- [ ] 4. 운영 UI 구현 (BasePageWithTree 템플릿 활용)
  - 전표 목록, 실패 큐, 이력 조회 화면 개발
  - TanStack Query 기반 데이터 페칭
  - 공통 템플릿 기반 일관된 UX 제공
  - _Requirements: F-JRN-008_

- [ ] 4.1 전표 목록 페이지 구현
  - BasePageWithTree 템플릿 적용
  - 트리 구조 데이터 변환 로직 (상태별 → 날짜별 → 전표 항목)
  - 전표 컬럼 정의 (ColumnDef 배열)
  - 필터링 설정 (상태, 전기일자, 금액)
  - 실시간 폴링 (TanStack Query refetchInterval: 30초)
  - 전표 상태 업데이트 핸들러
  - _Requirements: F-JRN-008_

- [ ] 4.2 실패 큐 모니터링 페이지 구현
  - BasePageWithTree 템플릿 적용
  - 트리 구조 데이터 변환 (실패 코드별 → 실패 건)
  - 실패 큐 컬럼 정의 (재시도 횟수, 다음 재시도 시각 포함)
  - 재시도/취소 액션 핸들러
  - 실패 코드별 필터링
  - 카운트다운 타이머 컴포넌트 통합
  - _Requirements: F-JRN-008_

- [ ] 4.3 전표 이력 페이지 구현
  - BasePageWithTree 템플릿 적용
  - 트리 구조 데이터 변환 (전표별 → 이력 항목)
  - 이력 컬럼 정의 (액션 유형, 실행자, 타임스탬프)
  - 상세 payload 모달 구현
  - 감사 로그 엑셀 다운로드 (transformDataForDownload 활용)
  - 민감 데이터 마스킹 표시
  - _Requirements: F-JRN-006, F-JRN-008_

- [ ] 4.4 공통 컴포넌트 개발
  - `JournalStatusBadge` 컴포넌트 (상태별 색상 매핑)
  - `JournalAmountCell` 컴포넌트 (통화 포맷팅)
  - `RetryCountdownTimer` 컴포넌트 (재시도 카운트다운)
  - `PayloadViewerModal` 컴포넌트 (JSON payload 표시)
  - _Requirements: F-JRN-008_

- [ ] 4.5 트리 데이터 변환 유틸리티 구현
  - `transformJournalsToTree` 함수 (상태별/날짜별 그룹화)
  - `transformFailureQueueToTree` 함수 (실패 코드별 그룹화)
  - `transformHistoryToTree` 함수 (전표별 그룹화)
  - 트리 노드 ID 생성 로직
  - _Requirements: F-JRN-008_

- [ ] 5. 배치 작업 및 자동화 구현
  - 재시도 Cron, 환율 동기화, 감사 로그 백업, 헬스체크 작업 설정
  - _Requirements: F-JRN-005, N-JRN-001, N-JRN-004_

- [ ] 5.1 재시도 Cron Job 구현
  - Supabase Edge Function 또는 Serverless Cron 설정
  - 5분 주기 재시도 대상 조회 및 실행
  - 재시도 결과 로깅
  - _Requirements: F-JRN-005_

- [ ] 5.2 환율 동기화 작업 구현
  - 매시간 환율 최신화
  - Fallback 환율 저장
  - 환율 서비스 장애 감지 및 알림
  - _Requirements: F-JRN-003_

- [ ] 5.3 감사 로그 백업 작업 구현
  - 매일 02:00 감사 로그 외부 백업
  - S3/Supabase Storage에 암호화 저장
  - 7년 보존 정책 적용
  - _Requirements: F-JRN-006, N-JRN-004_

- [ ] 5.4 SAP 헬스체크 작업 구현
  - 10분 주기 OData/SOAP 엔드포인트 상태 확인
  - 장애 감지 시 알림 발송
  - 서킷브레이커 상태 모니터링
  - _Requirements: N-JRN-001_

- [ ] 6. 통합 테스트 및 검증
  - 전체 플로우 통합 테스트
  - 성능 테스트 및 부하 테스트
  - 보안 테스트
  - _Requirements: All_

- [ ] 6.1 전표 생성 플로우 통합 테스트
  - 결재 이벤트 → 전표 생성 → SAP 전송 → 응답 처리
  - 성공 시나리오 및 예산 이벤트 발행 확인
  - _Requirements: F-JRN-001, F-JRN-004, F-JRN-007_

- [ ] 6.2 재처리 플로우 통합 테스트
  - 실패 감지 → 큐 적재 → 자동 재시도 → 성공
  - 3회 실패 후 수동 재처리 시나리오
  - _Requirements: F-JRN-005_

- [ ] 6.3 멱등성 및 중복 방지 테스트
  - 동일 멱등키 동시 요청 테스트
  - Redis 락 및 DB unique 제약 검증
  - _Requirements: F-JRN-002_

- [ ] 6.4 환율 스냅샷 테스트
  - 환율 조회 및 저장
  - Fallback 환율 적용
  - 재처리 시 기존 스냅샷 재사용
  - _Requirements: F-JRN-003_

- [ ]\* 6.5 성능 테스트
  - 단건 전표 생성 응답 시간 (목표: 2초 이내)
  - 배치 처리 성능 (목표: 1만건/시간)
  - 동시 요청 처리 (목표: 100건/초)
  - _Requirements: N-JRN-002_

- [ ]\* 6.6 보안 테스트
  - WS-Security 서명 검증
  - 권한 우회 시도 차단
  - 감사 로그 변조 방지
  - 민감 데이터 마스킹 확인
  - _Requirements: N-JRN-003_

- [ ] 7. 모니터링 및 알림 설정
  - Grafana/Metabase 대시보드 구성
  - Slack/PagerDuty 알림 연동
  - _Requirements: F-JRN-008, N-JRN-001_

- [ ] 7.1 메트릭 수집 설정
  - 전표 생성 성공률
  - 평균 응답 시간
  - 실패 큐 크기
  - 재시도 횟수
  - SAP 호출 성공률
  - _Requirements: F-JRN-008_

- [ ] 7.2 대시보드 구성
  - Grafana/Metabase에 전표 지표 시각화
  - 실시간 상태 모니터링
  - 트렌드 분석 차트
  - _Requirements: F-JRN-008_

- [ ] 7.3 알림 규칙 설정
  - 실패 큐 10건 이상 알림
  - 재시도 3회 이상 알림
  - 응답 지연 5초 이상 알림
  - SAP 호출 실패율 1% 이상 알림
  - _Requirements: N-JRN-001_

- [ ] 8. 배포 및 운영 준비
  - 환경 변수 설정
  - 마이그레이션 적용
  - 운영 문서 작성
  - _Requirements: All_

- [ ] 8.1 환경 변수 및 시크릿 설정
  - SAP 엔드포인트 및 인증 정보
  - Redis 연결 문자열
  - 환율 API 키
  - 알림 Webhook URL
  - _Requirements: N-JRN-003_

- [ ] 8.2 데이터베이스 마이그레이션 적용
  - 운영 환경에 스키마 적용
  - RLS 정책 검증
  - 인덱스 성능 확인
  - _Requirements: All_

- [ ] 8.3 SAP 연동 설정 및 테스트
  - 테스트 환경 연동 확인
  - 인증서 및 방화벽 설정
  - 운영 환경 전환 준비
  - _Requirements: F-JRN-004_

- [ ] 8.4 운영 문서 작성
  - API 사용 가이드
  - 재처리 매뉴얼
  - 장애 대응 절차
  - 모니터링 가이드
  - _Requirements: F-JRN-008_
