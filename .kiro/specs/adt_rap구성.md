ADT(ABAP Development Tools, Eclipse 기반)에서 **SAP RAP(Restful ABAP Programming Model)** 프로그램을 개발할 때는 오브젝트 유형(예: Business Object 단위, Table 단위, CDS 단위, Behavior 단위 등)에 따라 생성되는 파일이 명확히 구분돼.

---

## [개요]

- 문서명: SAP RAP 오브젝트별 필수 파일 구성 정리
- 작성일: 2025-10-21
- 작성자: 송영근
- 내용: ADT에서 RAP 프로젝트 구성 시 오브젝트별로 생성되는 주요 파일(CDS View, Behavior Definition/Implementation, Service Definition/Binding 등)을 단계별로 정리.

---

## ※ 1. 기본 구조 개요

SAP RAP은 크게 **BO 구조 (Business Object Structure)** 를 기준으로 아래 세 그룹의 오브젝트를 가진다:

| 구분             | 주요 오브젝트                                | 역할 요약                                          |
| ---------------- | -------------------------------------------- | -------------------------------------------------- |
| 데이터 정의 계층 | Table, Interface CDS, Projection CDS         | DB Table과 Entity 구조 정의                        |
| 비헤이비어 계층  | Behavior Definition, Behavior Implementation | Create/Update/Delete/Draft 등 트랜잭션 로직 정의   |
| 서비스 계층      | Service Definition, Service Binding          | 외부로 노출(API/Fiori App)할 Entity 정의 및 바인딩 |

---

## ※ 2. 오브젝트별 생성 파일 목록

### (1) **테이블 및 기본 데이터 정의**

| 파일 종류                 | 파일명 예시        | 설명                                |
| ------------------------- | ------------------ | ----------------------------------- |
| Database Table            | `ZEA_CUSTOMER`     | 기본 저장 테이블                    |
| Text Table (Optional)     | `ZEA_CUSTOMER_T`   | 다국어 텍스트 관리용                |
| Metadata Table (Optional) | `ZEA_CUSTOMER_HIS` | 변경 이력 관리용                    |
| DDIC Structure            | `ZEA_CUSTOMER_S`   | View, Behavior에서 공통 구조로 사용 |

---

### (2) **Interface CDS View (Root Entity)**

| 파일 종류                         | 파일명 예시          | 설명                                         |
| --------------------------------- | -------------------- | -------------------------------------------- |
| Interface View (Root)             | `ZC_CUSTOMER_I`      | BO의 핵심 Entity 정의, Key 및 필드 지정      |
| Interface View (Child/Sub-Entity) | `ZC_CUSTOMER_ADDR_I` | 하위 엔티티 정의 (Composition 포함 가능)     |
| Metadata Extension (Optional)     | `ZC_CUSTOMER_I.MDE`  | UI Annotation 분리 시 사용 (@UI, @Search 등) |

---

### (3) **Projection CDS View**

| 파일 종류               | 파일명 예시          | 설명                                                     |
| ----------------------- | -------------------- | -------------------------------------------------------- |
| Projection View (Root)  | `ZC_CUSTOMER_P`      | 실제 서비스에 노출되는 Projection (필드 제한, Join 가능) |
| Projection View (Child) | `ZC_CUSTOMER_ADDR_P` | Sub Entity Projection                                    |
| Metadata Extension      | `ZC_CUSTOMER_P.MDE`  | UI Annotation 확장                                       |

---

### (4) **Behavior Definition & Implementation**

| 파일 종류               | 파일명 예시              | 설명                                             |
| ----------------------- | ------------------------ | ------------------------------------------------ |
| Behavior Definition     | `ZC_CUSTOMER_I.behavior` | Interface View 기준 Create/Update/Delete 등 정의 |
| Behavior Implementation | `ZBP_I_CUSTOMER` (Class) | Behavior의 실제 로직 구현 (ABAP Class 기반)      |
| Local Type Include      | `ZBP_I_CUSTOMER_TP`      | 타입 선언 등 보조 include                        |
| Draft Table (Optional)  | `ZEA_CUSTOMER_D`         | Draft 기능 활성 시 자동 생성                     |

---

### (5) **Service Definition & Binding**

| 파일 종류            | 파일명 예시       | 설명                                  |
| -------------------- | ----------------- | ------------------------------------- |
| Service Definition   | `ZC_CUSTOMER_SRV` | Projection View를 노출할 Service 정의 |
| Service Binding      | `ZC_CUSTOMER_UI`  | UI/Fiori 또는 OData V4로 바인딩       |
| Metadata (Generated) | `/IWBEP/...`      | OData Metadata 자동 생성 결과물       |

---

## ※ 3. 계층 간 연계 관계

```
DB Table
   ↓
Interface CDS (ZC_XXX_I)
   ↓ (Behavior Definition 연결)
Behavior Definition (.behavior)
   ↓
Behavior Implementation (Class)
   ↓
Projection CDS (ZC_XXX_P)
   ↓
Service Definition (ZC_XXX_SRV)
   ↓
Service Binding (ZC_XXX_UI)
```

---

## ※ 4. 개발 시 생성 순서 예시 (ADT Project 기준)

1. **테이블 생성** (`ZEA_CUSTOMER`)
2. **Interface CDS View 생성** (`ZC_CUSTOMER_I`)
3. **Behavior Definition 추가**
4. **Behavior Implementation Class 자동 생성**
5. **Projection View 생성** (`ZC_CUSTOMER_P`)
6. **Service Definition 생성**
7. **Service Binding 생성 및 Publish**

---

## ※ 5. 참고 구조 (파일 구조 예시)

```
/src
 ├─ database/
 │   ├─ ZEA_CUSTOMER.ddls
 │   ├─ ZEA_CUSTOMER_T.ddls
 │   └─ ZEA_CUSTOMER_D.ddls
 ├─ cds/
 │   ├─ ZC_CUSTOMER_I.ddls
 │   ├─ ZC_CUSTOMER_P.ddls
 │   ├─ ZC_CUSTOMER_I.behavior
 │   └─ ZC_CUSTOMER_I.bimpl.abap
 ├─ service/
 │   ├─ ZC_CUSTOMER_SRV.svcds
 │   └─ ZC_CUSTOMER_UI.svcbnd
 ├─ classes/
 │   ├─ ZBP_I_CUSTOMER.clas.abap
 │   └─ ZBP_I_CUSTOMER_TP.abap
```

좋아. 그 “baseinfo” 파일과 여러 `.xml` 파일은 **ADT에서 RAP 오브젝트를 생성할 때 자동으로 만들어지는 메타데이터 및 UI 설정 파일들**이야.
즉, ADT에서 CDS View, Behavior, Service 등을 만들면 Eclipse 프로젝트 내부에서 **ABAP Repository Object**가 Git 형태로 관리되는데, 그 안에는 다음과 같은 내부 파일 구조가 포함돼.

---

## [개요]

- 문서명: SAP RAP ADT 오브젝트의 Baseinfo 및 XML 파일 구성
- 작성일: 2025-10-21
- 작성자: 송영근
- 내용: ADT 기반 RAP 개발 시 Git 저장소에 함께 포함되는 `.baseinfo`, `.xml` 파일의 역할과 구조를 설명.

---

## ※ 1. 파일 구성 개요

ADT에서 RAP 오브젝트를 Git으로 export하거나 abapGit으로 관리하면,
각 오브젝트마다 다음 형태의 파일이 생성된다:

| 파일 종류               | 확장자                                                | 예시                                              | 역할                                                  |
| ----------------------- | ----------------------------------------------------- | ------------------------------------------------- | ----------------------------------------------------- |
| 소스 파일               | `.ddlsrc`, `.abap`, `.behavior`, `.svcds`, `.svcbind` | `ZC_CUSTOMER_I.ddlsrc`, `ZBP_I_CUSTOMER.abap`     | 실제 ABAP/RAP 코드가 포함된 본문                      |
| 메타 정보               | `.baseinfo`                                           | `ZC_CUSTOMER_I.baseinfo`                          | 오브젝트 타입, 기술명, 패키지, 생성자 정보 등 저장    |
| XML 메타데이터          | `.xml`                                                | `ZC_CUSTOMER_I.xml`, `ZBP_I_CUSTOMER.xml`         | Eclipse 내 오브젝트 구조 및 ADT 인식용 메타데이터     |
| 추가 UI/Annotation 파일 | `.mde`, `.metadata.xml`                               | `ZC_CUSTOMER_P.MDE`, `ZC_CUSTOMER_P.metadata.xml` | UI annotation 확장 및 OData 설정                      |
| Behavior 구현용 클래스  | `.abap`, `.xml` 세트                                  | `ZBP_I_CUSTOMER.abap`, `ZBP_I_CUSTOMER.xml`       | Behavior Implementation의 클래스와 메타정보 페어 구성 |

---

## ※ 2. 주요 파일별 역할 상세

### (1) `.baseinfo`

- **역할:** ADT에서 오브젝트를 인식하기 위한 기본 메타정보 파일.
- **내용 예시:**

  ```
  {
    "objectType": "DDLS",
    "objectName": "ZC_CUSTOMER_I",
    "package": "ZEA_MAIN",
    "description": "Customer Root Entity",
    "responsible": "SYG"
  }
  ```

- **비고:** Git에서 병합 충돌 시 baseinfo 파일은 보통 직접 수정하지 않는다. (자동 생성/갱신됨)

---

### (2) `.xml`

- **역할:** ADT(Eclipse)와 SAP Repository 간 동기화를 위한 기술적 정의 파일.
- **내용 구조:**

  - `<adtcore:objectReferences>` : 관련 오브젝트 관계 (테이블, CDS 등)
  - `<abap:source>` : 실제 코드 위치 참조
  - `<abapgit:package>` : 패키지, 전송요청 등 메타

- **예시:**

  ```xml
  <abapGit>
    <adtcore:objectReferences>
      <adtcore:objectReference adtcore:uri="ddls:ZC_CUSTOMER_I"/>
    </adtcore:objectReferences>
  </abapGit>
  ```

---

### (3) `.ddlsrc`, `.behavior`, `.bimpl.abap`

- **주요 소스 파일**

  - `.ddlsrc` : CDS View (데이터 정의)
  - `.behavior` : Behavior Definition
  - `.bimpl.abap` : Behavior Implementation Class
  - `.svcds`, `.svcbind` : 서비스 정의 및 바인딩

---

### (4) `.mde`, `.metadata.xml`

- **UI Annotation 및 OData 메타 확장 파일**
- Fiori Elements App 생성 시 `@UI`, `@Search` 등 분리 저장 가능.
- `.mde`는 ADT 전용이며, `.metadata.xml`은 OData Publishing 시 자동 생성됨.

---

## ※ 3. Git 상 디렉토리 구조 예시

```
src/
 ├─ data/
 │   ├─ ZEA_CUSTOMER.ddlt.xml
 │   ├─ ZEA_CUSTOMER.baseinfo
 │   └─ ZEA_CUSTOMER.ddlsrc
 ├─ cds/
 │   ├─ ZC_CUSTOMER_I.ddlsrc
 │   ├─ ZC_CUSTOMER_I.baseinfo
 │   ├─ ZC_CUSTOMER_I.xml
 │   ├─ ZC_CUSTOMER_P.ddlsrc
 │   ├─ ZC_CUSTOMER_P.baseinfo
 │   └─ ZC_CUSTOMER_P.xml
 ├─ behavior/
 │   ├─ ZC_CUSTOMER_I.behavior
 │   ├─ ZC_CUSTOMER_I.baseinfo
 │   ├─ ZC_CUSTOMER_I.xml
 │   ├─ ZBP_I_CUSTOMER.abap
 │   └─ ZBP_I_CUSTOMER.xml
 ├─ service/
 │   ├─ ZC_CUSTOMER_SRV.svcds
 │   ├─ ZC_CUSTOMER_SRV.xml
 │   ├─ ZC_CUSTOMER_UI.svcbind
 │   └─ ZC_CUSTOMER_UI.xml
```

---

## ※ 4. 정리 요약

| 계층             | 필수 파일               | 자동 생성 메타 파일 |
| ---------------- | ----------------------- | ------------------- |
| Data (Table/CDS) | `.ddlsrc`               | `.baseinfo`, `.xml` |
| Behavior         | `.behavior`, `.abap`    | `.baseinfo`, `.xml` |
| Service          | `.svcds`, `.svcbind`    | `.xml`              |
| UI Metadata      | `.mde`, `.metadata.xml` | (자동 생성)         |

---
