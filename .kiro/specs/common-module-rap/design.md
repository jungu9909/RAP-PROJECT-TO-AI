# Design Document

## Overview

본 문서는 Common Module의 SAP RAP 구현을 위한 상세 설계를 정의합니다. 공통코드 관리, 시스템 설정, ValueHelp, 첨부파일 관리, 로그 관리 등의 기능을 SAP 표준 기능과 커스텀 구현을 조합하여 제공합니다.

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Fiori Elements UI                        │
│  (List Report, Object Page, Value Help Dialog)              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   OData V4 Service                          │
│  (Service Definition + Service Binding)                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                RAP Business Object Layer                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Consumption  │  │ Consumption  │  │ Consumption  │     │
│  │ View (ZC_*)  │  │ View (ZC_*)  │  │ View (ZC_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Root View    │  │ Root View    │  │ Root View    │     │
│  │ (ZR_*)       │  │ (ZR_*)       │  │ (ZR_*)       │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Interface    │  │ Interface    │  │ Interface    │     │
│  │ View (ZI_*)  │  │ View (ZI_*)  │  │ View (ZI_*)  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  Database Tables (ZEA_*)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Active Table │  │ Active Table │  │ Active Table │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Draft Table  │  │ Draft Table  │  │ Draft Table  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Package Structure

```
ZEA_DMO_CMM (Common Module Domain Objects)
├── Domains
│   ├── ZE_CODE_GRP (기존 활용)
│   ├── ZE_CODE_VAL (기존 활용)
│   ├── ZE_CODE_NM (기존 활용)
│   ├── ZE_STATUS (기존 활용)
│   ├── ZE_DISP_ORD (기존 활용)
│   ├── ZE_SETTING_KEY (신규)
│   ├── ZE_SETTING_VAL (신규)
│   ├── ZE_SETTING_TYPE (신규)
│   ├── ZE_LOG_LEVEL (신규)
│   ├── ZE_LOG_MODULE (신규)
│   └── ZE_FILE_TYPE (신규)
└── Data Elements
    ├── ZE_CODE_GRP (기존 활용)
    ├── ZE_CODE_VAL (기존 활용)
    ├── ZE_CODE_NM (기존 활용)
    ├── ZE_STATUS (기존 활용)
    ├── ZE_DISP_ORD (기존 활용)
    ├── ZE_SETTING_KEY (신규)
    ├── ZE_SETTING_VAL (신규)
    ├── ZE_SETTING_TYPE (신규)
    ├── ZE_LOG_LEVEL (신규)
    ├── ZE_LOG_MODULE (신규)
    └── ZE_FILE_TYPE (신규)

ZEA_CMM (Common Module)
├── Tables
│   ├── ZEA_CODE (공통코드)
│   ├── ZEA_CODE_D (공통코드 Draft)
│   ├── ZEA_SETTING (시스템 설정)
│   ├── ZEA_SETTING_D (시스템 설정 Draft)
│   ├── ZEA_FILE (첨부파일)
│   ├── ZEA_FILE_D (첨부파일 Draft)
│   ├── ZEA_LOG (로그)
│   └── ZEA_FISCAL_YEAR (회계연도)
├── CDS Views
│   ├── Interface Views (ZI_*)
│   ├── Root Views (ZR_*)
│   └── Consumption Views (ZC_*)
├── Behavior Definitions
│   ├── ZR_CODE
│   ├── ZR_SETTING
│   ├── ZR_FILE
│   └── ZR_FISCAL_YEAR
├── Behavior Implementations
│   ├── ZBP_R_CODE
│   ├── ZBP_R_SETTING
│   ├── ZBP_R_FILE
│   └── ZBP_R_FISCAL_YEAR
├── Service Definitions
│   └── ZUI_CMM_COMMON
└── Service Bindings
    └── ZUI_CMM_COMMON_O4
```

## Domain and Data Element Design

### 기존 도메인 활용 (zea_dmo 패키지)

| 도메인명      | 데이터 타입 | 길이 | 설명            | 용도                      |
| ------------- | ----------- | ---- | --------------- | ------------------------- |
| ZE_CODE_GRP   | CHAR        | 20   | 코드 그룹       | 공통코드 그룹 식별자      |
| ZE_CODE_VAL   | CHAR        | 20   | 코드 값         | 공통코드 값               |
| ZE_CODE_NM    | CHAR        | 100  | 코드 이름       | 공통코드 이름 (한글/영문) |
| ZE_CODE_TXT   | CHAR        | 200  | 코드 텍스트     | 공통코드 설명             |
| ZE_STATUS     | CHAR        | 1    | 상태            | 사용(Y)/미사용(N)         |
| ZE_DISP_ORD   | NUMC        | 3    | 표시 순서       | 정렬 순서 (001-999)       |
| ZE_DISP_ORD4  | NUMC        | 4    | 표시 순서 4자리 | 정렬 순서 (0001-9999)     |
| ZE_DESC       | CHAR        | 1000 | 설명            | 상세 설명                 |
| ZE_FLAG       | CHAR        | 1    | 플래그          | X/공백                    |
| ZE_YEAR       | NUMC        | 4    | 연도            | 회계연도 (YYYY)           |
| ZE_VALID_FROM | DATS        | 8    | 유효 시작일     | YYYYMMDD                  |
| ZE_VALID_TO   | DATS        | 8    | 유효 종료일     | YYYYMMDD                  |

### 신규 도메인 정의 (zea_dmo_cmm 패키지)

#### 1. ZE_SETTING_KEY (시스템 설정 키)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_KEY</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000050</LENG>
  <OUTPUTLEN>000050</OUTPUTLEN>
  <DDTEXT>System Setting Key</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 2. ZE_SETTING_VAL (시스템 설정 값)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_VAL</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000500</LENG>
  <OUTPUTLEN>000500</OUTPUTLEN>
  <DDTEXT>System Setting Value</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 3. ZE_SETTING_TYPE (시스템 설정 타입)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>System Setting Type</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>STRING</DOMVALUE_L>
    <DDTEXT>문자열</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>NUMBER</DOMVALUE_L>
    <DDTEXT>숫자</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>BOOLEAN</DOMVALUE_L>
    <DDTEXT>불린</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_SETTING_TYPE</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>JSON</DOMVALUE_L>
    <DDTEXT>JSON</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 4. ZE_LOG_LEVEL (로그 레벨)

```xml
<DD01V>
  <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000005</LENG>
  <OUTPUTLEN>000005</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>Log Level</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>ERROR</DOMVALUE_L>
    <DDTEXT>오류</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>WARN</DOMVALUE_L>
    <DDTEXT>경고</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>INFO</DOMVALUE_L>
    <DDTEXT>정보</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_LOG_LEVEL</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DEBUG</DOMVALUE_L>
    <DDTEXT>디버그</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 5. ZE_LOG_MODULE (로그 모듈)

```xml
<DD01V>
  <DOMNAME>ZE_LOG_MODULE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000020</LENG>
  <OUTPUTLEN>000020</OUTPUTLEN>
  <DDTEXT>Log Module Name</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 6. ZE_FILE_TYPE (파일 타입)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_TYPE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>File Type</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>PDF</DOMVALUE_L>
    <DDTEXT>PDF</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DOC</DOMVALUE_L>
    <DDTEXT>Word</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>DOCX</DOMVALUE_L>
    <DDTEXT>Word (DOCX)</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0004</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>XLS</DOMVALUE_L>
    <DDTEXT>Excel</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0005</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>XLSX</DOMVALUE_L>
    <DDTEXT>Excel (XLSX)</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0006</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>JPG</DOMVALUE_L>
    <DDTEXT>JPEG Image</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FILE_TYPE</DOMNAME>
    <VALPOS>0007</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>PNG</DOMVALUE_L>
    <DDTEXT>PNG Image</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

#### 7. ZE_SETTING_CATE (시스템 설정 카테고리)

```xml
<DD01V>
  <DOMNAME>ZE_SETTING_CATE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000020</LENG>
  <OUTPUTLEN>000020</OUTPUTLEN>
  <DDTEXT>Setting Category</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 8. ZE_FILE_SIZE (파일 크기)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_SIZE</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>INT8</DATATYPE>
  <LENG>000019</LENG>
  <OUTPUTLEN>000019</OUTPUTLEN>
  <DDTEXT>File Size (Bytes)</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 9. ZE_FILE_PATH (파일 경로)

```xml
<DD01V>
  <DOMNAME>ZE_FILE_PATH</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000255</LENG>
  <OUTPUTLEN>000255</OUTPUTLEN>
  <DDTEXT>File Path</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
```

#### 10. ZE_FISCAL_STATUS (회계연도 상태)

```xml
<DD01V>
  <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DATATYPE>CHAR</DATATYPE>
  <LENG>000010</LENG>
  <OUTPUTLEN>000010</OUTPUTLEN>
  <VALEXI>X</VALEXI>
  <DDTEXT>Fiscal Year Status</DDTEXT>
  <DOMMASTER>E</DOMMASTER>
</DD01V>
<DD07V_TAB>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0001</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>OPEN</DOMVALUE_L>
    <DDTEXT>개방</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0002</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>CLOSED</DOMVALUE_L>
    <DDTEXT>마감</DDTEXT>
  </DD07V>
  <DD07V>
    <DOMNAME>ZE_FISCAL_STATUS</DOMNAME>
    <VALPOS>0003</VALPOS>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DOMVALUE_L>CURRENT</DOMVALUE_L>
    <DDTEXT>현재</DDTEXT>
  </DD07V>
</DD07V_TAB>
```

### 데이터 엘리먼트 정의

모든 도메인에 대응하는 데이터 엘리먼트를 생성합니다. 데이터 엘리먼트는 도메인과 동일한 이름을 사용하며, 필드 레이블(SCRTEXT_S/M/L)을 한글로 정의합니다.

예시 (ZE_SETTING_KEY):

```xml
<DD04V>
  <ROLLNAME>ZE_SETTING_KEY</ROLLNAME>
  <DDLANGUAGE>E</DDLANGUAGE>
  <DOMNAME>ZE_SETTING_KEY</DOMNAME>
  <HEADLEN>55</HEADLEN>
  <SCRLEN1>10</SCRLEN1>
  <SCRLEN2>20</SCRLEN2>
  <SCRLEN3>40</SCRLEN3>
  <DDTEXT>시스템 설정 키</DDTEXT>
  <REPTEXT>설정 키</REPTEXT>
  <SCRTEXT_S>설정키</SCRTEXT_S>
  <SCRTEXT_M>시스템 설정 키</SCRTEXT_M>
  <SCRTEXT_L>시스템 설정 키</SCRTEXT_L>
  <DTELMASTER>E</DTELMASTER>
  <REFKIND>D</REFKIND>
  <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
</DD04V>
```

## Database Tables

### 1. ZEA_CODE (공통코드)

공통코드 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                      |
| --------------------- | ----------------------------- | --- | ---- | ------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                |
| code_id               | sysuuid_x16                   | X   | X    | 코드 ID (UUID)            |
| code_group            | ze_code_grp                   |     | X    | 코드 그룹                 |
| code_value            | ze_code_val                   |     | X    | 코드 값                   |
| code_name_ko          | ze_code_nm                    |     | X    | 코드 이름 (한글)          |
| code_name_en          | ze_code_nm                    |     |      | 코드 이름 (영문)          |
| code_desc             | ze_code_txt                   |     |      | 코드 설명                 |
| parent_code_id        | sysuuid_x16                   |     |      | 상위 코드 ID              |
| sort_order            | ze_disp_ord                   |     |      | 정렬 순서                 |
| is_system             | ze_flag                       |     |      | 시스템 코드 여부 (X/공백) |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)           |
| created_by            | abp_creation_user             |     | X    | 생성자                    |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                  |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자               |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시             |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시        |

#### DDL 정의

```abap
@EndUserText.label : '공통코드'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_code {

  key client              : abap.clnt not null;
  key code_id             : sysuuid_x16 not null;
  code_group              : ze_code_grp not null;
  code_value              : ze_code_val not null;
  code_name_ko            : ze_code_nm not null;
  code_name_en            : ze_code_nm;
  code_desc               : ze_code_txt;
  @AbapCatalog.foreignKey.screenCheck : false
  parent_code_id          : sysuuid_x16
    with foreign key [0..*,0..1] zea_code
      where client = zea_code.client
        and code_id = zea_code.parent_code_id;
  sort_order              : ze_disp_ord;
  is_system               : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 2. ZEA_CODE_D (공통코드 Draft)

공통코드 Draft 테이블 (Managed Draft 지원)

```abap
@EndUserText.label : '공통코드 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_code_d {

  key client              : abap.clnt not null;
  key code_id             : sysuuid_x16 not null;
  code_group              : ze_code_grp;
  code_value              : ze_code_val;
  code_name_ko            : ze_code_nm;
  code_name_en            : ze_code_nm;
  code_desc               : ze_code_txt;
  parent_code_id          : sysuuid_x16;
  sort_order              : ze_disp_ord;
  is_system               : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 3. ZEA_SETTING (시스템 설정)

시스템 전역 설정 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                                   |
| --------------------- | ----------------------------- | --- | ---- | -------------------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                             |
| setting_id            | sysuuid_x16                   | X   | X    | 설정 ID (UUID)                         |
| setting_key           | ze_setting_key                |     | X    | 설정 키                                |
| setting_value         | ze_setting_val                |     | X    | 설정 값                                |
| setting_type          | ze_setting_type               |     | X    | 설정 타입 (STRING/NUMBER/BOOLEAN/JSON) |
| setting_category      | ze_setting_cate               |     |      | 설정 카테고리                          |
| setting_desc          | ze_desc                       |     |      | 설정 설명                              |
| is_editable           | ze_flag                       |     |      | 편집 가능 여부 (X/공백)                |
| is_public             | ze_flag                       |     |      | 공개 여부 (X/공백)                     |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)                        |
| created_by            | abp_creation_user             |     | X    | 생성자                                 |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                               |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                            |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시                          |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시                     |

#### DDL 정의

```abap
@EndUserText.label : '시스템 설정'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_setting {

  key client              : abap.clnt not null;
  key setting_id          : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'SETTING_KEY_UNIQUE'
  setting_key             : ze_setting_key not null;
  setting_value           : ze_setting_val not null;
  setting_type            : ze_setting_type not null;
  setting_category        : ze_setting_cate;
  setting_desc            : ze_desc;
  is_editable             : ze_flag;
  is_public               : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 4. ZEA_SETTING_D (시스템 설정 Draft)

```abap
@EndUserText.label : '시스템 설정 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_setting_d {

  key client              : abap.clnt not null;
  key setting_id          : sysuuid_x16 not null;
  setting_key             : ze_setting_key;
  setting_value           : ze_setting_val;
  setting_type            : ze_setting_type;
  setting_category        : ze_setting_cate;
  setting_desc            : ze_desc;
  is_editable             : ze_flag;
  is_public               : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 5. ZEA_FILE (첨부파일)

첨부파일 메타데이터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                       |
| --------------------- | ----------------------------- | --- | ---- | -------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                 |
| file_id               | sysuuid_x16                   | X   | X    | 파일 ID (UUID)             |
| file_name             | abap.char(255)                |     | X    | 파일명                     |
| file_type             | ze_file_type                  |     | X    | 파일 타입 (PDF/DOC/XLS 등) |
| file_size             | ze_file_size                  |     | X    | 파일 크기 (Bytes)          |
| file_path             | ze_file_path                  |     | X    | 파일 경로 (Storage)        |
| mime_type             | abap.char(100)                |     |      | MIME 타입                  |
| entity_type           | abap.char(30)                 |     |      | 연결 엔티티 타입           |
| entity_id             | sysuuid_x16                   |     |      | 연결 엔티티 ID             |
| version               | ze_version                    |     |      | 파일 버전                  |
| is_virus_scanned      | ze_flag                       |     |      | 바이러스 스캔 여부         |
| is_active             | ze_status                     |     | X    | 사용 여부 (Y/N)            |
| created_by            | abp_creation_user             |     | X    | 생성자                     |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                   |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시              |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시         |

#### DDL 정의

```abap
@EndUserText.label : '첨부파일'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_file {

  key client              : abap.clnt not null;
  key file_id             : sysuuid_x16 not null;
  file_name               : abap.char(255) not null;
  file_type               : ze_file_type not null;
  file_size               : ze_file_size not null;
  file_path               : ze_file_path not null;
  mime_type               : abap.char(100);
  entity_type             : abap.char(30);
  entity_id               : sysuuid_x16;
  version                 : ze_version;
  is_virus_scanned        : ze_flag;
  is_active               : ze_status not null;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 6. ZEA_FILE_D (첨부파일 Draft)

```abap
@EndUserText.label : '첨부파일 Draft'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_file_d {

  key client              : abap.clnt not null;
  key file_id             : sysuuid_x16 not null;
  file_name               : abap.char(255);
  file_type               : ze_file_type;
  file_size               : ze_file_size;
  file_path               : ze_file_path;
  mime_type               : abap.char(100);
  entity_type             : abap.char(30);
  entity_id               : sysuuid_x16;
  version                 : ze_version;
  is_virus_scanned        : ze_flag;
  is_active               : ze_status;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;
  "%admin"                : include sych_bdl_draft_admin_inc;

}
```

### 7. ZEA_LOG (로그)

시스템 로그 테이블 (읽기 전용)

#### 필드 정의

| 필드명      | 데이터 엘리먼트     | 키  | 필수 | 설명                              |
| ----------- | ------------------- | --- | ---- | --------------------------------- |
| client      | abap.clnt           | X   | X    | 클라이언트                        |
| log_id      | sysuuid_x16         | X   | X    | 로그 ID (UUID)                    |
| log_level   | ze_log_level        |     | X    | 로그 레벨 (ERROR/WARN/INFO/DEBUG) |
| log_module  | ze_log_module       |     | X    | 모듈명                            |
| log_message | abap.char(500)      |     | X    | 로그 메시지                       |
| log_detail  | abap.string(0)      |     |      | 로그 상세 (JSON)                  |
| user_id     | syuname             |     |      | 사용자 ID                         |
| created_at  | abp_creation_tstmpl |     | X    | 생성일시                          |

#### DDL 정의

```abap
@EndUserText.label : '시스템 로그'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #DISPLAY_ONLY
define table zea_log {

  key client              : abap.clnt not null;
  key log_id              : sysuuid_x16 not null;
  log_level               : ze_log_level not null;
  log_module              : ze_log_module not null;
  log_message             : abap.char(500) not null;
  log_detail              : abap.string(0);
  user_id                 : syuname;
  created_at              : abp_creation_tstmpl not null;

}
```

### 8. ZEA_FISCAL_YEAR (회계연도)

회계연도 마스터 테이블

#### 필드 정의

| 필드명                | 데이터 엘리먼트               | 키  | 필수 | 설명                       |
| --------------------- | ----------------------------- | --- | ---- | -------------------------- |
| client                | abap.clnt                     | X   | X    | 클라이언트                 |
| fiscal_year_id        | sysuuid_x16                   | X   | X    | 회계연도 ID (UUID)         |
| fiscal_year           | ze_year                       |     | X    | 회계연도 (YYYY)            |
| start_date            | ze_valid_from                 |     | X    | 시작일                     |
| end_date              | ze_valid_to                   |     | X    | 종료일                     |
| fiscal_status         | ze_fiscal_status              |     | X    | 상태 (OPEN/CLOSED/CURRENT) |
| is_current            | ze_flag                       |     |      | 현재 회계연도 여부         |
| description           | ze_desc                       |     |      | 설명                       |
| created_by            | abp_creation_user             |     | X    | 생성자                     |
| created_at            | abp_creation_tstmpl           |     | X    | 생성일시                   |
| last_changed_by       | abp_lastchange_user           |     | X    | 최종 변경자                |
| last_changed_at       | abp_lastchange_tstmpl         |     | X    | 최종 변경일시              |
| local_last_changed_at | abp_locinst_lastchange_tstmpl |     | X    | 로컬 최종 변경일시         |

#### DDL 정의

```abap
@EndUserText.label : '회계연도'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zea_fiscal_year {

  key client              : abap.clnt not null;
  key fiscal_year_id      : sysuuid_x16 not null;
  @AbapCatalog.uniqueKey : 'FISCAL_YEAR_UNIQUE'
  fiscal_year             : ze_year not null;
  start_date              : ze_valid_from not null;
  end_date                : ze_valid_to not null;
  fiscal_status           : ze_fiscal_status not null;
  is_current              : ze_flag;
  description             : ze_desc;
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

## CDS Views Design

### 공통코드 (Common Code)

#### ZI_CODE (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_CODE
  as select from zea_code
{
  key code_id               as CodeId,              // 코드 ID
      code_group            as CodeGroup,           // 코드 그룹
      code_value            as CodeValue,           // 코드 값
      code_name_ko          as CodeNameKo,          // 코드 이름 (한글)
      code_name_en          as CodeNameEn,          // 코드 이름 (영문)
      code_desc             as CodeDesc,            // 코드 설명
      parent_code_id        as ParentCodeId,        // 상위 코드 ID
      sort_order            as SortOrder,           // 정렬 순서
      is_system             as IsSystem,            // 시스템 코드 여부
      is_active             as IsActive,            // 사용 여부

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,           // 생성자
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,           // 생성일시
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,       // 최종 변경자
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,       // 최종 변경일시
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt   // 로컬 최종 변경일시
}
```

#### ZR_CODE (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_CODE
  as select from ZI_CODE
  association [0..1] to ZR_CODE as _ParentCode on $projection.ParentCodeId = _ParentCode.CodeId
{
  key CodeId,
      CodeGroup,
      CodeValue,
      CodeNameKo,
      CodeNameEn,
      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // 연관관계
      _ParentCode
}
```

#### ZC_CODE (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_CODE
  provider contract transactional_query
  as projection on ZR_CODE
{
  key CodeId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeGroup,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeValue,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      CodeNameKo,
      CodeNameEn,
      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // 연관관계
      _ParentCode : redirected to ZC_CODE
}
```

### 시스템 설정 (System Setting)

#### ZI_SETTING (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 인터페이스 뷰'
define view entity ZI_SETTING
  as select from zea_setting
{
  key setting_id            as SettingId,           // 설정 ID
      setting_key           as SettingKey,          // 설정 키
      setting_value         as SettingValue,        // 설정 값
      setting_type          as SettingType,         // 설정 타입
      setting_category      as SettingCategory,     // 설정 카테고리
      setting_desc          as SettingDesc,         // 설정 설명
      is_editable           as IsEditable,          // 편집 가능 여부
      is_public             as IsPublic,            // 공개 여부
      is_active             as IsActive,            // 사용 여부

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_SETTING (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_SETTING
  as select from ZI_SETTING
{
  key SettingId,
      SettingKey,
      SettingValue,
      SettingType,
      SettingCategory,
      SettingDesc,
      IsEditable,
      IsPublic,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

#### ZC_SETTING (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_SETTING
  provider contract transactional_query
  as projection on ZR_SETTING
{
  key SettingId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      SettingKey,
      SettingValue,
      SettingType,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      SettingCategory,
      SettingDesc,
      IsEditable,
      IsPublic,
      IsActive,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

### 회계연도 (Fiscal Year)

#### ZI_FISCAL_YEAR (Interface View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 인터페이스 뷰'
define view entity ZI_FISCAL_YEAR
  as select from zea_fiscal_year
{
  key fiscal_year_id        as FiscalYearId,       // 회계연도 ID
      fiscal_year           as FiscalYear,         // 회계연도
      start_date            as StartDate,          // 시작일
      end_date              as EndDate,            // 종료일
      fiscal_status         as FiscalStatus,       // 상태
      is_current            as IsCurrent,          // 현재 회계연도 여부
      description           as Description,        // 설명

      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by       as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt
}
```

#### ZR_FISCAL_YEAR (Root View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 루트 뷰'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZR_FISCAL_YEAR
  as select from ZI_FISCAL_YEAR
{
  key FiscalYearId,
      FiscalYear,
      StartDate,
      EndDate,
      FiscalStatus,
      IsCurrent,
      Description,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

#### ZC_FISCAL_YEAR (Consumption View)

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 - 소비 뷰'
@Metadata.allowExtensions: true
@Search.searchable: true
define root view entity ZC_FISCAL_YEAR
  provider contract transactional_query
  as projection on ZR_FISCAL_YEAR
{
  key FiscalYearId,
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      FiscalYear,
      StartDate,
      EndDate,
      FiscalStatus,
      IsCurrent,
      Description,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt
}
```

## Behavior Definitions

### ZR_CODE (공통코드 Behavior)

```abap
managed implementation in class zbp_r_code unique;
strict ( 2 );
with draft;

define behavior for ZR_CODE alias Code
persistent table zea_code
draft table zea_code_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) CodeId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) CodeGroup, CodeValue, CodeNameKo, IsActive;

  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }
  validation validateParentCode on save { field ParentCodeId; }
  validation validateSystemCode on save { field IsSystem; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateCode on save { field CodeGroup, CodeValue; }

  action ( features : instance ) setActive result [1] $self;
  action ( features : instance ) setInactive result [1] $self;

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_code
  {
    CodeId = code_id;
    CodeGroup = code_group;
    CodeValue = code_value;
    CodeNameKo = code_name_ko;
    CodeNameEn = code_name_en;
    CodeDesc = code_desc;
    ParentCodeId = parent_code_id;
    SortOrder = sort_order;
    IsSystem = is_system;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### ZR_SETTING (시스템 설정 Behavior)

```abap
managed implementation in class zbp_r_setting unique;
strict ( 2 );
with draft;

define behavior for ZR_SETTING alias Setting
persistent table zea_setting
draft table zea_setting_d
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) SettingId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) SettingKey, SettingValue, SettingType, IsActive;

  validation validateSettingKey on save { field SettingKey; }
  validation validateSettingValue on save { field SettingValue, SettingType; }
  validation validateEditableFlag on save { field IsEditable; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateKey on save { field SettingKey; }

  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare;

  mapping for zea_setting
  {
    SettingId = setting_id;
    SettingKey = setting_key;
    SettingValue = setting_value;
    SettingType = setting_type;
    SettingCategory = setting_category;
    SettingDesc = setting_desc;
    IsEditable = is_editable;
    IsPublic = is_public;
    IsActive = is_active;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

### ZR_FISCAL_YEAR (회계연도 Behavior)

```abap
managed implementation in class zbp_r_fiscal_year unique;
strict ( 2 );

define behavior for ZR_FISCAL_YEAR alias FiscalYear
persistent table zea_fiscal_year
lock master total etag LastChangedAt
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( readonly ) FiscalYearId;
  field ( readonly ) CreatedBy, CreatedAt, LastChangedBy, LastChangedAt, LocalLastChangedAt;
  field ( mandatory ) FiscalYear, StartDate, EndDate, FiscalStatus;

  validation validateFiscalYear on save { field FiscalYear; }
  validation validateDateRange on save { field StartDate, EndDate; }
  validation validateCurrentYear on save { field IsCurrent; }

  determination setDefaultValues on modify { create; }
  determination checkDuplicateYear on save { field FiscalYear; }
  determination updateCurrentYear on save { field IsCurrent; }

  action ( features : instance ) setAsCurrent result [1] $self;
  action ( features : instance ) closeFiscalYear result [1] $self;

  mapping for zea_fiscal_year
  {
    FiscalYearId = fiscal_year_id;
    FiscalYear = fiscal_year;
    StartDate = start_date;
    EndDate = end_date;
    FiscalStatus = fiscal_status;
    IsCurrent = is_current;
    Description = description;
    CreatedBy = created_by;
    CreatedAt = created_at;
    LastChangedBy = last_changed_by;
    LastChangedAt = last_changed_at;
    LocalLastChangedAt = local_last_changed_at;
  }
}
```

## Service Definitions

### ZUI_CMM_COMMON (공통 모듈 서비스)

```abap
@EndUserText.label: '공통 모듈 서비스'
define service ZUI_CMM_COMMON {
  expose ZC_CODE as Code;
  expose ZC_SETTING as Setting;
  expose ZC_FISCAL_YEAR as FiscalYear;
}
```

## Service Binding

- **Service Binding Name**: ZUI_CMM_COMMON_O4
- **Binding Type**: OData V4 - UI
- **Service Definition**: ZUI_CMM_COMMON

## UI Annotations

### ZC_CODE Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '공통코드',
    typeNamePlural: '공통코드 목록',
    title: { type: #STANDARD, value: 'CodeNameKo' }
  }
}
annotate view ZC_CODE with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ],
    selectionField: [ { position: 10 } ]
  }
  CodeGroup;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  CodeValue;

  @UI: {
    lineItem: [ { position: 30, importance: #HIGH } ],
    identification: [ { position: 30 } ]
  }
  CodeNameKo;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ]
  }
  CodeNameEn;

  @UI: {
    identification: [ { position: 50 } ]
  }
  CodeDesc;

  @UI: {
    lineItem: [ { position: 50 } ],
    identification: [ { position: 60 } ]
  }
  SortOrder;

  @UI: {
    lineItem: [ { position: 60, importance: #HIGH } ],
    identification: [ { position: 70 } ],
    selectionField: [ { position: 20 } ]
  }
  IsActive;
}
```

### ZC_SETTING Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '시스템 설정',
    typeNamePlural: '시스템 설정 목록',
    title: { type: #STANDARD, value: 'SettingKey' }
  }
}
annotate view ZC_SETTING with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ]
  }
  SettingKey;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  SettingValue;

  @UI: {
    lineItem: [ { position: 30 } ],
    identification: [ { position: 30 } ],
    selectionField: [ { position: 10 } ]
  }
  SettingType;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ],
    selectionField: [ { position: 20 } ]
  }
  SettingCategory;

  @UI: {
    identification: [ { position: 50 } ]
  }
  SettingDesc;

  @UI: {
    lineItem: [ { position: 50, importance: #HIGH } ],
    identification: [ { position: 60 } ],
    selectionField: [ { position: 30 } ]
  }
  IsActive;
}
```

### ZC_FISCAL_YEAR Metadata Extension

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '회계연도',
    typeNamePlural: '회계연도 목록',
    title: { type: #STANDARD, value: 'FiscalYear' }
  }
}
annotate view ZC_FISCAL_YEAR with
{
  @UI.facet: [
    {
      id: 'GeneralInfo',
      purpose: #STANDARD,
      type: #IDENTIFICATION_REFERENCE,
      label: '기본 정보',
      position: 10
    }
  ]

  @UI: {
    lineItem: [ { position: 10, importance: #HIGH } ],
    identification: [ { position: 10 } ],
    selectionField: [ { position: 10 } ]
  }
  FiscalYear;

  @UI: {
    lineItem: [ { position: 20, importance: #HIGH } ],
    identification: [ { position: 20 } ]
  }
  StartDate;

  @UI: {
    lineItem: [ { position: 30, importance: #HIGH } ],
    identification: [ { position: 30 } ]
  }
  EndDate;

  @UI: {
    lineItem: [ { position: 40 } ],
    identification: [ { position: 40 } ],
    selectionField: [ { position: 20 } ]
  }
  FiscalStatus;

  @UI: {
    lineItem: [ { position: 50, importance: #HIGH } ],
    identification: [ { position: 50 } ]
  }
  IsCurrent;

  @UI: {
    identification: [ { position: 60 } ]
  }
  Description;
}
```

## Error Handling

### 에러 메시지 클래스

- **Message Class**: ZCM_COMMON
- **Message Numbers**:
  - 001: 코드 그룹이 유효하지 않습니다
  - 002: 코드 값이 중복되었습니다
  - 003: 시스템 코드는 삭제할 수 없습니다
  - 004: 하위 코드가 존재하여 삭제할 수 없습니다
  - 005: 설정 키가 중복되었습니다
  - 006: 설정 값이 유효하지 않습니다
  - 007: 편집 불가능한 설정입니다
  - 008: 회계연도가 중복되었습니다
  - 009: 종료일이 시작일보다 이전입니다
  - 010: 이미 현재 회계연도가 존재합니다

## Testing Strategy

### 단위 테스트

- ABAP Unit Test를 사용하여 Behavior Implementation 클래스 테스트
- Validation 로직 테스트
- Determination 로직 테스트
- Action 로직 테스트

### 통합 테스트

- Fiori Elements Preview를 사용한 UI 테스트
- OData Service 테스트 (Postman 또는 SAP Gateway Client)
- Draft 기능 테스트

## Performance Optimization

### 인덱스 정의

- ZEA_CODE: (code_group, code_value) 복합 인덱스
- ZEA_SETTING: (setting_key) 유니크 인덱스
- ZEA_FISCAL_YEAR: (fiscal_year) 유니크 인덱스
- ZEA_LOG: (created_at) 인덱스 (로그 조회 성능 향상)

### 캐싱 전략

- 공통코드: Application Server 메모리 캐싱 (5분 TTL)
- 시스템 설정: Shared Memory 캐싱 (변경 시 무효화)
- 회계연도: Application Server 메모리 캐싱 (1일 TTL)

## Security Considerations

### 권한 객체

- **ZEA_CODE**: S_TABU_DIS (테이블 유지보수 권한)
- **ZEA_SETTING**: 커스텀 권한 객체 ZEA_SETTING (관리자만 접근)
- **ZEA_LOG**: 읽기 전용 (S_TABU_DIS 읽기 권한)

### 데이터 보안

- 민감한 설정 값은 암호화 저장 (is_public=false)
- 로그 데이터는 90일 후 자동 아카이브
- 개인정보 포함 로그는 자동 마스킹

## Integration Points

### SAP 표준 기능 연동

- **GOS (Generic Object Services)**: 첨부파일 관리 (선택적 구현)
- **BAL (Business Application Log)**: 애플리케이션 로그 (선택적 구현)
- **Background Job**: 로그 아카이브 배치 작업

### 다른 모듈과의 연동

- 모든 모듈에서 공통코드 조회 API 사용
- 모든 모듈에서 시스템 설정 조회 API 사용
- 모든 모듈에서 회계연도 정보 조회 API 사용
