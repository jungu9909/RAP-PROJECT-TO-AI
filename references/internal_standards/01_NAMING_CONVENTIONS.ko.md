# 사내 SAP RAP 네이밍 규칙 (Internal Naming Conventions) 🏷️

이 문서는 [SAP 공식 가이드(Naming Conventions for Development Objects)](https://help.sap.com/docs/abap-cloud/abap-rap/naming-conventions-for-development-objects)를 기반으로 정의된 우리 조직의 네이밍 규칙입니다. **별도의 프로젝트/모듈 접두사(예: EA)는 사용하지 않으며**, 표준 접두사와 `Z` 영역을 사용합니다.

---

## 1. 기본 구성 (General Pattern)
`[/내임스페이스/][접두사]_[엔티티명]_[접미사]`
*   **고객사 예약 영역**: `Z` 로 시작

---

## 2. ABAP Dictionary (테이블)
데이터 타입에 따라 구분합니다.
*   **활성 테이블 (Active Table)**: `Z` + `A_` + `엔티티명` (예: `ZA_TRAVEL`)
*   **드래프트 테이블 (Draft Table)**: `Z` + `D_` + `엔티티명` (예: `ZD_TRAVEL`)

---

## 3. CDS View 엔티티 규칙
레이어와 기능에 따라 접두사와 접미사를 조합합니다.

| 분류 | 접두사 | 접미사 | 예시 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| **Interface View** | `ZI_` | `_TP` (옵션) | `ZI_Travel_TP` | 재사용 가능한 기본 데이터 모델 (Transactional 시 TP) |
| **Base/Root View** | `ZR_` | `_TP` (옵션) | `ZR_Travel_TP` | 비즈니스 로직 중심 (Base Layer) |
| **Projection View** | `ZC_` | - | `ZC_Travel` | UI 및 소모용 (Consumption Layer) |
| **Extension View** | `ZE_` | - | `ZE_Travel` | 표준 View 확장용 |

*   **Value Help**: 엔티티명 뒤에 `VH`를 붙입니다. (예: `ZI_AgencyVH`)

---

## 4. Behavior Definition & Implementation
비즈니스 로직 정의 및 구현체입니다.

*   **Behavior Definition**: **Root 엔티티와 동일한 이름**을 사용합니다. (예: `ZR_Travel_TP`)
*   **Metadata Extension (MDE)**: **관련 CDS 엔티티와 동일한 이름**을 사용합니다.
*   **Behavior Pool (Class)**: `ZBP_` + `엔티티명`. (예: `ZBP_R_TRAVEL`)
*   **Local Classes**: 핸들러는 `LHC_`, 세이버는 `LSC_`로 시작합니다.

---

## 5. Business Services
UI 노출 및 API API 정의입니다.

*   **Service Definition**: 별도 접두사 없이 기능 중심 명명. (예: `ZTRAVEL_SERVICE`)
*   **Service Binding**:
    *   **UI 서비스**: `ZUI_` + `기능명` + `_O4` (OData v4 기준)
    *   **Web API**: `ZAPI_` + `기능명` + `_O4`
    *   예: `ZUI_TRAVEL_O4`

---

## 💡 AI 가이드라인 (에이전트 준수 사항)
1.  **프로젝트 접두사 금지**: `EA_`, `GS_` 등 특정 프로젝트를 명시하는 접두사를 붙이지 않고 바로 `Z` 뒤에 개체명을 붙입니다.
2.  **Transactional 여부 확인**: 대량 데이터 처리 및 트랜잭션이 발생하는 View는 접미사 `_TP`를 붙입니다.
3.  **테이블 구분**: 입력을 받는 테이블은 반드시 `A_`(활성)와 `D_`(드래프트)로 구분하여 생성합니다.
