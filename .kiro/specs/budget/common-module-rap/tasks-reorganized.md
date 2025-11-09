# Implementation Plan - 재구성 (의존성 순서 기반)

## 📌 개요

이 문서는 Common Module RAP 구현을 의존성 순서에 따라 재구성한 작업 계획입니다.

- ✅ 완료된 작업
- 🔴 Critical 우선순위 (즉시 수행)
- 🟠 High 우선순위 (다음 단계)
- 🟡 Medium 우선순위 (개선 사항)

---

## Phase 0: 기반 작업 (완료됨) ✅

- [x] 0.1 패키지 및 도메인/데이터 엘리먼트 생성
- [x] 0.2 데이터베이스 테이블 생성 (ZEA_CODE, ZEA_SETTING, ZEA_FISCAL_YEAR)
- [x] 0.3 ADT Generate ABAP Repository Objects 실행
- [x] 0.4 기초 데이터 생성 클래스 구현

---

## Phase 1: 공통코드 (ZEA_CODE) - 핵심 기능 완성 🔴

- 필수 사항 : C:\neo\sap_rap\Export 폴더 파일을 생성 또는 수정한다.
- 소스 폴더 에는 직접 파일을 수정하지 않는다. C:\neo\sap_rap\Export
- [ ] 1

### 1.1 CDS Views 구조

- [x] 1.1

  - [ ] 1.1.1 Interface View (ZI_EACODE) 생성

    - ZEA_CODE 테이블 기반 필드 매핑
    - @VDM.viewType: #BASIC 사용
    - Association 정의 (Text, Parent, Value Help)
    - @Semantics 어노테이션 추가
    - _Requirements: 1.1, 11.1_

  - [ ] 1.1.2 Root View (ZR_EACODE) 수정

    - Interface View 참조로 변경
    - Composition 정의 (필요시)
    - _Requirements: 1.1, 11.2_

  - [ ] 1.1.3 Consumption View (ZC_EACODE) 수정
    - @Search 어노테이션 추가
    - redirected to 구문 사용
    - _Requirements: 1.1, 11.3, 13.1_

### 1.2 Behavior Definition & Implementation

- [x] 1.2

- [ ] 1.2.1 Behavior Definition (ZR_EACODE.bdef) 수정

  - Validation 메서드 선언 (validateCodeGroup, validateCodeValue, validateParentCode, validateSystemCode, checkDuplicateCode)
  - Determination 메서드 선언 (setDefaultValues)
  - Action 메서드 선언 (setActive, setInactive)
  - Side Effects 정의
  - _Requirements: 1.1, 12.1-12.5_

- [ ] 1.2.2 Validation 메서드 구현

  - validateCodeGroup, validateCodeValue, validateParentCode, validateSystemCode, checkDuplicateCode
  - 한글 에러 메시지
  - _Requirements: 1.1, 1.4, 1.5, 12.3_

- [ ] 1.2.3 Determination 메서드 구현

  - setDefaultValues (정렬 순서=0, 활성화=true)
  - _Requirements: 1.2, 12.4_

- [ ] 1.2.4 Action 메서드 구현
  - setActive, setInactive
  - _Requirements: 1.8, 12.5_

- [x] 1.2.5 사용자 액션 이력 기록 구현 ✅
  - setActive, setInactive, copyCode 액션 실행 시 ZEA_CODE_HIST에 이력 기록
  - 변경 타입: 'A' (Action)
  - 액션 유형 (action_type) 기록: 'SETACTIVE', 'SETINACTIVE', 'COPYCODE'
  - 작업 폴더: C:\neo\sap_rap_mcp\Export
  - 참고: zbp_r_eacode.clas.locals_imp.abap:405 (log_action_history 메서드)
  - _Requirements: 1.8, 12.5, History Pattern_

### 1.4 History 패턴 구현 (완료됨) ✅

- [x] 1.4.1 Saver Class 구현
  - lsc_zr_eacode 클래스에서 save_modified 메서드 구현
  - CREATE/UPDATE/DELETE 이력 자동 기록
  - 참고: zbp_r_eacode.clas.locals_imp.abap:441 (save_modified 메서드)
  - _Requirements: History Pattern_

- [x] 1.4.2 Action History 메서드 구현
  - log_action_history 헬퍼 메서드 구현
  - 모든 Action에서 호출 (setActive, setInactive, copyCode)
  - 참고: zbp_r_eacode.clas.locals_imp.abap:405
  - _Requirements: History Pattern_

### 1.3 UI Annotations

- [x] 1.3

  - 1.3.1 Metadata Extension (ZC_EACODE.ddlx) 개선
    [ zsport\src\zc_match.ddlx.asddlxs ] 참고 한다.
  - 1.3.2 Service Definition & Binding

  - [ ] 1.3.1 Metadata Extension (ZC_EACODE.ddlx) 개선

    - 한글 레이블
    - @UI.headerInfo, @UI.facet, @UI.lineItem
    - _Requirements: 11.5, 13.1-13.5_

  - [ ] 1.3.2 Service Definition & Binding
    - ZUI_EACODE_O4 확인
    - Service Binding Publish
    - _Requirements: 13.1_

---

## Phase 2: RAP110 고급 기능 추가 - 공통코드 🟠

### 2.1 Advanced Actions

- [ ] 2.1.1 copyCode factory action 추가

  - BDEF에 factory action 선언
  - Implementation: copyCode 메서드 (RAP110 Ex6 패턴)
  - 복사본 생성 시 CodeValue에 '\_COPY' 추가, IsSystem=false 설정
  - _Requirements: RAP110 Advanced Actions_

- [ ] 2.1.2 batchSetStatus action with parameter 추가

  - Abstract Entity (ZD_BATCHSTATUSPARAMS) 생성
  - BDEF에 action with parameter 선언
  - Implementation: batchSetStatus 메서드
  - 파라미터 검증 (reason 필수), 시스템 코드 필터링
  - _Requirements: RAP110 Advanced Actions_

- [ ] 2.1.3 Metadata Extension에 action 버튼 배치
  - List Report: copyCode 버튼
  - Object Page: setActive, setInactive, batchSetStatus 버튼
  - _Requirements: RAP110 UI Integration_

### 2.2 Functions 구현 🟠

- [ ] 2.2.1 getCodeHierarchy function 추가

  - Abstract Entity (ZD_CODEHIERARCHY) 생성
  - BDEF에 function 선언
  - Implementation: 계층 구조 조회 (재귀 로직)
  - Level, Path 필드 계산
  - _Requirements: RAP110 Functions_

- [ ] 2.2.2 calculateStatistics function 추가
  - Abstract Entity (ZD_CODESTATISTICS) 생성
  - BDEF에 function 선언
  - Implementation: 코드 그룹별 통계 (총 개수, 활성/비활성, 시스템 코드)
  - _Requirements: RAP110 Functions_

### 2.3 Value Help 최적화 🟡

- [ ] 2.3.1 ZI_EACODE_VH 개선

  - @VDM.viewType:#CONSUMPTION 적용
  - @Search.fuzzinessThreshold: 0.90
  - @ObjectModel.resultSet.sizeCategory: #XS
  - _Requirements: RAP110 Value Help Optimization_

- [ ] 2.3.2 presentationVariant 추가
  - Consumption View에 presentationVariant 정의
  - sortOrder, visualizations 설정
  - _Requirements: RAP110 Value Help Optimization_

---

## Phase 3: 시스템 설정 (ZEA_SETTING) RAP 구현 🟠

### 3.1 CDS Views 구조

- [ ] 3.1.1 ADT Generate 실행

  - ZEA_SETTING 테이블 선택
  - ZR_SETTING, ZC_SETTING, Behavior, Service 자동 생성
  - _Requirements: 2.1_

- [ ] 3.1.2 Interface View (ZI_SETTING) 생성

  - ZEA_SETTING 테이블 기반 필드 매핑
  - @VDM.viewType: #BASIC
  - Association to ZI_EACODE (SettingType, SettingCategory)
  - _Requirements: 2.1, 11.1_

- [ ] 3.1.3 Root View (ZR_SETTING) 수정
  - Interface View 참조로 변경
  - Association 추가
  - _Requirements: 2.1, 11.2_

### 3.2 Behavior Definition & Implementation

- [ ] 3.2.1 Behavior Definition (ZR_SETTING.bdef) 수정

  - Validation 메서드 선언 (validateSettingKey, validateSettingValue, validateEditableFlag)
  - Determination 메서드 선언 (setDefaultValues, checkDuplicateKey)
  - Side Effects 정의
  - _Requirements: 2.1, 12.1-12.4_

- [ ] 3.2.2 Validation 메서드 구현

  - validateSettingKey: 예약어 체크
  - validateSettingValue: 타입별 검증 (STRING, NUMBER, BOOLEAN, JSON)
  - validateEditableFlag: is_editable='' 수정 방지
  - _Requirements: 2.2-2.7, 12.3_

- [ ] 3.2.3 Determination 메서드 구현
  - setDefaultValues, checkDuplicateKey
  - _Requirements: 2.2, 12.4_

### 3.3 History 패턴 구현 🔴

- [ ] 3.3.1 History 테이블 생성
  - ZEA_SETTING_HIST 테이블 생성
  - 필드: history_uuid, setting_id, change_type, setting_key, setting_value 등
  - change_type: 'C' (Create), 'U' (Update), 'D' (Delete), 'A' (Action)
  - 참고: ZEA_CODE_HIST 테이블 구조
  - _Requirements: History Pattern_

- [ ] 3.3.2 Saver Class 구현
  - lsc_zr_setting 클래스에서 save_modified 메서드 구현
  - CREATE: change_type = 'C'
  - UPDATE: change_type = 'U'
  - DELETE: change_type = 'D' (삭제 전 데이터 조회)
  - 참고: zbp_r_eacode.clas.locals_imp.abap:441
  - _Requirements: History Pattern_

- [ ] 3.3.3 Action History 메서드 구현 (필요시)
  - log_action_history 헬퍼 메서드 구현
  - 비즈니스 상황에 따른 Action 추가 시 사용
  - change_type = 'A', code_desc에 액션 유형 저장
  - 참고: zbp_r_eacode.clas.locals_imp.abap:405
  - _Requirements: History Pattern_

### 3.4 UI Annotations

- [ ] 3.4.1 Metadata Extension (ZC_SETTING.ddlx) 개선
  - 한글 레이블, UI Annotations
  - _Requirements: 11.5, 13.2-13.5_

### 3.5 Business Events 구현 (선택적) 🟡

- [ ] 3.5.1 setting_changed event 정의

  - Abstract Entity (ZD_SETTINGCHANGEDPARAMS) 생성
  - BDEF에 event 선언
  - Saver Class에서 save_modified 구현
  - _Requirements: RAP110 Business Events_

- [ ] 3.5.2 Event Handler 구현
  - Event Handler Class (ZCL_SETTING_EVENT_HANDLER) 생성
  - on_setting_changed 메서드 구현
  - Audit 로그 기록, 알림 발송
  - _Requirements: RAP110 Business Events_

---

## Phase 4: 회계연도 (ZEA_FISCAL_YEAR) RAP 구현 🟠

### 4.1 CDS Views 구조

- [ ] 4.1.1 ADT Generate 실행

  - ZEA_FISCAL_YEAR 테이블 선택
  - ZR_FISCAL_YEAR, ZC_FISCAL_YEAR, Behavior, Service 자동 생성
  - _Requirements: 6.1_

- [ ] 4.1.2 Interface View (ZI_FISCAL_YEAR) 생성

  - ZEA_FISCAL_YEAR 테이블 기반 필드 매핑
  - @VDM.viewType: #BASIC
  - _Requirements: 6.1, 11.1_

- [ ] 4.1.3 Root View (ZR_FISCAL_YEAR) 수정
  - Interface View 참조로 변경
  - _Requirements: 6.1, 11.2_

### 4.2 Behavior Definition & Implementation

- [ ] 4.2.1 Behavior Definition (ZR_FISCAL_YEAR.bdef) 수정

  - Validation 메서드 선언 (validateFiscalYear, validateDateRange, validateCurrentYear)
  - Determination 메서드 선언 (setDefaultValues, checkDuplicateYear, updateCurrentYear)
  - Action 메서드 선언 (setAsCurrent, closeFiscalYear)
  - _Requirements: 6.1, 12.1-12.5_

- [ ] 4.2.2 Validation 메서드 구현

  - validateFiscalYear, validateDateRange, validateCurrentYear
  - _Requirements: 6.1, 6.3, 6.4, 12.3_

- [ ] 4.2.3 Determination 메서드 구현

  - setDefaultValues, checkDuplicateYear, updateCurrentYear
  - _Requirements: 6.4, 12.4_

- [ ] 4.2.4 Action 메서드 구현
  - setAsCurrent, closeFiscalYear
  - _Requirements: 6.4, 6.5, 12.5_

### 4.3 History 패턴 구현 🔴

- [ ] 4.3.1 History 테이블 생성
  - ZEA_FISCAL_YEAR_HIST 테이블 생성
  - 필드: history_uuid, fiscal_year_id, change_type, fiscal_year, start_date, end_date, is_current 등
  - change_type: 'C' (Create), 'U' (Update), 'D' (Delete), 'A' (Action)
  - 참고: ZEA_CODE_HIST 테이블 구조
  - _Requirements: History Pattern_

- [ ] 4.3.2 Saver Class 구현
  - lsc_zr_fiscal_year 클래스에서 save_modified 메서드 구현
  - CREATE: change_type = 'C'
  - UPDATE: change_type = 'U'
  - DELETE: change_type = 'D' (삭제 전 데이터 조회)
  - 참고: zbp_r_eacode.clas.locals_imp.abap:441
  - _Requirements: History Pattern_

- [ ] 4.3.3 Action History 메서드 구현
  - log_action_history 헬퍼 메서드 구현
  - setAsCurrent, closeFiscalYear 액션에서 호출
  - change_type = 'A', action_type: 'SETASCURRENT', 'CLOSEFISCALYEAR'
  - 참고: zbp_r_eacode.clas.locals_imp.abap:405
  - _Requirements: History Pattern_

### 4.4 UI Annotations

- [ ] 4.4.1 Metadata Extension (ZC_FISCAL_YEAR.ddlx) 개선
  - 한글 레이블, UI Annotations
  - _Requirements: 11.5, 13.1, 13.3-13.5_

---

## Phase 5: 통합 및 공통 기능 🟡

### 5.1 메시지 클래스

- [ ] 5.1.1 ZCM_COMMON 메시지 클래스 생성
  - 에러 메시지 10개 정의 (001-010)
  - 한글 메시지 텍스트
  - _Requirements: 1.1, 1.4, 1.5, 2.2, 2.7, 6.1, 6.3, 6.4_

### 5.2 통합 Service (선택적)

- [ ] 5.2.1 ZUI_CMM_COMMON Service Definition 생성

  - ZC_EACODE, ZC_SETTING, ZC_FISCAL_YEAR 통합 노출
  - _Requirements: 13.1-13.3_

- [ ] 5.2.2 ZUI_CMM_COMMON_O4 Service Binding 생성
  - OData V4 바인딩
  - 서비스 활성화 및 게시
  - _Requirements: 13.1-13.3_

### 5.3 OData Streams (첨부파일) 🟡

- [ ] 5.3.1 ZEA_FILE 테이블 수정

  - mime_type, file_content (rawstring) 필드 추가
  - _Requirements: RAP110 OData Streams_

- [ ] 5.3.2 ZI_FILE Interface View 생성

  - @Semantics.mimeType, @Semantics.largeObject 어노테이션
  - acceptableMimeTypes 정의
  - _Requirements: RAP110 OData Streams_

- [ ] 5.3.3 Metadata Extension 개선
  - imageUrl, FileContent 표시
  - _Requirements: RAP110 OData Streams_

---

## Phase 6: 성능 최적화 및 보안 🟡

### 6.1 인덱스 생성

- [ ] 6.1.1 데이터베이스 인덱스 생성
  - ZEA_CODE: (code_group, code_value) 복합 인덱스
  - ZEA_SETTING: (setting_key) 유니크 인덱스
  - ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
  - ZEA_LOG: (created_at) 인덱스
  - _Requirements: 10.1, 10.2_

### 6.2 캐싱 구현

- [ ] 6.2.1 Application Server 메모리 캐싱

  - 공통코드: 5분 TTL
  - 회계연도: 1일 TTL
  - _Requirements: 10.3_

- [ ] 6.2.2 Shared Memory 캐싱
  - 시스템 설정 캐싱
  - _Requirements: 10.3_

### 6.3 권한 객체

- [ ] 6.3.1 커스텀 권한 객체 생성

  - ZEA_SETTING 권한 객체 (시스템 설정 관리자)
  - S_TABU_DIS 설정
  - _Requirements: 9.6, 9.7_

- [ ] 6.3.2 권한 역할 생성
  - COMMON_ADMIN, COMMON_USER 역할
  - _Requirements: 9.6, 9.7_

---

## Phase 7: 테스트 🟡

### 7.1 단위 테스트 (선택적)

- [ ]\* 7.1.1 ZBP_R_EACODE 단위 테스트

  - Validation, Determination, Action 테스트
  - _Requirements: 1.1-1.11_

- [ ]\* 7.1.2 ZBP_R_SETTING 단위 테스트

  - Validation (타입별), Determination 테스트
  - _Requirements: 2.1-2.11_

- [ ]\* 7.1.3 ZBP_R_FISCAL_YEAR 단위 테스트
  - Validation, Determination, Action 테스트
  - _Requirements: 6.1-6.6_

### 7.2 통합 테스트

- [ ] 7.2.1 공통코드 관리 앱 테스트

  - 목록, 생성, 수정, 삭제, Validation 확인
  - _Requirements: 13.1-13.5_

- [ ] 7.2.2 시스템 설정 관리 앱 테스트

  - 목록, 생성, 수정, 삭제, 타입별 검증
  - _Requirements: 13.1-13.5_

- [ ] 7.2.3 회계연도 관리 앱 테스트
  - 목록, 생성, 수정, 삭제, Action 테스트
  - _Requirements: 13.1-13.5_

### 7.3 최종 검증

- [ ] 7.3.1 통합 테스트 및 최종 검증
  - 전체 기능 통합 테스트
  - 성능 테스트 (API 응답 시간 200ms 이내)
  - 보안 테스트 (권한, XSS, SQL Injection)
  - 사용자 시나리오 테스트
  - _Requirements: 9.1-9.8, 10.1-10.8_

---

## 📊 작업 우선순위 요약

| Phase | 작업 영역                   | 우선순위    | 예상 시간 | 상태                              |
| ----- | --------------------------- | ----------- | --------- | --------------------------------- |
| 0     | 기반 작업                   | -           | -         | ✅ 완료                           |
| 1     | 공통코드 핵심 기능          | 🔴 Critical | -         | ✅ 완료                           |
| 2     | RAP110 고급 기능 (공통코드) | 🟠 High     | 10시간    | 🔄 진행중 (Advanced Actions 완료) |
| 3     | 시스템 설정 RAP             | 🟠 High     | 8시간     | ⏳ 대기                           |
| 4     | 회계연도 RAP                | 🟠 High     | 6시간     | ⏳ 대기                           |
| 5     | 통합 및 공통 기능           | 🟡 Medium   | 5시간     | ⏳ 대기                           |
| 6     | 성능 최적화 및 보안         | 🟡 Medium   | 4시간     | ⏳ 대기                           |
| 7     | 테스트                      | 🟡 Medium   | 6시간     | ⏳ 대기                           |

**총 예상 시간: 39시간 (약 5일)**

---

## 🎯 다음 작업 추천

### 즉시 수행 가능 (의존성 없음)

1. **Phase 2.2: Functions 구현** - copyCode/batchSetStatus 완료 후 바로 시작 가능
2. **Phase 2.3: Value Help 최적화** - 독립적 개선 작업

### 순차 수행 필요 (의존성 있음)

1. **Phase 3: 시스템 설정** → Phase 3.3 (Business Events)
2. **Phase 4: 회계연도** → 독립적
3. **Phase 5-7: 통합/최적화/테스트** → 모든 엔티티 완료 후

---

## 📝 구현 가이드

### 의존성 규칙

1. **Interface View → Root View → Consumption View** 순서 필수
2. **Behavior Definition → Behavior Implementation** 순서 필수
3. **CDS Views → Metadata Extension** 순서 필수
4. **Service Definition → Service Binding** 순서 필수
5. **Advanced Actions/Functions/Events**는 기본 CRUD 완료 후 추가

### 네이밍 규칙

- **Interface View**: ZI\_[ENTITY] (예: ZI_EACODE)
- **Root View**: ZR\_[ENTITY] (예: ZR_EACODE)
- **Consumption View**: ZC\_[ENTITY] (예: ZC_EACODE)
- **Behavior Pool**: ZBP*R*[ENTITY] (예: ZBP_R_EACODE)
- **Abstract Entity**: ZD\_[PURPOSE] (예: ZD_BATCHSTATUSPARAMS)
- **Service**: ZUI\_[ENTITY]\_O4 (예: ZUI_EACODE_O4)

### RAP 3-Layer 아키텍처

```
Database Table (ZEA_CODE)
    ↓
Interface View (ZI_EACODE) - @VDM.viewType: #BASIC/COMPOSITE/CONSUMPTION
    ↓
Root View (ZR_EACODE) - Behavior Definition 연결
    ↓
Consumption View (ZC_EACODE) - UI Projection
    ↓
Service (ZUI_EACODE_O4) - OData V4
```

---

## 📜 RAP History 패턴 가이드

### History 패턴 개요

모든 RAP 엔티티는 다음과 같은 이력 관리 패턴을 따릅니다:

- **History 테이블**: 원본 테이블명 + `_HIST` suffix (예: `ZEA_CODE_HIST`)
- **Change Type**:
  - `'C'` - Create (생성)
  - `'U'` - Update (수정)
  - `'D'` - Delete (삭제)
  - `'A'` - Action (액션 실행)
- **타임스탬프**: `created_at`, `created_by` 필드로 변경 시점과 변경자 기록

### History 테이블 구조 템플릿

```abap
@EndUserText.label : 'History table for [ENTITY]'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table z[entity]_hist {
  key history_uuid    : sysuuid_x16 not null;
  [entity_id]         : abap.raw(16) not null;
  change_type         : abap.char(1) not null;  // C/U/D/A

  // 원본 테이블의 모든 필드 복사
  field1              : ...;
  field2              : ...;

  // 이력 관리 필드
  created_at          : timestampl;
  created_by          : abp_creation_user;
}
```

### Saver Class 구현 패턴

**참고 소스**: `C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap:441`

```abap
CLASS lsc_zr_[entity] DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
ENDCLASS.

CLASS lsc_zr_[entity] IMPLEMENTATION.

  METHOD save_modified.
    DATA: lt_history TYPE STANDARD TABLE OF z[entity]_hist WITH EMPTY KEY.

    DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
    DATA(lv_user) = sy-uname.

    " ========================================
    " 1. CREATE 이력 기록
    " ========================================
    IF create-zr[entity] IS NOT INITIAL.
      READ ENTITIES OF zr_[entity] IN LOCAL MODE
        ENTITY zr[entity]
          ALL FIELDS
          WITH CORRESPONDING #( create-zr[entity] )
        RESULT DATA(lt_create_data).

      LOOP AT lt_create_data INTO DATA(ls_create).
        APPEND VALUE #(
          history_uuid = cl_system_uuid=>create_uuid_x16_static( )
          [entity_id]  = ls_create-[entity_id]
          change_type  = 'C'
          " 모든 필드 매핑
          field1       = ls_create-field1
          field2       = ls_create-field2
          created_at   = lv_timestamp
          created_by   = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 2. UPDATE 이력 기록
    " ========================================
    IF update-zr[entity] IS NOT INITIAL.
      READ ENTITIES OF zr_[entity] IN LOCAL MODE
        ENTITY zr[entity]
          ALL FIELDS
          WITH CORRESPONDING #( update-zr[entity] )
        RESULT DATA(lt_update_data).

      LOOP AT lt_update_data INTO DATA(ls_update).
        APPEND VALUE #(
          history_uuid = cl_system_uuid=>create_uuid_x16_static( )
          [entity_id]  = ls_update-[entity_id]
          change_type  = 'U'
          " 모든 필드 매핑
          field1       = ls_update-field1
          field2       = ls_update-field2
          created_at   = lv_timestamp
          created_by   = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 3. DELETE 이력 기록
    " ========================================
    IF delete-zr[entity] IS NOT INITIAL.
      " 삭제 전 데이터 조회 (중요!)
      SELECT FROM z[entity]
        FIELDS *
        FOR ALL ENTRIES IN @delete-zr[entity]
        WHERE [entity_id] = @delete-zr[entity]-[entity_id]
        INTO TABLE @DATA(lt_delete_data).

      LOOP AT lt_delete_data INTO DATA(ls_delete).
        APPEND VALUE #(
          history_uuid = cl_system_uuid=>create_uuid_x16_static( )
          [entity_id]  = ls_delete-[entity_id]
          change_type  = 'D'
          " 모든 필드 매핑
          field1       = ls_delete-field1
          field2       = ls_delete-field2
          created_at   = lv_timestamp
          created_by   = lv_user
        ) TO lt_history.
      ENDLOOP.
    ENDIF.

    " ========================================
    " 4. 히스토리 테이블에 INSERT
    " ========================================
    IF lt_history IS NOT INITIAL.
      INSERT z[entity]_hist FROM TABLE @lt_history.
    ENDIF.

  ENDMETHOD.

ENDCLASS.
```

### Action History 메서드 패턴

**참고 소스**: `C:\neo\sap_rap_mcp\Export\zea_core\zea_cmm\zbp_r_eacode.clas.locals_imp.abap:405`

```abap
CLASS lhc_zr_[entity] DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    " Action 메서드
    METHODS my_action FOR MODIFY
      IMPORTING keys FOR ACTION zr[entity]~myAction RESULT result.

    " Helper 메서드
    METHODS log_action_history
      IMPORTING
        it_data        TYPE ANY TABLE
        iv_action_type TYPE string.
ENDCLASS.

CLASS lhc_zr_[entity] IMPLEMENTATION.

  METHOD my_action.
    " 1. Action 비즈니스 로직 수행
    READ ENTITIES OF zr_[entity] IN LOCAL MODE
      ENTITY zr[entity]
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_data).

    MODIFY ENTITIES OF zr_[entity] IN LOCAL MODE
      ENTITY zr[entity]
        UPDATE FIELDS ( field1 )
        WITH VALUE #(
          FOR ls_data IN lt_data (
            %tky   = ls_data-%tky
            field1 = 'NEW_VALUE'
          )
        ).

    " 2. 결과 조회
    READ ENTITIES OF zr_[entity] IN LOCAL MODE
      ENTITY zr[entity]
        ALL FIELDS
        WITH CORRESPONDING #( keys )
      RESULT DATA(lt_result).

    result = VALUE #(
      FOR ls_result IN lt_result (
        %tky   = ls_result-%tky
        %param = ls_result
      )
    ).

    " 3. 액션 이력 기록 (중요!)
    log_action_history(
      it_data        = lt_result
      iv_action_type = 'MYACTION'
    ).
  ENDMETHOD.

  METHOD log_action_history.
    DATA: lt_action_history TYPE STANDARD TABLE OF z[entity]_hist WITH EMPTY KEY.
    FIELD-SYMBOLS: <ls_data> TYPE any.

    DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
    DATA(lv_user) = sy-uname.

    LOOP AT it_data ASSIGNING <ls_data>.
      APPEND VALUE #(
        history_uuid = cl_system_uuid=>create_uuid_x16_static( )
        [entity_id]  = <ls_data>-('[ENTITY_ID]')
        change_type  = 'A'  " Action

        " 모든 필드 매핑 (동적 필드 할당 사용)
        field1       = <ls_data>-('FIELD1')
        field2       = <ls_data>-('FIELD2')

        " 액션 유형 저장 (비즈니스 로직에 따라 적절한 필드 선택)
        code_desc    = iv_action_type  " 또는 action_type 별도 필드

        created_at   = lv_timestamp
        created_by   = lv_user
      ) TO lt_action_history.
    ENDLOOP.

    IF lt_action_history IS NOT INITIAL.
      INSERT z[entity]_hist FROM TABLE @lt_action_history.
    ENDIF.
  ENDMETHOD.

ENDCLASS.
```

### 구현 체크리스트

각 엔티티에 History 패턴을 적용할 때 다음 체크리스트를 따르세요:

- [ ] **1. History 테이블 생성**
  - [ ] 원본 테이블의 모든 필드 포함
  - [ ] `history_uuid` (PK)
  - [ ] `change_type` ('C', 'U', 'D', 'A')
  - [ ] `created_at`, `created_by`

- [ ] **2. Saver Class 구현**
  - [ ] `lsc_zr_[entity]` 클래스 정의
  - [ ] `save_modified` 메서드 재정의
  - [ ] CREATE/UPDATE/DELETE 이력 기록 로직

- [ ] **3. Action History (필요시)**
  - [ ] `log_action_history` 헬퍼 메서드 구현
  - [ ] 각 Action 메서드에서 호출
  - [ ] `change_type = 'A'` 설정

- [ ] **4. 테스트**
  - [ ] CREATE 시 이력 기록 확인
  - [ ] UPDATE 시 이력 기록 확인
  - [ ] DELETE 시 이력 기록 확인 (삭제 전 데이터 저장 확인)
  - [ ] Action 실행 시 이력 기록 확인

### 주의사항

1. **DELETE 처리**: 반드시 삭제 전에 데이터를 조회하여 이력에 저장해야 합니다.
   ```abap
   " 올바른 예
   SELECT FROM z[entity]
     FIELDS *
     FOR ALL ENTRIES IN @delete-zr[entity]
     WHERE [entity_id] = @delete-zr[entity]-[entity_id]
     INTO TABLE @DATA(lt_delete_data).
   ```

2. **필드 매핑**: 동적 필드 할당 시 대문자로 필드명 지정
   ```abap
   field1 = <ls_data>-('FIELD1')  " 올바름
   field1 = <ls_data>-('field1')  " 잘못됨
   ```

3. **타임스탬프**: `utclong_current()`를 `cl_abap_tstmp=>utclong2tstmp()`로 변환
   ```abap
   DATA(lv_timestamp) = cl_abap_tstmp=>utclong2tstmp( utclong_current( ) ).
   ```

4. **UUID 생성**: `cl_system_uuid=>create_uuid_x16_static()` 사용
   ```abap
   history_uuid = cl_system_uuid=>create_uuid_x16_static( )
   ```

### 비즈니스별 커스터마이징

각 엔티티의 비즈니스 특성에 따라 추가 필드나 로직을 구현할 수 있습니다:

- **공통코드 (ZEA_CODE)**:
  - Action History: `SETACTIVE`, `SETINACTIVE`, `COPYCODE`
  - `code_desc` 필드에 액션 유형 저장

- **시스템 설정 (ZEA_SETTING)**:
  - 설정 변경 이벤트 추가 가능
  - `setting_value` 변경 전후 비교 로직

- **회계연도 (ZEA_FISCAL_YEAR)**:
  - Action History: `SETASCURRENT`, `CLOSEFISCALYEAR`
  - `is_current` 변경 이력 추적

---

**문서 끝**
