---
name: SAP RAP Complete File Generator
description: Generate all required files for SAP RAP objects to be recognized by ADT (ABAP Development Tools). Creates CDS Views, Behavior Definitions, Service Definitions/Bindings with all necessary metadata files.
---

# SAP RAP Complete File Generator

## Purpose

ADT(ABAP Development Tools)에서 SAP RAP 객체를 완전히 인식하려면 소스 파일뿐만 아니라 여러 메타데이터 파일들이 필요합니다. 이 스킬은 모든 필수 파일을 생성합니다.

## 파일 구조 개요

SAP RAP 객체는 다음과 같은 파일 세트로 구성됩니다:

### 1. CDS View (Data Definition)
- `[name].ddls` - CDS 소스 코드
- `[name].ddls.xml` - 메타데이터 (abapGit 형식)
- `[name].ddls.asddls` - ADT 메타데이터
- `[name].ddls.baseinfo` - 의존성 정보 (JSON)

### 2. Metadata Extension
- `[name].ddlx` - Metadata Extension 소스 코드
- `[name].ddlx.xml` - 메타데이터 (abapGit 형식)
- `[name].ddlx.asddlxs` - ADT 메타데이터

### 3. Behavior Definition
- `[name].bdef` - Behavior Definition 소스 코드
- `[name].bdef.xml` - 메타데이터 (abapGit 형식)
- `[name].bdef.asbdef` - ADT 메타데이터

### 4. Access Control (DCLS)
- `[name].dcls` - Access Control 소스 코드
- `[name].dcls.xml` - 메타데이터 (abapGit 형식)
- `[name].dcls.asdcls` - ADT 메타데이터

### 5. Behavior Implementation (Class)
- `[name].clas.abap` - 클래스 소스 코드
- `[name].clas.xml` - 메타데이터 (abapGit 형식)
- `[name].clas.locals_imp.abap` - Local implementations (선택적)

### 6. Service Definition
- `[name].srvd` - Service Definition 소스 코드
- `[name].srvd.xml` - 메타데이터 (abapGit 형식)
- `[name].srvd.srvdsrv` - ADT 메타데이터

### 7. Service Binding
- `[name].srvb` - Service Binding 소스 코드
- `[name].srvb.xml` - 메타데이터 (abapGit 형식)

### 8. Additional Files
- `[name].nont.json` - Notation 정보
- `[name].ront.json` - Runtime notation 정보
- `[name].sco2.xml` - Service consumption 정보

## 파일 생성 템플릿

### 1. CDS View Files

#### 1.1 Root View DDLS XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DDLS" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DDLS>
    <DDLNAME>[VIEW_NAME]</DDLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DDTEXT>[Description]</DDTEXT>
    <SOURCE_TYPE>W</SOURCE_TYPE>
   </DDLS>
  </asx:values>
 </asx:abap>
</abapGit>
```

**SOURCE_TYPE 값:**
- `W` - Root View Entity
- `P` - Projection View (Consumption View)
- `V` - Basic View

#### 1.2 Consumption View DDLS XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DDLS" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DDLS>
    <DDLNAME>[VIEW_NAME]</DDLNAME>
    <DDLANGUAGE>E</DDLANGUAGE>
    <DDTEXT>Projection View for [ROOT_VIEW]</DDTEXT>
    <SOURCE_TYPE>P</SOURCE_TYPE>
   </DDLS>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 1.3 DDLS.BASEINFO (JSON)
```json
{
"BASEINFO":
{
"FROM":
[
"[TABLE_NAME]"
],
"ASSOCIATED":
[],
"BASE":
[],
"ANNO_REF":
[],
"SCALAR_FUNCTION":
[],
"VERSION":0,
"ANNOREF_EVALUATION_ERROR":""
}
}
```

**설명:**
- `FROM`: 데이터 소스 테이블/뷰 목록
- `ASSOCIATED`: 연관된 엔티티 목록
- `BASE`: 기본 뷰 목록
- `ANNO_REF`: 어노테이션 참조

#### 1.4 DDLS.ASDDLS
CDS 소스 코드와 동일한 내용이지만 ADT에서 생성한 어노테이션 포함

### 2. Metadata Extension Files

#### 2.1 DDLX XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DDLX" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DDLX>
    <METADATA>
     <NAME>[VIEW_NAME]</NAME>
     <DESCRIPTION>Metadata Extension for [VIEW_NAME]</DESCRIPTION>
     <MASTER_LANGUAGE>EN</MASTER_LANGUAGE>
    </METADATA>
   </DDLX>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 2.2 DDLX.ASDDLXS
Metadata Extension 소스 코드와 동일한 내용

### 3. Behavior Definition Files

#### 3.1 BDEF XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_BDEF" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <BDEF>
    <NAME>[VIEW_NAME]</NAME>
    <TYPE>BDEF/BDO</TYPE>
    <DESCRIPTION>Behavior Definition for [VIEW_NAME]</DESCRIPTION>
    <DESCRIPTION_TEXT_LIMIT>60</DESCRIPTION_TEXT_LIMIT>
    <LANGUAGE>EN</LANGUAGE>
    <LINKS>
     <item>
      <HREF>./[view_name_lower]/source/main/versions</HREF>
      <REL>http://www.sap.com/adt/relations/versions</REL>
      <TITLE>Historic versions</TITLE>
     </item>
     <item>
      <HREF>./[view_name_lower]/source/main</HREF>
      <REL>http://www.sap.com/adt/relations/source</REL>
      <TYPE>text/plain</TYPE>
      <TITLE>Source Content</TITLE>
     </item>
     <item>
      <HREF>./[view_name_lower]/source/main</HREF>
      <REL>http://www.sap.com/adt/relations/source</REL>
      <TYPE>text/html</TYPE>
      <TITLE>Source Content (HTML)</TITLE>
     </item>
    </LINKS>
    <MASTER_LANGUAGE>EN</MASTER_LANGUAGE>
    <ABAP_LANGU_VERSION>5</ABAP_LANGU_VERSION>
    <SOURCE_URI>./[view_name_lower]/source/main</SOURCE_URI>
    <SOURCE_TYPE>ABAP_SOURCE</SOURCE_TYPE>
    <SOURCE_FIXED_POINT_ARITHMETIC>true</SOURCE_FIXED_POINT_ARITHMETIC>
    <SOURCE_UNICODE_CHECKS_ACTIVE>true</SOURCE_UNICODE_CHECKS_ACTIVE>
   </BDEF>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 3.2 BDEF.ASBDEF
Behavior Definition 소스 코드와 동일한 내용

### 4. Access Control Files

#### 4.1 DCLS XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_DCLS" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <DCLS>
    <DCLNAME>[VIEW_NAME]</DCLNAME>
    <DCL_TYPE>ROLE</DCL_TYPE>
    <MASTERLANG>E</MASTERLANG>
    <LANGUAGE>E</LANGUAGE>
    <SHORT_TEXT>Access Control for [VIEW_NAME]</SHORT_TEXT>
    <ABAP_LANGUAGE_VERSION>5</ABAP_LANGUAGE_VERSION>
   </DCLS>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 4.2 DCLS.ASDCLS
Access Control 소스 코드와 동일한 내용

### 5. Behavior Implementation Class Files

#### 5.1 CLAS XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_CLAS" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <VSEOCLASS>
    <CLSNAME>[CLASS_NAME]</CLSNAME>
    <LANGU>E</LANGU>
    <DESCRIPT>Behavior Implementation for [VIEW_NAME]</DESCRIPT>
    <STATE>1</STATE>
    <CLSCCINCL>X</CLSCCINCL>
    <FIXPT>X</FIXPT>
    <UNICODE>X</UNICODE>
    <WITH_UNIT_TESTS>X</WITH_UNIT_TESTS>
   </VSEOCLASS>
  </asx:values>
 </asx:abap>
</abapGit>
```

### 6. Service Definition Files

#### 6.1 SRVD XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_SRVD" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <SRVD>
    <NAME>[SERVICE_NAME]</NAME>
    <TYPE>SRVD/SRV</TYPE>
    <DESCRIPTION>Service Definition for [VIEW_NAME]</DESCRIPTION>
    <LANGUAGE>EN</LANGUAGE>
    <MASTER_LANGUAGE>EN</MASTER_LANGUAGE>
    <SOURCE_URI>./[service_name_lower]/source/main</SOURCE_URI>
    <SOURCE_TYPE>ABAP_SOURCE</SOURCE_TYPE>
    <SOURCE_ORIGIN_DESCRIPTION>ABAP Development Tools</SOURCE_ORIGIN_DESCRIPTION>
    <SRVD_SOURCE_TYPE>S</SRVD_SOURCE_TYPE>
    <SRVD_SOURCE_TYPE_DESC>Definition</SRVD_SOURCE_TYPE_DESC>
   </SRVD>
  </asx:values>
 </asx:abap>
</abapGit>
```

#### 6.2 SRVD.SRVDSRV
Service Definition 소스 코드와 동일한 내용

### 7. Service Binding Files

#### 7.1 SRVB XML
```xml
<?xml version="1.0" encoding="utf-8"?>
<abapGit version="v1.0.0" serializer="LCL_OBJECT_SRVB" serializer_version="v1.0.0">
 <asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0">
  <asx:values>
   <SRVB>
    <METADATA>
     <NAME>[SERVICE_NAME]</NAME>
     <TYPE>SRVB/SVB</TYPE>
     <DESCRIPTION>Service Binding for [SERVICE_NAME]</DESCRIPTION>
     <LANGUAGE>EN</LANGUAGE>
     <MASTER_LANGUAGE>EN</MASTER_LANGUAGE>
     <ABAP_LANGU_VERSION>5</ABAP_LANGU_VERSION>
    </METADATA>
    <CONTENT>
     <BIND_TYPE_IMPL>
      <NAME>[SERVICE_NAME]</NAME>
     </BIND_TYPE_IMPL>
     <BIND_TYPE>ODATA</BIND_TYPE>
     <BIND_TYPE_VERSION>V4</BIND_TYPE_VERSION>
     <SERVICES>
      <item>
       <SERVICE_NAME>[SERVICE_NAME]</SERVICE_NAME>
       <SERVICE_CONTENT>
        <item>
         <SERVICE_VERSION>0001</SERVICE_VERSION>
         <RELEASE_STATE>NOT_RELEASED</RELEASE_STATE>
         <SRVD_REF>
          <URI>/sap/bc/adt/ddic/srvd/sources/[service_name_lower]</URI>
          <TYPE>SRVD/SRV</TYPE>
          <NAME>[SERVICE_NAME]</NAME>
         </SRVD_REF>
         <BIND_TYPE_DATA>
          <CONTENT>
           <ENCODING>base64</ENCODING>
          </CONTENT>
         </BIND_TYPE_DATA>
        </item>
       </SERVICE_CONTENT>
      </item>
     </SERVICES>
    </CONTENT>
    <CONTRACT>C1</CONTRACT>
    <RELEASE_SUPPORTED>true</RELEASE_SUPPORTED>
    <BINDING_CREATED>true</BINDING_CREATED>
   </SRVB>
  </asx:values>
 </asx:abap>
</abapGit>
```

**BIND_TYPE_VERSION 값:**
- `V2` - OData V2
- `V4` - OData V4

## 완전한 RAP 객체 생성 순서

### Root View (ZR_EACODE) 생성

1. `zr_eacode.ddls` - CDS 소스
2. `zr_eacode.ddls.xml` - 메타데이터
3. `zr_eacode.ddls.asddls` - ADT 메타데이터
4. `zr_eacode.ddls.baseinfo` - 의존성 정보
5. `zr_eacode.bdef` - Behavior Definition
6. `zr_eacode.bdef.xml` - Behavior 메타데이터
7. `zr_eacode.bdef.asbdef` - Behavior ADT 메타데이터
8. `zr_eacode.dcls` - Access Control
9. `zr_eacode.dcls.xml` - Access Control 메타데이터
10. `zr_eacode.dcls.asdcls` - Access Control ADT 메타데이터
11. `zbp_r_eacode000.clas.abap` - Behavior Implementation
12. `zbp_r_eacode000.clas.xml` - Class 메타데이터
13. `zbp_r_eacode000.clas.locals_imp.abap` - Local implementations

### Consumption View (ZC_EACODE) 생성

1. `zc_eacode.ddls` - CDS 소스
2. `zc_eacode.ddls.xml` - 메타데이터
3. `zc_eacode.ddls.asddls` - ADT 메타데이터
4. `zc_eacode.ddls.baseinfo` - 의존성 정보
5. `zc_eacode.ddlx` - Metadata Extension
6. `zc_eacode.ddlx.xml` - Metadata Extension 메타데이터
7. `zc_eacode.ddlx.asddlxs` - Metadata Extension ADT 메타데이터
8. `zc_eacode.bdef` - Projection Behavior
9. `zc_eacode.bdef.xml` - Behavior 메타데이터
10. `zc_eacode.bdef.asbdef` - Behavior ADT 메타데이터
11. `zc_eacode.dcls` - Access Control
12. `zc_eacode.dcls.xml` - Access Control 메타데이터
13. `zc_eacode.dcls.asdcls` - Access Control ADT 메타데이터
14. `zbp_c_eacode000.clas.abap` - Projection Behavior Implementation
15. `zbp_c_eacode000.clas.xml` - Class 메타데이터

### Service Definition & Binding 생성

1. `zui_code_o4.srvd` - Service Definition 소스
2. `zui_code_o4.srvd.xml` - Service Definition 메타데이터
3. `zui_code_o4.srvd.srvdsrv` - Service Definition ADT 메타데이터
4. `zui_code_o4.srvb` - Service Binding 소스
5. `zui_code_o4.srvb.xml` - Service Binding 메타데이터

## 파일 생성 체크리스트

### Root View 체크리스트
- [ ] .ddls 소스 파일
- [ ] .ddls.xml 메타데이터
- [ ] .ddls.asddls ADT 메타데이터
- [ ] .ddls.baseinfo 의존성 정보
- [ ] .bdef Behavior Definition
- [ ] .bdef.xml Behavior 메타데이터
- [ ] .bdef.asbdef Behavior ADT 메타데이터
- [ ] .dcls Access Control
- [ ] .dcls.xml Access Control 메타데이터
- [ ] .dcls.asdcls Access Control ADT 메타데이터
- [ ] .clas.abap Behavior Implementation
- [ ] .clas.xml Class 메타데이터
- [ ] .clas.locals_imp.abap Local implementations

### Consumption View 체크리스트
- [ ] .ddls 소스 파일
- [ ] .ddls.xml 메타데이터
- [ ] .ddls.asddls ADT 메타데이터
- [ ] .ddls.baseinfo 의존성 정보
- [ ] .ddlx Metadata Extension
- [ ] .ddlx.xml Metadata Extension 메타데이터
- [ ] .ddlx.asddlxs Metadata Extension ADT 메타데이터
- [ ] .bdef Projection Behavior
- [ ] .bdef.xml Behavior 메타데이터
- [ ] .bdef.asbdef Behavior ADT 메타데이터
- [ ] .dcls Access Control
- [ ] .dcls.xml Access Control 메타데이터
- [ ] .dcls.asdcls Access Control ADT 메타데이터
- [ ] .clas.abap Projection Behavior Implementation
- [ ] .clas.xml Class 메타데이터

### Service 체크리스트
- [ ] .srvd Service Definition 소스
- [ ] .srvd.xml Service Definition 메타데이터
- [ ] .srvd.srvdsrv Service Definition ADT 메타데이터
- [ ] .srvb Service Binding 소스
- [ ] .srvb.xml Service Binding 메타데이터

## 명명 규칙

### 파일명 규칙
- CDS View: 소문자 (예: `zr_eacode.ddls`)
- Behavior Pool: 대문자 + 숫자 (예: `ZBP_R_EACODE000`)
- Service: 대문자 (예: `ZUI_CODE_O4`)

### 객체명 규칙
- Root View: `ZR_[ENTITY]`
- Consumption View: `ZC_[ENTITY]`
- Behavior Pool (Root): `ZBP_R_[ENTITY]000`
- Behavior Pool (Consumption): `ZBP_C_[ENTITY]000`
- Service Definition: `ZUI_[ENTITY]_O4`
- Service Binding: `ZUI_[ENTITY]_O4`

## 사용 예시

### 예시 1: 완전한 Code 엔티티 생성

```
Entity: EACODE
Table: ZEA_CODE

생성할 파일:
1. Root View (ZR_EACODE): 13개 파일
2. Consumption View (ZC_EACODE): 15개 파일
3. Service (ZUI_CODE_O4): 5개 파일

총 33개 파일
```

### 예시 2: 간단한 Interface View만 생성

```
Entity: SPORT
Table: ZSPORT

생성할 파일:
1. Interface View (ZI_SPORT): 4개 파일
   - zi_sport.ddls
   - zi_sport.ddls.xml
   - zi_sport.ddls.asddls
   - zi_sport.ddls.baseinfo
```

## 중요 사항

1. **파일명은 항상 소문자**: ADT는 파일명을 소문자로 인식
2. **XML 인코딩**: 모든 XML 파일은 UTF-8 인코딩
3. **JSON 형식**: baseinfo 파일은 JSON 형식
4. **메타데이터 일관성**: 모든 메타데이터 파일의 이름과 설명이 일치해야 함
5. **의존성 순서**: Root View → Consumption View → Service 순서로 생성

## 다음 단계

이 스킬을 사용하여 파일을 생성한 후:
1. abapGit을 통해 SAP 시스템에 import
2. ADT에서 객체 활성화
3. Service Binding 게시
4. Fiori Elements 앱 생성
