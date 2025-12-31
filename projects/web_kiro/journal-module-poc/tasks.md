# Implementation Plan - POC

- [ ] 1. POC 데이터베이스 스키마 생성
  - 전표 헤더 및 라인 테이블 생성 (POC 전용)
  - 인덱스 및 제약 조건 설정
  - _Requirements: All_

- [ ] 1.1 POC 테이블 스키마 작성
  - `poc_journal_hdr` 테이블 생성 (25개 필드)
  - `poc_journal_line` 테이블 생성 (19개 필드)
  - 외래 키 및 체크 제약 조건 추가
  - _Requirements: Requirement 2_

- [ ] 2. Excel Parser 구현
  - 엑셀 파일 파싱 및 컬럼 매핑
  - 데이터 타입 변환
  - _Requirements: Requirement 3_

- [ ] 2.1 엑셀 파일 읽기 및 헤더 검증
  - xlsx 라이브러리로 파일 읽기
  - 6행 헤더 확인 (25개 컬럼)
  - 7행부터 데이터 추출
  - _Requirements: Requirement 3_

- [ ] 2.2 컬럼 매핑 로직 구현
  - A~Y 컬럼을 필드명으로 매핑
  - 공백 제거 및 트림 처리
  - 대소문자 정규화
  - _Requirements: Requirement 3_

- [ ] 2.3 데이터 타입 변환
  - 날짜 필드 변환 (증빙일자, 전기일자, 지급예정일)
  - 숫자 필드 변환 (환율, 금액류)
  - 문자 필드 트림 (코드, 적요 등)
  - _Requirements: Requirement 3_

- [ ] 3. Data Validator 구현
  - 필수 필드 검증
  - 차변/대변 균형 검증
  - 금액 계산 검증
  - _Requirements: Requirement 4_

- [ ] 3.1 필수 필드 검증 로직
  - 전기일자, 차대 구분, 계정 코드, 전표통화금액, 통화키 확인
  - 누락 시 구체적인 오류 메시지 생성
  - _Requirements: Requirement 4_

- [ ] 3.2 차변/대변 균형 검증
  - 차변 합계 계산 (차대구분='S')
  - 대변 합계 계산 (차대구분='H')
  - 차변 = 대변 확인 (전표통화금액 및 현지금액)
  - _Requirements: Requirement 4_

- [ ] 3.3 금액 계산 검증
  - 전표통화금액 × 환율 = 현지금액 확인
  - 반올림 규칙 적용 (소수점 2자리)
  - 허용 오차 범위 설정 (±1원)
  - _Requirements: Requirement 4_

- [ ] 4. SOAP Client 구현
  - SAP Public Cloud SOAP 서비스 연동
  - 전표 조회 및 저장 기능
  - _Requirements: Requirement 1_

- [ ] 4.1 SOAP 클라이언트 초기화
  - WSDL 파일 로드
  - 엔드포인트 설정
  - 타임아웃 설정 (30초)
  - _Requirements: Requirement 1_

- [ ] 4.2 전표 조회 기능 구현
  - SOAP 요청 생성 (GetJournal)
  - 응답 파싱 (헤더 + 라인)
  - 오류 처리
  - _Requirements: Requirement 1_

- [ ] 4.3 전표 저장 기능 구현
  - SOAP 요청 생성 (PostJournal)
  - 전표 DTO → SOAP XML 변환
  - 응답 파싱 (문서번호, 성공/실패)
  - _Requirements: Requirement 1_

- [ ] 4.4 SOAP 오류 처리
  - 연결 오류 처리
  - 타임아웃 처리
  - 비즈니스 오류 파싱
  - 사용자 친화적 오류 메시지 생성
  - _Requirements: Requirement 1_

- [ ] 5. API 엔드포인트 구현
  - 업로드, SAP 전송, 조회 API 개발
  - _Requirements: All_

- [ ] 5.1 POST /api/poc/journal/upload 구현
  - 파일 업로드 처리
  - Excel Parser 호출
  - Data Validator 호출
  - DB 저장 (헤더 + 라인)
  - 결과 반환 (성공/실패 건수, 오류 목록)
  - _Requirements: Requirement 3, 4_

- [ ] 5.2 POST /api/poc/journal/send-to-sap 구현
  - 전표 ID로 DB 조회
  - SOAP Client 호출
  - SAP 문서번호 저장
  - 결과 반환
  - _Requirements: Requirement 1_

- [ ] 5.3 GET /api/poc/journal/list 구현
  - 전표 목록 조회
  - 페이지네이션
  - 기본 정렬 (생성일 역순)
  - _Requirements: Requirement 5_

- [ ] 5.4 GET /api/poc/journal/[id] 구현
  - 전표 헤더 조회
  - 전표 라인 조회 (line_no 순)
  - 상세 정보 반환
  - _Requirements: Requirement 5_

- [ ] 6. UI 구현 (BasePageWithTree 템플릿 활용)
  - 목록, 상세 화면 개발
  - 공통 템플릿 기반 일관된 UX 제공
  - _Requirements: Requirement 5_

- [ ] 6.1 전표 목록 페이지 구현
  - BasePageWithTree 템플릿 적용
  - 전표 컬럼 정의 (전기일자, 통화, 총금액, SAP 문서번호, 액션)
  - 엑셀 업로드 기능 활성화 (showExcelUpload: true)
  - 엑셀 템플릿 다운로드 설정 (25개 컬럼)
  - 필터링 설정 (전기일자, 통화)
  - SAP 전송 버튼 (액션 컬럼)
  - onExcelSave 핸들러 구현 (업로드 → 파싱 → 검증 → 저장)
  - _Requirements: Requirement 5_

- [ ] 6.2 전표 상세 페이지 구현
  - 전표 헤더 정보 카드 (전기일자, 통화, 환율, SAP 문서번호)
  - BasePageWithTree로 라인 목록 표시
  - 라인 컬럼 정의 (행번호, 차대, 계정, 코스트센터, 금액, 적요)
  - SAP 전송 버튼 (전송 완료 시 비활성화)
  - 전송 결과 토스트 메시지
  - _Requirements: Requirement 5_

- [ ] 6.3 엑셀 템플릿 설정 구현
  - 25개 컬럼 헤더 정의 (증빙일자 ~ 참조3)
  - 헤더 행 설정 (6행)
  - 데이터 시작 행 설정 (7행)
  - 컬럼 너비 설정
  - 샘플 데이터 1행 포함
  - _Requirements: Requirement 5_

- [ ] 6.4 검증 결과 표시 컴포넌트
  - ValidationResultsCard 컴포넌트 구현
  - 전체/유효/오류 행 수 표시
  - 오류 목록 표시 (행 번호 + 메시지)
  - 성공률 진행바
  - _Requirements: Requirement 5_

- [ ] 6.5 TanStack Query 설정
  - 전표 목록 쿼리 (30초 폴링)
  - 전표 상세 쿼리
  - 엑셀 업로드 뮤테이션
  - SAP 전송 뮤테이션
  - 낙관적 업데이트 설정
  - _Requirements: Requirement 5_

- [ ] 7. 통합 테스트
  - 전체 플로우 테스트
  - _Requirements: All_

- [ ] 7.1 엑셀 업로드 플로우 테스트
  - 샘플 엑셀 파일 준비 (전표모듈필수요소.md 기준)
  - 업로드 → 파싱 → 검증 → DB 저장 확인
  - 오류 케이스 테스트 (필수 필드 누락, 차변/대변 불일치)
  - _Requirements: Requirement 3, 4_

- [ ] 7.2 SAP 전송 플로우 테스트
  - DB에서 전표 조회
  - SOAP 요청 생성 확인
  - SAP Public Cloud 연동 테스트
  - 응답 파싱 및 문서번호 저장 확인
  - _Requirements: Requirement 1_

- [ ] 7.3 UI 플로우 테스트
  - 목록 → 업로드 → 상세 → SAP 전송 전체 플로우
  - 공통 템플릿 정상 작동 확인
  - 오류 메시지 표시 확인
  - _Requirements: Requirement 5_

- [ ] 8. POC 문서화 및 검증
  - 테스트 결과 문서화
  - 성공 기준 달성 확인
  - _Requirements: All_

- [ ] 8.1 테스트 결과 문서 작성
  - 엑셀 업로드 성공률
  - 데이터 검증 정확도
  - SAP 통신 성공 여부
  - 전표모듈필수요소.md 필드 처리 확인
  - _Requirements: All_

- [ ] 8.2 POC 성공 기준 검증
  - ✅ 엑셀 파일 업로드 및 파싱 성공률 100%
  - ✅ 데이터 검증 정확도 100%
  - ✅ SAP SOAP 통신 성공 (조회/저장)
  - ✅ 전표모듈필수요소.md의 모든 필드 처리
  - ✅ 기본 UI에서 전체 플로우 테스트 완료
  - _Requirements: All_

- [ ] 8.3 다음 단계 계획 수립
  - POC 결과 리뷰
  - 전체 모듈 구현 계획 수립
  - 추가 기능 우선순위 결정
  - _Requirements: All_
