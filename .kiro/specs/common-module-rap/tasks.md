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

- [x] 2. 데이터베이스 테이블 생성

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
    - setting_type은 공통코드 참조 (CODE_GROUP='SETTING_TYPE')
    - setting_category는 공통코드 참조 (CODE_GROUP='SETTING_CATEGORY')
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 2.3 첨부파일 테이블 생성

    - ZEA_FILE (Active 테이블) 생성
    - ZEA_FILE_D (Draft 테이블) 생성
    - file_type은 공통코드 참조 (CODE_GROUP='FILE_TYPE')
    - _Requirements: 4.1, 4.2, 4.3_

  - [x] 2.4 로그 테이블 생성

    - ZEA_LOG (읽기 전용 테이블) 생성
    - log_level은 공통코드 참조 (CODE_GROUP='LOG_LEVEL')
    - log_module은 일반 CHAR 필드 (모듈명 자유 입력)
    - 인덱스 생성 (created_at)
    - _Requirements: 5.1, 5.2, 5.3_

  - [x] 2.5 회계연도 테이블 생성

    - ZEA_FISCAL_YEAR (Active 테이블) 생성
    - fiscal_status는 공통코드 참조 (CODE_GROUP='FISCAL_STATUS')
    - 유니크 인덱스 생성 (fiscal_year)
    - _Requirements: 6.1, 6.2, 6.3_

- [x] 3. CDS Views 생성 - 공통코드

  - [x] 3.1 ZI_CODE (Interface View) 생성

    - zea_code 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - Semantics 어노테이션 추가 (createdBy, createdAt 등)
    - **필수 파일**: zi_code.ddls.asddls, zi_code.ddls.xml
    - _Requirements: 1.1, 11.1_

  - [x] 3.2 ZR_CODE (Root View) 생성

    - ZI_CODE 기반 루트 뷰 생성
    - 상위 코드 연관관계 정의 (\_ParentCode)
    - Value Help 정의 (다른 엔티티에서 공통코드 참조 시 사용)
    - **필수 파일**: zr_code.ddls.asddls, zr_code.ddls.xml
    - _Requirements: 1.1, 11.2_

  - [x] 3.3 ZC_CODE (Consumption View) 생성

    - ZR_CODE 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (CodeGroup, CodeValue, CodeNameKo)
    - redirected to 구문으로 연관관계 리디렉션
    - **필수 파일**: zc_code.ddls.asddls, zc_code.ddls.xml
    - _Requirements: 1.1, 11.3, 13.1_

- [ ] 4. CDS Views 생성 - 시스템 설정

  - [x] 4.1 ZI_SETTING (Interface View) 생성

    - zea_setting 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - **필수 파일**: zi_setting.ddls.asddls, zi_setting.ddls.xml
    - _Requirements: 2.1, 11.1_

  - [x] 4.2 ZR_SETTING (Root View) 생성

    - ZI_SETTING 기반 루트 뷰 생성
    - 공통코드 연관관계 정의 (\_SettingType, \_SettingCategory)
    - **필수 파일**: zr_setting.ddls.asddls, zr_setting.ddls.xml
    - _Requirements: 2.1, 11.2_

  - [x] 4.3 ZC_SETTING (Consumption View) 생성

    - ZR_SETTING 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (SettingKey, SettingCategory)
    - **필수 파일**: zc_setting.ddls.asddls, zc_setting.ddls.xml
    - _Requirements: 2.1, 11.3, 13.2_

- [x] 5. CDS Views 생성 - 회계연도

  - [x] 5.1 ZI_FISCAL_YEAR (Interface View) 생성

    - zea_fiscal_year 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - _Requirements: 6.1, 11.1_

  - [x] 5.2 ZR_FISCAL_YEAR (Root View) 생성

    - ZI_FISCAL_YEAR 기반 루트 뷰 생성
    - _Requirements: 6.1, 11.2_

  - [x] 5.3 ZC_FISCAL_YEAR (Consumption View) 생성

    - ZR_FISCAL_YEAR 기반 소비 뷰 생성
    - @Search 어노테이션 추가 (FiscalYear)
    - _Requirements: 6.1, 11.3, 13.1_

- [x] 6. Behavior Definition 생성 - 공통코드

  - [x] 6.1 ZR_CODE Behavior Definition 생성

    - managed implementation 정의 (class zbp_r_code unique)
    - draft 지원 활성화 (with draft)
    - CRUD 작업 정의 (create, update, delete)
    - 읽기 전용 필드 정의 (CodeId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt)
    - 필수 필드 정의 (CodeGroup, CodeValue, CodeNameKo, IsActive)
    - Validation 메서드 선언 (validateCodeGroup, validateCodeValue, validateParentCode, validateSystemCode)
    - Determination 메서드 선언 (setDefaultValues, checkDuplicateCode)
    - Action 메서드 선언 (setActive, setInactive)
    - Draft action 정의 (Edit, Activate, Discard, Resume, Prepare)
    - Mapping 정의 (CDS 필드 ↔ DB 테이블 필드)
    - **필수 파일**: zr_code.bdef.asddls, zr_code.bdef.xml
    - _Requirements: 1.1, 12.1, 12.2, 12.3, 12.4, 12.5_

  - [ ] 6.2 ZBP_R_CODE Behavior Implementation 클래스 생성

    - Global Class 자동 생성 확인 (zbp_r_code.clas.abap)
    - 클래스 메타데이터 생성 (zbp_r_code.clas.xml)
    - **필수 파일**: zbp_r_code.clas.abap, zbp_r_code.clas.xml
    - _Requirements: 12.3, 12.4, 12.5_

  - [ ] 6.3 Validation 메서드 구현 (locals_imp.abap)

    - Local Handler Class 생성 (lhc_code)
    - validateCodeGroup 구현: 코드 그룹 유효성 검증
    - validateCodeValue 구현: 코드 값 유효성 검증
    - validateParentCode 구현: 상위 코드 순환 참조 방지
    - validateSystemCode 구현: 시스템 코드 삭제 방지
    - 에러 메시지 처리 (reported-code 사용)
    - **필수 파일**: zbp_r_code.clas.locals_imp.abap
    - _Requirements: 1.1, 1.4, 1.5, 12.3_

  - [ ] 6.4 Determination 메서드 구현 (locals_imp.abap)

    - setDefaultValues 구현: UUID 생성, 기본값 설정
    - checkDuplicateCode 구현: 코드 그룹+값 중복 검증
    - **필수 파일**: zbp_r_code.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 1.2, 12.4_

  - [ ] 6.5 Action 메서드 구현 (locals_imp.abap)

    - setActive 구현: IsActive = 'Y' 설정
    - setInactive 구현: IsActive = 'N' 설정
    - result 반환 처리
    - **필수 파일**: zbp_r_code.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 1.8, 12.5_

- [x] 7. Behavior Definition 생성 - 시스템 설정

  - [x] 7.1 ZR_SETTING Behavior Definition 생성

    - managed implementation 정의 (class zbp_r_setting unique)
    - draft 지원 활성화 (with draft)
    - CRUD 작업 정의 (create, update, delete)
    - 읽기 전용 필드 정의 (SettingId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt)
    - 필수 필드 정의 (SettingKey, SettingValue, SettingType, IsActive)
    - Validation 메서드 선언 (validateSettingKey, validateSettingValue, validateEditableFlag)
    - Determination 메서드 선언 (setDefaultValues, checkDuplicateKey)
    - Draft action 정의 (Edit, Activate, Discard, Resume, Prepare)
    - Mapping 정의 (CDS 필드 ↔ DB 테이블 필드)
    - **필수 파일**: zr_setting.bdef.asddls, zr_setting.bdef.xml
    - _Requirements: 2.1, 12.1, 12.2, 12.3, 12.4_

  - [ ] 7.2 ZBP_R_SETTING Behavior Implementation 클래스 생성

    - Global Class 자동 생성 확인 (zbp_r_setting.clas.abap)
    - 클래스 메타데이터 생성 (zbp_r_setting.clas.xml)
    - **필수 파일**: zbp_r_setting.clas.abap, zbp_r_setting.clas.xml
    - _Requirements: 12.3, 12.4_

  - [ ] 7.3 Validation 메서드 구현 (locals_imp.abap)

    - Local Handler Class 생성 (lhc_setting)
    - validateSettingKey 구현: 설정 키 유효성 검증 (예약어 체크)
    - validateSettingValue 구현: 타입별 값 검증
      - STRING: 길이 체크
      - NUMBER: 숫자 형식 검증
      - BOOLEAN: true/false 값 검증
      - JSON: JSON 형식 검증
    - validateEditableFlag 구현: is_editable='' 인 경우 수정 방지
    - 에러 메시지 처리 (reported-setting 사용)
    - **필수 파일**: zbp_r_setting.clas.locals_imp.abap
    - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 12.3_

  - [ ] 7.4 Determination 메서드 구현 (locals_imp.abap)

    - setDefaultValues 구현: UUID 생성, 기본값 설정
    - checkDuplicateKey 구현: 설정 키 중복 검증
    - **필수 파일**: zbp_r_setting.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 2.2, 12.4_

- [ ] 8. Behavior Definition 생성 - 회계연도

  - [ ] 8.1 ZR_FISCAL_YEAR Behavior Definition 생성

    - managed implementation 정의 (class zbp_r_fiscal_year unique)
    - CRUD 작업 정의 (draft 미사용)
    - 읽기 전용 필드 정의 (FiscalYearId, CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt)
    - 필수 필드 정의 (FiscalYear, StartDate, EndDate, FiscalStatus)
    - Validation 메서드 선언 (validateFiscalYear, validateDateRange, validateCurrentYear)
    - Determination 메서드 선언 (setDefaultValues, checkDuplicateYear, updateCurrentYear)
    - Action 메서드 선언 (setAsCurrent, closeFiscalYear)
    - Mapping 정의 (CDS 필드 ↔ DB 테이블 필드)
    - **필수 파일**: zr_fiscal_year.bdef.asddls, zr_fiscal_year.bdef.xml
    - _Requirements: 6.1, 12.1, 12.2, 12.3, 12.4, 12.5_

  - [ ] 8.2 ZBP_R_FISCAL_YEAR Behavior Implementation 클래스 생성

    - Global Class 자동 생성 확인 (zbp_r_fiscal_year.clas.abap)
    - 클래스 메타데이터 생성 (zbp_r_fiscal_year.clas.xml)
    - **필수 파일**: zbp_r_fiscal_year.clas.abap, zbp_r_fiscal_year.clas.xml
    - _Requirements: 12.3, 12.4, 12.5_

  - [ ] 8.3 Validation 메서드 구현 (locals_imp.abap)

    - Local Handler Class 생성 (lhc_fiscalyear)
    - validateFiscalYear 구현: 회계연도 중복 검증
    - validateDateRange 구현: 시작일 ≤ 종료일 검증
    - validateCurrentYear 구현: 현재 회계연도 중복 방지 (IsCurrent='X' 체크)
    - 에러 메시지 처리 (reported-fiscalyear 사용)
    - **필수 파일**: zbp_r_fiscal_year.clas.locals_imp.abap
    - _Requirements: 6.1, 6.3, 6.4, 12.3_

  - [ ] 8.4 Determination 메서드 구현 (locals_imp.abap)

    - setDefaultValues 구현: UUID 생성, 기본값 설정
    - checkDuplicateYear 구현: 회계연도 중복 검증
    - updateCurrentYear 구현: IsCurrent='X' 설정 시 기존 현재 연도 해제
    - **필수 파일**: zbp_r_fiscal_year.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 6.4, 12.4_

  - [ ] 8.5 Action 메서드 구현 (locals_imp.abap)

    - setAsCurrent 구현: 현재 회계연도로 설정 (IsCurrent='X', FiscalStatus='CURRENT')
    - closeFiscalYear 구현: 회계연도 마감 (FiscalStatus='CLOSED')
    - result 반환 처리
    - **필수 파일**: zbp_r_fiscal_year.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 6.4, 6.5, 12.5_

- [ ] 9. Service Definition 및 Service Binding 생성

  - [ ] 9.1 ZUI_CMM_COMMON Service Definition 생성

    - ZC_CODE 노출
    - ZC_SETTING 노출
    - ZC_FISCAL_YEAR 노출
    - _Requirements: 13.1, 13.2, 13.3_

  - [ ] 9.2 ZUI_CMM_COMMON_O4 Service Binding 생성
    - OData V4 - UI 바인딩 타입 설정
    - ZUI_CMM_COMMON 서비스 정의 연결
    - 서비스 활성화 및 게시
    - **필수 파일**: zui_cmm_common_o4.srvb.xml
    - _Requirements: 13.1, 13.2, 13.3_

- [ ] 10. Metadata Extension 생성 (UI Annotations)

  - [ ] 10.1 ZC_CODE Metadata Extension 생성

    - @UI.headerInfo 정의 (typeName, title)
    - @UI.facet 정의 (기본 정보 그룹)
    - @UI.lineItem 정의 (목록 화면 컬럼)
    - @UI.identification 정의 (상세 화면 필드)
    - @UI.selectionField 정의 (필터 필드: CodeGroup, IsActive)
    - 필드 레이블 한글로 정의
    - _Requirements: 11.5, 13.1, 13.2, 13.3, 13.4, 13.5_

  - [ ] 10.2 ZC_SETTING Metadata Extension 생성

    - @UI.headerInfo 정의
    - @UI.facet 정의
    - @UI.lineItem 정의
    - @UI.identification 정의
    - @UI.selectionField 정의 (필터 필드: SettingType, SettingCategory, IsActive)
    - 필드 레이블 한글로 정의
    - **필수 파일**: zc_setting.ddlx.asddlxs, zc_setting.ddlx.xml
    - _Requirements: 11.5, 13.2, 13.3, 13.4, 13.5_

  - [ ] 10.3 ZC_FISCAL_YEAR Metadata Extension 생성
    - @UI.headerInfo 정의
    - @UI.facet 정의
    - @UI.lineItem 정의
    - @UI.identification 정의
    - @UI.selectionField 정의 (필터 필드: FiscalYear, FiscalStatus)
    - 필드 레이블 한글로 정의
    - **필수 파일**: zc_fiscal_year.ddlx.asddlxs, zc_fiscal_year.ddlx.xml
    - _Requirements: 11.5, 13.1, 13.3, 13.4, 13.5_

- [ ] 11. 메시지 클래스 생성

  - ZCM_COMMON 메시지 클래스 생성
  - 에러 메시지 10개 정의 (001-010)
  - 메시지 텍스트 한글로 작성
  - **필수 파일**: zcm_common.msag.xml
  - _Requirements: 1.1, 1.4, 1.5, 2.2, 2.7, 6.1, 6.3, 6.4_

- [ ]\* 12. 단위 테스트 작성

  - [ ]\* 12.1 ZBP_R_CODE 단위 테스트

    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - **필수 파일**: zbp_r_code.clas.testclasses.abap
    - _Requirements: 1.1-1.11_

  - [ ]\* 12.2 ZBP_R_SETTING 단위 테스트

    - Validation 로직 테스트 (타입별 검증)
    - Determination 로직 테스트
    - **필수 파일**: zbp_r_setting.clas.testclasses.abap
    - _Requirements: 2.1-2.11_

  - [ ]\* 12.3 ZBP_R_FISCAL_YEAR 단위 테스트
    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - **필수 파일**: zbp_r_fiscal_year.clas.testclasses.abap
    - _Requirements: 6.1-6.6_

- [ ] 13. Fiori Elements 앱 테스트

  - [ ] 13.1 공통코드 관리 앱 테스트

    - 목록 화면 테스트 (필터링, 정렬, 검색)
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - Validation 에러 메시지 확인
    - _Requirements: 13.1-13.5_

  - [ ] 13.2 시스템 설정 관리 앱 테스트

    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - 타입별 검증 테스트 (NUMBER, BOOLEAN, JSON)
    - _Requirements: 13.1-13.5_

  - [ ] 13.3 회계연도 관리 앱 테스트
    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트
    - 삭제 기능 테스트
    - 현재 회계연도 설정 Action 테스트
    - 회계연도 마감 Action 테스트
    - _Requirements: 13.1-13.5_

- [ ] 14. 성능 최적화

  - [ ] 14.1 인덱스 생성

    - ZEA_CODE: (code_group, code_value) 복합 인덱스
    - ZEA_SETTING: (setting_key) 유니크 인덱스
    - ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
    - ZEA_LOG: (created_at) 인덱스
    - _Requirements: 10.1, 10.2_

  - [ ] 14.2 캐싱 구현
    - 공통코드 Application Server 메모리 캐싱 (5분 TTL)
    - 시스템 설정 Shared Memory 캐싱
    - 회계연도 Application Server 메모리 캐싱 (1일 TTL)
    - _Requirements: 10.3_

- [ ] 15. 권한 객체 생성 및 설정

  - 커스텀 권한 객체 ZEA_SETTING 생성 (시스템 설정 관리자 권한)
  - S_TABU_DIS 권한 객체 설정 (공통코드, 로그)
  - 권한 역할 생성 (COMMON_ADMIN, COMMON_USER)
  - _Requirements: 9.6, 9.7_

- [x] 16. 기초 데이터 생성 클래스 구현 (ZEA_CORE 패키지)

  - [x] 16.1 ZCREATE_COMMON_DATA 클래스 생성

    - if_oo_adt_classrun 인터페이스 구현
    - get_uuid 헬퍼 메서드 구현
    - **필수 파일**: zcreate_common_data.clas.abap, zcreate_common_data.clas.xml
    - _Requirements: 1.1, 2.1, 6.1_

  - [x] 16.2 공통코드 기초 데이터 생성 메서드 구현

    - insert_common_codes 메서드 구현
    - FILE_TYPE, SETTING_TYPE, SETTING_CATEGORY, LOG_LEVEL, FISCAL_STATUS 코드 생성
    - 시스템 코드로 표시 (is_system='X')
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 16.3 시스템 설정 기초 데이터 생성 메서드 구현

    - insert_system_settings 메서드 구현
    - SYSTEM_INITIALIZED, DEFAULT_LANGUAGE, DEFAULT_CURRENCY 설정 생성
    - 편집 불가능 설정 표시 (is_editable='')
    - _Requirements: 2.1, 2.2, 2.7_

  - [x] 16.4 회계연도 기초 데이터 생성 메서드 구현
    - insert_fiscal_years 메서드 구현
    - 2024 회계연도 (현재), 2025 회계연도 (계획) 생성
    - 현재 회계연도 표시 (is_current='X')
    - _Requirements: 6.1, 6.2, 6.4_

- [ ] 17. 통합 테스트 및 최종 검증
  - 전체 기능 통합 테스트
  - 성능 테스트 (API 응답 시간 200ms 이내 확인)
  - 보안 테스트 (권한 검증, XSS 방지, SQL Injection 방지)
  - 사용자 시나리오 테스트
  - _Requirements: 9.1-9.8, 10.1-10.8_
