# 전표(Journal) 모듈 스펙

## 개요

전표(Journal) 모듈은 예산관리시스템에서 결재 완료된 문서를 SAP 전표로 자동 변환하고 생성하는 핵심 모듈입니다. 멱등성 보장, 환율 스냅샷, 자동 재처리, 감사 로그를 핵심 기능으로 하며, OData/SOAP 인터페이스를 통해 SAP 시스템과 안전하게 연동합니다.

## 주요 기능

### 1. 전표 자동 생성

- 결재 모듈의 승인 이벤트를 수신하여 자동으로 전표 생성
- 결재 데이터를 전표 헤더와 라인으로 매핑
- 차변/대변 검증 및 필수 필드 확인

### 2. 멱등성 보장

- `idempotent_key`를 통한 중복 생성 방지
- Redis 락과 DB unique 제약 이중 검증
- 동시 요청 처리 시 안전성 보장

### 3. 환율 스냅샷

- 전표 생성 시점의 환율을 스냅샷으로 저장
- 환율 서비스 장애 시 fallback 환율 적용
- 재처리 시 기존 스냅샷 재사용

### 4. SAP 시스템 연동

- OData $batch 및 SOAP WS-Security 지원
- 토큰 관리 및 자동 갱신
- Exponential backoff 재시도 전략

### 5. 자동 재처리

- 실패 건 자동 큐 적재
- 5분 주기 자동 재시도 (최대 3회)
- 운영자 수동 재처리 지원

### 6. 감사 로그

- 모든 처리 과정 불변 기록
- 7년 이상 보존
- 민감 데이터 마스킹

### 7. 운영 모니터링

- 전표 상태 실시간 조회
- 실패 큐 모니터링
- 이력 타임라인 조회

## 기술 스택

- **Frontend**: Next.js 14 App Router, TanStack Query, shadcn/ui
- **Backend**: Next.js API Routes, Supabase Functions
- **Database**: Supabase PostgreSQL
- **Cache/Queue**: Redis
- **External**: SAP OData/SOAP, Exchange Rate API
- **Monitoring**: Grafana, Slack, PagerDuty

## 아키텍처

```
결재 모듈 (Approval Event)
    ↓
전표 생성 API (/api/journal/create)
    ↓
Mapper Service (데이터 변환)
    ↓
Idempotency Service (중복 검증)
    ↓
SAP Adapter (OData/SOAP 전송)
    ↓
SAP 시스템
    ↓
SAP Callback (/api/journal/sap-callback)
    ↓
성공: 예산 모듈 이벤트 발행
실패: 재처리 큐 적재
    ↓
Retry Cron Job (5분 주기)
    ↓
자동 재시도 (최대 3회)
```

## 데이터 모델

### 주요 테이블

- `VCH_JOURNAL_HDR`: 전표 헤더
- `VCH_JOURNAL_LINE`: 전표 라인
- `VCH_FAILED_QUEUE`: 실패 큐
- `VCH_EXCHANGE_RATE`: 환율 스냅샷
- `VCH_JOURNAL_HISTORY`: 전표 이력

### 전표 상태

- `PENDING`: 생성 대기
- `PROCESSING`: 처리 중
- `SUCCESS`: 성공
- `FAILED`: 실패
- `RETRY_WAIT`: 재시도 대기
- `CANCELLED`: 취소

## API 엔드포인트

### POST `/api/journal/create`

전표 생성 요청 (결재 모듈에서 호출)

### POST `/api/journal/retry`

실패 건 재처리 (운영자 전용)

### POST `/api/journal/sap-callback`

SAP 응답 Webhook

### GET `/api/journal/list`

전표 목록 조회

### GET `/api/journal/failures`

실패 큐 모니터링

### POST `/api/journal/rates`

환율 스냅샷 생성

## 성능 목표

- 단건 전표 생성: 2초 이내
- 배치 처리: 1만건/시간
- 동시 요청: 100건/초
- 전표 생성 성공률: 99.9% 이상

## 보안

- SAP 연동: WS-Security 인증
- API 인증: 세션 기반 인증 + app_user_roles 역할 기반 권한
- 운영자 기능: MFA 적용
- 감사 로그: Append Only, 수정 불가
- RLS 정책: current_setting('app.current_user_id')로 사용자 식별

## 모니터링

### 주요 메트릭

- 전표 생성 성공률
- 평균 응답 시간
- 실패 큐 크기
- 재시도 횟수
- SAP 호출 성공률

### 알림 규칙

- 실패 큐 10건 이상
- 재시도 3회 이상
- 응답 지연 5초 이상
- SAP 호출 실패율 1% 이상

## 배포

### 환경 변수

```env
SAP_ODATA_ENDPOINT=https://sap.example.com/odata
SAP_SOAP_ENDPOINT=https://sap.example.com/soap
SAP_WS_SECURITY_KEY=***
REDIS_URL=redis://localhost:6379
EXCHANGE_RATE_API_URL=https://rates.example.com
SLACK_WEBHOOK_URL=***
```

### 배치 작업

- `journal-retry-cron`: 5분 주기 재시도
- `exchange-rate-sync`: 매시간 환율 동기화
- `journal-audit-export`: 매일 02:00 감사 로그 백업
- `sap-healthcheck`: 10분 주기 헬스체크

## 참조 문서

- [Requirements](./requirements.md): 기능 요구사항 및 수락 기준
- [Design](./design.md): 아키텍처 및 기술 설계
- [Tasks](./tasks.md): 구현 작업 목록

## 원본 설계 문서

- `docs/Journal/CORE_CONTEXT.md`: 핵심 컨텍스트
- `docs/Journal/REQUIREMENTS_MAP.md`: 요구사항 매핑
- `docs/Journal/TECH_SPECS.md`: 기술 명세
- `docs/Journal/VALIDATION_RULES.md`: 검증 규칙
- `docs/Journal/AUTOMATION_TASKS.md`: 자동화 태스크

## 다음 단계

1. Requirements 문서를 검토하고 승인
2. Design 문서를 검토하고 승인
3. Tasks 문서를 검토하고 승인
4. 작업 시작: Tasks 문서의 1번 항목부터 순차 진행

## 문의

스펙 관련 문의사항이 있으시면 개발팀에 연락해주세요.
