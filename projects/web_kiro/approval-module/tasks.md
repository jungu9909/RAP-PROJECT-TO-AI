# 전자결재 모듈 구현 계획

## 개요

본 문서는 전자결재 모듈의 구현을 위한 단계별 작업 계획입니다. 각 작업은 요구사항과 설계 문서를 기반으로 하며, 테스트 주도 개발(TDD) 방식으로 점진적으로 구현됩니다.

## 구현 작업

- [ ] 1. 데이터베이스 스키마 및 시드 데이터 구축
  - 전자결재 모듈의 핵심 테이블과 초기 데이터를 생성합니다.
  - _Requirements: 1.1, 1.2, 2.1, 3.1, 4.1, 9.1_

- [ ] 1.1 전자결재 테이블 마이그레이션 생성
  - `supabase/migrations/071_approval_module_schema.sql` 파일 생성
  - `apr_doc_hdr`, `apr_doc_line`, `apr_approval_line`, `apr_doc_history`, `apr_doc_template`, `apr_approval_policy` 테이블 정의
  - 인덱스, 제약조건, 트리거 추가
  - _Requirements: 1.1, 1.2, 2.1, 3.1, 9.1, 9.2_

- [ ] 1.2 RLS 정책 설정
  - 문서 조회/수정 권한 정책 구현
  - 결재선 및 이력 조회 권한 정책 구현
  - _Requirements: 4.9, 9.7_

- [ ] 1.3 문서 템플릿 시드 데이터 생성
  - 17종 문서 유형별 템플릿 데이터 작성
  - 필수 필드, 첨부 규칙, Zod 스키마 정의
  - _Requirements: 1.2_

- [ ] 1.4 결재선 정책 시드 데이터 생성
  - 기본 결재선 정책(금액 구간별) 작성
  - 조직별, 세목별 정책 샘플 데이터 작성
  - _Requirements: 3.1, 3.2_

- [ ] 2. 타입 정의 및 공통 유틸리티
  - TypeScript 타입과 공통 함수를 정의합니다.
  - _Requirements: 1.1, 2.1, 3.1_

- [ ] 2.1 타입 정의 파일 생성
  - `lib/approval/types.ts` 파일 생성
  - Document, ApprovalLine, History, Template, Policy 타입 정의
  - DocumentStatus, DocumentType, ActionType enum 정의
  - _Requirements: 1.1, 2.1_

- [ ] 2.2 Zod 스키마 정의
  - `lib/approval/schemas.ts` 파일 생성
  - CreateDocumentSchema, UpdateDocumentSchema, ProcessApprovalSchema 정의
  - 입력 검증 및 sanitization 함수 구현
  - _Requirements: 1.3, 1.8_

- [ ] 2.3 에러 처리 유틸리티
  - `lib/approval/errors.ts` 파일 생성
  - ApprovalError 클래스 및 에러 코드 정의
  - 에러 핸들러 함수 구현
  - _Requirements: 2.10, 3.8, 4.9_

- [ ] 2.4 상수 및 설정 파일
  - `lib/approval/constants.ts` 파일 생성
  - 상태 전환 규칙, 성능 임계값, 재시도 설정 정의
  - _Requirements: 2.1, 2.2, 6.6, 7.6_

- [ ] 3. 서비스 계층 구현 - DocumentService
  - 문서 생명주기 관리 서비스를 구현합니다.
  - _Requirements: 1.1, 1.3, 1.4, 1.5, 1.6, 1.7_

- [ ] 3.1 DocumentService 기본 구조 생성
  - `lib/approval/document-service.ts` 파일 생성
  - DocumentService 인터페이스 및 클래스 정의
  - Supabase 클라이언트 연결
  - _Requirements: 1.1_

- [ ] 3.2 문서 작성 기능 구현
  - `createDraft` 메서드 구현
  - 문서번호 자동 생성 로직 (P/R+연도+순번)
  - 템플릿 기반 필수 필드 검증
  - _Requirements: 1.2, 1.3, 1.6_

- [ ] 3.3 문서 수정 기능 구현
  - `updateDraft` 메서드 구현
  - 작성자 권한 검증
  - DRAFT 상태 제한 확인
  - _Requirements: 1.7_

- [ ] 3.4 문서 조회 기능 구현
  - `getDocument` 메서드 구현 (단건 조회)
  - `listDocuments` 메서드 구현 (목록 조회, 필터링, 페이지네이션)
  - _Requirements: 4.2_

- [ ] 3.5 첨부파일 관리 기능 구현
  - `attachFiles` 메서드 구현 (Supabase Storage 연동)
  - `deleteAttachment` 메서드 구현
  - 파일 크기 및 형식 검증
  - _Requirements: 1.5_

- [ ] 4. 서비스 계층 구현 - WorkflowService
  - 상태머신 기반 워크플로우를 제어합니다.
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10_

- [ ] 4.1 WorkflowService 기본 구조 생성
  - `lib/approval/workflow-service.ts` 파일 생성
  - WorkflowService 인터페이스 및 클래스 정의
  - 상태 전환 규칙 테이블 구현
  - _Requirements: 2.1, 2.2_

- [ ] 4.2 상태 전환 검증 로직 구현
  - `canTransition` 메서드 구현
  - `getNextStates` 메서드 구현
  - 허용되지 않은 전환 차단
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.10_

- [ ] 4.3 상태 전환 실행 로직 구현
  - `advance` 메서드 구현
  - `reject` 메서드 구현
  - `complete` 메서드 구현
  - _Requirements: 2.3, 2.4, 2.5, 2.6, 2.7_

- [ ] 4.4 이벤트 발행 로직 구현
  - `triggerEvent` 메서드 구현
  - DocumentSubmitted, ApprovalCompleted, ExecutionOrdered 이벤트 발행
  - _Requirements: 2.9_

- [ ] 5. 서비스 계층 구현 - ApprovalLineService
  - 결재선 생성 및 관리를 담당합니다.
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8_

- [ ] 5.1 ApprovalLineService 기본 구조 생성
  - `lib/approval/line-service.ts` 파일 생성
  - ApprovalLineService 인터페이스 및 클래스 정의
  - _Requirements: 3.1_

- [ ] 5.2 결재선 정책 조회 로직 구현
  - `findPolicy` 메서드 구현
  - 조직 정책 > 세목 정책 > 기본 정책 우선순위 적용
  - _Requirements: 3.2_

- [ ] 5.3 결재자 결정 로직 구현
  - `resolveApprovers` 메서드 구현
  - 금액 구간별 결재자 배정
  - 예산 초과 시 상위 결재자 추가
  - _Requirements: 3.3, 3.4_

- [ ] 5.4 대리자 자동 지정 로직 구현
  - `checkDelegates` 메서드 구현
  - 권한 모듈 연동하여 대리자 조회
  - _Requirements: 3.5_

- [ ] 5.5 결재선 생성 메인 로직 구현
  - `generate` 메서드 구현
  - 최대 5단계 제한 적용
  - 권한 검증
  - _Requirements: 3.4, 3.6, 3.7_

- [ ] 5.6 결재선 조회 기능 구현
  - `listByDocument` 메서드 구현
  - `getCurrentApprover` 메서드 구현
  - _Requirements: 4.1_

- [ ] 5.7 결재선 검증 기능 구현
  - `validateSequence` 메서드 구현
  - 결재 순서 검증
  - _Requirements: 4.7_

- [ ]\* 5.8 결재선 생성 성능 테스트
  - 2초 이내 생성 검증
  - 성능 메트릭 수집
  - _Requirements: 3.7_

- [ ] 6. 서비스 계층 구현 - BudgetIntegrationService
  - 예산 모듈과의 연동을 담당합니다.
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7, 6.8, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8_

- [ ] 6.1 BudgetIntegrationService 기본 구조 생성
  - `lib/approval/budget-service.ts` 파일 생성
  - BudgetIntegrationService 인터페이스 및 클래스 정의
  - 재시도 설정 구현
  - _Requirements: 6.1, 6.7, 7.6_

- [ ] 6.2 예산 가용성 검증 로직 구현
  - `validateAvailability` 메서드 구현
  - 예산 모듈 API 호출 (`/api/budget/availability`)
  - 재시도 로직 (최대 3회)
  - _Requirements: 6.1, 6.2, 6.7_

- [ ] 6.3 예산 검증 결과 처리 로직 구현
  - 예산 충분 시 처리
  - 예산 부족(허용 범위 내) 시 상위 결재자 추가
  - 예산 초과 시 상신 차단
  - _Requirements: 6.3, 6.4, 6.5, 6.8_

- [ ] 6.4 예산 예약 로직 구현
  - `reserve` 메서드 구현
  - 예산 모듈 API 호출 (`/api/budget/reservations`)
  - 재시도 및 보상 트랜잭션
  - _Requirements: 7.1, 7.2, 7.6, 7.8_

- [ ] 6.5 예산 확정 로직 구현
  - `confirmExecution` 메서드 구현
  - 예산 모듈 API 호출 (`/api/budget/executions`)
  - 예약 해제 처리
  - _Requirements: 7.3, 7.4, 7.6, 7.8_

- [ ] 6.6 예산 예약 해제 로직 구현
  - `releaseReservation` 메서드 구현
  - 반려 시 자동 해제
  - _Requirements: 7.5_

- [ ]\* 6.7 예산 검증 성능 테스트
  - 500ms 이내 응답 검증
  - 성능 메트릭 수집
  - _Requirements: 6.6_

- [ ] 7. 서비스 계층 구현 - ExecutionService
  - 집행지시 및 전표 연동을 담당합니다.
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 8.8_

- [ ] 7.1 ExecutionService 기본 구조 생성
  - `lib/approval/execution-service.ts` 파일 생성
  - ExecutionService 인터페이스 및 클래스 정의
  - _Requirements: 8.1_

- [ ] 7.2 집행지시 생성 로직 구현
  - `createOrder` 메서드 구현
  - 문서 상태 및 유형 검증
  - 집행 정보 저장
  - _Requirements: 8.1, 8.2, 8.3_

- [ ] 7.3 전표 생성 요청 로직 구현
  - `requestVoucher` 메서드 구현
  - 전표 모듈 API 호출 (`/api/voucher/requests`)
  - 재시도 로직 (최대 3회)
  - _Requirements: 8.4, 8.8_

- [ ] 7.4 집행 완료 처리 로직 구현
  - `completeExecution` 메서드 구현
  - 문서 상태를 SETTLED로 변경
  - 정산 완료 이벤트 발행
  - _Requirements: 8.6, 8.7_

- [ ] 7.5 집행 상태 조회 로직 구현
  - `getStatus` 메서드 구현
  - `getVoucherStatus` 메서드 구현
  - _Requirements: 8.5_

- [ ] 8. 서비스 계층 구현 - HistoryService
  - 감사 이력 관리를 담당합니다.
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7, 9.8_

- [ ] 8.1 HistoryService 기본 구조 생성
  - `lib/approval/history-service.ts` 파일 생성
  - HistoryService 인터페이스 및 클래스 정의
  - _Requirements: 9.1_

- [ ] 8.2 이력 기록 로직 구현
  - `logAction` 메서드 구현
  - 불변 플래그 설정
  - 외부 감사 시스템 이벤트 발행
  - _Requirements: 9.1, 9.2, 9.6_

- [ ] 8.3 이력 조회 로직 구현
  - `listHistory` 메서드 구현 (시간 순 정렬)
  - `getHistory` 메서드 구현 (단건 조회)
  - 권한 검증
  - _Requirements: 9.3, 9.4, 9.7_

- [ ] 8.4 이력 통계 기능 구현
  - `summarizeLeadTime` 메서드 구현
  - `getApprovalMetrics` 메서드 구현
  - _Requirements: 9.4_

- [ ] 8.5 이력 아카이브 정책 구현
  - 7년 이상 데이터 아카이브 로직
  - 아카이브 데이터 조회 기능
  - _Requirements: 9.5_

- [ ] 9. 서비스 계층 구현 - NotificationService
  - 알림 발송을 담당합니다.
  - _Requirements: 2.9, 4.3, 4.4, 5.6_

- [ ] 9.1 NotificationService 기본 구조 생성
  - `lib/approval/notification-service.ts` 파일 생성
  - NotificationService 인터페이스 및 클래스 정의
  - _Requirements: 2.9_

- [ ] 9.2 알림 발송 로직 구현
  - `send` 메서드 구현
  - `sendBatch` 메서드 구현
  - 채널별 발송 (EMAIL, IN_APP, SLACK)
  - _Requirements: 2.9, 4.3, 4.4_

- [ ] 9.3 알림 템플릿 구현
  - ApprovalRequestedTemplate
  - ApprovalCompletedTemplate
  - DocumentRejectedTemplate
  - ExecutionOrderedTemplate
  - _Requirements: 2.9_

- [ ] 10. API 라우트 구현 - 문서 관리
  - 문서 CRUD API를 구현합니다.
  - _Requirements: 1.1, 1.3, 1.4, 1.5, 1.6, 1.7_

- [ ] 10.1 문서 목록 조회 API
  - `app/api/approval/documents/route.ts` 파일 생성 (GET)
  - 필터링, 페이지네이션 구현
  - TanStack Query 친화적 응답 형식
  - _Requirements: 4.2_

- [ ] 10.2 문서 작성 API
  - `app/api/approval/documents/route.ts` 파일 수정 (POST)
  - Zod 스키마 검증
  - DocumentService.createDraft 호출
  - _Requirements: 1.3, 1.6_

- [ ] 10.3 문서 상세 조회 API
  - `app/api/approval/documents/[id]/route.ts` 파일 생성 (GET)
  - 문서, 결재선, 이력 포함 옵션
  - _Requirements: 4.2_

- [ ] 10.4 문서 수정 API
  - `app/api/approval/documents/[id]/route.ts` 파일 수정 (PUT)
  - 작성자 권한 검증
  - DRAFT 상태 제한
  - _Requirements: 1.7_

- [ ] 10.5 문서 상신 API
  - `app/api/approval/documents/[id]/submit/route.ts` 파일 생성 (POST)
  - 예산 검증 호출
  - 결재선 생성 트리거
  - Idempotency Key 처리
  - _Requirements: 6.1, 6.2, 6.3, 3.1_

- [ ] 11. API 라우트 구현 - 결재 처리
  - 결재 승인/반려 API를 구현합니다.
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7_

- [ ] 11.1 결재 대기 목록 조회 API
  - `app/api/approval/pending/route.ts` 파일 생성 (GET)
  - 현재 결재자 필터링
  - _Requirements: 4.1_

- [ ] 11.2 결재 처리 API
  - `app/api/approval/process/route.ts` 파일 생성 (POST)
  - 승인/반려 처리
  - 결재 순서 검증
  - Idempotency Key 처리
  - _Requirements: 4.3, 4.4, 4.5, 4.6, 4.7_

- [ ] 11.3 결재선 조회 API
  - `app/api/approval/line/[docId]/route.ts` 파일 생성 (GET)
  - 결재선 목록 반환
  - _Requirements: 3.1_

- [ ] 11.4 결재선 생성 API
  - `app/api/approval/line/generate/route.ts` 파일 생성 (POST)
  - 수동 결재선 재생성
  - _Requirements: 3.1_

- [ ] 12. API 라우트 구현 - 전환 및 집행
  - 품의→결의 전환 및 집행지시 API를 구현합니다.
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 8.1, 8.2, 8.3, 8.4, 8.6_

- [ ] 12.1 품의→결의 전환 API
  - `app/api/approval/convert/route.ts` 파일 생성 (POST)
  - 승인 상태 검증
  - 템플릿 매핑
  - 예약액 이관
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ] 12.2 전환 이력 조회 API
  - `app/api/approval/conversions/route.ts` 파일 생성 (GET)
  - 전환 이력 목록 반환
  - _Requirements: 5.6_

- [ ] 12.3 집행지시 생성 API
  - `app/api/approval/execution/route.ts` 파일 생성 (POST)
  - 문서 상태 및 유형 검증
  - 전표 생성 요청
  - 예산 확정
  - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [ ] 12.4 집행 상태 조회 API
  - `app/api/approval/execution/[id]/route.ts` 파일 생성 (GET)
  - 집행 상태 반환
  - _Requirements: 8.5_

- [ ] 12.5 집행 완료 처리 API
  - `app/api/approval/execution/[id]/route.ts` 파일 수정 (PUT)
  - 정산 완료 처리
  - _Requirements: 8.6_

- [ ] 13. 프론트엔드 컴포넌트 - 문서 작성 폼
  - 문서 작성 UI를 구현합니다.
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_

- [ ] 13.1 문서 작성 폼 컴포넌트
  - `components/approval/forms/ApprovalDocumentForm.tsx` 파일 생성
  - React Hook Form + Zod 통합
  - 문서 유형별 동적 필드 렌더링
  - 문서 분류 정보 입력 (분류코드, 보안등급, 보존기간, 공개여부, 긴급여부, 키워드)
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [ ] 13.2 라인 항목 입력 컴포넌트
  - `components/approval/forms/DocumentLineInput.tsx` 파일 생성
  - 라인 추가/삭제 기능
  - 금액 자동 계산
  - _Requirements: 1.4_

- [ ] 13.3 첨부파일 업로드 컴포넌트
  - `components/approval/forms/FileUpload.tsx` 파일 생성
  - Drag & Drop 지원
  - 파일 미리보기
  - _Requirements: 1.5_

- [ ] 13.4 문서 작성 페이지
  - `app/(dashboard)/approval/documents/new/page.tsx` 파일 생성
  - 문서 작성 폼 통합
  - 임시저장 및 상신 기능
  - _Requirements: 1.6_

- [ ] 14. 프론트엔드 컴포넌트 - 문서 목록 및 상세
  - 문서 조회 UI를 구현합니다.
  - _Requirements: 4.1, 4.2_

- [ ] 14.1 문서 목록 테이블 컴포넌트
  - `components/approval/tables/ApprovalDocumentTable.tsx` 파일 생성
  - TanStack Table 사용
  - 필터링, 정렬, 페이지네이션
  - _Requirements: 4.2_

- [ ] 14.2 문서 목록 페이지
  - `app/(dashboard)/approval/documents/page.tsx` 파일 생성
  - 문서 목록 테이블 통합
  - 상태별 필터링
  - _Requirements: 4.2_

- [ ] 14.3 문서 상세 페이지
  - `app/(dashboard)/approval/documents/[id]/page.tsx` 파일 생성
  - 문서 정보 표시
  - 결재선 및 이력 표시
  - _Requirements: 4.2_

- [ ] 15. 프론트엔드 컴포넌트 - 결재 처리
  - 결재 승인/반려 UI를 구현합니다.
  - _Requirements: 4.1, 4.3, 4.4_

- [ ] 15.1 결재 대기함 페이지
  - `app/(dashboard)/approval/pending/page.tsx` 파일 생성
  - 결재 대기 문서 목록
  - _Requirements: 4.1_

- [ ] 15.2 결재 처리 모달 컴포넌트
  - `components/approval/modals/ApprovalProcessModal.tsx` 파일 생성
  - 승인/반려 선택
  - 의견 입력
  - _Requirements: 4.3, 4.4_

- [ ] 15.3 결재선 뷰어 컴포넌트
  - `components/approval/line/ApprovalLineViewer.tsx` 파일 생성
  - 결재선 단계별 카드
  - 대리자 표시
  - 진행 상태 시각화
  - _Requirements: 3.5_

- [ ] 16. 프론트엔드 컴포넌트 - 워크플로우 및 이력
  - 워크플로우 시각화 및 이력 조회 UI를 구현합니다.
  - _Requirements: 2.1, 9.3, 9.4_

- [ ] 16.1 워크플로우 타임라인 컴포넌트
  - `components/approval/workflow/ApprovalTimeline.tsx` 파일 생성
  - 상태 변경 이력 시각화
  - 상태별 배지
  - _Requirements: 2.1, 9.3_

- [ ] 16.2 이력 상세 컴포넌트
  - `components/approval/history/HistoryDetail.tsx` 파일 생성
  - 액션 타입별 아이콘
  - 수행자 정보 표시
  - _Requirements: 9.4_
