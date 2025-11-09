# 예산 전자결재 모듈 구현 계획

## 개요

본 문서는 SAP RAP 기반 예산 전자결재 모듈의 구현을 위한 단계별 작업 계획을 정의합니다. 각 작업은 SAP RAP 개발 방법론에 따라 데이터베이스 테이블부터 CDS View, Behavior Definition, UI까지 순차적으로 구현됩니다.

## 구현 작업 목록

- [ ] 1. 데이터베이스 테이블 및 기본 구조 생성

  - 전자결재 문서 헤더, 라인, 결재선, 이력, 첨부파일 테이블 생성
  - 외래키 관계 설정 및 인덱스 최적화
  - Draft 테이블 자동 생성을 위한 기본 구조 준비
  - _Requirements: 1.1, 1.2, 1.3, 7.1, 7.2, 9.1_

- [ ] 1.1 전자결재 문서 헤더 테이블 (ZEA_APPR_HDR) 생성

  - 문서 ID, 유형, 상태, 번호, 제목 등 기본 필드 정의
  - 조직, 예산분류, 마스터데이터 참조 필드 추가
  - 예산 예약/확정 ID 연결 필드 포함
  - 생성/수정 정보 및 Draft 플래그 설정

- [ ] 1.2 전자결재 문서 라인 테이블 (ZEA_APPR_LINE) 생성

  - 라인 ID, 문서 ID, 라인 번호, 설명 필드 정의
  - 수량, 단가, 금액, VAT 금액 필드 추가
  - 코스트센터, GL계정, WBS 요소 참조 필드 포함

- [ ] 1.3 결재선 정보 테이블 (ZEA_APPR_FLOW) 생성

  - 결재선 ID, 문서 ID, 단계 번호, 결재자 ID 필드 정의
  - 대리자 ID, 상태, 결정 시각, 의견 필드 추가
  - 반려 사유 필드 포함

- [ ] 1.4 결재 이력 테이블 (ZEA_APPR_HIST) 생성

  - 이력 ID, 문서 ID, 액션 타입, 수행자 ID 필드 정의
  - 액션 시각, 이전/신규 상태, 의견, 페이로드 필드 추가
  - 불변 플래그 설정으로 수정/삭제 방지

- [ ] 1.5 첨부파일 정보 테이블 (ZEA_APPR_ATTACH) 생성

  - 첨부파일 ID, 문서 ID, 파일명, 파일 타입 필드 정의
  - 파일 크기, 파일 경로, 업로드 정보 필드 추가

- [ ] 2. Interface Views (ZI\_\*) 구현

  - 각 테이블에 대한 기본 Interface View 생성
  - Association 관계 정의 및 계산 필드 추가
  - 마스터데이터 모듈과의 연결 설정
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 8.1, 8.2_

- [ ] 2.1 ZI_APPR_HDR Interface View 구현

  - zea_appr_hdr 테이블 기반 Interface View 생성
  - 부모-자식 문서 관계 Association 정의
  - 라인, 결재선, 이력, 첨부파일 Association 추가
  - 마스터데이터 모듈 엔티티와 Association 연결
  - 상태별 Criticality 계산 필드 구현

- [ ] 2.2 ZI_APPR_LINE Interface View 구현

  - zea_appr_line 테이블 기반 Interface View 생성
  - 헤더와의 parent Association 정의
  - 마스터데이터 참조 Association 추가
  - 통화 코드 상속 및 기본 단위 설정

- [ ] 2.3 ZI_APPR_FLOW Interface View 구현

  - zea_appr_flow 테이블 기반 Interface View 생성
  - 헤더와의 parent Association 정의
  - 결재자/대리자 사용자 정보 Association 추가

- [ ] 2.4 ZI_APPR_HIST Interface View 구현

  - zea_appr_hist 테이블 기반 Interface View 생성
  - 헤더와의 parent Association 정의
  - 수행자 사용자 정보 Association 추가

- [ ] 2.5 ZI_APPR_ATTACH Interface View 구현

  - zea_appr_attach 테이블 기반 Interface View 생성
  - 헤더와의 parent Association 정의
  - 업로드 사용자 정보 Association 추가

- [ ] 3. Root Views (ZR\_\*) 구현

  - Interface View 기반 Root View 생성
  - Composition 관계 정의 및 Draft 기능 활성화
  - 비즈니스 로직을 위한 추가 Association 설정
  - _Requirements: 2.1, 2.2, 7.1, 7.2, 8.1, 8.2_

- [ ] 3.1 ZR_APPR_HDR Root View 구현

  - ZI_APPR_HDR 기반 Root View 생성
  - 라인, 결재선, 이력, 첨부파일 Composition 정의
  - 부모-자식 문서 Association 유지
  - transactional_query provider contract 설정

- [ ] 3.2 ZR_APPR_LINE Root View 구현

  - ZI_APPR_LINE 기반 Root View 생성
  - 헤더와의 parent Association 유지

- [ ] 3.3 ZR_APPR_FLOW Root View 구현

  - ZI_APPR_FLOW 기반 Root View 생성
  - 헤더와의 parent Association 유지

- [ ] 3.4 ZR_APPR_HIST Root View 구현

  - ZI_APPR_HIST 기반 Root View 생성
  - 헤더와의 parent Association 유지

- [ ] 3.5 ZR_APPR_ATTACH Root View 구현

  - ZI_APPR_ATTACH 기반 Root View 생성
  - 헤더와의 parent Association 유지

- [ ] 4. Consumption Views (ZC\_\*) 구현

  - Root View 기반 Consumption View 생성
  - ValueHelp 정의 및 UI 어노테이션 준비
  - 사용자 인터페이스 최적화를 위한 필드 조정
  - _Requirements: 1.1, 1.2, 2.1, 2.2_

- [ ] 4.1 ZC_APPR_HDR Consumption View 구현

  - ZR_APPR_HDR 기반 Consumption View 생성
  - 마스터데이터 ValueHelp 정의 추가
  - 문서 유형 및 상태 ValueHelp 설정
  - Composition 관계를 redirected to로 변경

- [ ] 4.2 ZC_APPR_LINE Consumption View 구현

  - ZR_APPR_LINE 기반 Consumption View 생성
  - 마스터데이터 ValueHelp 정의 추가

- [ ] 4.3 ZC_APPR_FLOW Consumption View 구현

  - ZR_APPR_FLOW 기반 Consumption View 생성
  - 사용자 ValueHelp 정의 추가

- [ ] 4.4 ZC_APPR_HIST Consumption View 구현

  - ZR_APPR_HIST 기반 Consumption View 생성
  - 읽기 전용 프로젝션으로 설정

- [ ] 4.5 ZC_APPR_ATTACH Consumption View 구현

  - ZR_APPR_ATTACH 기반 Consumption View 생성
  - 파일 관리 기능을 위한 필드 최적화

- [ ] 5. Behavior Definition 구현

  - Draft-enabled Behavior Definition 생성
  - CRUD 작업 및 Action 정의
  - Determination 및 Validation 규칙 설정
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 7.1, 7.2_

- [ ] 5.1 ZR_APPR_HDR Behavior Definition 구현

  - managed implementation with draft 설정
  - 기본 CRUD 작업 정의 (create, update, delete)
  - Draft 액션 정의 (Edit, Activate, Discard, Resume, Prepare)
  - 비즈니스 액션 정의 (Submit, Approve, Reject, CreateNextStage, CheckBudgetAvailability)
  - 필드 속성 설정 (readonly, mandatory, numbering)

- [ ] 5.2 ZR_APPR_LINE Behavior Definition 구현

  - dependent by \_ApprovalHeader 설정
  - 기본 CRUD 작업 정의 (update, delete)
  - 필드 속성 설정 및 매핑 정의

- [ ] 5.3 ZR_APPR_FLOW Behavior Definition 구현

  - dependent by \_ApprovalHeader 설정
  - ProcessApproval 액션 정의
  - 결재 처리를 위한 필드 속성 설정

- [ ] 5.4 ZR_APPR_HIST Behavior Definition 구현

  - dependent by \_ApprovalHeader 설정
  - 읽기 전용 엔티티로 설정 (create만 허용)

- [ ] 5.5 ZR_APPR_ATTACH Behavior Definition 구현

  - dependent by \_ApprovalHeader 설정
  - 파일 업로드/삭제 작업 정의

- [ ] 6. Behavior Implementation 핵심 로직 구현

  - 워크플로우 상태 전환 로직 구현
  - 예산 가용성 검증 연동 구현
  - 결재선 자동 생성 로직 구현
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2_

- [ ] 6.1 문서 상신 (Submit) 액션 구현

  - 예산 가용성 검증 API 호출 로직
  - Authority 모듈 연동 결재선 생성 로직
  - 문서 상태를 SUBMITTED로 변경
  - 첫 번째 결재자 알림 발송
  - 감사 로그 생성

- [ ] 6.2 결재 승인 (Approve) 액션 구현

  - 결재자 권한 검증 로직
  - 결재 순서 검증 및 승인 처리
  - 다음 결재자 또는 다음 단계 처리 분기
  - 예산 예약/확정 처리 (단계별)
  - 승인 완료 알림 발송

- [ ] 6.3 결재 반려 (Reject) 액션 구현

  - 반려 권한 검증 로직
  - 문서 상태를 REJECTED로 변경
  - 예약된 예산 해제 처리
  - 반려 알림 발송 및 이력 기록

- [ ] 6.4 다음 단계 생성 (CreateNextStage) 액션 구현

  - 5단계 프로세스 순서 검증
  - 다음 단계 문서 자동 생성 로직
  - 부모-자식 문서 연결 관계 설정
  - 이전 단계 데이터 상속 처리

- [ ] 6.5 예산 가용성 검증 (CheckBudgetAvailability) 액션 구현

  - Budget 모듈 API 연동 로직
  - 실시간 예산 상태 조회
  - 가용성 결과 반환 및 오류 처리

- [ ] 7. Determination 로직 구현

  - 자동 계산 및 필드 설정 로직 구현
  - 문서 번호 자동 생성 및 단계 번호 설정
  - 금액 계산 및 기한 설정 로직
  - _Requirements: 1.1, 1.2, 7.1, 7.2_

- [ ] 7.1 문서 번호 자동 생성 (SetDocNumber) 구현

  - 문서 유형별 번호 체계 적용
  - 연도별 순번 관리 로직
  - 중복 방지 및 트랜잭션 안전성 보장

- [ ] 7.2 단계 번호 설정 (SetStageNumber) 구현

  - 5단계 프로세스 순서 자동 설정
  - 부모 문서 기반 다음 단계 계산

- [ ] 7.3 총 금액 계산 (CalculateTotalAmount) 구현

  - 라인 항목 금액 합계 자동 계산
  - VAT 금액 포함 총액 산출

- [ ] 7.4 기한 설정 (SetDueDate) 구현

  - 문서 유형별 기본 기한 설정
  - 긴급 문서 기한 단축 로직

- [ ] 8. Validation 로직 구현

  - 필수 필드 검증 및 비즈니스 규칙 검증
  - 예산 가용성 및 권한 검증 구현
  - 데이터 무결성 보장을 위한 검증 로직
  - _Requirements: 3.1, 3.2, 4.1, 4.2, 5.1, 5.2_

- [ ] 8.1 예산 가용성 검증 (ValidateBudgetAvailability) 구현

  - Budget 모듈 연동 실시간 검증
  - 금액 변경 시 자동 재검증
  - 예산 부족 시 오류 메시지 표시

- [ ] 8.2 결재 권한 검증 (ValidateApprovalAuthority) 구현

  - Authority 모듈 연동 권한 확인
  - 결재자 자격 및 SOD 규칙 검증
  - 권한 부족 시 접근 차단

- [ ] 8.3 필수 필드 검증 (ValidateMandatoryFields) 구현

  - 문서 유형별 필수 필드 확인
  - 단계별 필수 정보 검증
  - 누락 필드 오류 메시지 표시

- [ ] 9. 모듈 연동 서비스 클래스 구현

  - Common, Authority, Budget, Master Data 모듈 연동
  - API 호출 및 오류 처리 로직 구현
  - 캐싱 및 성능 최적화 적용
  - _Requirements: 3.1, 3.2, 5.1, 5.2, 6.1, 6.2_

- [ ] 9.1 Budget 모듈 연동 서비스 (ZCL_APPR_BUDGET_SERVICE) 구현

  - 예산 가용성 검증 API 호출
  - 예산 예약/확정/해제 API 연동
  - 재시도 로직 및 보상 트랜잭션 구현
  - 응답 시간 모니터링 및 성능 최적화

- [ ] 9.2 Authority 모듈 연동 서비스 (ZCL_APPR_AUTH_SERVICE) 구현

  - 결재선 정책 조회 API 호출
  - 사용자 권한 검증 API 연동
  - 대리자 정보 조회 및 SOD 검증
  - 권한 캐싱 및 세션 관리

- [ ] 9.3 Common 모듈 연동 서비스 (ZCL_APPR_COMMON_SERVICE) 구현

  - 감사 로그 생성 API 호출
  - 파일 관리 API 연동
  - 알림 발송 API 호출
  - 공통 코드 조회 및 캐싱

- [ ] 9.4 Master Data 모듈 연동 서비스 (ZCL_APPR_MASTER_SERVICE) 구현

  - 조직, 코스트센터, GL계정 등 마스터데이터 조회
  - ValueHelp 데이터 제공
  - 마스터데이터 유효성 검증
  - 동기화 상태 확인

- [ ] 10. ValueHelp Views 구현

  - 사용자 입력 지원을 위한 ValueHelp View 생성
  - 마스터데이터 기반 검색 기능 구현
  - 필터링 및 정렬 최적화
  - _Requirements: 1.1, 1.2, 2.1, 2.2_

- [ ] 10.1 문서 유형 ValueHelp (ZC_APPR_DOC_TYPE_VH) 구현

  - 5단계 문서 유형 목록 제공
  - 단계별 필터링 기능
  - 다국어 지원 레이블

- [ ] 10.2 문서 상태 ValueHelp (ZC_APPR_STATUS_VH) 구현

  - 워크플로우 상태 목록 제공
  - 상태별 설명 및 아이콘
  - 권한별 필터링

- [ ] 10.3 조직 ValueHelp (ZC_ORGANIZATION_VH) 구현

  - Master Data 모듈 조직 정보 연동
  - 계층 구조 표시 및 검색
  - 사용자 권한별 필터링

- [ ] 10.4 예산 분류 ValueHelp (ZC_BUDG_CLASS_VH) 구현

  - Budget 모듈 4단계 분류 체계 연동
  - 트리 구조 표시 및 검색
  - 활성 분류만 필터링

- [ ] 11. Metadata Extensions 구현

  - UI 어노테이션 및 한글 레이블 정의
  - Fiori Elements 화면 구성 최적화
  - 필드 그룹화 및 섹션 정의
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 4.1, 4.2_

- [ ] 11.1 ZC_APPR_HDR Metadata Extension 구현

  - 문서 헤더 화면 레이아웃 정의
  - 기본 정보, 예산 정보, 결재 정보 섹션 구성
  - 필드별 한글 레이블 및 도움말 추가
  - 상태별 색상 및 아이콘 설정

- [ ] 11.2 ZC_APPR_LINE Metadata Extension 구현

  - 라인 항목 테이블 레이아웃 정의
  - 필수 컬럼 및 편집 가능 필드 설정
  - 금액 필드 포맷 및 계산 표시

- [ ] 11.3 ZC_APPR_FLOW Metadata Extension 구현

  - 결재선 정보 표시 레이아웃
  - 결재자 정보 및 상태 표시
  - 결재 이력 시간순 정렬

- [ ] 12. Service Definition 및 Service Binding 구현

  - OData V4 서비스 정의 및 바인딩
  - 권한 제어 및 필터링 설정
  - API 문서화 및 테스트 준비
  - _Requirements: 전체 요구사항 통합_

- [ ] 12.1 Service Definition (ZSD_APPR_BUDGET) 구현

  - 전자결재 관련 모든 엔티티 노출
  - 적절한 권한 제어 설정
  - API 버전 관리 준비

- [ ] 12.2 Service Binding (ZSB_APPR_BUDGET) 구현

  - OData V4 UI 서비스 바인딩 생성
  - Fiori Elements 앱 생성 준비
  - 개발/테스트 환경 설정

- [ ] 13. 오류 처리 및 로깅 구현

  - 체계적인 오류 처리 클래스 구현
  - 성능 모니터링 및 로깅 시스템 구축
  - 알림 및 경고 시스템 구현
  - _Requirements: 3.1, 3.2, 5.1, 5.2, 6.1, 6.2_

- [ ] 13.1 오류 처리 클래스 (ZCL_APPR_ERROR_HANDLER) 구현

  - 모듈별 오류 코드 체계 정의
  - 오류 메시지 다국어 지원
  - 오류 로깅 및 알림 연동

- [ ] 13.2 성능 모니터링 클래스 (ZCL_APPR_MONITOR) 구현

  - API 응답 시간 측정
  - 임계값 초과 시 알림 발송
  - 성능 메트릭 수집 및 분석

- [ ] 13.3 캐시 관리 클래스 (ZCL_APPR_CACHE) 구현

  - 결재선 정책 캐싱
  - 예산 가용성 정보 캐싱
  - 캐시 무효화 및 갱신 로직

- [ ] 14. 단위 테스트 구현

  - 핵심 비즈니스 로직 단위 테스트 작성
  - Mock 객체를 활용한 모듈 연동 테스트
  - 테스트 커버리지 80% 이상 달성
  - _Requirements: 전체 요구사항 검증_

- [ ] 14.1 Behavior Implementation 단위 테스트

  - Submit, Approve, Reject 액션 테스트
  - 예산 검증 로직 테스트
  - 결재선 생성 로직 테스트

- [ ] 14.2 Validation 로직 단위 테스트

  - 필수 필드 검증 테스트
  - 예산 가용성 검증 테스트
  - 권한 검증 테스트

- [ ] 14.3 모듈 연동 서비스 단위 테스트

  - Budget 모듈 연동 테스트
  - Authority 모듈 연동 테스트
  - Common 모듈 연동 테스트

- [ ] 15. 통합 테스트 및 시나리오 검증

  - 5단계 전자결재 프로세스 End-to-End 테스트
  - 모듈 간 연동 통합 테스트 수행
  - 성능 테스트 및 부하 테스트 실행
  - _Requirements: 전체 요구사항 통합 검증_

- [ ] 15.1 5단계 프로세스 통합 테스트

  - 예산증액부터 자금집행까지 전체 플로우 테스트
  - 각 단계별 상태 전환 검증
  - 예산 예약/확정 연동 테스트

- [ ] 15.2 권한 및 보안 통합 테스트

  - 역할별 접근 권한 테스트
  - SOD 규칙 검증 테스트
  - 데이터 보안 및 감사 로그 테스트

- [ ] 15.3 성능 및 부하 테스트

  - 동시 100건 결재 처리 테스트
  - API 응답 시간 성능 테스트
  - 대용량 데이터 처리 테스트

- [ ] 16. 배포 준비 및 문서화

  - 운영 환경 배포를 위한 설정 및 문서 작성
  - 사용자 매뉴얼 및 관리자 가이드 작성
  - 데이터 마이그레이션 스크립트 준비
  - _Requirements: 운영 환경 준비_

- [ ] 16.1 배포 스크립트 및 설정 파일 작성

  - 개발/테스트/운영 환경별 설정
  - 데이터베이스 마이그레이션 스크립트
  - 권한 설정 및 역할 할당 스크립트

- [ ] 16.2 사용자 매뉴얼 작성

  - 5단계 전자결재 프로세스 사용법
  - 화면별 기능 설명 및 FAQ
  - 오류 상황 대처 방법

- [ ] 16.3 관리자 가이드 작성
  - 시스템 모니터링 및 관리 방법
  - 성능 튜닝 및 최적화 가이드
  - 장애 대응 및 복구 절차

## 구현 순서 및 의존성

### Phase 1: 기반 구조 (1-4주)

- 작업 1-5: 데이터베이스 테이블 및 CDS View 구현
- 기본적인 CRUD 기능 및 Draft 지원

### Phase 2: 비즈니스 로직 (5-8주)

- 작업 6-9: Behavior Implementation 및 모듈 연동
- 핵심 워크플로우 및 검증 로직 구현

### Phase 3: UI 및 통합 (9-12주)

- 작업 10-13: ValueHelp, Metadata Extension, 서비스 구현
- 오류 처리 및 성능 최적화

### Phase 4: 테스트 및 배포 (13-16주)

- 작업 14-16: 테스트, 문서화, 배포 준비
- 품질 보증 및 운영 준비

## 성공 기준

1. **기능적 요구사항**: 모든 요구사항이 구현되고 테스트를 통과
2. **성능 요구사항**: 결재선 생성 2초, 결재 처리 1초, 예산 검증 500ms 이내
3. **품질 요구사항**: 테스트 커버리지 80% 이상, 코드 품질 기준 준수
4. **통합 요구사항**: 모든 외부 모듈과의 연동이 정상 동작
5. **사용성 요구사항**: Fiori Elements 기반 직관적인 사용자 인터페이스 제공

---

## History Pattern Implementation

### Current Status

The Budget Approval module already has **ZEA_APPR_HIST** table defined (Task 1.4) for recording approval workflow history.

**Reference**: `C:\neo\sap_rap_mcp\.kiro\specs\budget\common-module-rap\tasks-reorganized.md` - Section "📜 RAP History 패턴 가이드"

### Existing History Table

- **ZEA_APPR_HIST**: Captures approval workflow history including actions, state transitions, and user comments

### Recommended Enhancement: Saver Class Pattern

While ZEA_APPR_HIST tracks workflow history, additional entity-level history tables should be implemented for comprehensive audit trail.

### Implementation Tasks

- [ ] 17. Implement Complete History Pattern for Approval Module

  - Extend existing ZEA_APPR_HIST for workflow actions
  - Create entity-specific history tables for data changes
  - Implement Saver Class for automatic change tracking
  - _Requirements: Audit and compliance requirements_
  - _Reference: C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap_

#### 17.1 Additional History Tables

- [ ] 17.1.1 Create ZEA_APPR_HDR_HIST table

  - Include all fields from ZEA_APPR_HDR
  - Add history_uuid (PK), change_type ('C'/'U'/'D'/'W')
  - Add created_at, created_by for audit trail
  - 'W' = Workflow action (different from data changes)
  - Reference: `common-module-rap/tasks-reorganized.md` - History 테이블 구조 템플릿

- [ ] 17.1.2 Create ZEA_APPR_LINE_HIST table

  - Include all fields from ZEA_APPR_LINE
  - Add history fields
  - Track amount and item changes

- [ ] 17.1.3 Create ZEA_APPR_FLOW_HIST table
  - Include all fields from ZEA_APPR_FLOW
  - Add history fields
  - Track approval line changes and delegate assignments

#### 17.2 Saver Class Implementation

- [ ] 17.2.1 Implement Header Saver Class

  - Create lsc_zr_appr_hdr class inheriting from cl_abap_behavior_saver
  - Implement save_modified method for CREATE/UPDATE/DELETE
  - Track document status changes
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:441`

- [ ] 17.2.2 Implement Line Saver Class

  - Create lsc_zr_appr_line class
  - Track line item changes and amount modifications

- [ ] 17.2.3 Implement Flow Saver Class
  - Create lsc_zr_appr_flow class
  - Track approval line changes

#### 17.3 Workflow Action History (Using ZEA_APPR_HIST)

The existing ZEA_APPR_HIST table should continue to be used for workflow actions:

- [ ] 17.3.1 Enhance Workflow Action Logging

  - Implement log_action_history helper method
  - Track actions: SUBMIT, APPROVE, REJECT, DELEGATE, RECALL, WITHDRAW
  - Use ZEA_APPR_HIST for workflow history
  - Use entity_HIST tables for data changes
  - Reference: `zbp_r_eacode.clas.locals_imp.abap:405`

- [ ] 17.3.2 Track Budget Reservation Actions
  - Log budget reservation creation
  - Log budget confirmation
  - Track budget release

### Special Considerations for Approval Module

**Dual History Tracking**:

1. **Workflow History (ZEA_APPR_HIST)**:
   - Action type (SUBMIT, APPROVE, REJECT, etc.)
   - State transitions (DRAFT → SUBMITTED → APPROVED)
   - Approver comments and decision timestamps
   - Delegate assignments

2. **Data History (ZEA_APPR_HDR_HIST, etc.)**:
   - Document field changes (title, amount, etc.)
   - Line item modifications
   - Approval flow modifications

**Implementation Pattern**:

```abap
METHOD approve_document.
  " 1. Perform approval logic
  MODIFY ENTITIES OF zr_appr_hdr IN LOCAL MODE
    ENTITY zrapprhdr
      UPDATE FIELDS ( approval_status )
      WITH VALUE #( FOR key IN keys (
        %tky = key-%tky
        approval_status = 'APPROVED'
      ) ).

  " 2. Log workflow action in ZEA_APPR_HIST
  INSERT zea_appr_hist FROM TABLE @VALUE #( FOR key IN keys (
    history_uuid = cl_system_uuid=>create_uuid_x16_static( )
    document_id  = key-documentid
    action_type  = 'APPROVE'
    performer_id = sy-uname
    action_time  = utclong_current( )
    comment      = iv_comment
    " ... workflow-specific fields ...
  ) ).

  " 3. Data changes logged automatically by Saver Class in ZEA_APPR_HDR_HIST
ENDMETHOD.
```

### Business-Specific Action Tracking

**Document Actions** (log in ZEA_APPR_HIST):
- SUBMIT - Submit for approval
- APPROVE - Approve document
- REJECT - Reject document
- DELEGATE - Delegate to another approver
- RECALL - Recall submitted document
- WITHDRAW - Withdraw from approval process

**Budget Actions** (log in ZEA_APPR_HIST):
- RESERVE_BUDGET - Reserve budget amount
- CONFIRM_BUDGET - Confirm budget usage
- RELEASE_BUDGET - Release reserved budget

### Testing Requirements

- [ ] 17.4 Test History Implementation
  - Test document CREATE/UPDATE/DELETE data history
  - Test workflow action history (SUBMIT, APPROVE, REJECT)
  - Test dual history: data changes vs workflow actions
  - Test budget reservation action logging
  - Test approver delegation history
  - Verify timestamps and user tracking
  - Test comment and payload storage

---
