# 로그 모듈 (Log Module) Spec

## 개요

로그 모듈은 시스템 전반의 로그를 통합 관리하는 핵심 모듈입니다. 시스템 오류, 원격지 검증, 사용자 활동 등 모든 로그를 수집, 저장, 조회하여 시스템 운영 상태를 모니터링하고 문제 해결을 지원합니다.

## 주요 기능

### 1. 로그 수집 및 저장

- 애플리케이션 로그 자동 수집 (구조화된 JSON 형태)
- API 요청/응답 로깅 (처리 시간, 사용자 정보 포함)
- 오류 로그 상세 기록 (오류 유형, 심각도, 스택 트레이스)
- 사용자 활동 로그 (활동 유형, 리소스 정보, 변경 전후 데이터)
- 민감 정보 자동 마스킹
- 30일 이상 경과 데이터 자동 압축

### 2. 로그 조회 및 검색

- BasePage 컴포넌트 기반 일관된 UI
- 다양한 조건 필터링 (시간 범위, 로그 레벨, 서비스명, 키워드)
- 100만건 이상 데이터에서 1초 이내 검색
- 로그 상세 정보 조회 (요청/응답 데이터, 스택 트레이스, 비즈니스 컨텍스트)
- 연관 로그 표시 (동일 trace_id)

### 3. 실시간 로그 모니터링

- WebSocket 기반 실시간 로그 스트림
- 자동 스크롤 및 일시정지/재개 기능
- 실시간 필터링
- 임계값 초과 시 브라우저 알림

### 4. 로그 분석 대시보드

- 핵심 지표 표시 (총 로그 수, 오류율, 평균 응답시간, 활성 사용자 수)
- 시간별 로그 발생량 라인 차트
- 로그 레벨별 분포 파이 차트
- 서비스별 로그 현황 바 차트
- API별 평균 응답시간 및 느린 API 순위
- 자주 발생하는 오류 TOP 10 및 해결 현황

### 5. 로그 알림 및 경고

- 알림 규칙 생성 (로그 유형, 조건, 임계값, 알림 방식)
- 다중 채널 알림 (브라우저, 이메일, 슬랙)
- 알림 이력 관리
- 중복 알림 방지 (시간 창 기반)

### 6. 로그 데이터 관리

- 테이블별 차등 보관 기간 (시스템 로그 365일, 오류 로그 730일, 사용자 활동 로그 1095일)
- 자동 데이터 삭제
- 월별 테이블 파티셔닝
- 자동 파티션 생성

### 7. 성능 및 확장성

- 초당 1,000건 이상 로그 처리
- 3초 이내 로그 조회 응답
- 50명 동시 접속 지원
- 인덱스 최적화 (timestamp, user_id, service_name, trace_id)
- 무한 스크롤 (페이지당 20건)

### 8. 보안 및 접근 제어

- 역할 기반 접근 제어
- 민감 정보 자동 마스킹
- 로그 조회 활동 감사
- 데이터 암호화

## 기술 스택

- **Frontend**: Next.js 14 (App Router), React 18, TypeScript
- **UI Components**: BasePage, BaseTable, shadcn/ui
- **State Management**: React Hooks, TanStack Query
- **Database**: Supabase PostgreSQL
- **Real-time**: Supabase Realtime / WebSocket
- **Charts**: Recharts
- **Styling**: Tailwind CSS

## 데이터베이스 테이블

### 주요 테이블

1. **error_logs**: 오류 로그 (오류 유형, 심각도, 스택 트레이스, 해결 상태)
2. **user_activity_logs**: 사용자 활동 로그 (활동 유형, 리소스 정보, 변경 전후 데이터)
3. **api_call_logs**: API 호출 로그 (요청/응답 정보, 처리 시간, trace_id)
4. **performance_logs**: 시스템 성능 로그 (메트릭 이름, 값, 임계값 초과 여부)
5. **log_alert_config**: 로그 알림 설정 (알림 규칙, 조건, 임계값, 알림 채널)
6. **log_alert_history**: 로그 알림 이력 (발송 시간, 알림 레벨, 메시지, 해결 시간)
7. **log_retention_policy**: 로그 보관 정책 (테이블별 보관 기간, 압축 설정)

## 파일 구조

```
.kiro/specs/log-module/
├── README.md           # 이 파일
├── requirements.md     # 요구사항 문서 (EARS 형식)
├── design.md          # 설계 문서 (아키텍처, 컴포넌트, 데이터 모델)
└── tasks.md           # 구현 태스크 목록
```

## 구현 순서

1. **데이터베이스 스키마 및 초기 설정** (Task 1-2)
2. **서비스 레이어 구현** (Task 3-5)
3. **API 라우트 구현** (Task 6-7)
4. **프론트엔드 페이지 구현** (Task 8-12)
5. **데이터 관리 및 보안** (Task 13-14)
6. **성능 최적화 및 테스트** (Task 15-16)
7. **문서화 및 배포** (Task 17)

## 시작하기

### 태스크 실행 방법

1. `tasks.md` 파일을 열어 구현할 태스크를 확인합니다.
2. 각 태스크 옆의 "Start task" 버튼을 클릭하여 구현을 시작합니다.
3. 태스크가 완료되면 자동으로 체크 표시됩니다.

### 참고 문서

- **요구사항 문서**: `requirements.md` - 8개의 주요 요구사항과 상세 수락 기준
- **설계 문서**: `design.md` - 시스템 아키텍처, 컴포넌트 설계, 데이터 모델
- **태스크 목록**: `tasks.md` - 17개의 주요 태스크와 하위 태스크

## 주요 컴포넌트

### 페이지

- **LogListPage**: 로그 목록 조회 (BasePage 활용)
- **LogDashboardPage**: 로그 분석 대시보드
- **RealTimeMonitorPage**: 실시간 로그 모니터링
- **AlertRulesPage**: 알림 규칙 관리

### 서비스

- **LogService**: 로그 검색, 조회, 생성, 마스킹
- **AlertService**: 알림 규칙 관리, 알림 발송, 이력 조회
- **AnalyticsService**: 메트릭 계산, 통계 생성, 성능 분석

### API 라우트

- **GET /api/logs/search**: 로그 검색
- **GET /api/logs/statistics**: 로그 통계
- **GET /api/logs/stream**: 실시간 로그 스트림
- **POST /api/logs/alerts**: 알림 규칙 생성
- **PUT /api/logs/alerts/[id]**: 알림 규칙 수정
- **DELETE /api/logs/alerts/[id]**: 알림 규칙 삭제

## 성능 목표

- **로그 수집**: 초당 1,000건 이상
- **로그 조회**: 3초 이내 응답
- **검색 성능**: 100만건 데이터에서 1초 이내
- **동시 사용자**: 50명 이상
- **서비스 가용성**: 99.9% 이상

## 보안 고려사항

- 역할 기반 접근 제어 (ADMIN, SYSTEM_MANAGER)
- 민감 정보 자동 마스킹 (password, token, apiKey 등)
- 로그 조회 활동 감사
- 데이터 암호화
- 로그 내보내기 이력 기록

## 다음 단계

1. `tasks.md`의 Task 1부터 시작하여 데이터베이스 스키마를 생성합니다.
2. 각 태스크를 순차적으로 완료하면서 기능을 구현합니다.
3. 선택 사항인 단위 테스트는 필요에 따라 작성합니다.
4. 모든 태스크 완료 후 E2E 테스트를 실행하여 전체 기능을 검증합니다.

## 참고 자료

- [Next.js 14 Documentation](https://nextjs.org/docs)
- [Supabase Documentation](https://supabase.com/docs)
- [TanStack Query Documentation](https://tanstack.com/query/latest)
- [Recharts Documentation](https://recharts.org/)
- [BasePage Component](../../app/templates/base/BasePage.tsx)
- [BaseTable Component](../../components/tables/BaseTable.tsx)
