# 상세 설계서 (Sample)

## 1. 데이터 모델 설계 (Data Model)

> 💡 **RAG 활용**: AI에게 다음 프롬프트로 테이블 설계를 요청하세요.
> "RAG를 사용하여 `abap-platform-rap-workshops`의 `zrap_travel` 테이블 구조를 검색하고, 이를 참조하여 우리 프로젝트의 `zexpense` 테이블을 설계해줘. 표준 감사 필드(CreatedBy 등)도 포함해야 해."

### 1.1 테이블 정의 (Tables)
- **ZEXPENSE_HEAD** (지출 헤더)
  - Key: `TravelUUID` (Raw16)
  - Fields: `AgencyID`, `CustomerID`, `BeginDate`, `EndDate`, `BookingFee`, `TotalPrice`, `CurrencyCode`, `Description`, `Status`
  - Audit Fields: `LocalLastChangedAt`, `LastChangedAt`, ...

### 1.2 CDS 뷰 설계 (CDS Views)

> 💡 **RAG 활용**:
> "RAP 3-Layer(Interface-Root-Consumption) 아키텍처에 맞춰 CDS View 이름을 제안해줘."

- **Interface View**: `ZI_Expense`
- **Consumption View**: `ZC_Expense`
  - `@UI` 어노테이션을 사용하여 리스트 및 상세 화면 구성.

## 2. 행동 정의 설계 (Behavior Definition)

### 2.1 Managed Implementation
- **시나리오**: Managed with Draft
- **AI/RAG 질문 가이드**:
  - "`SAP_RAP_SKILLS.markdown`에서 `Managed Implementation (with Draft)` 패턴을 찾아서 BDEF 기본 템플릿을 생성해줘."

### 2.2 로직 명세
- **Validation**: `validateDates`
  - 시작일이 종료일보다 늦으면 에러 발생.
- **Action**: `approveTravel`, `rejectTravel`
  - 상태 코드를 변경하는 로직.
- **Determination**: `calculateTotalPrice`
  - BookingFee + FlightPrice 합산.

## 3. 서비스 정의 (Service Definition)
- **Service Name**: `UI_EXPENSE`
- **Binding Type**: OData V4 - UI
