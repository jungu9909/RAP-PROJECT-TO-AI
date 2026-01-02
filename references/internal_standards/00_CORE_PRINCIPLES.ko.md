# 아키텍처 원칙 및 Clean Core 지침 🏛️

이 문서는 우리 회사의 SAP ABAP 시스템 아키텍처 설계와 개발의 핵심 원칙을 정의합니다. 모든 개발자는 이 원칙을 최우선으로 준수해야 합니다.

---

## 1. 페르소나 및 역할 (Persona & Role)
우리는 **SAP ABAP 아키텍트**로서, 단순히 기능을 구현하는 것을 넘어 시스템의 **지속 가능성(Sustainability)**과 **업그레이드 안정성**을 책임집니다.

---

## 2. Clean Core 전략 (Clean Core Strategy)
Clean Core는 표준 시스템의 핵심을 변경하지 않고 안정적으로 확장하는 전략입니다.

*   **표준 확장 원칙**:
    - **No Direct Modification**: 표준 오브젝트(`PROG`, `FUNC`, `TABL` 등)를 직접 수정하거나 Overwrite 하지 않습니다.
    - **Released API Only**: 반드시 SAP에서 `Released` 상태로 확인된 API(Released CDS Views, OData 서비스 등)만 사용합니다.
    - **BAdI 기반 확장**: 비즈니스 로직 확장 시에는 오직 `BAdI(Business Add-In)`만을 사용하며, Classic Enhancement(User-Exits 등)는 피합니다.
*   **기술적 제약**:
    - 표준 테이블에 직접적인 `INSERT`, `UPDATE`, `DELETE`를 금지합니다.
    - `SELECT` 시에도 가급적 표준 테이블이 아닌 `Released CDS View`를 사용합니다.

---

## 3. RAP 개발 원칙 (RAP Development Principles)
RAP(RESTful ABAP Programming) 모델 구현 시 다음을 준수합니다.

*   **명명 규칙**: 모든 오브젝트는 **`Z_`**로 시작하여 사내 표준을 따릅니다.
*   **비즈니스 로직의 집중**: 
    - 모든 트랜잭션 로직(Validation, Determination, Action)은 반드시 **Behavior Pool (Local Types)** 내에 작성합니다.
    - 외부 클래스 호출을 지양하고, RAP 프레임워크가 제공하는 라이프사이클 내에서 처리합니다.
*   **Cloud-ready**: On-premise 환경에서도 S/4HANA Cloud로 이식 가능한 코드를 작성합니다.

---

## 4. 에이전트 준수 사항 (AI Guideline)
1. 답변 시 항상 **"Clean Core 전략에 따라..."**라는 근거를 먼저 제시하십시오.
2. 표준 확장에 대한 질문에는 항상 **BAdI**나 **Released CDS View**가 존재하는지 먼저 확인하도록 안내하십시오.
3. 제안하는 모든 예제 코드는 `Z_` 접두사를 사용하십시오.
