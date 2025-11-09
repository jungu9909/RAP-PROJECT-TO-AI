# Implementation Plan

- [ ] 1. 데이터베이스 테이블 및 기본 구조 설정

  - 전표 관련 테이블 생성 (ZEA_JOURNAL_HDR, ZEA_JOURNAL_LINE, ZEA_FAILED_QUEUE, ZEA_EXCHANGE_RATE, ZEA_JOURNAL_HISTORY)
  - 도메인, 데이터 엘리먼트, 메시지 클래스 생성
  - 권한 객체 및 기본 설정 테이블 구성
  - _Requirements: 1.1, 1.2, 1.3, 1.6, 1.11, 1.12_

- [ ] 1.1 도메인 및 데이터 엘리먼트 생성

  - 전표 상태, 소스 타입, 실패 코드 등 기본 도메인 정의
  - 재사용 가능한 데이터 엘리먼트 생성
  - 한글 레이블 및 도움말 텍스트 추가
  - _Requirements: 1.12_

- [ ] 1.2 전표 헤더 및 라인 테이블 생성

  - `ZEA_JOURNAL_HDR` 테이블 생성 (전표 헤더 정보)
  - `ZEA_JOURNAL_LINE` 테이블 생성 (전표 라인 정보)
  - 기본키, 외래키, 인덱스 설정
  - 테이블 유지보수 설정 및 기술 설정
  - _Requirements: 1.1, 1.2_

- [ ] 1.3 실패 큐 및 환율 테이블 생성

  - `ZEA_FAILED_QUEUE` 테이블 생성 (실패 건 관리)
  - `ZEA_EXCHANGE_RATE` 테이블 생성 (환율 스냅샷)
  - `ZEA_JOURNAL_HISTORY` 테이블 생성 (전표 이력)
  - 적절한 인덱스 및 제약 조건 설정
  - _Requirements: 1.3, 1.5, 1.6_

- [ ] 1.4 메시지 클래스 및 예외 클래스 생성

  - `ZCM_JOURNAL` 메시지 클래스 생성
  - 한글 오류 메시지 정의 (멱등키 중복, 균형 불일치 등)
  - `ZCX_JOURNAL_ERROR` 예외 클래스 구현
  - _Requirements: 1.12_

- [ ] 1.5 권한 객체 및 설정 테이블 생성

  - `ZJOURNAL` 권한 객체 생성
  - `ZEA_JOURNAL_CONFIG` 설정 테이블 생성
  - 기본 설정값 입력 (재시도 횟수, 타임아웃 등)
  - _Requirements: 1.8_

- [ ] 2. Interface View 레이어 구현

  - 각 테이블에 대한 Interface View 생성 (ZI\_\*)
  - 기본 연관 관계 및 계산 필드 정의
  - 재사용 가능한 데이터 모델 구축
  - _Requirements: 1.1, 1.2, 1.3, 1.6, 1.12_

- [ ] 2.1 전표 헤더 Interface View 구현

  - `ZI_JOURNAL` Interface View 생성
  - 전표 라인, 환율, 이력과의 연관 관계 정의
  - 상태별 중요도(Criticality) 계산 필드 추가
  - 관리 필드 시맨틱 어노테이션 적용
  - _Requirements: 1.1, 1.12_

- [ ] 2.2 전표 라인 Interface View 구현

  - `ZI_JOURNAL_LINE` Interface View 생성
  - 부모 전표와의 연관 관계 정의
  - 차변/대변 구분 계산 필드 추가
  - 계정 코드 검증을 위한 추가 필드 정의
  - _Requirements: 1.1, 1.10, 1.11_

- [ ] 2.3 실패 큐 및 환율 Interface View 구현

  - `ZI_FAILED_QUEUE` Interface View 생성
  - `ZI_EXCHANGE_RATE` Interface View 생성
  - `ZI_JOURNAL_HISTORY` Interface View 생성
  - 각 뷰의 기본 연관 관계 및 계산 필드 정의
  - _Requirements: 1.3, 1.5, 1.6_

- [ ] 3. Root View 레이어 구현

  - Interface View를 기반으로 Root View 생성 (ZR\_\*)
  - Composition 관계 정의 (부모-자식)
  - 트랜잭셔널 쿼리 계약 설정
  - _Requirements: 1.1, 1.2, 1.3, 1.5, 1.6, 1.12_

- [ ] 3.1 전표 헤더 Root View 구현

  - `ZR_JOURNAL` Root View 생성
  - 전표 라인과의 Composition 관계 정의
  - 전표 이력과의 Composition 관계 정의
  - 환율 정보와의 Association 정의
  - _Requirements: 1.1, 1.12_

- [ ] 3.2 전표 라인 Root View 구현

  - `ZR_JOURNAL_LINE` Root View 생성
  - 부모 전표와의 Association 정의
  - 라인별 검증을 위한 필드 매핑
  - _Requirements: 1.1, 1.10, 1.11_

- [ ] 3.3 실패 큐 및 이력 Root View 구현

  - `ZR_FAILED_QUEUE` Root View 생성
  - `ZR_JOURNAL_HISTORY` Root View 생성
  - 각각의 부모 전표와의 연관 관계 정의
  - _Requirements: 1.5, 1.6_

- [ ] 4. Behavior Definition 구현

  - 전표 엔티티에 대한 Behavior Definition 생성
  - CRUD 작업, 액션, 검증, 결정 정의
  - Draft 기능 및 잠금 메커니즘 설정
  - _Requirements: 1.1, 1.2, 1.5, 1.8, 1.12_

- [ ] 4.1 전표 헤더 Behavior Definition 구현

  - `ZR_JOURNAL` Behavior Definition 생성
  - 필드 속성 정의 (읽기 전용, 필수 입력)
  - 액션 정의 (createFromApproval, retryJournal, cancelJournal)
  - Draft 기능 활성화 및 Etag 설정
  - _Requirements: 1.1, 1.2, 1.5, 1.8, 1.12_

- [ ] 4.2 전표 라인 Behavior Definition 구현

  - `ZR_JOURNAL_LINE` Behavior Definition 생성
  - 부모 전표에 종속적인 권한 및 잠금 설정
  - 라인별 필수 필드 및 검증 규칙 정의
  - _Requirements: 1.1, 1.10, 1.11_

- [ ] 4.3 Determination 및 Validation 정의

  - 전표 ID 자동 생성 Determination
  - 상태 설정 및 합계 계산 Determination
  - 환율 캡처 Determination
  - 멱등키, 균형, 필수 필드, 비즈니스 로직 Validation
  - _Requirements: 1.1, 1.2, 1.3, 1.10, 1.11, 1.12_

- [ ] 5. Behavior Pool 구현

  - Behavior Definition에 정의된 로직 구현
  - EML을 활용한 데이터 조작
  - SAP BAPI 호출 및 외부 시스템 연동
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.12_

- [ ] 5.1 Determination 메서드 구현

  - `setJournalId`: UUID 기반 전표 ID 자동 생성
  - `setStatus`: 초기 상태 설정 로직
  - `calculateTotals`: 차변/대변 합계 자동 계산
  - `captureExchangeRate`: 환율 스냅샷 생성 및 저장
  - _Requirements: 1.1, 1.3, 1.12_

- [ ] 5.2 Validation 메서드 구현

  - `validateIdempotentKey`: 멱등키 중복 검증 로직
  - `validateBalance`: 차변/대변 균형 검증
  - `validateMandatoryFields`: 필수 필드 검증
  - `validateBusinessLogic`: 비즈니스 규칙 검증
  - 한글 오류 메시지 및 failed/reported 테이블 처리
  - _Requirements: 1.1, 1.2, 1.10, 1.11, 1.12_

- [ ] 5.3 Action 메서드 구현

  - `createFromApproval`: 결재 데이터로부터 전표 생성
  - `retryJournal`: 실패한 전표 재처리
  - `cancelJournal`: 전표 취소 처리
  - EML IN LOCAL MODE를 활용한 데이터 조작
  - _Requirements: 1.1, 1.5, 1.7, 1.12_

- [ ] 5.4 SAP BAPI 연동 구현

  - `call_sap_bapi`: BAPI_ACC_DOCUMENT_POST 호출
  - BAPI 파라미터 매핑 및 결과 처리
  - 타임아웃 및 오류 처리 로직
  - 성공 시 예산 이벤트 발행
  - _Requirements: 1.4, 1.7_

- [ ] 5.5 헬퍼 메서드 구현

  - `generate_journal_id`: UUID 생성 유틸리티
  - `check_idempotent_key`: 멱등키 중복 체크
  - `capture_exchange_rate`: 환율 조회 및 저장
  - `create_audit_log`: 감사 로그 생성
  - _Requirements: 1.2, 1.3, 1.6_

- [ ] 6. Consumption View 및 UI Annotations 구현

  - UI 프로젝션을 위한 Consumption View 생성 (ZC\_\*)
  - Metadata Extension을 통한 UI Annotations 정의
  - Fiori Elements에 최적화된 UI 구성
  - _Requirements: 1.8, 1.12_

- [ ] 6.1 전표 헤더 Consumption View 구현

  - `ZC_JOURNAL` Consumption View 생성
  - Root View로부터 프로젝션
  - 리다이렉트된 연관 관계 정의
  - _Requirements: 1.8, 1.12_

- [ ] 6.2 전표 라인 Consumption View 구현

  - `ZC_JOURNAL_LINE` Consumption View 생성
  - `ZC_FAILED_QUEUE` Consumption View 생성
  - `ZC_JOURNAL_HISTORY` Consumption View 생성
  - 각각의 UI 최적화 필드 정의
  - _Requirements: 1.8, 1.12_

- [ ] 6.3 Metadata Extension 구현

  - `ZC_JOURNAL.ddlx` Metadata Extension 생성
  - Header Info, Facet, Field Group 정의
  - 한글 레이블 및 UI 어노테이션 추가
  - List Report 및 Object Page 최적화
  - _Requirements: 1.8, 1.12_

- [ ] 6.4 추가 UI Annotations 구현

  - 전표 라인 및 이력에 대한 Metadata Extension
  - 상태별 색상 표시 (Criticality)
  - 필터링 및 정렬 옵션 설정
  - 액션 버튼 및 네비게이션 정의
  - _Requirements: 1.8, 1.12_

- [ ] 7. Service Definition 및 Binding 구현

  - OData V4 서비스 정의 및 바인딩
  - Fiori Elements 앱을 위한 서비스 노출
  - 권한 기반 접근 제어 설정
  - _Requirements: 1.8, 1.12_

- [ ] 7.1 Service Definition 구현

  - `ZUI_JOURNAL_O4` Service Definition 생성
  - 모든 Consumption View 노출
  - 서비스 레벨 어노테이션 추가
  - _Requirements: 1.8, 1.12_

- [ ] 7.2 Service Binding 구현

  - `ZUI_JOURNAL_O4_02` Service Binding 생성
  - OData V4 UI 서비스로 바인딩
  - 서비스 활성화 및 테스트
  - _Requirements: 1.8, 1.12_

- [ ] 8. 엑셀 업로드 기능 구현

  - 엑셀 파일 업로드 및 파싱 로직
  - 대량 전표 생성 처리
  - 행별 성공/실패 결과 반환
  - _Requirements: 1.9_

- [ ] 8.1 엑셀 파싱 클래스 구현

  - `ZCL_JOURNAL_EXCEL_PARSER` 클래스 생성
  - 엑셀 파일 읽기 및 데이터 추출
  - 헤더(6행) 및 데이터(7행 이후) 파싱
  - 필수 컬럼 검증 로직
  - _Requirements: 1.9_

- [ ] 8.2 배치 전표 생성 로직 구현

  - 엑셀 데이터를 전표 DTO로 변환
  - 금액 계산 검증 (전표통화금액 × 환율 = 현지금액)
  - 차변/대변 균형 검증
  - 배치 EML 처리 및 결과 수집
  - _Requirements: 1.9_

- [ ] 8.3 업로드 결과 처리 구현

  - 행별 성공/실패 결과 생성
  - 오류 메시지 수집 및 반환
  - 업로드 통계 정보 제공
  - _Requirements: 1.9_

- [ ] 9. 세무 및 BP 처리 로직 구현

  - 세금 코드 기반 세액 계산
  - BP 정보 검증 및 AP/AR 처리
  - 지급 조건 및 방법 검증
  - _Requirements: 1.10_

- [ ] 9.1 세무 처리 로직 구현

  - 세금 코드별 세율 조회
  - 과세표준액 기반 세액 자동 계산
  - 부가세사업장 및 국가 매핑 검증
  - _Requirements: 1.10_

- [ ] 9.2 BP 처리 로직 구현

  - BP 유형 및 코드 유효성 검증
  - 매입/매출 방향 일치성 확인
  - AP/AR 오픈아이템 자동 생성
  - _Requirements: 1.10_

- [ ] 9.3 지급 조건 검증 구현

  - 지급조건, 지급방법, 지급예정일 논리적 일관성 검증
  - 전기일자 이후 지급예정일 확인
  - 유효한 지급 조건 코드 검증
  - _Requirements: 1.10_

- [ ] 10. 원가 객체 검증 로직 구현

  - 코스트센터, WBS, 활동, 사원코드 유효성 검증
  - 조직 구조와의 일치성 확인
  - 유효기간 및 활성 상태 검증
  - _Requirements: 1.11_

- [ ] 10.1 코스트센터 검증 구현

  - 코스트센터 마스터 데이터 조회
  - 유효기간 및 사용 여부 확인
  - 회사 코드별 코스트센터 매핑 검증
  - _Requirements: 1.11_

- [ ] 10.2 프로젝트 구조 검증 구현

  - WBS 요소 유효성 확인
  - 활동 코드와 프로젝트 구조 일치성 검증
  - 프로젝트 상태 및 기간 확인
  - _Requirements: 1.11_

- [ ] 10.3 사원 정보 검증 구현

  - 사원 마스터 데이터 조회
  - 활성 상태 및 유효 기간 확인
  - 조직 할당 정보 검증
  - _Requirements: 1.11_

- [ ] 11. 재처리 및 배치 작업 구현

  - 실패 큐 관리 및 자동 재시도 로직
  - Background Job을 통한 배치 처리
  - 환율 동기화 및 감사 로그 관리
  - _Requirements: 1.5, 1.6_

- [ ] 11.1 실패 큐 관리 구현

  - `ZCL_JOURNAL_RETRY_MANAGER` 클래스 생성
  - 실패 큐 enqueue/dequeue 로직
  - 재시도 대상 조회 및 스케줄링
  - 재시도 횟수 및 간격 관리
  - _Requirements: 1.5_

- [ ] 11.2 Background Job 구현

  - `ZCL_JOURNAL_BATCH_PROCESSOR` 클래스 생성
  - 5분 주기 재시도 작업 스케줄링
  - 환율 동기화 작업 (매시간)
  - 감사 로그 정리 작업 (매일)
  - _Requirements: 1.5, 1.6_

- [ ] 11.3 알림 및 모니터링 구현

  - 실패 건 알림 로직
  - 성능 메트릭 수집
  - Application Log 연동
  - _Requirements: 1.8_

- [ ] 12. 단위 테스트 구현

  - Behavior Pool 및 핵심 로직에 대한 ABAP Unit Test
  - CDS Test Framework를 활용한 View 테스트
  - Mock 데이터 및 테스트 더블 활용
  - _Requirements: All_

- [ ] 12.1 Behavior Pool 단위 테스트

  - `ZCL_TEST_JOURNAL_BEHAVIOR` 테스트 클래스 생성
  - 전표 생성, 검증, 액션 메서드 테스트
  - 성공/실패 시나리오 커버리지
  - _Requirements: 1.1, 1.2, 1.5_

- [ ] 12.2 CDS View 테스트

  - CDS Test Environment를 활용한 View 테스트
  - 연관 관계 및 계산 필드 검증
  - 권한 및 필터링 로직 테스트
  - _Requirements: 1.8, 1.12_

- [ ] 12.3 유틸리티 클래스 테스트

  - 엑셀 파서, 재시도 매니저 등 유틸리티 테스트
  - 경계값 및 예외 상황 테스트
  - 성능 테스트 (대량 데이터 처리)
  - _Requirements: 1.9, 1.5_

- [ ] 12.4 통합 테스트

  - End-to-End 시나리오 테스트
  - 외부 시스템 연동 테스트 (Mock BAPI)
  - 동시성 및 멀티유저 테스트
  - _Requirements: All_

- [ ] 13. Fiori Elements 앱 구성

  - List Report & Object Page 앱 생성
  - 엑셀 업로드 커스텀 앱 개발
  - 모니터링 대시보드 구성
  - _Requirements: 1.8, 1.9_

- [ ] 13.1 전표 관리 List Report 앱

  - SAP Fiori Elements List Report 생성
  - 필터링, 정렬, 검색 기능 구성
  - 상태별 색상 표시 및 액션 버튼 설정
  - _Requirements: 1.8_

- [ ] 13.2 전표 상세 Object Page 앱

  - SAP Fiori Elements Object Page 생성
  - 전표 라인 및 이력 표시
  - 인라인 편집 및 액션 실행 기능
  - _Requirements: 1.8_

- [ ] 13.3 엑셀 업로드 커스텀 앱

  - SAPUI5 기반 엑셀 업로드 앱 개발
  - 파일 선택, 업로드, 결과 표시 기능
  - 진행률 표시 및 오류 메시지 처리
  - _Requirements: 1.9_

- [ ] 13.4 모니터링 대시보드

  - 실패 큐 모니터링 앱
  - 전표 처리 현황 대시보드
  - 실시간 상태 업데이트 기능
  - _Requirements: 1.8_

- [ ] 14. 권한 및 보안 설정

  - 권한 객체 기반 접근 제어
  - 역할 및 프로필 생성
  - 민감 데이터 보호 설정
  - _Requirements: 1.6, 1.8_

- [ ] 14.1 권한 객체 구성

  - `ZJOURNAL` 권한 객체 필드 값 정의
  - 활동별 권한 분리 (생성, 조회, 재시도, 취소)
  - 회사 코드별 권한 제어
  - _Requirements: 1.8_

- [ ] 14.2 역할 및 프로필 생성

  - 전표 생성자 역할 (ZEA_JOURNAL_CREATE)
  - 전표 운영자 역할 (ZEA_JOURNAL_OPERATOR)
  - 전표 조회자 역할 (ZEA_JOURNAL_DISPLAY)
  - 관리자 역할 (ZEA_JOURNAL_ADMIN)
  - _Requirements: 1.8_

- [ ] 14.3 데이터 보호 설정

  - 민감 데이터 마스킹 로직
  - 감사 로그 접근 제어
  - 개인정보 보호 규정 준수
  - _Requirements: 1.6_

- [ ] 15. 성능 최적화 및 모니터링

  - CDS View 성능 튜닝
  - 인덱스 최적화
  - 메모리 사용량 모니터링
  - _Requirements: All_

- [ ] 15.1 CDS View 성능 튜닝

  - 복잡한 조인 및 계산 필드 최적화
  - 적절한 WHERE 절 및 필터링 적용
  - View 계층별 성능 분석
  - _Requirements: 1.12_

- [ ] 15.2 데이터베이스 최적화

  - 테이블 인덱스 성능 분석
  - 파티셔닝 전략 검토
  - 통계 정보 업데이트 자동화
  - _Requirements: All_

- [ ] 15.3 애플리케이션 모니터링

  - Custom Performance Metrics 구현
  - Application Log 통합
  - 성능 임계값 알림 설정
  - _Requirements: 1.8_

- [ ] 16. 배포 및 운영 준비

  - Transport 관리 및 배포 계획
  - 설정 데이터 및 Customizing
  - 운영 문서 및 사용자 가이드 작성
  - _Requirements: All_

- [ ] 16.1 Transport 패키지 구성

  - 개발 패키지 구조 정리
  - Transport 순서 및 의존성 관리
  - 테스트 및 운영 환경 배포 계획
  - _Requirements: All_

- [ ] 16.2 Customizing 데이터 설정

  - 전표 설정 테이블 초기 데이터 입력
  - 회사 코드별 설정 구성
  - 환경별 설정 차이점 관리
  - _Requirements: All_

- [ ] 16.3 운영 문서 작성

  - 기능 명세서 및 사용자 매뉴얼
  - 장애 대응 절차서
  - 성능 모니터링 가이드
  - 백업 및 복구 절차
  - _Requirements: All_

- [ ] 16.4 사용자 교육 및 지원
  - 최종 사용자 교육 자료 준비
  - 운영자 교육 프로그램 구성
  - 헬프데스크 지원 체계 구축
  - _Requirements: 1.8_

---

## History Pattern Implementation

### Current Status

The Journal module already has **ZEA_JOURNAL_HISTORY** table defined (Task 1.3) for recording journal entry history.

**Reference**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

### Existing History Table

- **ZEA_JOURNAL_HISTORY**: Captures journal entry changes and audit trail

### Recommended Enhancement: Complete Saver Class Pattern

The existing history table should be enhanced with proper Saver Class implementation following RAP best practices.

### Implementation Tasks

- [ ] 17. Implement Complete History Pattern for Journal Module

  - Enhance ZEA_JOURNAL_HISTORY with proper change types
  - Implement Saver Class for automatic change tracking
  - Track both header and line changes
  - Track posting and reversal actions
  - _Requirements: 1.5, 1.6, Audit requirements_
  - _Reference: C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap_

#### 17.1 History Table Enhancement

- [ ] 17.1.1 Enhance ZEA_JOURNAL_HISTORY structure

  - Add change_type field ('C'/'U'/'D'/'P'/'R')
  - 'P' = Posted (journal posting action)
  - 'R' = Reversed (journal reversal action)
  - Add created_at, created_by for audit trail
  - Reference: `common-module-rap/tasks-reorganized.md` - History 테이블 구조 템플릿

- [ ] 17.1.2 Create ZEA_JOURNAL_LINE_HIST table

  - Include all fields from ZEA_JOURNAL_LINE
  - Add history fields (history_uuid, change_type, created_at, created_by)
  - Track line item changes separately from header

#### 17.2 Saver Class Implementation

- [ ] 17.2.1 Implement Header Saver Class

  - Create lsc_zr_journal class inheriting from cl_abap_behavior_saver
  - Implement save_modified method for CREATE/UPDATE/DELETE
  - Track journal status changes (DRAFT → POSTED → REVERSED)
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:441`

- [ ] 17.2.2 Implement Line Saver Class
  - Create lsc_zr_journal_line class
  - Track debit/credit amount changes
  - Track GL account changes

#### 17.3 Posting Action History

- [ ] 17.3.1 Implement Posting Action Logging

  - Implement log_action_history helper method
  - Track POST action with change_type = 'P'
  - Track REVERSE action with change_type = 'R'
  - Store idempotency key for duplicate detection
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:405`

- [ ] 17.3.2 Track Balance Validation
  - Log balance validation results
  - Track debit/credit balance checks
  - Store validation error history for troubleshooting

### Special Considerations for Journal Module

**Idempotency Key Tracking**:

```abap
METHOD post_journal.
  " 1. Check idempotency
  SELECT SINGLE FROM zea_journal_history
    WHERE idempotency_key = @iv_idempotency_key
    INTO @DATA(ls_existing).

  IF sy-subrc = 0.
    " Already posted - return existing result
    RETURN.
  ENDIF.

  " 2. Perform posting logic
  " ...

  " 3. Log posting action
  INSERT zea_journal_history FROM VALUE #(
    history_uuid     = cl_system_uuid=>create_uuid_x16_static( )
    journal_id       = lv_journal_id
    change_type      = 'P'  " Posted
    idempotency_key  = iv_idempotency_key
    posting_time     = utclong_current( )
    posted_by        = sy-uname
    " ... all journal fields ...
  ).
ENDMETHOD.
```

**Balance Tracking**:

Track balance changes in history for audit:

```abap
" Log balance validation in history
APPEND VALUE #(
  history_uuid    = cl_system_uuid=>create_uuid_x16_static( )
  journal_id      = ls_journal-journalid
  change_type     = 'V'  " Validation
  debit_total     = lv_debit_sum
  credit_total    = lv_credit_sum
  balance_status  = COND #( WHEN lv_debit_sum = lv_credit_sum
                            THEN 'BALANCED'
                            ELSE 'UNBALANCED' )
  " ...
) TO lt_history.
```

**Failed Queue Integration**:

Link history with failed queue for retry tracking:

```abap
" When journal posting fails
INSERT zea_failed_queue FROM VALUE #( ... ).

" Also log in history
INSERT zea_journal_history FROM VALUE #(
  change_type  = 'F'  " Failed
  error_code   = lv_error_code
  error_message = lv_error_msg
  retry_count  = 0
  " ...
).
```

### Business-Specific Change Types

**Journal Change Types**:
- 'C' = Create (draft creation)
- 'U' = Update (draft modification)
- 'D' = Delete (draft deletion)
- 'P' = Posted (journal posting)
- 'R' = Reversed (journal reversal)
- 'V' = Validation (balance check, GL account validation)
- 'F' = Failed (posting failure)

**Action Tracking**:
- POST - Post journal to ledger
- REVERSE - Reverse posted journal
- RETRY - Retry failed posting
- VALIDATE - Validate balance and GL accounts

### Testing Requirements

- [ ] 17.4 Test History Implementation
  - Test journal CREATE/UPDATE/DELETE data history
  - Test posting action history (change_type = 'P')
  - Test reversal action history (change_type = 'R')
  - Test idempotency key duplicate detection
  - Test balance validation logging
  - Test failed queue integration
  - Test retry attempt tracking
  - Verify timestamps and user tracking

---
