## [AI Agent용 가이드 문서 예시]

### 문서명: SAP RAP 기반 Fiori Element Type 선택 및 설계 가이드

### 작성일: 2025-10-22

### 작성자: 송영근

### 내 용: AI Agent가 SAP RAP 요구사항을 분석하여 올바른 Fiori Element App 유형(Object Page, List Report, Analytical List Page 등)을 자동 결정하고, 그에 맞는 CDS View, Behavior, Metadata 구조를 생성하기 위한 설계 기준.

---

## 1. 목적

AI Agent가 업무 요구사항 설명(예: “부서별 예산 현황을 조회하고 수정 가능”)을 입력받았을 때,
SAP Fiori Element Type을 **자동으로 판별**하고 해당 RAP Object 설계를 자동 생성하기 위함.

---

## 2. Fiori Element Type 매핑 규칙

| 목적 유형               | 업무 예시                         | 권장 Element Type                  | 주요 특징                      | RAP 설계 포인트                           |
| ----------------------- | --------------------------------- | ---------------------------------- | ------------------------------ | ----------------------------------------- |
| **데이터 조회 중심형**  | 예산현황 조회, 전표 목록 조회     | **List Report**                    | 대량 데이터 필터 + 테이블 조회 | Root View = 조회 CDS, Behavior: Read-only |
| **상세정보 관리형**     | 예산항목 상세 수정, 결재문서 관리 | **Object Page**                    | 마스터/디테일 구조, 수정 가능  | Root = Editable, Draft 활성화             |
| **분석형 대시보드형**   | 부서별 예산 집행률, 매출 분석     | **Analytical List Page (ALP)**     | 차트+테이블 통합, KPI 노출     | Cube View + Consumption View 구성         |
| **워크플로우 중심형**   | 결재/승인/반려, 상태전이          | **Worklist**                       | 상태별 필터 및 액션 버튼 중심  | Status Field, Determination, Action 정의  |
| **간단 입력형**         | 신규 예산 등록, 거래입력          | **Form Entry Page**                | Form 중심 입력                 | Object Page + Inline Create               |
| **마스터데이터 관리형** | 코드관리, 사용자 관리             | **List Report + Object Page 조합** | 목록 + 상세 관리               | Root + Child 구성, Draft 필수             |

---

## 3. AI Agent 의사결정 트리 (Pseudo Logic)

```
if 목적 contains ["조회", "목록", "리스트"]:
    element_type = "List Report"
elif 목적 contains ["수정", "상세", "등록", "입력"]:
    element_type = "Object Page"
elif 목적 contains ["분석", "통계", "KPI", "차트"]:
    element_type = "Analytical List Page"
elif 목적 contains ["결재", "승인", "업무흐름"]:
    element_type = "Worklist"
else:
    element_type = "List Report + Object Page (조합형)"
```

---

## 4. 설계 연계 규칙

| Element Type         | 필수 CDS 구성             | Behavior 설정        | Draft 여부 | UI Annotation 핵심                                          |
| -------------------- | ------------------------- | -------------------- | ---------- | ----------------------------------------------------------- |
| List Report          | Root CDS, Consumption CDS | Read Only            | No         | @UI.lineItem, @UI.selectionField                            |
| Object Page          | Root CDS, Text CDS        | CRUD + Determination | Yes        | @UI.fieldGroup, @ObjectModel.transactionalProcessingEnabled |
| Analytical List Page | Cube CDS, Consumption CDS | Read Only            | No         | @Analytics.query: true, @UI.chart                           |
| Worklist             | Root CDS                  | Action + Validation  | Optional   | @UI.lineItem.actions, @UI.status                            |

---

## 5. 샘플 요구사항과 매핑 예시

| 요구사항                                         | 추출 키워드 | Element Type             | 생성할 CDS 구조 예시                                           |
| ------------------------------------------------ | ----------- | ------------------------ | -------------------------------------------------------------- |
| “부서별 예산을 조회하고 집행률을 분석하고 싶다”  | 조회, 분석  | **Analytical List Page** | ZC_BudgetAnalysis (Cube), ZC_BudgetAnalysis_Cons (Consumption) |
| “결재자가 승인 또는 반려를 수행해야 한다”        | 승인, 반려  | **Worklist**             | ZC_ApprovalWorklist, ZBP_Approval                              |
| “법인카드 거래를 등록하고 수정할 수 있어야 한다” | 등록, 수정  | **Object Page**          | ZC_CorpCard, ZBP_CorpCard                                      |
| “전표 목록과 상태를 필터링해 보고 싶다”          | 조회, 목록  | **List Report**          | ZC_VoucherList                                                 |

---

## 6. AI Agent Prompt Template

AI Agent가 설계를 수행할 때 사용하는 기본 입력 템플릿:

```
요구사항: [예: 부서별 예산을 조회하고 집행률을 분석한다]
업무유형: [예: 예산 관리, 자산 관리, 전표 관리 등]
데이터특성: [예: 집계형, 상세형, 이벤트형]
기능요구: [예: 조회, 수정, 등록, 결재, 통계]
→ Element Type을 선택하고, Root / Consumption / Projection CDS 및 Behavior 설계 제안
```

AI가 반환해야 하는 출력 포맷 예:

```
선택된 Element Type: Analytical List Page
Root CDS: ZR_BudgetAnalysis
Consumption CDS: ZC_BudgetAnalysis
Behavior Definition: ZBP_BudgetAnalysis (Read Only)
Draft: False
주요 Annotation: @Analytics.query: true, @UI.chart, @UI.lineItem
```

---

## 7. 확장 규칙

- 복합 요구사항일 경우 **조합형 패턴**(`List Report + Object Page`) 적용
- 이벤트 기반 프로세스(승인/반려)는 Action 정의 포함
- 데이터 집계 기반이면 `Analytical Query` 활성화 필수
- 생성/수정이 포함되면 Draft 활성화 필수
