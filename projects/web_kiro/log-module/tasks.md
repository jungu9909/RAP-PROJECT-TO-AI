# Implementation Plan

- [ ] 1. 데이터베이스 스키마 및 초기 설정
  - 로그 테이블 생성 (error_logs, user_activity_logs, api_call_logs, performance_logs)
  - 알림 관련 테이블 생성 (log_alert_config, log_alert_history)
  - 인덱스 생성 및 성능 최적화
  - 파티셔닝 함수 및 자동 정리 함수 구현
  - _Requirements: 1.1, 1.2, 6.5_

- [ ] 2. 데이터 모델 및 타입 정의
  - TypeScript 인터페이스 정의 (ErrorLog, UserActivityLog, ApiCallLog, AlertRule)
  - Enum 타입 정의 (LogLevel, ErrorType, ActivityType, Severity)
  - Supabase 클라이언트 타입 생성
  - _Requirements: 1.1, 1.3, 1.4_

- [ ] 3. 로그 서비스 레이어 구현
- [ ] 3.1 LogService 기본 기능 구현
  - 로그 검색 함수 (searchLogs)
  - 로그 상세 조회 함수 (getLogDetail)
  - 연관 로그 조회 함수 (getRelatedLogs)
  - 로그 생성 함수 (createLog)
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.7_

- [ ] 3.2 민감 정보 마스킹 기능 구현
  - maskSensitiveData 함수 구현
  - 민감 필드 목록 정의 (password, token, apiKey 등)
  - 재귀적 객체 마스킹 처리
  - _Requirements: 1.5, 8.3_

- [ ]\* 3.3 LogService 단위 테스트 작성
  - searchLogs 테스트
  - maskSensitiveData 테스트
  - getLogDetail 테스트
  - _Requirements: 2.2, 2.7_

- [ ] 4. 알림 서비스 구현
- [ ] 4.1 AlertService 기본 기능 구현
  - 알림 규칙 CRUD 함수 (createAlertRule, getAlertRules, updateAlertRule, deleteAlertRule)
  - 알림 발송 함수 (sendAlert)
  - 알림 이력 조회 함수 (getAlertHistory)
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ] 4.2 알림 채널 통합
  - 브라우저 알림 구현
  - 이메일 알림 구현 (SMTP)
  - 슬랙 알림 구현 (Webhook)
  - _Requirements: 5.3_

- [ ] 4.3 알림 중복 방지 로직 구현
  - 시간 창(time_window_minutes) 기반 중복 체크
  - 알림 발송 이력 관리
  - _Requirements: 5.6_

- [ ]\* 4.4 AlertService 단위 테스트 작성
  - createAlertRule 테스트
  - sendAlert 테스트
  - 중복 방지 로직 테스트
  - _Requirements: 5.1, 5.2, 5.6_

- [ ] 5. 분석 서비스 구현
- [ ] 5.1 AnalyticsService 메트릭 계산 함수 구현
  - getDashboardMetrics 함수 (총 로그 수, 오류율, 평균 응답시간, 활성 사용자 수)
  - getTimeSeriesData 함수 (시간별 로그 발생량)
  - getLogLevelDistribution 함수 (로그 레벨별 분포)
  - getServiceDistribution 함수 (서비스별 분포)
  - _Requirements: 4.1, 4.2, 4.3, 4.4_

- [ ] 5.2 AnalyticsService 성능 분석 함수 구현
  - getSlowApiRanking 함수 (느린 API 순위)
  - API별 평균 응답시간 계산
  - _Requirements: 4.5_

- [ ] 5.3 AnalyticsService 오류 분석 함수 구현
  - getTopErrors 함수 (자주 발생하는 오류 TOP 10)
  - 오류 발생 패턴 분석
  - _Requirements: 4.6_

- [ ]\* 5.4 AnalyticsService 단위 테스트 작성
  - getDashboardMetrics 테스트
  - getTimeSeriesData 테스트
  - getTopErrors 테스트
  - _Requirements: 4.1, 4.5, 4.6_

- [ ] 6. API 라우트 구현
- [ ] 6.1 로그 검색 API 구현
  - GET /api/logs/search 라우트 핸들러
  - 쿼리 파라미터 검증 (startDate, endDate, logLevel, serviceName, keyword)
  - 페이지네이션 처리
  - 권한 체크 (canViewLogs)
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 8.1, 8.2_

- [ ] 6.2 로그 통계 API 구현
  - GET /api/logs/statistics 라우트 핸들러
  - 기간별 통계 데이터 생성 (hour, day, week, month)
  - 캐싱 적용 (5분 TTL)
  - _Requirements: 4.1, 4.2, 4.3, 4.4_

- [ ] 6.3 실시간 로그 스트림 API 구현
  - GET /api/logs/stream 라우트 핸들러
  - Server-Sent Events (SSE) 또는 WebSocket 구현
  - Supabase Realtime 구독
  - 필터 적용 지원
  - _Requirements: 3.1, 3.2, 3.4_

- [ ] 6.4 알림 규칙 관리 API 구현
  - POST /api/logs/alerts 라우트 핸들러 (생성)
  - PUT /api/logs/alerts/[id] 라우트 핸들러 (수정)
  - DELETE /api/logs/alerts/[id] 라우트 핸들러 (삭제)
  - GET /api/logs/alerts 라우트 핸들러 (조회)
  - _Requirements: 5.1, 5.5_

- [ ]\* 6.5 API 라우트 통합 테스트 작성
  - 로그 검색 API 테스트
  - 로그 통계 API 테스트
  - 알림 규칙 API 테스트
  - _Requirements: 2.2, 4.1, 5.1_

- [ ] 7. 로깅 미들웨어 구현
- [ ] 7.1 LoggingMiddleware 기본 기능 구현
  - HTTP 요청/응답 로깅
  - trace_id 생성 및 전파
  - 처리 시간 측정
  - 오류 로깅
  - _Requirements: 1.2, 1.3_

- [ ] 7.2 미들웨어 적용 및 설정
  - Next.js middleware.ts 파일 생성
  - 로깅 대상 경로 설정
  - 제외 경로 설정 (정적 파일, 이미지 등)
  - _Requirements: 1.2_

- [ ] 8. 로그 목록 페이지 구현
- [ ] 8.1 LogListPage 컴포넌트 구현
  - BasePage 컴포넌트 활용
  - 로그 데이터 페칭 (TanStack Query)
  - 컬럼 정의 (timestamp, logLevel, serviceName, message, userId)
  - _Requirements: 2.1, 7.5_

- [ ] 8.2 필터링 기능 구현
  - TableFilterBar 통합
  - 시간 범위 필터 (절대 시간, 상대 시간)
  - 로그 레벨 필터 (다중 선택)
  - 서비스명 필터 (다중 선택)
  - 키워드 검색
  - _Requirements: 2.2, 2.3, 2.4, 2.5_

- [ ] 8.3 무한 스크롤 구현
  - BaseTable의 enableInfiniteScroll 옵션 활용
  - 페이지당 20건 로드
  - 스크롤 이벤트 처리
  - _Requirements: 7.5, 7.6_

- [ ] 8.4 엑셀 다운로드 기능 구현
  - showDataDownload 옵션 활성화
  - 템플릿 설정 (dataDownloadConfig)
  - 데이터 변환 함수 (transformDataForDownload)
  - _Requirements: 8.6_

- [ ] 9. 로그 상세 다이얼로그 구현
- [ ] 9.1 LogDetailDialog 컴포넌트 구현
  - Dialog UI 구성
  - 로그 상세 정보 표시 (기본 정보, 요청/응답 데이터, 스택 트레이스)
  - JSON 뷰어 통합
  - _Requirements: 2.7_

- [ ] 9.2 연관 로그 표시 기능 구현
  - 동일 trace_id 로그 조회
  - 연관 로그 목록 표시
  - 연관 로그 클릭 시 상세 정보 업데이트
  - _Requirements: 2.7_

- [ ] 10. 대시보드 페이지 구현
- [ ] 10.1 LogDashboardPage 컴포넌트 구현
  - 페이지 레이아웃 구성
  - 핵심 지표 카드 (총 로그 수, 오류율, 평균 응답시간, 활성 사용자 수)
  - 시간 범위 선택 UI
  - _Requirements: 4.1_

- [ ] 10.2 차트 컴포넌트 구현
  - 시간별 로그 발생량 라인 차트 (Recharts)
  - 로그 레벨별 분포 파이 차트
  - 서비스별 로그 현황 바 차트
  - _Requirements: 4.2, 4.3, 4.4_

- [ ] 10.3 성능 분석 탭 구현
  - API별 평균 응답시간 테이블
  - 느린 API 순위 차트
  - 응답시간 분포 히스토그램
  - _Requirements: 4.5_

- [ ] 10.4 오류 분석 탭 구현
  - 자주 발생하는 오류 TOP 10 테이블
  - 오류 발생 트렌드 차트
  - 해결 현황 표시
  - _Requirements: 4.6_

- [ ] 11. 실시간 모니터링 페이지 구현
- [ ] 11.1 RealTimeMonitorPage 컴포넌트 구현
  - 페이지 레이아웃 구성
  - WebSocket 연결 관리
  - 실시간 로그 스트림 표시
  - _Requirements: 3.1, 3.2_

- [ ] 11.2 실시간 필터링 기능 구현
  - 로그 레벨 필터
  - 서비스명 필터
  - 실시간 스트림에 필터 적용
  - _Requirements: 3.4_

- [ ] 11.3 스트림 제어 기능 구현
  - 일시정지/재개 버튼
  - 자동 스크롤 토글
  - 스트림 상태 표시
  - _Requirements: 3.3_

- [ ] 12. 알림 관리 페이지 구현
- [ ] 12.1 AlertRulesPage 컴포넌트 구현
  - BasePage 컴포넌트 활용
  - 알림 규칙 목록 표시
  - 알림 규칙 생성/수정/삭제 기능
  - _Requirements: 5.1, 5.5_

- [ ] 12.2 알림 규칙 생성 다이얼로그 구현
  - 알림 이름 입력
  - 로그 유형 선택
  - 조건 설정 (임계값, 연산자)
  - 알림 채널 선택 (브라우저, 이메일, 슬랙)
  - 수신자 목록 입력
  - _Requirements: 5.1_

- [ ] 12.3 알림 이력 페이지 구현
  - 알림 이력 목록 표시
  - 알림 레벨별 필터링
  - 시간 범위 필터링
  - _Requirements: 5.4_

- [ ] 13. 데이터 관리 기능 구현
- [ ] 13.1 로그 보관 정책 설정 페이지 구현
  - 테이블별 보관 기간 설정
  - 압축 설정
  - 아카이빙 설정
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [ ] 13.2 자동 정리 스케줄러 구현
  - 일일 정리 작업 스케줄링
  - cleanup_old_logs 함수 호출
  - 정리 결과 로깅
  - _Requirements: 6.1, 6.6_

- [ ] 13.3 파티션 관리 기능 구현
  - 월별 파티션 자동 생성
  - create_monthly_partitions 함수 호출
  - 파티션 상태 모니터링
  - _Requirements: 6.5_

- [ ] 14. 보안 및 권한 관리 구현
- [ ] 14.1 권한 체크 함수 구현
  - canViewLogs 함수
  - canViewSensitiveLogs 함수
  - canManageAlerts 함수
  - _Requirements: 8.1, 8.2_

- [ ] 14.2 감사 로깅 구현
  - 로그 조회 활동 기록
  - 로그 내보내기 활동 기록
  - 알림 규칙 변경 이력 기록
  - _Requirements: 8.4, 8.6_

- [ ] 14.3 데이터 암호화 구현
  - 저장 데이터 암호화 설정
  - Supabase 암호화 기능 활용
  - _Requirements: 8.5_

- [ ] 15. 성능 최적화 및 캐싱
- [ ] 15.1 데이터베이스 쿼리 최적화
  - 인덱스 활용 확인
  - 쿼리 실행 계획 분석
  - 느린 쿼리 최적화
  - _Requirements: 7.1, 7.2, 7.4_

- [ ] 15.2 캐싱 구현
  - 대시보드 메트릭 캐싱 (5분 TTL)
  - 통계 데이터 캐싱 (1분 TTL)
  - 캐시 무효화 전략
  - _Requirements: 7.2_

- [ ] 15.3 무한 스크롤 최적화
  - 가상 스크롤링 적용 검토
  - 렌더링 성능 최적화
  - 메모리 사용량 최적화
  - _Requirements: 7.5, 7.6_

- [ ]\* 16. E2E 테스트 작성
  - 로그 목록 페이지 테스트
  - 필터링 기능 테스트
  - 로그 상세 다이얼로그 테스트
  - 대시보드 페이지 테스트
  - 실시간 모니터링 페이지 테스트
  - 알림 관리 페이지 테스트
  - _Requirements: 2.1, 2.2, 4.1, 3.1, 5.1_

- [ ] 17. 문서화 및 배포 준비
- [ ] 17.1 API 문서 작성
  - API 엔드포인트 목록
  - 요청/응답 스키마
  - 에러 코드 정의
  - 사용 예제
  - _Requirements: 모든 요구사항_

- [ ] 17.2 사용자 가이드 작성
  - 로그 조회 방법
  - 필터링 사용법
  - 대시보드 활용법
  - 알림 설정 방법
  - _Requirements: 모든 요구사항_

- [ ] 17.3 배포 스크립트 작성
  - 데이터베이스 마이그레이션 스크립트
  - 환경 변수 설정 가이드
  - 배포 체크리스트
  - _Requirements: 모든 요구사항_

- [ ] 17.4 모니터링 설정
  - Supabase Dashboard 설정
  - Next.js Analytics 설정
  - 알림 설정 (시스템 오류 발생 시)
  - _Requirements: 7.1, 7.2, 7.3_
