# SAP RAP 개발 시나리오 가이드 (Detailed Development Scenarios) 🏗️

이 문서는 [SAP 공식 상세 개발 가이드](https://help.sap.com/docs/abap-cloud/abap-rap/develop-applications)를 바탕으로, 각 시나리오별 **필수 구성 요소, 개발 순서, 기술적 제약 사항**을 상세히 설명합니다.

---

## 1. 개요: 시나리오 선택 매트릭스
어떤 앱을 만드느냐에 따라 필요한 아티팩트와 단계가 달라집니다.

| 시나리오 | 핵심 요구사항 | BDEF 필요 여부 | 저장 책임 |
| :--- | :--- | :--- | :--- |
| **Read-Only** | 데이터 조회 및 분석 전용 | **아니오** | N/A |
| **Managed** | 신규 CRUD 로직 개발 | **예 (managed)** | RAP 프레임워크 |
| **Unmanaged** | 레거시(BAPI 등) 연동 | **예 (unmanaged)** | 개발자 직접 구현 |

---

## 2. Read-Only List Reporting (조회 전용 리포트)
기존 데이터를 탐색하고 상세 내용을 확인하는 앱입니다.

### 🛠️ 개발 오브젝트 생성 순서
1.  **Database Tables**: 영속성 데이터 소스.
2.  **CDS Data Definitions (Base)**: 테이블을 직접 반영하는 인터페이스 뷰 (예: `ZI_...`).
3.  **Metadata Extensions (MDE)**: UI 속성(@UI 주석)을 분리하여 관리.
4.  **Service Definition (SRVD)**: 노출할 CDS 뷰들을 그룹화.
5.  **Service Binding (SRVB)**: OData 프로토콜 바인딩 및 활성화.

*   **주의**: 수정 기능이 없으므로 Behavior Definition(BDEF)을 생성하지 않습니다.

---

## 3. Managed Transactional App (관리형 트랜잭션)
전체 생명주기를 RAP 프레임워크가 제어합니다.

### 🛠️ 개발 오브젝트 생성 순서
1.  **Database Tables**: 신규 테이블 정의.
2.  **CDS Data Definitions (Base)**: 데이터 로직 및 관계 정의.
3.  **Behavior Definition (BDEF)**: `managed` 키워드로 생성.
4.  **Behavior Pool (Class)**: Validation, Action 등 비즈니스 로직 ABAP 코딩.
5.  **Projection Layer**: 서비스 소비용 CDS(`ZC_...`) 및 BDEF(`projection`).
6.  **Service Exposure**: SRVD 및 SRVB 생성.

### ⚠️ 필수 및 권장 사항
*   **Key 가이드**: 프레임워크가 키 생성을 자동 처리하도록 **UUID** 사용을 권장합니다.
*   **Concurrency**: 데이터 충돌 방지를 위해 **Entity Tag (ETag)** 필드 기입이 필수입니다.

---

## 4. Unmanaged Transactional App (비관리형 트랜잭션)
기존 로직(BAPI, FM)을 RAP 아키텍처로 래핑할 때 사용합니다.

### 🛠️ 개발 오브젝트 생성 및 구현
*   **개발 순서**: Managed와 유사하나, BDEF를 `unmanaged`로 정의합니다.
*   **개발자 책임**: 프레임워크가 저장을 돕지 않으므로, **Behavior Pool에서 모든 CRUD와 Save 시퀀스(Lock, Save 등)를 직접 구현**해야 합니다.

---

## 5. Draft Capabilities (임시 저장 기능)
Fiori UI에서 편집 중 자동 저장 및 다중 사용자 충돌 방지를 위해 필수적입니다.

### ✅ 구현 필수 단계
1.  **BDEF 선언**: `with draft;` 키워드 추가.
2.  **Draft Table**: 각 엔티티마다 `draft table [TABLE_NAME_D]` 정의.
3.  **Total ETag**: Root 엔티티에 `last_changed_at`과 같은 타임스탬프 필드 지정 필수.
4.  **Projection Layer**: Projection BDEF에서 `use draft;` 선언.

---

## 💡 AI 가이드라인 (에이전트 준수 사항)
에이전트는 단순히 코드를 짜주는 것을 넘어, 사용자가 선택한 시나리오에 따라 **"BDEF가 필요한지 여부"**와 **"Save 시퀀스 구현 범위"**를 먼저 명확히 안내해야 합니다. 특히 Draft 활성화 시 **Total ETag** 필드가 모델에 포함되어 있는지 반드시 체크하십시오.
