# 전표(Journal) 모듈 POC 스펙

## 개요

전표 모듈 POC(Proof of Concept)는 SAP Public Cloud SOAP 서비스와의 통신 기능을 검증하기 위한 최소 기능 구현입니다. 복잡한 인증, 결재 연동, 재처리 큐 없이 핵심 기능만 구현하여 빠르게 검증합니다.

## POC 목표

1. **SAP SOAP 통신 검증**: 조회 및 저장 기능 정상 작동 확인
2. **엑셀 업로드 검증**: 25개 컬럼 파싱 및 데이터 변환 확인
3. **데이터 검증 로직**: 차변/대변 균형, 금액 계산, 필수 필드 확인
4. **기본 UI 구현**: 공통 템플릿 활용하여 목록/업로드/상세 화면 구현
5. **전표모듈필수요소 처리**: 모든 필드 정상 처리 확인

## POC Scope

### ✅ In Scope (구현할 기능)

- SAP SOAP 서비스 연동 (조회/저장)
- 엑셀 파일 업로드 및 파싱 (6행 헤더, 7행부터 데이터)
- 전표 헤더/라인 데이터 구조 (25개 컬럼)
- 데이터 검증 (차변/대변 균형, 필수 필드, 금액 계산)
- 기본 UI (BasePage, BaseTable, BasePageWithTree 활용)
- POC 전용 데이터베이스 테이블

### ❌ Out of Scope (구현하지 않을 기능)

- 사용자 인증/권한 시스템
- 결재 모듈 연동
- 예산 모듈 연동
- 실패 재처리 큐
- 감사 로그 및 이력 관리
- 환율 스냅샷
- 운영 모니터링 대시보드
- 알림 시스템

## 기술 스택

- **Frontend**: Next.js 14 App Router, 공통 템플릿 (BasePage, BaseTable)
- **Backend**: Next.js API Routes
- **Database**: Supabase PostgreSQL (POC 테이블만)
- **Excel**: xlsx 라이브러리
- **SOAP**: soap 또는 node-soap 라이브러리
- **External**: SAP Public Cloud SOAP Service

## 데이터 구조

### POC_JOURNAL_HDR (전표 헤더)

- 증빙일자, 전기일자, 통화키, 환율
- 지급조건, 지급방법, 지급예정일
- 부가세사업장, 국가
- 참조1, 참조2, 참조3
- 총차변금액, 총대변금액
- SAP 문서번호, SAP 전송 시각

### POC_JOURNAL_LINE (전표 라인)

- 차대구분 (S=차변, H=대변)
- 계정코드, 코스트센터, WBS, 활동, 사원코드
- 적요
- 전표통화금액, 현지금액, 과세표준액
- 세금코드, BP유형, BP코드
- 참조1, 참조2, 참조3

## API 엔드포인트

### POST `/api/poc/journal/upload`

엑셀 파일 업로드 및 전표 생성

### POST `/api/poc/journal/send-to-sap`

전표를 SAP로 전송

### GET `/api/poc/journal/list`

전표 목록 조회

### GET `/api/poc/journal/[id]`

전표 상세 조회 (헤더 + 라인)

## UI 화면

### 1. 전표 목록 (`/poc/journal/list`)

- BasePage + BaseTable 사용
- 전기일자, 통화, 총금액, SAP 문서번호 표시
- 행 클릭 시 상세 페이지 이동

### 2. 전표 업로드 (`/poc/journal/upload`)

- BasePage 사용
- 엑셀 파일 업로드
- 검증 결과 표시 (성공/실패 건수, 오류 목록)

### 3. 전표 상세 (`/poc/journal/[id]`)

- BasePage 사용
- 전표 헤더 정보
- BaseTable로 라인 목록 표시
- SAP 전송 버튼 및 결과 표시

## 데이터 플로우

```
1. 엑셀 업로드
   사용자 → 파일 선택 → Upload API
   → Excel Parser (6행 헤더, 7행부터 데이터)
   → Data Validator (필수 필드, 차변/대변 균형)
   → DB 저장 (poc_journal_hdr + poc_journal_line)
   → 결과 반환

2. SAP 전송
   사용자 → 전표 선택 → SAP 전송 버튼
   → DB 조회 (헤더 + 라인)
   → SOAP Client (전표 DTO 변환)
   → SAP Public Cloud
   → 응답 파싱 → SAP 문서번호 저장
   → 결과 표시
```

## 검증 규칙

### 필수 필드

- 전기일자
- 차대 구분 (S 또는 H)
- 계정 코드
- 전표통화금액
- 통화키

### 차변/대변 균형

- 차변 합계 (차대구분='S') = 대변 합계 (차대구분='H')
- 전표통화금액 및 현지금액 모두 확인

### 금액 계산

- 전표통화금액 × 환율 = 현지금액
- 반올림 규칙: 소수점 2자리
- 허용 오차: ±1원

## 성공 기준

POC가 성공으로 간주되려면:

1. ✅ **엑셀 업로드 성공률 100%**
   - 샘플 엑셀 파일 정상 파싱
   - 25개 컬럼 모두 정확히 매핑

2. ✅ **데이터 검증 정확도 100%**
   - 필수 필드 누락 감지
   - 차변/대변 불일치 감지
   - 금액 계산 오류 감지

3. ✅ **SAP SOAP 통신 성공**
   - 전표 조회 정상 작동
   - 전표 저장 정상 작동
   - 오류 처리 정상 작동

4. ✅ **전표모듈필수요소.md 필드 처리**
   - 모든 필드 정상 처리
   - 데이터 타입 변환 정확

5. ✅ **기본 UI 플로우 완료**
   - 목록 → 업로드 → 상세 → SAP 전송
   - 공통 템플릿 정상 작동

## 환경 변수

```env
# SAP SOAP
SAP_SOAP_WSDL_URL=https://sap-public-cloud.example.com/service?wsdl
SAP_SOAP_ENDPOINT=https://sap-public-cloud.example.com/service
SAP_SOAP_TIMEOUT=30000

# Database
DATABASE_URL=postgresql://...
```

## 실행 방법

### 1. 데이터베이스 설정

```bash
# POC 테이블 생성
supabase migration up
```

### 2. 환경 변수 설정

```bash
cp .env.example .env.local
# .env.local 파일에 SAP SOAP 정보 입력
```

### 3. 개발 서버 실행

```bash
npm run dev
```

### 4. POC 화면 접속

```
http://localhost:3000/poc/journal/list
```

## 테스트 시나리오

### 시나리오 1: 정상 케이스

1. 샘플 엑셀 파일 업로드
2. 검증 성공 확인
3. 전표 목록에서 확인
4. 상세 페이지에서 헤더/라인 확인
5. SAP 전송 버튼 클릭
6. SAP 문서번호 확인

### 시나리오 2: 필수 필드 누락

1. 계정 코드 누락된 엑셀 업로드
2. 검증 실패 확인
3. 오류 메시지 확인: "필수 필드가 누락되었습니다: 계정코드"

### 시나리오 3: 차변/대변 불일치

1. 차변 합계 ≠ 대변 합계인 엑셀 업로드
2. 검증 실패 확인
3. 오류 메시지 확인: "차변 합계와 대변 합계가 일치하지 않습니다"

### 시나리오 4: SAP 통신 오류

1. SAP 서비스 중단 상태에서 전송
2. 오류 처리 확인
3. 사용자 친화적 오류 메시지 확인

## 다음 단계 (POC 이후)

POC 성공 후 전체 모듈 구현 시 추가할 기능:

1. **인증/권한**
   - app_users, app_user_roles 연동
   - 세션 기반 인증
   - RLS 정책

2. **결재 연동**
   - 결재 완료 이벤트 수신
   - 자동 전표 생성

3. **재처리 메커니즘**
   - 실패 큐 (Redis + DB)
   - 자동 재시도 (5분 주기, 최대 3회)
   - 수동 재처리

4. **감사 로그**
   - 전표 이력 관리
   - 7년 보존
   - 불변 기록

5. **운영 기능**
   - 모니터링 대시보드
   - 알림 시스템
   - 환율 스냅샷

## 참조 문서

- [Requirements](./requirements.md): POC 요구사항
- [Design](./design.md): POC 설계
- [Tasks](./tasks.md): POC 구현 작업 목록
- [전표모듈필수요소.md](../ journal-module/전표모듈필수요소.md): 필드 정의

## 문의

POC 관련 문의사항이 있으시면 개발팀에 연락해주세요.
