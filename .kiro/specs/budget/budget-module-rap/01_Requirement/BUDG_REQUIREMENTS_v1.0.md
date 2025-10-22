# 예산 모듈 요구사항 문서 (SAP RAP)

## 문서 정보
- **문서명**: 예산 모듈 요구사항 정의서
- **작성일**: 2025-10-20
- **작성자**: eAccounting 개발팀
- **버전**: v1.0
- **상태**: 작성 중

## 변경 이력
| 버전 | 날짜 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| v1.0 | 2025-10-20 | eAccounting 개발팀 | web_kiro requirements.md 기반 최초 작성 |

---

## 1. Introduction

본 문서는 SAP BTP RAP 기반 예산관리시스템의 요구사항을 정의합니다.
web_kiro 프로젝트의 requirements.md를 SAP RAP 환경에 맞게 변환하여 작성되었습니다.

**참조 문서**: `web_kiro/budget-module/requirements.md`

---

## 2. Requirements

### Requirement 1: 예산 분류체계 관리 (4레벨)

**User Story:** As a 예산 담당자, I want 4레벨 예산 분류체계(관-항-목-세목)를 관리할 수 있어야, so that 체계적인 예산 편성과 통제가 가능합니다.

#### Acceptance Criteria

1. WHEN 사용자가 예산 분류 화면에 접근하면 THEN 시스템은 4레벨 계층 구조(관-항-목-세목)를 트리 형태로 표시해야 한다
   - **RAP 구현**: `@UI.presentationVariant: [{ visualizations: [{ type: #AS_TREE }] }]`

2. WHEN 사용자가 새로운 분류를 추가하면 THEN 시스템은 상위 분류를 필수로 선택하도록 해야 한다 (1레벨 제외)
   - **RAP 구현**: Behavior Definition의 validation으로 구현
   ```abap
   validation validateParent on save
   {
     field ParentId;
   }
   ```

3. WHEN 사용자가 세목(4레벨)을 생성하면 THEN 시스템은 GL 계정 연계를 허용해야 한다
   - **RAP 구현**: Value Help for GL Account 제공
   ```abap
   @Consumption.valueHelpDefinition: [{
     entity: { name: 'I_GLAccountStdVH', element: 'GLAccount' }
   }]
   GlAccount;
   ```

4. WHEN 사용자가 상위 분류를 비활성화하면 THEN 시스템은 모든 하위 분류도 자동으로 비활성화해야 한다
   - **RAP 구현**: Behavior Definition의 determination으로 구현
   ```abap
   determination deactivateChildren on modify
   {
     field IsActive;
   }
   ```

5. WHEN 사용자가 분류 코드를 입력하면 THEN 시스템은 중복 코드를 검증하고 오류 메시지를 표시해야 한다
   - **RAP 구현**: Behavior Definition의 validation으로 구현
   ```abap
   validation validateUniqueCode on save
   {
     field ClassCode;
   }
   ```

6. WHEN 사용자가 Excel 템플릿을 다운로드하면 THEN 시스템은 관/항/목/세목 별도 컬럼 형식의 템플릿을 제공해야 한다
   - **RAP 구현**: Action으로 Excel 다운로드 기능 구현
   ```abap
   action downloadTemplate result [1] $self;
   ```

7. WHEN 사용자가 Excel 파일을 업로드하면 THEN 시스템은 계층 구조를 자동으로 생성하고 검증해야 한다
   - **RAP 구현**: Action으로 Excel 업로드 기능 구현
   ```abap
   action uploadExcel parameter ZA_BudgetClassificationUpload result [1] $self;
   ```

### Requirement 2: 예산 편성 관리

**User Story:** As a 부서 예산 담당자, I want SAP에서 동기화된 데이터를 기반으로 예산을 편성할 수 있어야, so that 정확한 예산 계획을 수립할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 "SAP 동기화" 버튼을 클릭하면 THEN 시스템은 SAP OData 서비스에서 예산 편성 항목을 가져와야 한다
   - **RAP 구현**: Action으로 SAP API 호출
   ```abap
   action syncFromSAP result [1] $self;
   ```

2. WHEN SAP 동기화가 완료되면 THEN 시스템은 최근 동기화 시간을 화면에 표시해야 한다
   - **RAP 구현**: LastSyncDate 필드에 타임스탬프 저장

3. WHEN 사용자가 예산 편성 항목을 조회하면 THEN 시스템은 GL계정, 코스트센터, 프로핏센터, 회계연도, 회계기간별로 필터링할 수 있어야 한다
   - **RAP 구현**: Selection Fields 제공
   ```abap
   @UI.selectionField: [{ position: 10 }]
   GlAccount;

   @UI.selectionField: [{ position: 20 }]
   CostCenter;
   ```

4. WHEN 사용자가 예산 금액을 수정하면 THEN 시스템은 변경 내역을 임시 저장할 수 있어야 한다
   - **RAP 구현**: Draft-enabled Entity로 구현
   ```abap
   draft table zea_budg_plan_d;
   ```

5. WHEN 사용자가 "임시저장" 버튼을 클릭하면 THEN 시스템은 편집 중인 데이터를 임시 버전으로 저장해야 한다
   - **RAP 구현**: Draft Activate Action 활용

6. WHEN 사용자가 "최종저장" 버튼을 클릭하면 THEN 시스템은 데이터를 확정하고 제출 가능 상태로 변경해야 한다
   - **RAP 구현**: Custom Action으로 구현
   ```abap
   action finalize result [1] $self;
   ```

7. WHEN 사용자가 무한 스크롤로 데이터를 조회하면 THEN 시스템은 100건씩 추가 데이터를 로드해야 한다
   - **RAP 구현**: Fiori Elements의 기본 페이징 기능 활용
   - OData V4 `$top` 및 `$skip` 파라미터 지원

### Requirement 3: 예산 버전 관리

**User Story:** As a 예산 담당자, I want 예산 편성 버전을 관리할 수 있어야, so that 여러 시나리오의 예산안을 비교하고 선택할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 새로운 예산 편성을 시작하면 THEN 시스템은 새로운 버전을 생성해야 한다
   - **RAP 구현**: 부모-자식 관계로 Version과 PlanningItem 구성
   ```abap
   define root view entity ZR_BudgetVersion
   composition [0..*] of ZR_BudgetPlanningItem as _PlanningItems
   ```

2. WHEN 사용자가 버전을 선택하면 THEN 시스템은 해당 버전의 데이터를 로드해야 한다
   - **RAP 구현**: Association을 통한 데이터 로드

3. WHEN 버전이 제출 상태이면 THEN 시스템은 편집을 차단하고 조회만 허용해야 한다
   - **RAP 구현**: Feature Control로 구현
   ```abap
   field ( readonly : update ) GlAccount, Amount;
   ```

4. WHEN 사용자가 Value Help를 열면 THEN 시스템은 미제출 버전만 목록에 표시해야 한다
   - **RAP 구현**: Value Help 정의에 필터 조건 추가
   ```abap
   @Consumption.valueHelpDefinition: [{
     entity: { name: 'ZI_BudgetVersion_VH', element: 'VersionId' },
     additionalBinding: [{ element: 'Status', constantValue: 'DRAFT' }]
   }]
   ```

5. WHEN 사용자가 버전을 제출하면 THEN 시스템은 상태를 SUBMITTED로 변경하고 제출 일시를 기록해야 한다
   - **RAP 구현**: Action으로 구현
   ```abap
   action submit result [1] $self;
   ```

### Requirement 4: 예산 가용성 검증

**User Story:** As a 예산 통제 담당자, I want 실시간으로 예산 가용성을 검증할 수 있어야, so that 예산 초과 집행을 방지할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 예산 사용을 요청하면 THEN 시스템은 500ms 이내에 가용 예산을 계산해야 한다
   - **RAP 구현**: Function으로 구현하여 성능 최적화
   ```abap
   function checkAvailability
     parameter classificationId : sysuuid_x16,
               organizationId : sysuuid_x16,
               amount : abap.curr(15,2),
               fiscalYear : gjahr
     result availabilityInfo : ZA_BudgetAvailabilityInfo;
   ```

2. WHEN 가용 예산이 충분하면 THEN 시스템은 자동 승인 처리해야 한다
   - **RAP 구현**: Validation에서 자동 처리

3. WHEN 가용 예산이 부족하면 THEN 시스템은 오류 메시지를 표시하고 요청을 차단해야 한다
   - **RAP 구현**: Validation에서 에러 발생
   ```abap
   validation validateBudgetAvailability on save
   {
     field Amount;
   }
   ```

4. WHEN 예산 정책 임계값을 초과하면 THEN 시스템은 결재 프로세스를 시작해야 한다
   - **RAP 구현**: Action으로 전자결재 모듈 호출

5. WHEN 예산 가용성 조회 시 THEN 시스템은 배정액, 집행액, 예약액, 가용액을 표시해야 한다
   - **RAP 구현**: Virtual Element로 계산 필드 제공
   ```abap
   @ObjectModel.virtualElement: true
   @ObjectModel.virtualElementCalculatedBy: 'ABAP:ZCL_BUDG_AVAILABILITY'
   AvailableAmount : abap.curr(15,2);
   ```

### Requirement 5: 5단계 전자결재 프로세스

**User Story:** As a 예산 사용자, I want 예산 증액부터 자금집행까지 5단계 전자결재를 진행할 수 있어야, so that 체계적인 예산 통제가 가능합니다.

#### Acceptance Criteria

1. WHEN 사용자가 예산 증액을 신청하면 THEN 시스템은 증액 사유와 금액을 입력받고 결재 라인을 생성해야 한다
   - **RAP 구현**: Action으로 전자결재 모듈 연동
   ```abap
   action requestIncrease
     parameter requestReason : abap.string(500),
               increaseAmount : abap.curr(15,2)
     result [1] approvalRequestId : sysuuid_x16;
   ```

2. WHEN 예산 증액이 승인되면 THEN 시스템은 자동으로 예산 사용 단계로 진행해야 한다
   - **RAP 구현**: Workflow Integration

3. WHEN 예산 사용이 승인되면 THEN 시스템은 지급신청 단계로 진행해야 한다
   - **RAP 구현**: Workflow Integration

4. WHEN 지급신청이 승인되면 THEN 시스템은 지출결의 단계로 진행해야 한다
   - **RAP 구현**: Workflow Integration

5. WHEN 지출결의가 승인되면 THEN 시스템은 자금집행을 처리하고 ERP 승인 전표를 자동 생성해야 한다
   - **RAP 구현**: SAP Public Cloud API 호출

6. WHEN 각 단계가 승인되면 THEN 시스템은 다음 승인자에게 자동으로 메일을 발송해야 한다
   - **RAP 구현**: Determination에서 메일 발송
   ```abap
   determination sendNotification on save
   {
     field ApprovalStatus;
   }
   ```

7. WHEN 결재가 반려되면 THEN 시스템은 요청자에게 반려 사유와 함께 알림을 발송해야 한다
   - **RAP 구현**: Determination에서 메일 발송

### Requirement 6: Excel 대량 업로드

**User Story:** As a 부서 예산 담당자, I want Excel 파일로 예산 데이터를 대량 업로드할 수 있어야, so that 효율적으로 예산을 편성할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 Excel 파일을 업로드하면 THEN 시스템은 파일 크기(최대 50MB)와 형식(xlsx, xls, csv)을 검증해야 한다
   - **RAP 구현**: Validation에서 파일 검증
   ```abap
   validation validateUploadFile on save
   {
     field UploadFile;
   }
   ```

2. WHEN Excel 파일이 유효하면 THEN 시스템은 1000건씩 배치 처리해야 한다
   - **RAP 구현**: Background Job으로 처리

3. WHEN 데이터 검증 중 오류가 발생하면 THEN 시스템은 오류 행과 사유를 표시해야 한다
   - **RAP 구현**: 오류 로그 테이블에 기록하고 화면에 표시

4. WHEN 업로드가 완료되면 THEN 시스템은 성공 건수, 실패 건수, 처리 시간을 표시해야 한다
   - **RAP 구현**: Action 결과로 반환

5. WHEN 사용자가 템플릿을 다운로드하면 THEN 시스템은 샘플 데이터가 포함된 Excel 파일을 제공해야 한다
   - **RAP 구현**: Action으로 Excel 파일 생성

### Requirement 7: 예산 이월 처리

**User Story:** As a 예산 담당자, I want 연말 미집행 예산을 다음 연도로 이월할 수 있어야, so that 예산 집행의 연속성을 유지할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 이월 대상 예산을 선택하면 THEN 시스템은 원예산, 집행액, 잔액을 자동 계산해야 한다
   - **RAP 구현**: Virtual Element로 계산

2. WHEN 이월 유형(사고이월, 명시이월, 계속비)을 선택하면 THEN 시스템은 해당 유형의 규칙을 적용해야 한다
   - **RAP 구현**: Determination에서 유형별 규칙 적용
   ```abap
   determination applyCarryoverRules on save
   {
     field CarryoverType;
   }
   ```

3. WHEN 이월 금액이 잔액을 초과하면 THEN 시스템은 오류 메시지를 표시해야 한다
   - **RAP 구현**: Validation으로 검증

4. WHEN 이월 신청이 제출되면 THEN 시스템은 승인 워크플로우를 시작해야 한다
   - **RAP 구현**: Action으로 워크플로우 시작

5. WHEN 이월이 승인되면 THEN 시스템은 다음 연도 예산에 이월액을 자동 반영해야 한다
   - **RAP 구현**: Determination에서 자동 반영

### Requirement 8: 기간별 예산 배분

**User Story:** As a 예산 담당자, I want 연간 예산을 월별/분기별로 배분할 수 있어야, so that 기간별 예산 통제가 가능합니다.

#### Acceptance Criteria

1. WHEN 사용자가 배분 방식을 선택하면 THEN 시스템은 균등배분, 가중치배분, 전년실적, 수동배분 중 하나를 적용해야 한다
   - **RAP 구현**: Action 파라미터로 배분 방식 선택
   ```abap
   action allocatePeriods
     parameter allocationType : ze_allocation_type,
               weights : ZTT_PeriodWeights
     result [1] $self;
   ```

2. WHEN 균등배분을 선택하면 THEN 시스템은 총액을 기간 수로 나누어 자동 배분해야 한다
   - **RAP 구현**: Action 내부 로직

3. WHEN 가중치배분을 선택하면 THEN 시스템은 월별/분기별 가중치를 입력받아 배분해야 한다
   - **RAP 구현**: Action 파라미터로 가중치 전달

4. WHEN 전년실적 배분을 선택하면 THEN 시스템은 전년도 집행 비율을 조회하여 적용해야 한다
   - **RAP 구현**: Action에서 전년도 데이터 조회

5. WHEN 수동배분을 선택하면 THEN 시스템은 사용자가 직접 기간별 금액을 입력할 수 있어야 한다
   - **RAP 구현**: 자식 엔티티로 기간별 항목 관리

6. WHEN 배분 금액의 합계가 총액과 다르면 THEN 시스템은 오류 메시지를 표시해야 한다
   - **RAP 구현**: Validation으로 검증

### Requirement 9: 예산 그룹 관리

**User Story:** As a 예산 담당자, I want 예산 그룹을 생성하고 관리할 수 있어야, so that 유사한 예산 항목을 묶어서 관리할 수 있습니다.

#### Acceptance Criteria

1. WHEN 사용자가 예산 그룹을 생성하면 THEN 시스템은 그룹 코드, 그룹명, GL계정 그룹을 입력받아야 한다
   - **RAP 구현**: Draft-enabled Entity로 구현

2. WHEN 예산 그룹에 항목을 추가하면 THEN 시스템은 GL계정, 예산 유형, 계획 금액을 입력받아야 한다
   - **RAP 구현**: 부모-자식 관계로 구현
   ```abap
   define root view entity ZR_BudgetGroup
   composition [0..*] of ZR_BudgetGroupItem as _Items
   ```

3. WHEN 예산 그룹 통계를 조회하면 THEN 시스템은 총 계획액, 총 사용액, 총 가용액을 자동 집계해야 한다
   - **RAP 구현**: Virtual Element로 계산

4. WHEN 예산 그룹이 비활성화되면 THEN 시스템은 해당 그룹의 모든 항목도 비활성화해야 한다
   - **RAP 구현**: Determination으로 구현

### Requirement 10: 자금일보 자동 생성

**User Story:** As a 자금 담당자, I want 자금일보가 자동으로 생성되어야, so that 일일 자금 현황을 실시간으로 파악할 수 있습니다.

#### Acceptance Criteria

1. WHEN 매일 자정이 되면 THEN 시스템은 전일 자금일보를 자동 생성해야 한다
   - **RAP 구현**: Background Job으로 스케줄링

2. WHEN 자금일보를 조회하면 THEN 시스템은 전일 잔액, 당일 입금, 당일 출금, 당일 잔액을 표시해야 한다
   - **RAP 구현**: CDS View에서 계산

3. WHEN 당일 잔액이 마이너스이면 THEN 시스템은 경고 알림을 발송해야 한다
   - **RAP 구현**: Determination에서 알림 발송

4. WHEN 자금 흐름을 예측하면 THEN 시스템은 30일간의 예상 잔액을 계산해야 한다
   - **RAP 구현**: Function으로 예측 계산

5. WHEN 예측 잔액이 임계값 미만이면 THEN 시스템은 위험도(HIGH/MEDIUM/LOW)를 표시해야 한다
   - **RAP 구현**: Virtual Element로 위험도 계산

---

## 3. 비기능 요구사항

### 3.1 성능 요구사항

| 항목 | 목표 | 측정 방법 |
|------|------|-----------|
| 예산 가용성 검증 | 500ms 이내 | 응답 시간 측정 |
| Excel 업로드 (1000건) | 10초 이내 | 처리 시간 측정 |
| 예산 분류 트리 로딩 | 2초 이내 | 화면 로딩 시간 측정 |
| 동시 사용자 | 100명 이상 | 부하 테스트 |

### 3.2 보안 요구사항

| 항목 | 요구사항 |
|------|----------|
| 권한 관리 | CDS Access Control 적용 |
| 데이터 암호화 | SAP HANA 암호화 적용 |
| 감사 로그 | 모든 변경 이력 기록 |
| 인증 | SAP BTP 인증 연동 |

### 3.3 사용성 요구사항

| 항목 | 요구사항 |
|------|----------|
| UI 프레임워크 | Fiori Elements 사용 |
| 모바일 지원 | 반응형 디자인 적용 |
| 다국어 지원 | 한글, 영어 지원 |
| 접근성 | WCAG 2.1 Level AA 준수 |

---

## 4. 제약 사항

### 4.1 기술적 제약

1. **SAP BTP RAP 표준 준수**: 모든 개발은 RAP 표준을 따라야 함
2. **CDS 뷰 성능**: 복잡한 계산은 ABAP 클래스로 분리
3. **Draft 제한**: Draft 테이블은 최대 10만 레코드까지 지원
4. **Excel 파일 크기**: 최대 50MB로 제한

### 4.2 비즈니스 제약

1. **회계연도**: 한국 회계연도 기준 (1월 1일 ~ 12월 31일)
2. **통화**: KRW 기준, 다른 통화는 환율 적용
3. **조직 구조**: 회사 > 부서 > 팀 계층 구조
4. **승인 단계**: 최대 5단계까지 지원

---

## 5. 참조 문서

### 5.1 web_kiro 프로젝트
- `web_kiro/budget-module/requirements.md`
- `web_kiro/budget-module/design.md`

### 5.2 기존 RAP 프로젝트
- `eAccounting_project/01_Requirement/COMMON_STD_RAP_DEVELOPMENT_v2.0.md`
- `eAccounting_project/01_Requirement/COMMON_STD_RAP_UI_ANNOTATION_v2.0.md`

---

## 6. 용어 정의

| 용어 | 정의 |
|------|------|
| 관-항-목-세목 | 한국 예산 분류체계의 4레벨 구조 |
| Draft | SAP RAP의 임시 저장 기능 |
| OData V4 | RESTful API 프로토콜 |
| Fiori Elements | SAP의 UI 프레임워크 |
| CDS | Core Data Services |
| RAP | RESTful ABAP Programming |

---

## 7. 승인

| 역할 | 이름 | 날짜 | 서명 |
|------|------|------|------|
| 작성자 | eAccounting 개발팀 | 2025-10-20 | |
| 검토자 | | | |
| 승인자 | | | |
