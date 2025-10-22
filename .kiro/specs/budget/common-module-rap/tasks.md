# Implementation Plan

## 구현 완료 항목

- [x] 1. 패키지 및 도메인/데이터 엘리먼트 생성 ✅
- [x] 2. 데이터베이스 테이블 생성 ✅
- [x] 3. ADT Generate ABAP Repository Objects 실행 - 공통코드 ✅
- [x] 4. Interface View 생성 - 공통코드 ✅
- [x] 5. Root View 수정 - 공통코드 ✅
- [x] 6. Consumption View 수정 - 공통코드 ✅
- [x] 7. Behavior Definition 수정 - 공통코드 ✅
- [x] 8. Metadata Extension 수정 - 공통코드 ✅
- [x] 9. Service Definition 수정 - 공통코드 ✅
- [x] 16. 기초 데이터 생성 클래스 구현 ✅

## 미구현 항목

### Phase 1: 공통코드 (ZEA_CODE) RAP 구현 완성 ✅

- [ ] 4. Interface View 생성 - 공통코드 ✅

  - [ ] 4.1 ZI_EACODE (Interface View) 신규 생성 ✅

    - ZEA_CODE 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - Semantics 어노테이션 추가 (createdBy, createdAt 등)
    - **필수 파일**: zi_eacode.ddls.asddls, zi_eacode.ddls.xml
    - _Requirements: 1.1, 11.1_

- [ ] 5. Root View 수정 - 공통코드 ✅

  - [ ] 5.1 ZR_EACODE 수정 ✅
    - 테이블 직접 참조 제거: `as select from ZEA_CODE` 삭제
    - Interface View 참조로 변경: `as select from ZI_EACODE`
    - 상위 코드 연관관계 정의 (\_ParentCode)
    - Value Help 정의 추가
    - **수정 파일**: zr_eacode.ddls.asddls
    - _Requirements: 1.1, 11.2_

- [ ] 6. Consumption View 수정 - 공통코드 ✅

  - [ ] 6.1 ZC_EACODE 수정 ✅
    - @Search 어노테이션 추가 (CodeGroup, CodeValue, CodeNameKo)
    - ParentCodeName 필드 추가
    - **수정 파일**: zc_eacode.ddls.asddls
    - _Requirements: 1.1, 11.3, 13.1_

- [ ] 7. Behavior Definition 수정 - 공통코드 ✅

  - [ ] 7.1 ZR_EACODE Behavior Definition 수정 ✅

    - Validation 메서드 선언 추가
      - validateCodeGroup on save
      - validateCodeValue on save
      - validateParentCode on save
      - validateSystemCode on save
    - Determination 메서드 선언 추가
      - setDefaultValues on modify
      - checkDuplicateCode on save
    - Action 메서드 선언 추가
      - setActive
      - setInactive
    - **수정 파일**: zr_eacode.bdef.asbdef
    - _Requirements: 1.1, 12.1, 12.2, 12.3, 12.4, 12.5_

  - [ ] 7.2 Validation 메서드 구현 (locals_imp.abap) ✅

    - Local Handler Class 확인 (lhc_zr_eacode)
    - validateCodeGroup 구현: 코드 그룹 유효성 검증 (필수값, 길이 30자)
    - validateCodeValue 구현: 코드 값 유효성 검증 (필수값, 길이 30자)
    - validateParentCode 구현: 상위 코드 순환 참조 방지, 존재 여부 확인
    - validateSystemCode 구현: 시스템 코드 삭제 방지
    - 에러 메시지 처리 (reported-zreacode 사용, 한글 메시지)
    - **수정 파일**: zbp_r_eacode.clas.locals_imp.abap
    - _Requirements: 1.1, 1.4, 1.5, 12.3_

  - [ ] 7.3 Determination 메서드 구현 (locals_imp.abap) ✅

    - setDefaultValues 구현: 정렬 순서=0, 활성화=true 기본값 설정
    - checkDuplicateCode 구현: 코드 그룹+값 중복 검증
    - **수정 파일**: zbp_r_eacode.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 1.2, 12.4_

  - [ ] 7.4 Action 메서드 구현 (locals_imp.abap) ✅
    - setActive 구현: IsActive = abap_true 설정
    - setInactive 구현: IsActive = abap_false 설정
    - result 반환 처리
    - **수정 파일**: zbp_r_eacode.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 1.8, 12.5_

- [ ] 8. Metadata Extension 수정 - 공통코드 ✅

  - [ ] 8.1 ZC_EACODE Metadata Extension 개선 ✅
    - 필드 레이블 한글로 변경
    - @UI.headerInfo 개선 (typeName: '공통코드', title: CodeNameKo)
    - @UI.facet 그룹화 개선 (기본 정보, 관리 정보)
    - @UI.lineItem 중요도 설정 (importance: #HIGH, #MEDIUM, #LOW)
    - @UI.selectionField 필터 필드 최적화 (CodeGroup, CodeValue, IsActive)
    - 관리 필드는 fieldGroup으로 분리
    - **수정 파일**: zc_eacode.ddlx.asddlxs
    - _Requirements: 11.5, 13.1, 13.2, 13.3, 13.4, 13.5_

- [ ] 9. Service Definition 수정 - 공통코드 ✅

  - [ ] 9.1 ZUI_EACODE_O4 Service Definition 확인 ✅

    - ZC_EACODE 노출 확인
    - Alias 추가 (expose ZC_EACODE as Code)
    - 한글 레이블 추가 ('공통코드 관리 서비스')
    - **수정 파일**: zui_eacode_o4.srvd.srvdsrv
    - _Requirements: 13.1_

  - [ ] 9.2 Service Binding Publish 및 테스트
    - Service Binding 활성화
    - Publish 실행
    - Fiori Elements Preview 테스트
    - _Requirements: 13.1-13.5_
    - **Note**: ADT에서 수동 작업 필요

### Phase 2: 시스템 설정 (ZEA_SETTING) RAP 구현

- [ ] 10. ADT Generate 실행 - 시스템 설정

  - [ ] 10.1 ZEA_SETTING 테이블 선택
  - [ ] 10.2 Generate ABAP Repository Objects 실행
    - ZR_SETTING, ZC_SETTING, Behavior, Service 자동 생성
    - _Requirements: 2.1_

- [ ] 11. Interface View 생성 - 시스템 설정

  - [ ] 11.1 ZI_SETTING (Interface View) 신규 생성
    - ZEA_SETTING 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - Semantics 어노테이션 추가
    - **필수 파일**: zi_setting.ddls.asddls, zi_setting.ddls.xml
    - _Requirements: 2.1, 11.1_

- [ ] 12. Root View 수정 - 시스템 설정

  - [ ] 12.1 ZR_SETTING 수정
    - Interface View 참조로 변경: `as select from ZI_SETTING`
    - 공통코드 연관관계 정의 (\_SettingType, \_SettingCategory)
    - **수정 파일**: zr_setting.ddls.asddls
    - _Requirements: 2.1, 11.2_

- [ ] 13. Behavior Definition 수정 - 시스템 설정

  - [ ] 13.1 ZR_SETTING Behavior Definition 수정

    - Validation 메서드 선언 추가
      - validateSettingKey on save
      - validateSettingValue on save
      - validateEditableFlag on save
    - Determination 메서드 선언 추가
      - setDefaultValues on modify
      - checkDuplicateKey on save
    - **수정 파일**: zr_setting.bdef.asbdef
    - _Requirements: 2.1, 12.1, 12.2, 12.3, 12.4_

  - [ ] 13.2 Validation 메서드 구현 (locals_imp.abap)

    - validateSettingKey 구현: 설정 키 유효성 검증 (예약어 체크)
    - validateSettingValue 구현: 타입별 값 검증
      - STRING: 길이 체크
      - NUMBER: 숫자 형식 검증
      - BOOLEAN: true/false 값 검증
      - JSON: JSON 형식 검증
    - validateEditableFlag 구현: is_editable='' 인 경우 수정 방지
    - **수정 파일**: zbp_r_setting.clas.locals_imp.abap
    - _Requirements: 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 12.3_

  - [ ] 13.3 Determination 메서드 구현 (locals_imp.abap)
    - setDefaultValues 구현: UUID 생성, 기본값 설정
    - checkDuplicateKey 구현: 설정 키 중복 검증
    - **수정 파일**: zbp_r_setting.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 2.2, 12.4_

- [ ] 14. Metadata Extension 수정 - 시스템 설정
  - [ ] 14.1 ZC_SETTING Metadata Extension 개선
    - 필드 레이블 한글로 변경
    - UI Annotations 최적화
    - **수정 파일**: zc_setting.ddlx.asddlxs
    - _Requirements: 11.5, 13.2, 13.3, 13.4, 13.5_

### Phase 3: 회계연도 (ZEA_FISCAL_YEAR) RAP 구현

- [ ] 15. ADT Generate 실행 - 회계연도

  - [ ] 15.1 ZEA_FISCAL_YEAR 테이블 선택
  - [ ] 15.2 Generate ABAP Repository Objects 실행
    - ZR_FISCAL_YEAR, ZC_FISCAL_YEAR, Behavior, Service 자동 생성
    - _Requirements: 6.1_

- [ ] 16. Interface View 생성 - 회계연도

  - [ ] 16.1 ZI_FISCAL_YEAR (Interface View) 신규 생성
    - ZEA_FISCAL_YEAR 테이블 기반 필드 매핑
    - 필드 주석 한글로 작성
    - **필수 파일**: zi_fiscal_year.ddls.asddls, zi_fiscal_year.ddls.xml
    - _Requirements: 6.1, 11.1_

- [ ] 17. Root View 수정 - 회계연도

  - [ ] 17.1 ZR_FISCAL_YEAR 수정
    - Interface View 참조로 변경: `as select from ZI_FISCAL_YEAR`
    - **수정 파일**: zr_fiscal_year.ddls.asddls
    - _Requirements: 6.1, 11.2_

- [ ] 18. Behavior Definition 수정 - 회계연도

  - [ ] 18.1 ZR_FISCAL_YEAR Behavior Definition 수정

    - Validation 메서드 선언 추가
      - validateFiscalYear on save
      - validateDateRange on save
      - validateCurrentYear on save
    - Determination 메서드 선언 추가
      - setDefaultValues on modify
      - checkDuplicateYear on save
      - updateCurrentYear on save
    - Action 메서드 선언 추가
      - setAsCurrent
      - closeFiscalYear
    - **수정 파일**: zr_fiscal_year.bdef.asbdef
    - _Requirements: 6.1, 12.1, 12.2, 12.3, 12.4, 12.5_

  - [ ] 18.2 Validation 메서드 구현 (locals_imp.abap)

    - validateFiscalYear 구현: 회계연도 중복 검증
    - validateDateRange 구현: 시작일 ≤ 종료일 검증
    - validateCurrentYear 구현: 현재 회계연도 중복 방지
    - **수정 파일**: zbp_r_fiscal_year.clas.locals_imp.abap
    - _Requirements: 6.1, 6.3, 6.4, 12.3_

  - [ ] 18.3 Determination 메서드 구현 (locals_imp.abap)

    - setDefaultValues 구현: UUID 생성, 기본값 설정
    - checkDuplicateYear 구현: 회계연도 중복 검증
    - updateCurrentYear 구현: IsCurrent='X' 설정 시 기존 현재 연도 해제
    - **수정 파일**: zbp_r_fiscal_year.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 6.4, 12.4_

  - [ ] 18.4 Action 메서드 구현 (locals_imp.abap)
    - setAsCurrent 구현: 현재 회계연도로 설정
    - closeFiscalYear 구현: 회계연도 마감
    - **수정 파일**: zbp_r_fiscal_year.clas.locals_imp.abap (기존 파일에 추가)
    - _Requirements: 6.4, 6.5, 12.5_

- [ ] 19. Metadata Extension 수정 - 회계연도
  - [ ] 19.1 ZC_FISCAL_YEAR Metadata Extension 개선
    - 필드 레이블 한글로 변경
    - UI Annotations 최적화
    - **수정 파일**: zc_fiscal_year.ddlx.asddlxs
    - _Requirements: 11.5, 13.1, 13.3, 13.4, 13.5_

### Phase 4: 통합 및 테스트

- [ ] 20. 메시지 클래스 생성

  - ZCM_COMMON 메시지 클래스 생성
  - 에러 메시지 10개 정의 (001-010)
  - 메시지 텍스트 한글로 작성
  - **필수 파일**: zcm_common.msag.xml
  - _Requirements: 1.1, 1.4, 1.5, 2.2, 2.7, 6.1, 6.3, 6.4_

- [ ] 21. 통합 Service Definition 생성 (선택적)

  - [ ] 21.1 ZUI_CMM_COMMON Service Definition 생성

    - ZC_EACODE, ZC_SETTING, ZC_FISCAL_YEAR 통합 노출
    - **필수 파일**: zui_cmm_common.srvd.srvdsrv, zui_cmm_common.srvd.xml
    - _Requirements: 13.1, 13.2, 13.3_

  - [ ] 21.2 ZUI_CMM_COMMON_O4 Service Binding 생성
    - OData V4 - UI 바인딩 타입 설정
    - ZUI_CMM_COMMON 서비스 정의 연결
    - 서비스 활성화 및 게시
    - **필수 파일**: zui_cmm_common_o4.srvb.xml
    - _Requirements: 13.1, 13.2, 13.3_

- [ ]\* 22. 단위 테스트 작성

  - [ ]\* 22.1 ZBP_R_EACODE 단위 테스트

    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - **필수 파일**: zbp_r_eacode.clas.testclasses.abap
    - _Requirements: 1.1-1.11_

  - [ ]\* 22.2 ZBP_R_SETTING 단위 테스트

    - Validation 로직 테스트 (타입별 검증)
    - Determination 로직 테스트
    - **필수 파일**: zbp_r_setting.clas.testclasses.abap
    - _Requirements: 2.1-2.11_

  - [ ]\* 22.3 ZBP_R_FISCAL_YEAR 단위 테스트
    - Validation 로직 테스트
    - Determination 로직 테스트
    - Action 로직 테스트
    - **필수 파일**: zbp_r_fiscal_year.clas.testclasses.abap
    - _Requirements: 6.1-6.6_

- [ ] 23. Fiori Elements 앱 통합 테스트

  - [ ] 23.1 공통코드 관리 앱 테스트

    - 목록 화면 테스트 (필터링, 정렬, 검색)
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - Validation 에러 메시지 확인
    - _Requirements: 13.1-13.5_

  - [ ] 23.2 시스템 설정 관리 앱 테스트

    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트 (Draft 포함)
    - 삭제 기능 테스트
    - 타입별 검증 테스트 (NUMBER, BOOLEAN, JSON)
    - _Requirements: 13.1-13.5_

  - [ ] 23.3 회계연도 관리 앱 테스트
    - 목록 화면 테스트
    - 생성 기능 테스트
    - 수정 기능 테스트
    - 삭제 기능 테스트
    - 현재 회계연도 설정 Action 테스트
    - 회계연도 마감 Action 테스트
    - _Requirements: 13.1-13.5_

- [ ] 24. 성능 최적화

  - [ ] 24.1 인덱스 생성

    - ZEA_CODE: (code_group, code_value) 복합 인덱스
    - ZEA_SETTING: (setting_key) 유니크 인덱스
    - ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
    - ZEA_LOG: (created_at) 인덱스
    - _Requirements: 10.1, 10.2_

  - [ ] 24.2 캐싱 구현
    - 공통코드 Application Server 메모리 캐싱 (5분 TTL)
    - 시스템 설정 Shared Memory 캐싱
    - 회계연도 Application Server 메모리 캐싱 (1일 TTL)
    - _Requirements: 10.3_

- [ ] 25. 권한 객체 생성 및 설정

  - 커스텀 권한 객체 ZEA_SETTING 생성 (시스템 설정 관리자 권한)
  - S_TABU_DIS 권한 객체 설정 (공통코드, 로그)
  - 권한 역할 생성 (COMMON_ADMIN, COMMON_USER)
  - _Requirements: 9.6, 9.7_

- [ ] 26. 통합 테스트 및 최종 검증
  - 전체 기능 통합 테스트
  - 성능 테스트 (API 응답 시간 200ms 이내 확인)
  - 보안 테스트 (권한 검증, XSS 방지, SQL Injection 방지)
  - 사용자 시나리오 테스트
  - _Requirements: 9.1-9.8, 10.1-10.8_

## 구현 가이드

### ADT 자동 생성 후 필수 수정 사항

1. **Interface View 생성** (수동)

   - 각 테이블마다 ZI\_\* 뷰 생성
   - 테이블 필드 1:1 매핑
   - Semantics 어노테이션 추가

2. **Root View 수정** (필수)

   - 테이블 직접 참조 → Interface View 참조로 변경
   - Association 추가

3. **Behavior Definition 수정** (필수)

   - Validation 메서드 선언
   - Determination 메서드 선언
   - Action 메서드 선언

4. **Behavior Implementation 구현** (필수)

   - locals_imp.abap에 비즈니스 로직 구현

5. **Metadata Extension 개선** (권장)
   - 한글 레이블 적용
   - UI Annotations 최적화

### 네이밍 규칙

- **Interface View**: ZI_EACODE, ZI_SETTING, ZI_FISCAL_YEAR
- **Root View**: ZR_EACODE, ZR_SETTING, ZR_FISCAL_YEAR (ADT 자동 생성)
- **Consumption View**: ZC_EACODE, ZC_SETTING, ZC_FISCAL_YEAR (ADT 자동 생성)
- **Behavior Pool**: ZBP_R_EACODE, ZBP_R_SETTING, ZBP_R_FISCAL_YEAR (ADT 자동 생성)
- **Service**: ZUI_EACODE_O4, ZUI_SETTING_O4, ZUI_FISCAL_YEAR_O4 (ADT 자동 생성)

### 3-Layer 아키텍처 원칙

```
Database Table (ZEA_CODE)
    ↓
Interface View (ZI_EACODE) - 수동 생성 필요
    ↓
Root View (ZR_EACODE) - ADT 자동 생성 → 수정 필요
    ↓
Consumption View (ZC_EACODE) - ADT 자동 생성 → 개선 권장
    ↓
Service (ZUI_EACODE_O4) - ADT 자동 생성
```
