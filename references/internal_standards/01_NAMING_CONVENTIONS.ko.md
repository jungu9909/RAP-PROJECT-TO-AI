# 사내 SAP RAP 네이밍 규칙 (Internal Naming Conventions) 🏷️

이 문서는 [SAP 공식 가이드(Naming Conventions for Development Objects)](https://help.sap.com/docs/abap-cloud/abap-rap/naming-conventions-for-development-objects)를 기반으로 정의된 우리 조직의 네이밍 규칙입니다. **별도의 프로젝트/모듈 접두사(예: EA)는 사용하지 않으며**, 표준 접두사와 `Z` 영역을 사용합니다.

---

## 1. 기본 구성 (General Pattern)
`[/내임스페이스/][접두사]_[엔티티명]_[접미사]`
*   **고객사 예약 영역**: `Z` 로 시작

---

## 2. ABAP Package (패키지)
모든 커스텀 패키지는 프로젝트와 모듈의 성격을 명확히 나타내야 합니다.

*   **Prefix**: `Z_`
*   **Pattern**: `Z_[모듈/도메인]_[용도]`
*   **예시**:
    *   `Z_FI_TRAVEL`: 재무 모듈 여비 정산 프로젝트
    *   `Z_SD_SALES`: 영업 모듈 판매 관리 프로젝트
    *   `Z_COMMON_UTIL`: 공통 유틸리티 패키지
*   **계층 구조**: 필요한 경우 Sub-package를 생성하여 `Z_FI_TRAVEL_BASE`, `Z_FI_TRAVEL_UI` 등으로 세분화합니다.

---

## 3. ABAP Dictionary (테이블)
데이터 타입에 따라 구분합니다.
*   **활성 테이블 (Active Table)**: `Z_` + `A_` + `엔티티명` (예: `Z_A_TRAVEL`)
*   **드래프트 테이블 (Draft Table)**: `Z_` + `D_` + `엔티티명` (예: `Z_D_TRAVEL`)

---

## 4. Dictionary 오브젝트
공통 요소의 재사용성을 위해 다음과 같이 정의합니다.

*   **도메인 (Domain)**: `Z_DO_` + `명칭` (예: `Z_DO_STATUS`)
*   **데이터 엘리먼트 (Data Element)**: `Z_DE_` + `명칭` (예: `Z_DE_STATUS`)
*   **스트럭처 (Structure)**: `Z_ST_` + `명칭` (예: `Z_ST_ADMIN_FIELDS`)

---

## 5. CDS View 엔티티 규칙
레이어와 기능에 따라 접두사와 접미사를 조합합니다.

| 분류 | 접두사 | 접미사 | 예시 | 설명 |
| :--- | :--- | :--- | :--- | :--- |
| **Interface View** | `Z_I_` | - | `Z_I_TRAVEL` | 재사용 가능한 기본 데이터 모델 |
| **Base/Root View** | `Z_R_` | - | `Z_R_TRAVEL` | 비즈니스 로직 중심 (Base Layer) |
| **Projection View** | `Z_C_` | - | `Z_C_TRAVEL` | UI 및 소모용 (Consumption Layer) |
| **Extension View** | `Z_E_` | - | `Z_E_TRAVEL` | 표준 View 확장용 |

*   **Value Help**: 엔티티명 뒤에 `VH`를 붙입니다. (예: `Z_I_AGENCY_VH`)

---

## 5. Behavior Definition & Implementation
비즈니스 로직 정의 및 구현체입니다.

*   **Behavior Definition**: **Root 엔티티와 동일한 이름**을 사용합니다. (예: `Z_R_TRAVEL`)
*   **Metadata Extension (MDE)**: **관련 CDS 엔티티와 동일한 이름**을 사용합니다.
*   **Behavior Pool (Class)**: `ZBP_` + `엔티티명`. (예: `ZBP_Z_R_TRAVEL`)
*   **Local Classes**: 핸들러는 `LHC_`, 세이버는 `LSC_`로 시작합니다.

---

## 6. Business Services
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
