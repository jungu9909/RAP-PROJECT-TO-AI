# Dashboard 모듈 구현 계획

## 개요

본 문서는 Dashboard 모듈의 구현을 위한 단계별 작업 계획입니다. Requirements와 Design 문서를 기반으로 작성되었으며, 테스트 주도 개발(TDD) 방식으로 점진적으로 구현합니다.

## 구현 작업 목록

- [ ] 1. 데이터베이스 스키마 및 Materialized Views 구축
  - 대시보드 캐시 테이블, 알림 테이블, 사용자 설정 테이블 생성
  - 예산 집행 현황 및 Drill-down 집계를 위한 Materialized Views 생성
  - 인덱스 및 제약조건 설정
  - _Requirements: 1.2, 2.1, 3.1, 12.3_

- [ ] 2. 공통 타입 정의 및 유틸리티 함수
  - 2.1 TypeScript 인터페이스 정의
    - KPI, Drill-down, Variance, Fund Daily 등 데이터 모델 인터페이스 작성
    - API 요청/응답 타입 정의
    - _Requirements: 4.1, 5.1, 6.1_

  - [ ] 2.2 유틸리티 함수 구현
    - KPI 계산 함수 (집행률, 증감률, 트렌드 방향)
    - Drill-down 계층 구조 빌드 함수
    - Variance 계산 함수
    - 날짜 포맷팅 및 숫자 포맷팅 함수
    - _Requirements: 4.2, 4.3, 9.2, 9.3_

  - [ ]\* 2.3 유틸리티 함수 단위 테스트
    - KPI 계산 로직 테스트
    - Drill-down 계층 구조 검증 테스트
    - Variance 계산 테스트
    - _Requirements: 4.1, 6.4, 9.2_

- [ ] 3. 캐싱 시스템 구현
  - 3.1 3단계 캐싱 클래스 구현
    - 메모리 캐시 레이어
    - 데이터베이스 캐시 레이어
    - 실시간 계산 레이어
    - TTL 관리 및 자동 만료
    - _Requirements: 12.4, 12.7_

  - [ ] 3.2 캐시 무효화 로직 구현
    - 데이터 변경 시 관련 캐시 자동 무효화
    - 수동 캐시 갱신 API
    - _Requirements: 12.4_

  - [ ]\* 3.3 캐싱 시스템 통합 테스트
    - 캐시 히트/미스 시나리오 테스트
    - TTL 만료 테스트
    - 캐시 무효화 테스트
    - _Requirements: 12.4_

- [ ] 4. KPI API 구현
  - 4.1 KPI 데이터 조회 API 엔드포인트
    - `/api/dashboard/kpi` GET 엔드포인트 구현
    - 개인/부서/경영층별 KPI 계산 로직
    - 캐싱 적용
    - 권한 검증
    - _Requirements: 1.1, 1.2, 2.1, 3.1, 11.1_

  - [ ] 4.2 KPI 데이터 집계 함수
    - Materialized View 기반 집계
    - 전월 대비 증감률 계산
    - 트렌드 방향 결정
    - _Requirements: 4.1, 4.2, 4.3_

  - [ ]\* 4.3 KPI API 통합 테스트
    - 정상 응답 테스트
    - 캐시 동작 테스트
    - 권한 검증 테스트
    - 에러 처리 테스트
    - _Requirements: 4.6, 11.5_

- [ ] 5. Drill-down API 구현
  - 5.1 Drill-down 조회 API 엔드포인트
    - `/api/dashboard/drill-down` GET 엔드포인트 구현
    - 부서 → 팀 → 담당자 계층 조회
    - 재귀 쿼리 최적화
    - _Requirements: 2.4, 6.1, 6.2, 6.3_

  - [ ] 5.2 Drill-down 확장 API 엔드포인트
    - `/api/dashboard/drill-down/expand` POST 엔드포인트 구현
    - 특정 노드의 하위 레벨 조회
    - 필터 적용
    - _Requirements: 6.2, 6.3, 6.5_

  - [ ] 5.3 Drill-down 합계 검증 로직
    - 상위 합계 = 하위 합계의 합 검증
    - 불일치 시 경고 로그
    - _Requirements: 2.5, 6.4_

  - [ ]\* 5.4 Drill-down API 통합 테스트
    - 계층 구조 조회 테스트
    - 합계 검증 테스트
    - 필터 적용 테스트
    - 권한 검증 테스트
    - _Requirements: 6.4, 6.7_

- [ ] 6. Variance 분석 API 구현
  - 6.1 Variance 조회 API 엔드포인트
    - `/api/dashboard/variance` GET 엔드포인트 구현
    - 실적 vs 계획 비교
    - Variance 및 비율 계산
    - 상태 판정 (초과/미달/정상)
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

  - [ ]\* 6.2 Variance API 통합 테스트
    - Variance 계산 정확성 테스트
    - 상태 판정 테스트
    - 차트 데이터 형식 테스트
    - _Requirements: 9.2, 9.3, 9.6_

- [ ] 7. 자금일보 API 구현
  - 7.1 자금일보 조회 API 엔드포인트
    - `/api/dashboard/fund-daily` GET 엔드포인트 구현
    - 전일 잔액, 당일 입출금, 당일 잔액 계산
    - 향후 7일 잔액 예측
    - 위험도 판정
    - _Requirements: 8.1, 8.3, 8.4_

  - [ ] 7.2 자금일보 생성 스케줄러
    - 매일 자동 생성 Cron Job
    - 데이터 집계 및 저장
    - _Requirements: 8.1, 8.5_

  - [ ]\* 7.3 자금일보 API 통합 테스트
    - 잔액 계산 테스트
    - 예측 로직 테스트
    - 위험도 판정 테스트
    - _Requirements: 8.1, 8.2, 8.4_

- [ ] 8. TOP5 랭킹 API 구현
  - 8.1 TOP5 조회 API 엔드포인트
    - `/api/dashboard/top5` GET 엔드포인트 구현
    - 예산 집행률 기준 상위 5개 부서 조회
    - 동일 집행률 시 조직 코드 정렬
    - 배지 할당 (금/은/동)
    - _Requirements: 10.1, 10.2, 10.3, 10.4_

  - [ ]\* 8.2 TOP5 API 통합 테스트
    - 랭킹 정렬 테스트
    - 동점 처리 테스트
    - 배지 할당 테스트
    - _Requirements: 10.2, 10.4_

- [ ] 9. 알림 시스템 구현
  - 9.1 알림 조회 API 엔드포인트
    - `/api/dashboard/notifications` GET 엔드포인트 구현
    - 사용자별 알림 조회
    - 읽음/안읽음 필터
    - 페이지네이션
    - _Requirements: 7.1, 7.6_

  - [ ] 9.2 알림 읽음 처리 API 엔드포인트
    - `/api/dashboard/notifications/:id/read` PUT 엔드포인트 구현
    - 읽음 상태 업데이트
    - _Requirements: 7.5_

  - [ ] 9.3 알림 생성 트리거 함수
    - 결재 대기 알림 생성
    - 예산 초과 알림 생성
    - 마감 임박 알림 생성
    - 우선순위 설정
    - _Requirements: 7.1, 7.2, 7.3_

  - [ ] 9.4 Supabase Realtime 연결 관리
    - WebSocket 연결 설정
    - 자동 재연결 로직
    - 연결 상태 모니터링
    - _Requirements: 7.7, 12.7_

  - [ ]\* 9.5 알림 시스템 통합 테스트
    - 알림 생성 테스트
    - 실시간 전송 테스트
    - 읽음 처리 테스트
    - 재연결 테스트
    - _Requirements: 7.1, 7.5, 7.7_

- [ ] 10. KPI Card 컴포넌트 구현
  - 10.1 KPICard 컴포넌트 작성
    - 제목, 값, 단위 표시
    - 증감률 및 트렌드 아이콘 표시
    - 로딩 상태 (스켈레톤 UI)
    - 에러 상태 표시
    - 클릭 이벤트 처리
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

  - [ ] 10.2 KPICard 스타일링
    - shadcn/ui Card 컴포넌트 활용
    - 색상 대비 WCAG AA 준수
    - 반응형 레이아웃
    - _Requirements: 13.1, 13.5_

  - [ ]\* 10.3 KPICard 컴포넌트 테스트
    - 렌더링 테스트
    - 트렌드 표시 테스트
    - 클릭 이벤트 테스트
    - 접근성 테스트
    - _Requirements: 4.1, 13.4_

- [ ] 11. Chart Widget 컴포넌트 구현
  - 11.1 ChartWidget 컴포넌트 작성
    - Recharts 라이브러리 통합
    - 파이/라인/막대/복합 차트 지원
    - 툴팁 및 범례 표시
    - 범례 클릭 시 데이터 시리즈 토글
    - 데이터 없음 상태 처리
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_

  - [ ] 11.2 ChartWidget 스타일링
    - 색맹 사용자를 위한 패턴 추가
    - 다크 모드 지원
    - 반응형 차트 크기
    - _Requirements: 13.2, 13.6_

  - [ ]\* 11.3 ChartWidget 컴포넌트 테스트
    - 차트 타입별 렌더링 테스트
    - 툴팁 표시 테스트
    - 범례 토글 테스트
    - 접근성 테스트
    - _Requirements: 5.5, 5.6, 13.2_

- [ ] 12. Drill-down Table 컴포넌트 구현
  - 12.1 DrillDownTable 컴포넌트 작성
    - 계층형 테이블 구조
    - 행 확장/축소 기능
    - 가상 스크롤링 (TanStack Virtual)
    - 필터 적용
    - Excel 내보내기
    - _Requirements: 6.1, 6.2, 6.3, 6.5, 6.6, 12.5_

  - [ ] 12.2 DrillDownTable 스타일링
    - 계층 레벨별 들여쓰기
    - 확장 아이콘 표시
    - 합계 행 강조
    - _Requirements: 6.1, 6.2_

  - [ ]\* 12.3 DrillDownTable 컴포넌트 테스트
    - 계층 구조 렌더링 테스트
    - 확장/축소 테스트
    - 필터 적용 테스트
    - 가상 스크롤링 테스트
    - 접근성 테스트
    - _Requirements: 6.2, 6.3, 6.5, 13.3_

- [ ] 13. Notification Widget 컴포넌트 구현
  - 13.1 NotificationWidget 컴포넌트 작성
    - 알림 목록 표시
    - 우선순위별 색상 구분
    - 읽음/안읽음 상태 표시
    - 알림 클릭 시 페이지 이동
    - 더보기 버튼 (10개 이상 시)
    - _Requirements: 7.1, 7.4, 7.5, 7.6_

  - [ ] 13.2 Realtime 알림 수신 Hook
    - useRealtimeNotifications Hook 구현
    - Supabase Realtime 구독
    - 새 알림 자동 추가
    - _Requirements: 7.1, 7.7, 12.7_

  - [ ]\* 13.3 NotificationWidget 컴포넌트 테스트
    - 알림 렌더링 테스트
    - 읽음 처리 테스트
    - 실시간 수신 테스트
    - 접근성 테스트
    - _Requirements: 7.5, 7.7, 13.4_

- [ ] 14. 개인 대시보드 페이지 구현
  - 14.1 PersonalDashboardPage 컴포넌트 작성
    - 3개 KPI 카드 배치 (예산 집행률, 승인 대기, 가용 잔액)
    - 품의/결의 현황 테이블
    - 예산 잔액 추세 차트 (최근 6개월)
    - 알림 위젯
    - TanStack Query로 데이터 페칭
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7_

  - [ ] 14.2 개인 대시보드 레이아웃
    - Grid 레이아웃 구성
    - Lazy Loading 적용
    - 스켈레톤 UI
    - _Requirements: 12.1, 12.6_

  - [ ]\* 14.3 개인 대시보드 E2E 테스트
    - 페이지 로딩 테스트
    - KPI 카드 표시 테스트
    - 차트 렌더링 테스트
    - 알림 수신 테스트
    - _Requirements: 1.1, 1.2, 12.1_

- [ ] 15. 부서별 대시보드 페이지 구현
  - 15.1 DepartmentDashboardPage 컴포넌트 작성
    - 부서별 KPI 카드
    - 파이 차트 (품의/결의 진행 단계별 분포)
    - 라인/막대 복합 차트 (전월 대비 추세)
    - Drill-down 테이블
    - 조직 필터
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.6_

  - [ ] 15.2 부서별 대시보드 레이아웃
    - Grid 레이아웃 구성
    - 필터 영역 배치
    - Lazy Loading 적용
    - _Requirements: 12.1, 12.2, 12.6_

  - [ ] 15.3 조직 필터 컴포넌트
    - 권한 범위 내 조직만 선택 가능
    - 필터 변경 시 1초 이내 반영
    - _Requirements: 2.6, 2.7, 11.6_

  - [ ]\* 15.4 부서별 대시보드 E2E 테스트
    - 페이지 로딩 테스트
    - Drill-down 확장 테스트
    - 필터 적용 테스트
    - 권한 검증 테스트
    - _Requirements: 2.4, 2.6, 2.7, 12.2_

- [ ] 16. 경영층 대시보드 페이지 구현
  - 16.1 ExecutiveDashboardPage 컴포넌트 작성
    - TOP5 랭킹 위젯
    - 초과 집행 알림 위젯
    - 자금일보 위젯
    - Variance 분석 차트
    - 제조 KPI 위젯
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [ ] 16.2 경영층 대시보드 레이아웃
    - Grid 레이아웃 구성
    - 병렬 데이터 페칭
    - 2초 이내 로딩 완료
    - _Requirements: 3.6, 12.1_

  - [ ]\* 16.3 경영층 대시보드 E2E 테스트
    - 페이지 로딩 테스트
    - 모든 위젯 표시 테스트
    - 성능 테스트 (2초 이내)
    - _Requirements: 3.6, 12.1_

- [ ] 17. 권한 및 개인화 시스템 구현
  - 17.1 대시보드 권한 검증 미들웨어
    - 역할 기반 접근 제어
    - 조직 범위 검증
    - 403 Forbidden 처리
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

  - [ ] 17.2 사용자 설정 관리
    - 기본 대시보드 설정
    - 위젯 레이아웃 저장
    - 즐겨찾기 위젯
    - 테마 설정
    - _Requirements: 11.6, 13.6_

  - [ ]\* 17.3 권한 시스템 통합 테스트
    - 역할별 접근 테스트
    - 조직 범위 검증 테스트
    - 권한 없음 처리 테스트
    - _Requirements: 11.5, 11.6_

- [ ] 18. 메뉴 연동 및 네비게이션
  - 18.1 메뉴 항목 추가
    - "예산 집행 분석" → 개인 대시보드
    - "Drill-down 분석" → 부서별 대시보드
    - "시뮬레이션 분석" → 경영층 대시보드
    - _Requirements: 14.1, 14.2, 14.3_

  - [ ] 18.2 메뉴 권한 필터링
    - 권한 없는 메뉴 숨김
    - 즐겨찾기 기능
    - _Requirements: 14.4, 14.5_

  - [ ]\* 18.3 메뉴 네비게이션 E2E 테스트
    - 메뉴 클릭 시 페이지 이동 테스트
    - 권한 필터링 테스트
    - 즐겨찾기 테스트
    - _Requirements: 14.1, 14.5_

- [ ] 19. 성능 최적화 및 모니터링
  - 19.1 성능 모니터링 시스템
    - 위젯 로딩 시간 추적
    - 느린 위젯 경고
    - 모니터링 데이터 전송
    - _Requirements: 12.1, 12.2_

  - [ ] 19.2 Materialized View 갱신 스케줄러
    - 매시간 예산 집행 현황 갱신
    - 매일 부서별 Drill-down 갱신
    - 갱신 실패 시 알림
    - _Requirements: 12.3_

  - [ ] 19.3 감사 로그 연동
    - 대시보드 접근 로그
    - Drill-down 조회 로그
    - 필터 변경 로그
    - _Requirements: 11.7_

  - [ ]\* 19.4 성능 테스트
    - 대시보드 로딩 시간 측정
    - Drill-down 전환 시간 측정
    - 동시 접속 부하 테스트
    - _Requirements: 12.1, 12.2_

- [ ] 20. 접근성 개선 및 최종 검증
  - 20.1 WCAG AA 준수 검증
    - 색상 대비 검증
    - 키보드 네비게이션 테스트
    - 스크린 리더 테스트
    - _Requirements: 13.1, 13.3, 13.4_

  - [ ] 20.2 반응형 디자인 검증
    - 모바일 레이아웃 테스트
    - 태블릿 레이아웃 테스트
    - 다양한 화면 크기 테스트
    - _Requirements: 13.5_

  - [ ] 20.3 다크 모드 구현
    - 다크 모드 색상 팔레트
    - 차트 색상 조정
    - 테마 전환 기능
    - _Requirements: 13.6_

  - [ ]\* 20.4 접근성 E2E 테스트
    - 키보드 전용 네비게이션 테스트
    - 스크린 리더 호환성 테스트
    - 색맹 시뮬레이션 테스트
    - _Requirements: 13.1, 13.2, 13.3, 13.4_

## 구현 순서 권장사항

1. **Phase 1: 기반 구축 (Task 1-3)**
   - 데이터베이스 스키마 및 Materialized Views
   - 공통 타입 및 유틸리티
   - 캐싱 시스템

2. **Phase 2: API 구현 (Task 4-9)**
   - KPI, Drill-down, Variance, Fund Daily, TOP5, Notification API
   - 실시간 알림 시스템

3. **Phase 3: 컴포넌트 구현 (Task 10-13)**
   - KPI Card, Chart Widget, Drill-down Table, Notification Widget

4. **Phase 4: 페이지 구현 (Task 14-16)**
   - 개인, 부서별, 경영층 대시보드 페이지

5. **Phase 5: 통합 및 최적화 (Task 17-20)**
   - 권한 시스템, 메뉴 연동, 성능 최적화, 접근성

## 참고 문서

- Requirements: `.kiro/specs/dashboard-module/requirements.md`
- Design: `.kiro/specs/dashboard-module/design.md`
- Budget Module: `.kiro/specs/budget-module/`
- Common Module: `.kiro/specs/common-module/`
