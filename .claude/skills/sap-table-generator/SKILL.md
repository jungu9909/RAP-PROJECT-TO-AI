# SAP Table Generator Skill

## 목적

SAP ADT에서 인식 가능한 데이터베이스 테이블을 생성하는 스킬입니다. 테이블 생성 시 필요한 두 가지 파일(.tabl.asddls와 .tabl.xml)을 모두 생성합니다.

## 핵심 원칙

### 1. 테이블 생성 시 필수 파일

SAP ADT에서 테이블을 정상적으로 인식하려면 **반드시 두 파일**을 생성해야 합니다:

1. **DDL Source 파일** (`.tabl.asddls`)

   - CDS 스타일의 테이블 정의
   - 필드 정의 및 어노테이션 포함

2. **메타데이터 XML 파일** (`.tabl.xml`)
   - abapGit 형식의 Dictionary 메타데이터
   - DD02V, DD09L, DD03P_TABLE 구조 포함

⚠️ **중요**: `.tabl.asddls` 파일만 생성하면 ADT에서 테이블을 인식하지 못합니다!

### 2. Draft 테이블 정책

- ❌ Draft 테이블은 **수동으로 생성하지 않음**
- ✅ Active 테이블만 수동 생성
- ✅ Draft 테이블은 Behavior Definition에서 `with draft` 선언 시 SAP 시스템이 자동 생성

## 파일 구조

### DDL Source 파일 (.tabl.asddls)

```abap
@EndUserText.label : '테이블 설명'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table {table_name} {

  key client              : abap.clnt not null;
  key {key_field}         : {data_element} not null;
  {field_name}            : {data_element};

  // 관리 필드 (표준)
  created_by              : abp_creation_user;
  created_at              : abp_creation_tstmpl;
  last_changed_by         : abp_lastchange_user;
  last_changed_at         : abp_lastchange_tstmpl;
  local_last_changed_at   : abp_locinst_lastchange_tstmpl;

}
```

### 메타데이터 XML 파일 (.tabl.xml)

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_TABL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD02V>
    <TABNAME>{TABLE_NAME}</TABNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <TABCLASS>TRANSP</TABCLASS>
    <CLIDEP>X</CLIDEP>
    <DDTEXT>테이블 설명</DDTEXT>
    <MASTERLANG>E</MASTERLANG>
    <CONTFLAG>A</CONTFLAG>
    <EXCLASS>1</EXCLASS>
   </DD02V>
   <DD09L>
    <TABNAME>{TABLE_NAME}</TABNAME>
    <AS4LOCAL>A</AS4LOCAL>
    <TABKAT>0</TABKAT>
    <TABART>APPL0</TABART>
    <BUFALLOW>N</BUFALLOW>
   </DD09L>
   <DD03P_TABLE>
    <DD03P>
     <FIELDNAME>CLIENT</FIELDNAME>
     <KEYFLAG>X</KEYFLAG>
     <ADMINFIELD>0</ADMINFIELD>
     <INTTYPE>C</INTTYPE>
     <INTLEN>000006</INTLEN>
     <NOTNULL>X</NOTNULL>
     <DATATYPE>CLNT</DATATYPE>
     <LENG>000003</LENG>
     <MASK>  CLNT</MASK>
    </DD03P>
    <DD03P>
     <FIELDNAME>{FIELD_NAME}</FIELDNAME>
     <KEYFLAG>X</KEYFLAG>
     <ROLLNAME>{DATA_ELEMENT}</ROLLNAME>
     <ADMINFIELD>0</ADMINFIELD>
     <NOTNULL>X</NOTNULL>
     <COMPTYPE>E</COMPTYPE>
    </DD03P>
    <!-- 추가 필드들 -->
   </DD03P_TABLE>
  </asx:values>
 </asx:abap>
</abapGit>
```

## 필드 타입별 XML 구조

### 1. 키 필드 (Data Element 사용)

```xml
<DD03P>
 <FIELDNAME>CODE_ID</FIELDNAME>
 <KEYFLAG>X</KEYFLAG>
 <ROLLNAME>SYSUUID_X16</ROLLNAME>
 <ADMINFIELD>0</ADMINFIELD>
 <NOTNULL>X</NOTNULL>
 <COMPTYPE>E</COMPTYPE>
</DD03P>
```

### 2. 일반 필드 (Data Element 사용)

```xml
<DD03P>
 <FIELDNAME>CODE_GROUP</FIELDNAME>
 <ROLLNAME>ZE_CODE_GRP</ROLLNAME>
 <ADMINFIELD>0</ADMINFIELD>
 <NOTNULL>X</NOTNULL>
 <COMPTYPE>E</COMPTYPE>
</DD03P>
```

### 3. Built-in 타입 필드 (CHAR)

```xml
<DD03P>
 <FIELDNAME>FILE_NAME</FIELDNAME>
 <ADMINFIELD>0</ADMINFIELD>
 <INTTYPE>C</INTTYPE>
 <INTLEN>000510</INTLEN>
 <NOTNULL>X</NOTNULL>
 <DATATYPE>CHAR</DATATYPE>
 <LENG>000255</LENG>
 <MASK>  CHAR</MASK>
</DD03P>
```

### 4. String 타입 필드

```xml
<DD03P>
 <FIELDNAME>LOG_DETAIL</FIELDNAME>
 <ADMINFIELD>0</ADMINFIELD>
 <INTTYPE>g</INTTYPE>
 <DATATYPE>STRG</DATATYPE>
 <MASK>  STRG</MASK>
</DD03P>
```

### 5. Foreign Key 필드

```xml
<DD03P>
 <FIELDNAME>PARENT_CODE_ID</FIELDNAME>
 <ROLLNAME>SYSUUID_X16</ROLLNAME>
 <ADMINFIELD>0</ADMINFIELD>
 <COMPTYPE>E</COMPTYPE>
</DD03P>
```

## 명명 규칙

### 테이블 명명

- **Active 테이블**: `ZEA_{ENTITY}` (예: `ZEA_CODE`, `ZEA_SETTING`)
- **Draft 테이블**: `ZEA_{ENTITY}_D` (자동 생성, 수동 생성 금지)

### 필드 명명

- 소문자 + 언더스코어 사용: `code_id`, `code_group`, `is_active`
- 키 필드: `{entity}_id` (UUID 사용)
- 플래그: `is_{attribute}` (예: `is_active`, `is_system`)
- 관리 필드: 표준 이름 사용 (`created_by`, `created_at` 등)

## 표준 관리 필드

모든 트랜잭셔널 테이블에는 다음 관리 필드를 포함해야 합니다:

```abap
created_by              : abp_creation_user;
created_at              : abp_creation_tstmpl;
last_changed_by         : abp_lastchange_user;
last_changed_at         : abp_lastchange_tstmpl;
local_last_changed_at   : abp_locinst_lastchange_tstmpl;
```

## 사용 예시

### 예시 1: 공통코드 테이블 (ZEA_CODE)

**파일 1: zea_code.tabl.asddls**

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

**파일 2: zea_code.tabl.xml**

```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_TABL" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DD02V>
    <TABNAME>ZEA_CODE</TABNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <TABCLASS>TRANSP</TABCLASS>
    <CLIDEP>X</CLIDEP>
    <DDTEXT>공통코드</DDTEXT>
    <MASTERLANG>E</MASTERLANG>
    <CONTFLAG>A</CONTFLAG>
    <EXCLASS>1</EXCLASS>
   </DD02V>
   <DD09L>
    <TABNAME>ZEA_CODE</TABNAME>
    <AS4LOCAL>A</AS4LOCAL>
    <TABKAT>0</TABKAT>
    <TABART>APPL0</TABART>
    <BUFALLOW>N</BUFALLOW>
   </DD09L>
   <DD03P_TABLE>
    <DD03P>
     <FIELDNAME>CLIENT</FIELDNAME>
     <KEYFLAG>X</KEYFLAG>
     <ADMINFIELD>0</ADMINFIELD>
     <INTTYPE>C</INTTYPE>
     <INTLEN>000006</INTLEN>
     <NOTNULL>X</NOTNULL>
     <DATATYPE>CLNT</DATATYPE>
     <LENG>000003</LENG>
     <MASK>  CLNT</MASK>
    </DD03P>
    <DD03P>
     <FIELDNAME>CODE_ID</FIELDNAME>
     <KEYFLAG>X</KEYFLAG>
     <ROLLNAME>SYSUUID_X16</ROLLNAME>
     <ADMINFIELD>0</ADMINFIELD>
     <NOTNULL>X</NOTNULL>
     <COMPTYPE>E</COMPTYPE>
    </DD03P>
    <DD03P>
     <FIELDNAME>CODE_GROUP</FIELDNAME>
     <ROLLNAME>ZE_CODE_GRP</ROLLNAME>
     <ADMINFIELD>0</ADMINFIELD>
     <NOTNULL>X</NOTNULL>
     <COMPTYPE>E</COMPTYPE>
    </DD03P>
    <!-- 나머지 필드들 -->
   </DD03P_TABLE>
  </asx:values>
 </asx:abap>
</abapGit>
```

## 체크리스트

테이블 생성 시 다음 사항을 확인하세요:

- [ ] `.tabl.asddls` 파일 생성
- [ ] `.tabl.xml` 파일 생성
- [ ] 테이블 이름이 명명 규칙을 따름 (ZEA\_\*)
- [ ] CLIENT 필드가 첫 번째 키로 정의됨
- [ ] UUID 키 필드 정의 (sysuuid_x16)
- [ ] 필수 필드에 `not null` 지정
- [ ] 관리 필드 5개 포함
- [ ] Foreign Key가 있는 경우 올바르게 정의
- [ ] Draft 테이블은 생성하지 않음

## 주의사항

1. **Draft 테이블 생성 금지**

   - Draft 테이블은 Behavior Definition에서 자동 생성됨
   - 수동으로 생성하면 충돌 발생 가능

2. **XML 필드 순서**

   - CLIENT 필드가 항상 첫 번째
   - 키 필드들이 먼저 나열
   - 일반 필드들이 그 다음
   - 관리 필드들이 마지막

3. **INTLEN 계산**

   - CHAR 타입: LENG \* 2 (유니코드)
   - 예: CHAR(255) → INTLEN=000510

4. **필드명 대소문자**
   - ASDDLS: 소문자 (code_id)
   - XML: 대문자 (CODE_ID)

## 참고 자료

- 기존 테이블 예시: `ZEACCOUNTING/src/zea_core/zea_cmm/`
- 도메인/데이터 엘리먼트: `ZEACCOUNTING/src/zea_core/zea_dmo/`
- Design 문서: `.kiro/specs/budget/common-module-rap/design.md`
