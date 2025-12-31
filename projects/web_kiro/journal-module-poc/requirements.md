# Requirements Document - POC (Proof of Concept)

## Introduction

전표(Journal) 모듈 POC는 SAP Public Cloud SOAP 서비스와의 통신 기능을 검증하기 위한 최소 기능 구현입니다. 인증, 결재 연동 없이 순수하게 SOAP 통신과 전표 데이터 처리 기능만을 테스트합니다.

## POC Scope

### In Scope

- SAP SOAP 서비스 연동 (조회/저장)
- 전표 헤더/라인 데이터 구조 검증
- 엑셀 업로드 및 파싱
- 기본 데이터 검증 (차변/대변 균형, 필수 필드)
- 간단한 UI (조회/등록)

### Out of Scope

- 사용자 인증/권한
- 결재 모듈 연동
- 예산 모듈 연동
- 실패 재처리 큐
- 감사 로그
- 환율 스냅샷
- 운영 모니터링

## Requirements

### Requirement 1: SOAP 서비스 연동

**User Story:** As a 개발자, I want SAP SOAP 서비스와 통신할 수 있기를, so that 전표 데이터를 조회하고 저장할 수 있다.

#### Acceptance Criteria

1. WHEN SOAP 클라이언트를 초기화하면 THEN SAP Public Cloud 엔드포인트에 연결되어야 한다
2. WHEN 전표 조회 요청을 보내면 THEN SOAP 응답을 파싱하여 전표 데이터를 반환해야 한다
3. WHEN 전표 저장 요청을 보내면 THEN SOAP 응답에서 성공/실패 여부를 확인할 수 있어야 한다
4. WHEN SOAP 오류가 발생하면 THEN 명확한 오류 메시지를 반환해야 한다

### Requirement 2: 전표 데이터 구조

**User Story:** As a 개발자, I want 전표 헤더와 라인 데이터 구조를 정의할 수 있기를, so that SAP 전표 형식에 맞게 데이터를 처리할 수 있다.

#### Acceptance Criteria

1. WHEN 전표 헤더를 생성하면 THEN 증빙일자, 전기일자, 통화, 환율, 지급 정보를 포함해야 한다
2. WHEN 전표 라인을 생성하면 THEN 차대 구분, 계정 코드, 금액, 원가 객체를 포함해야 한다
3. WHEN 전표를 저장하면 THEN 헤더와 라인이 연결되어 저장되어야 한다

### Requirement 3: 엑셀 업로드

**User Story:** As a 사용자, I want 엑셀 파일로 전표 데이터를 업로드할 수 있기를, so that 수동 입력 없이 대량 데이터를 처리할 수 있다.

#### Acceptance Criteria

1. WHEN 엑셀 파일을 업로드하면 THEN 6행의 헤더와 7행 이후의 데이터를 파싱해야 한다
2. WHEN 데이터를 파싱하면 THEN 25개 컬럼(증빙일자~참조3)을 매핑해야 한다
3. WHEN 필수 컬럼이 누락되면 THEN 오류 메시지를 표시해야 한다
4. WHEN 파싱이 완료되면 THEN 전표 데이터 구조로 변환되어야 한다

### Requirement 4: 데이터 검증

**User Story:** As a 사용자, I want 전표 데이터가 자동으로 검증되기를, so that 잘못된 데이터로 인한 오류를 방지할 수 있다.

#### Acceptance Criteria

1. WHEN 전표를 저장하면 THEN 차변 합계와 대변 합계가 일치해야 한다
2. WHEN 금액을 계산하면 THEN 전표통화금액 × 환율 = 현지금액이 일치해야 한다
3. WHEN 필수 필드를 확인하면 THEN 전기일자, 차대 구분, 계정 코드, 전표통화금액, 통화키가 존재해야 한다
4. WHEN 검증이 실패하면 THEN 구체적인 오류 메시지를 반환해야 한다

### Requirement 5: 기본 UI

**User Story:** As a 사용자, I want 전표를 조회하고 등록할 수 있는 화면이 있기를, so that POC 기능을 테스트할 수 있다.

#### Acceptance Criteria

1. WHEN 전표 목록 화면에 접근하면 THEN 저장된 전표 목록을 조회할 수 있어야 한다
2. WHEN 전표 등록 화면에 접근하면 THEN 엑셀 파일을 업로드할 수 있어야 한다
3. WHEN 전표를 선택하면 THEN 헤더와 라인 상세 정보를 확인할 수 있어야 한다
4. WHEN SAP 전송 버튼을 클릭하면 THEN SOAP 서비스로 전표를 전송하고 결과를 표시해야 한다

## Technical Constraints

- Next.js 14 App Router 사용
- Supabase PostgreSQL (기본 테이블만)
- SOAP 클라이언트 라이브러리 (soap 또는 node-soap)
- xlsx 라이브러리 (엑셀 파싱)
- 공통 템플릿 활용 (BasePage, BaseTable, BasePageWithTree)
- 인증/권한 시스템 제외

## Success Criteria

POC가 성공으로 간주되려면:

1. SAP SOAP 서비스와 정상적으로 통신 (조회/저장)
2. 엑셀 파일 업로드 및 파싱 성공
3. 전표 데이터 검증 (차변/대변 균형, 필수 필드)
4. 기본 UI에서 전체 플로우 테스트 가능
5. 전표모듈필수요소.md의 모든 필드 처리 가능
