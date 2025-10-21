# Implementation Plan

## 구현 완료 항목

현재 구현 완료된 항목이 없습니다. 아래 미구현 항목부터 순차적으로 진행합니다.

## 미구현 항목

- [x] 1. 패키지 및 도메인/데이터 엘리먼트 생성

  - zea_dmo_cmm 패키지 생성
  - 신규 도메인 10개 생성 (ZE_SETTING_KEY, ZE_SETTING_VAL, ZE_SETTING_TYPE, ZE_LOG_LEVEL, ZE_LOG_MODULE, ZE_FILE_TYPE, ZE_SETTING_CATE, ZE_FILE_SIZE, ZE_FILE_PATH, ZE_FISCAL_STATUS)
  - 신규 데이터 엘리먼트 10개 생성 (도메인과 동일 이름)
  - 필드 레이블을 한글로 정의 (SCRTEXT_S/M/L)
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1, 6.1_

- [-] 2. 데이터베이스 테이블 생성

  - [x] 2.1 공통코드 테이블 생성

    - ZEA_CODE (Active 테이블) 생성
    - ZEA_CODE_D (Draft 테이블) 생성
    - 외래키 제약조건 정의 (parent_code_id)
    - 유니크 인덱스 생성 (code_group, code_value)
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 2.2 시스템 설정 테이블 생성

    - ZEA_SETTING (Active 테이블) 생성
    - ZEA_SETTING_D (Draft 테이블) 생성
    - 유니크 인덱스 생성 (setting_key)
    - setting_type은 도메인 Fixed Values 사용 (STRING/NUMBER/BOOLEAN/JSON)
    - setting_category는 일반 CHAR 필드 (공통코드 참조 불필요)
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 2.3 첨부파일 테이블 생성

    - ZEA_FILE (Active 테이블) 생성
    - ZEA_FILE_D (Draft 테이블) 생성
    - file_type은 도메인 Fixed Values 사용 (PDF/DOC/DOCX/XLS/XLSX/JPG/PNG)
    - _Requirements: 4.1, 4.2, 4.3_

  - [ ] 2.4 로그 테이블 생성

    - ZEA_LOG (읽기 전용 테이블) 생성
    - log_level은 도메인 Fixed Values 사용 (ERROR/WARN/INFO/DEBUG)
    - log_module은 일반 CHAR 필드 (모듈명 자유 입력)
    - 인덱스 생성 (created_at)
    - _Requirements: 5.1, 5.2, 5.3_

  - [ ] 2.5 회계연도 테이블 생성

    - ZEA_FISCAL_YEAR (Active 테이블) 생성
    - fiscal_status는 도메인 Fixed Values 사용 (OPEN/CLOSED/CURRENT)
    - 유니크 인덱스 생성 (fiscal_year)
    - _Requirements: 6.1, 6.2, 6.3_

- [ ] 3. CDS Views 생성 - 공통코드

  - [ ] 3.1 ZI_CODE (Interface View) 생성

    - zea_code 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - Semantics 어노테이션 추가 (createdBy, createdAt 등)
    - _Requirements: 1.1, 11.1_

  - [ ] 3.2 ZR_CODE (Root View) 생성

    - ZI_CODE 기반 루트 뷰 생성
    - 상위 코드 연관관계 정의 (\_ParentCode)
    - Value Help 정의 (다른 엔티티에서 공통코드 참조 시 사용)
    - _Requirements: 1.1, 11.2_

  - [ ] 3.3 ZC_CODE (Consumption View) 생성
    - ZR_CODE 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (CodeGroup, CodeValue, CodeNameKo)
    - redirected to 구문으로 연관관계 리디렉션
    - _Requirements: 1.1, 11.3, 13.1_

- [ ] 4. CDS Views 생성 - 시스템 설정

  - [ ] 4.1 ZI_SETTING (Interface View) 생성

    - zea_setting 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - _Requirements: 2.1, 11.1_

  - [ ] 4.2 ZR_SETTING (Root View) 생성

    - ZI_SETTING 기반 루트 뷰 생성
    - 공통코드 연관관계 정의 (\_SettingType, \_SettingCategory)
    - _Requirements: 2.1, 11.2_

  - [ ] 4.3 ZC_SETTING (Consumption View) 생성
    - ZR_SETTING 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (SettingKey, SettingCategory)
    - _Requirements: 2.1, 11.3, 13.2_

- [ ] 5. CDS Views 생성 - 회계연도

  - [ ] 5.1 ZI_FISCAL_YEAR (Interface View) 생성

    - zea_fiscal_year 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - _Requirements: 6.1, 11.1_

  - [ ] 5.2 ZR_FISCAL_YEAR (Root View) 생성

    - ZI_FISCAL_YEAR 기반 루트 뷰 생성
    - _Requirements: 6.1, 11.2_

  - [ ] 5.3 ZC_FISCAL_YEAR (Consumption View) 생성
    - ZR_FISCAL_YEAR 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (FiscalYear)
    - _Requirements: 6.1, 11.3, 13.1_

- [ ] 6. Behavior Definition 생성 - 공통코드

  - [ ] 6.1 ZR_CODE Behavior Definition 생성

    - managed implementation 정의
    - draft 지원 활성화
    - CRUD 작업 정의 (create, update, delete)
    - 읽기 전용 필드 정의 (CodeId, CreatedBy 등)
    - 필수 필드 정의 (CodeGroup, CodeValue, CodeNameKo, IsActive)
    - _Requirements: 1.1, 12.1, 12.2_

  - [ ] 6.2 Validation 메서드 정의

    - validateCodeGroup: 코드 그룹 유효성 검증
    - validateCodeValue: 코드 값 유효성 검증
    - validateParentCode: 상위 코드 순환 참조 방지
    - validateSystemCode: 시스템 코드 삭제 방지
    - _Requirements: 1.1, 1.4, 1.5, 12.3_

  - [ ] 6.3 Determination 메서드 정의

    - setDefaultValues: 기본값 설정 (생성 시)
    - checkDuplicateCode: 코드 중복 검증
    - _Requirements: 1.2, 12.4_

  - [ ] 6.4 Action 메서드 정의
    - setActive: 코드 활성화
    - setInactive: 코드 비활성화
    - _Requirements: 1.8, 12.5_

- [ ] 7. Behavior Definition 생성 - 시스템 설정

  - [ ] 7.1 ZR_SETTING Behavior Definition 생성

    - managed implementation 정의
    - draft 지원 활성화
    - CRUD 작업 정의
    - 읽기 전용 필드 정의
    - 필수 필드 정의 (SettingKey, SettingValue, SettingType, IsActive)
    - _Requirements: 2.1, 12.1, 12.2_

  - [ ] 7.2 Validation 메서드 정의

    - validateSettingKey: 설정 키 유효성 검증
    - validateSettingValue: 설정 값 타입별 검증 (STRING/NUMBER/BOOLEAN/JSON)
    - validateEditableFlag: 편집 불가능한 설정 수정 방지
    - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 12.3_

  - [ ] 7.3 Determination 메서드 정의
    - setDefaultValues: 기본값 설정
    - checkDuplicateKey: 설정 키 중복 검증
    - _Requirements: 2.2, 12.4_

- [ ] 8. Behavior Definition 생성 - 회계연도

  - [ ] 8.1 ZR_FISCAL_YEAR Behavior Definition 생성

    - managed implementation 정의
    - CRUD 작업 정의 (draft 미사용)
    - 읽기 전용 필드 정의
    - 필수 필드 정의 (FiscalYear, StartDate, EndDate, FiscalStatus)
    - _Requirements: 6.1, 12.1, 12.2_

  - [ ] 8.2 Validation 메서드 정의

    - validateFiscalYear: 회계연도 중복 검증
    - validateDateRange: 시작일/종료일 유효성 검증
    - validateCurrentYear: 현재 회계연도 중복 방지
    - _Requirements: 6.1, 6.3, 6.4, 12.3_

  - [ ] 8.3 Determination 메서드 정의

    - setDefaultValues: 기본값 설정
    - checkDuplicateYear: 회계연도 중복 검증
    - updateCurrentYear: 현재 회계연도 자동 업데이트
    - _Requirements: 6.4, 12.4_

  - [ ] 8.4 Action 메서드 정의
    - setAsCurrent: 현재 회계연도로 설정
    - closeFiscalYear: 회계연도 마감
    - _Requirements: 6.4, 6.5, 12.5_

- [ ] 9. Behavior Implementation 클래스 생성

  - [ ] 9.1 ZBP_R_CODE 클래스 생성

    - Validation 메서드 구현 (validateCodeGroup, validateCodeValue, validateParentCode, validateSystemCode)
    - Determination 메서드 구현 (setDefaultValues, checkDuplicateCode)
    - Action 메서드 구현 (setActive, setInactive)
    - 에러 메시지 처리 (ZCM_COMMON 메시지 클래스 사용)
    - _Requirements: 1.1-1.11, 12.3, 12.4, 12.5_

  - [ ] 9.2 ZBP_R_SETTING 클래스 생성

    - Validation 메서드 구현 (validateSettingKey, validateSettingValue, validateEditableFlag)
    - Determination 메서드 구현 (setDefaultValues, checkDuplicateKey)
    - 설정 값 타입별 검증 로직 구현 (NUMBER, BOOLEAN, JSON)
    - _Requirements: 2.1-2.11, 12.3, 12.4_

  - [ ] 9.3 ZBP_R_FISCAL_YEAR 클래스 생성
    - Validation 메서드 구현 (validateFiscalYear, validateDateRange, validateCurrentYear)
    - Determination 메서드 구현 (setDefaultValues, checkDuplicateYear, updateCurrentYear)
    - Action 메서드 구현 (setAsCurrent, closeFiscalYear)
    - _Requirements: 6.1-6.6, 12.3, 12.4, 12.5_

- [ ] 10. Service Definition 및 Service Binding 생성

  - [ ] 10.1 ZUI_CMM_COMMON Service Definition 생성

    - ZC_CODE 노출
    - ZC_SETTING 노출
    - ZC_FISCAL_YEAR 노출
    - _Requirements: 13.1, 13.2, 13.3_

  - [ ] 10.2 ZUI_CMM_COMMON_O4 Service Binding 생성
    - OData V4 - UI 바인딩 타입 설정
    - ZUI_CMM_COMMON 서비스 정의 연결
    - 서비스 활성화 및 게시
    - _Requirements: 13.1, 13.2, 13.3_

- [ ] 11. Metadata Extension 생성 (UI Annotations)

  - [ ] 11.1 ZC_CODE Metadata Extension 생성

    - @UI.headerInfo 정의 (typeName, title)
    - @UI.facet 정의 (기본 정보 그룹)
    - @UI.lineItem 정의 (목록 화면 컬럼)
    - @UI.identification 정의 (상세 화면 필드)
    - @UI.selectionField 정의 (필터 필드: CodeGroup, IsActive)
    - 필드 레이블 한글로 정의
    - _Requirements: 11.5, 13.1, 13.2, 13.3, 13.4, 13.5_

  - [ ] 11.2 ZC_SETTING Metadata Extension 생성

    - @UI.headerInfo 정의
    - @UI.facet 정의
    - @UI.lineItem 정의
    - @UI.identification 정의
    - @UI.selectionField 정의 (필터 필드: SettingType, SettingCategory, IsActive)
    - 필드 레이블 한글로 정의
    - _Requirements: 11.5, 13.2, 13.3, 13.4, 13.5_

  - [ ] 11.3 ZC_FISCAL_YEAR Metadata Extension 생성
    - @UI.headerInfo 정의
    - @UI.facet 정의
    - @UI.lineItem 정의
    - @UI.identification 정의
    - @UI.selectionField 정의 (필터 필드: FiscalYear, FiscalStatus)
    - 필드 레이블 한글로 정의
    - _Requirements: 11.5, 13.1, 13.3, 13.4, 13.5_

- [ ] 12. 메시지 클래스 생성

  - ZCM_COMMON 메시지 클래스 생성
  - 에러 메시지 10개 정의 (001-010)
  - 메시지 텍스트 한글로 작성
  - _Requirements: 1.1, 1.4, 1.5, 2.2, 2.7, 6.1, 6.3, 6.4_

- [ ]\* 13. 단위 테스트 작성

  - [ ]\* 13.1 ZBP_R_CODE 단위 테스트

    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - _Requirements: 1.1-1.11_

  - [ ]\* 13.2 ZBP_R_SETTING 단위 테스트

    - Validation 로직 테스트 (타입별 검증)
    - Determination 로직 테스트
    - _Requirements: 2.1-2.11_

  - [ ]\* 13.3 ZBP_R_FISCAL_YEAR 단위 테스트
    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - _Requirements: 6.1-6.6_

- [ ] 14. Fiori Elements 앱 테스트

  - [ ] 14.1 공통코드 관리 앱 테스트

    - 목록 화면 테스트 (필터링, 정렬, 검색)
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - Validation 에러 메시지 확인
    - _Requirements: 13.1-13.5_

  - [ ] 14.2 시스템 설정 관리 앱 테스트

    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - 타입별 검증 테스트 (NUMBER, BOOLEAN, JSON)
    - _Requirements: 13.1-13.5_

  - [ ] 14.3 회계연도 관리 앱 테스트
    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트
    - 삭제 기능 테스트
    - 현재 회계연도 설정 Action 테스트
    - 회계연도 마감 Action 테스트
    - _Requirements: 13.1-13.5_

- [ ] 15. 성능 최적화

  - [ ] 15.1 인덱스 생성

    - ZEA_CODE: (code_group, code_value) 복합 인덱스
    - ZEA_SETTING: (setting_key) 유니크 인덱스
    - ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
    - ZEA_LOG: (created_at) 인덱스
    - _Requirements: 10.1, 10.2_

  - [ ] 15.2 캐싱 구현
    - 공통코드 Application Server 메모리 캐싱 (5분 TTL)
    - 시스템 설정 Shared Memory 캐싱
    - 회계연도 Application Server 메모리 캐싱 (1일 TTL)
    - _Requirements: 10.3_

- [ ] 16. 권한 객체 생성 및 설정

  - 커스텀 권한 객체 ZEA_SETTING 생성 (시스템 설정 관리자 권한)
  - S_TABU_DIS 권한 객체 설정 (공통코드, 로그)
  - 권한 역할 생성 (COMMON_ADMIN, COMMON_USER)
  - _Requirements: 9.6, 9.7_

- [ ] 17. 통합 테스트 및 최종 검증
  - 전체 기능 통합 테스트
  - 성능 테스트 (API 응답 시간 200ms 이내 확인)
  - 보안 테스트 (권한 검증, XSS 방지, SQL Injection 방지)
  - 사용자 시나리오 테스트
  - _Requirements: 9.1-9.8, 10.1-10.8_
