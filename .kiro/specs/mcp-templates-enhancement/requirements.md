# Requirements Document

## Introduction

MCP 서버의 기존 templates를 검토하고 개선하기 위한 요구사항 문서입니다. zsport 프로젝트, eAccounting 가이드, SAP 공식 RAP 워크샵에서 분석된 실제 SAP RAP 패턴을 기반으로, 현재 MCP 서버의 Jinja2 템플릿에서 부족한 부분을 찾아 개선합니다.

**목적**: 신규 템플릿 생성이 아닌, 기존 템플릿의 빠른 검토 및 부족한 부분 보완
**범위**: 기존 템플릿의 어노테이션, 패턴, 구조 개선

## Requirements

### Requirement 1: 기존 템플릿 검토 및 누락 패턴 확인

**User Story:** MCP 서버 개발자로서, 기존 템플릿에서 누락된 SAP RAP 패턴을 빠르게 찾아 보완하고 싶습니다. 이를 통해 완전한 RAP 애플리케이션을 생성할 수 있습니다.

#### Acceptance Criteria

1. WHEN 기존 템플릿을 검토할 때 THEN 다음 항목의 존재 여부를 확인해야 합니다:

   - Root View 패턴 (ZR\_\*)
   - Value Help View 패턴 (ZI\_\*\_STDVH)
   - Table Definition 패턴 (ABP 필드 포함)
   - Draft Table 패턴
   - Text Table 패턴
   - Projection Behavior 패턴 (ZC\_\*)

2. WHEN 누락된 패턴을 발견할 때 THEN 기존 템플릿에 해당 패턴을 추가하거나 새 템플릿을 최소한으로 생성해야 합니다.

3. WHEN 템플릿을 수정할 때 THEN SAP RAP 표준 네이밍 컨벤션(ZI*\*, ZR*\_, ZC\_\_ 등)을 준수해야 합니다.

### Requirement 2: 기존 템플릿 개선

**User Story:** MCP 서버 개발자로서, 기존 템플릿이 zsport 분석에서 발견된 모든 중요한 어노테이션과 패턴을 포함하도록 개선되기를 원합니다. 이를 통해 생성된 코드가 SAP 표준을 완전히 준수할 수 있습니다.

#### Acceptance Criteria

1. WHEN `interface_view.cds.j2` 템플릿을 사용할 때 THEN 다음 기능이 포함되어야 합니다:

   - `@VDM.viewType: #COMPOSITE` 어노테이션
   - `@ObjectModel.usageType` 정의
   - `@ObjectModel.semanticKey` 지원
   - `@ObjectModel.text.element` 텍스트 연관 지원
   - `@Consumption.valueHelpDefinition` Value Help 정의
   - `@Search` 어노테이션 지원
   - `@Semantics` 어노테이션 (user, systemDateTime, text 등)

2. WHEN `consumption_view.cds.j2` 템플릿을 사용할 때 THEN 다음 기능이 포함되어야 합니다:

   - `provider contract transactional_query` 선언
   - `@UI.textArrangement` 지원
   - `@Semantics.largeObject` 첨부파일 지원
   - `redirected to composition child` 구문 지원
   - Association redirection 패턴

3. WHEN `behavior_definition.bdef.j2` 템플릿을 사용할 때 THEN 다음 기능이 포함되어야 합니다:

   - `early numbering` 지원
   - `lock master total etag` Draft 패턴 지원
   - `field ( mandatory : create )` 조건부 필드 제어
   - `field ( readonly : update )` 업데이트 시 읽기 전용 필드
   - Draft actions (Edit, Activate, Discard, Resume, Prepare)
   - Composition associations 지원
   - Child behavior의 `lock dependent by`, `authorization dependent by` 패턴

4. WHEN `behavior_implementation.abap.j2` 템플릿을 사용할 때 THEN 다음 기능이 포함되어야 합니다:

   - Early numbering 메서드 구현 스켈레톤
   - Lock master 메서드 구현 스켈레톤
   - 더 상세한 validation 예제 (필드별 에러 메시지)
   - Determination 예제 개선
   - Action 구현 예제 개선

5. WHEN `service_definition.srvd.j2` 템플릿을 사용할 때 THEN 연관된 엔티티 자동 노출 기능이 개선되어야 합니다.

6. WHEN `service_binding.srvb.j2` 템플릿을 사용할 때 THEN 올바른 binding type 구문이 사용되어야 합니다.

### Requirement 3: 템플릿 문서화 및 예제

**User Story:** MCP 서버 사용자로서, 각 템플릿의 사용법과 필요한 입력 데이터 구조를 명확히 이해하고 싶습니다. 이를 통해 템플릿을 올바르게 활용할 수 있습니다.

#### Acceptance Criteria

1. WHEN 템플릿 디렉토리를 확인할 때 THEN `README.md` 파일이 존재해야 합니다.

2. WHEN `README.md`를 읽을 때 THEN 다음 정보가 포함되어야 합니다:

   - 각 템플릿의 목적과 사용 시나리오
   - 템플릿별 필수 입력 데이터 구조 (JSON 스키마 형식)
   - 템플릿 사용 예제 (최소 2개 이상)
   - zsport 프로젝트 패턴과의 매핑 정보

3. WHEN 각 템플릿 파일을 열 때 THEN 파일 상단에 주석으로 다음이 포함되어야 합니다:
   - 템플릿 설명
   - 필수 변수 목록
   - 선택적 변수 목록
   - 사용 예제 링크

### Requirement 4: 템플릿 검증 (테스트 작성 불필요)

**User Story:** MCP 서버 개발자로서, 템플릿이 올바르게 작동하는지 빠르게 검증하고 싶습니다. 단, 자동화된 테스트 작성은 불필요합니다.

#### Acceptance Criteria

1. WHEN 템플릿을 수정할 때 THEN 다음 항목을 수동으로 확인해야 합니다:

   - Jinja2 구문 오류 여부
   - 필수 변수 존재 여부
   - 생성된 코드의 기본 구조

2. WHEN 템플릿 검증이 필요할 때 THEN 간단한 렌더링 테스트로 확인하되, 별도의 테스트 파일은 작성하지 않습니다.

3. WHEN 템플릿 수정이 완료될 때 THEN zsport/eAccounting/SAP 공식 예제와 육안으로 비교하여 검증합니다.

### Requirement 5: 템플릿 매니저 개선

**User Story:** MCP 서버 개발자로서, 템플릿을 쉽게 관리하고 렌더링할 수 있는 개선된 TemplateManager를 사용하고 싶습니다. 이를 통해 템플릿 기반 코드 생성을 더 효율적으로 수행할 수 있습니다.

#### Acceptance Criteria

1. WHEN TemplateManager를 사용할 때 THEN 다음 기능이 제공되어야 합니다:

   - 템플릿 목록 조회
   - 템플릿 유효성 검증
   - 템플릿 렌더링 (데이터 바인딩)
   - 렌더링 결과 검증

2. WHEN 템플릿을 렌더링할 때 THEN 누락된 필수 변수에 대한 명확한 에러 메시지가 제공되어야 합니다.

3. WHEN 여러 템플릿을 순차적으로 렌더링할 때 THEN 의존성 순서가 자동으로 관리되어야 합니다 (예: Interface View → Root View → Consumption View).

4. WHEN 템플릿 렌더링 결과를 저장할 때 THEN 적절한 파일 확장자와 디렉토리 구조가 자동으로 생성되어야 합니다.

### Requirement 6: zsport 패턴 통합

**User Story:** MCP 서버 사용자로서, zsport 프로젝트에서 분석된 실제 패턴을 템플릿에 쉽게 적용하고 싶습니다. 이를 통해 검증된 SAP RAP 패턴을 재사용할 수 있습니다.

#### Acceptance Criteria

1. WHEN zsport 패턴 문서를 참조할 때 THEN 각 패턴이 어떤 템플릿에 매핑되는지 명확해야 합니다.

2. WHEN 템플릿을 사용할 때 THEN zsport 프로젝트의 네이밍 컨벤션이 기본값으로 적용되어야 합니다:

   - Table fields: snake_case (UPPERCASE)
   - CDS fields: PascalCase
   - Draft table fields: No underscore (PascalCase)

3. WHEN 템플릿을 사용할 때 THEN zsport 프로젝트의 표준 ABP 필드가 자동으로 포함되어야 합니다:

   - CREATED_BY (ABP_CREATION_USER)
   - CREATED_AT (ABP_CREATION_TSTMPL)
   - LOCAL_LAST_CHANGED_BY (ABP_LOCINST_LASTCHANGE_USER)
   - LOCAL_LAST_CHANGED_AT (ABP_LOCINST_LASTCHANGE_TSTMPL)
   - LAST_CHANGED_AT (ABP_LASTCHANGE_TSTMPL)

4. WHEN Association을 정의할 때 THEN zsport 프로젝트의 cardinality 패턴이 지원되어야 합니다:

   - `[1..1]` - Required association
   - `[0..1]` - Optional association
   - `[1..*]` - Required composition
   - `[0..*]` - Optional composition

5. WHEN Value Help View를 생성할 때 THEN zsport 프로젝트의 `_STDVH` 네이밍 컨벤션과 UI 어노테이션 패턴이 적용되어야 합니다.

### Requirement 7: 템플릿 확장성

**User Story:** MCP 서버 개발자로서, 프로젝트별 커스텀 템플릿을 추가하거나 기존 템플릿을 확장할 수 있기를 원합니다. 이를 통해 조직의 특정 요구사항을 반영할 수 있습니다.

#### Acceptance Criteria

1. WHEN 커스텀 템플릿 디렉토리를 지정할 때 THEN 시스템이 기본 템플릿과 커스텀 템플릿을 모두 인식해야 합니다.

2. WHEN 동일한 이름의 템플릿이 기본과 커스텀에 모두 존재할 때 THEN 커스텀 템플릿이 우선순위를 가져야 합니다.

3. WHEN 템플릿 상속 기능을 사용할 때 THEN Jinja2의 `{% extends %}` 구문이 지원되어야 합니다.

4. WHEN 템플릿 매크로를 정의할 때 THEN 여러 템플릿에서 재사용 가능해야 합니다.

---

**문서 작성일**: 2025-10-20
**작성자**: Kiro AI Assistant
**기반 분석**: zsport 프로젝트 패턴 분석 (zsport/패턴분석요약.md, zsport/cds_template.md, zsport/table_template.ddls, zsport/behavior_template.bdef)

### Requirement 8: eAccounting 프로젝트 패턴 통합

**User Story:** MCP 서버 사용자로서, eAccounting 프로젝트의 실제 개발 가이드와 패턴을 템플릿에 반영하고 싶습니다. 이를 통해 실무 프로젝트에서 검증된 패턴을 재사용할 수 있습니다.

#### Acceptance Criteria

1. WHEN eAccounting 가이드 문서를 참조할 때 THEN 다음 패턴이 템플릿에 반영되어야 합니다:

   - 모듈별 네이밍 컨벤션 (COMM, BUDG, CARD, APPR, GL, ORG, AUTH)
   - UI Annotation 표준 패턴 (List Report, Object Page)
   - Value Help 관리 원칙 및 구현 패턴
   - EML(Entity Manipulation Language) 표준 패턴
   - Behavior Method 구현 패턴 (Validation, Determination, Action)

2. WHEN 템플릿을 사용할 때 THEN eAccounting 프로젝트의 표준 어노테이션이 자동으로 적용되어야 합니다:

   - `@UI.facet` 정의 (헤더, 탭, 폼 섹션)
   - `@UI.fieldGroup` 정의
   - `@UI.lineItem` 정의 (position, importance)
   - `@UI.selectionField` 정의
   - `@Consumption.filter` 정의 (defaultValue, hidden)

3. WHEN Value Help View를 생성할 때 THEN eAccounting의 Value Help 표준이 적용되어야 합니다:

   - `_VH` 또는 `_STDVH` 접미사 사용
   - 텍스트 테이블 연결 패턴
   - `@ObjectModel.text.association` 사용
   - `@UI.textArrangement: #TEXT_ONLY` 또는 `#TEXT_SEPARATE`

4. WHEN Behavior Definition을 생성할 때 THEN eAccounting의 비즈니스 프로세스 패턴이 지원되어야 합니다:

   - 승인 워크플로우 (submit, approve, reject)
   - 상태 관리 (activate, deactivate)
   - 권한 체크 (checkCreateAuth, checkUpdateAuth, checkDeleteAuth)
   - Side Effects 정의

5. WHEN Behavior Implementation을 생성할 때 THEN eAccounting의 Method 패턴이 포함되어야 합니다:

   - Validation Methods (validate[FieldName])
   - Determination Methods (set[FieldName], calculate[FieldName])
   - Action Methods (비즈니스 액션)
   - Authorization Methods (권한 체크)

6. WHEN 템플릿 문서를 작성할 때 THEN eAccounting 가이드 문서와의 매핑 정보가 포함되어야 합니다:

   - RAP*CDS_View*생성*표준*가이드.md 참조
   - RAP_CDS_View_Quick_Reference.md 참조
   - RAP*CDS_View*자동생성\_템플릿.md 참조
   - RAP*Behavior_AI*명령어\_가이드.md 참조

7. WHEN 모듈별 템플릿을 생성할 때 THEN eAccounting의 모듈 구조가 지원되어야 합니다:
   - 모듈 접두어 자동 적용 (ZI*EA*[MODULE]\_[ENTITY])
   - 모듈별 특화 패턴 (예: BUDG 모듈의 예산 계산 로직)
   - 공통 코드 재사용 (COMM 모듈)

### Requirement 9: SAP 공식 RAP 워크샵 패턴 통합

**User Story:** MCP 서버 사용자로서, SAP 공식 RAP100 및 RAP110 워크샵에서 검증된 패턴을 템플릿에 반영하고 싶습니다. 이를 통해 SAP 표준을 완벽히 준수하는 코드를 생성할 수 있습니다.

#### Acceptance Criteria

1. WHEN SAP RAP100 패턴을 참조할 때 THEN 다음 기능이 템플릿에 반영되어야 합니다:

   - Abstract Entity 패턴 (파라미터 및 결과 타입 정의)
   - Large Object (첨부파일) 패턴 (`@Semantics.largeObject`)
   - Draft 테이블 패턴 (managed with draft)
   - Early numbering 패턴
   - Factory action 패턴 (copyTravel)
   - Instance action with parameter 패턴 (deductDiscount)
   - Draft determine action Prepare 패턴

2. WHEN SAP RAP110 패턴을 참조할 때 THEN 다음 고급 기능이 템플릿에 반영되어야 합니다:

   - Parent-Child composition 패턴 (Travel-Booking)
   - Late numbering 패턴
   - Side effects 정의 (필드 변경 시 자동 업데이트)
   - Business events 패턴 (travel_accepted, travel_rejected)
   - Static factory action 패턴 (createTravel with parameter)
   - Determine action 패턴 (checkDates)
   - Virtual element 패턴 (`@ObjectModel.virtualElementCalculatedBy`)
   - Additional save with full data 패턴
   - Function 패턴 (getDaysToFlight)

3. WHEN Root View를 생성할 때 THEN SAP 공식 패턴이 적용되어야 합니다:

   - Association to standard SAP entities (`/DMO/I_Agency`, `/DMO/I_Customer`, `I_Currency`)
   - Composition for child entities
   - Proper semantics annotations (`@Semantics.amount.currencyCode`, `@Semantics.largeObject`)
   - Public associations exposure

4. WHEN Consumption View를 생성할 때 THEN SAP 공식 패턴이 적용되어야 합니다:

   - `provider contract transactional_query`
   - `@Search.searchable` with `@Search.defaultSearchElement`
   - `@ObjectModel.semanticKey`
   - Text element associations (`_OverallStatus._Text.Text as OverallStatusText : localized`)
   - Association redirection (`redirected to composition child`)
   - Virtual elements for calculated fields

5. WHEN Behavior Definition을 생성할 때 THEN SAP 공식 패턴이 적용되어야 합니다:

   - `managed implementation in class` with `strict (2)`
   - `with draft` 지원
   - `etag master` and `lock master total etag`
   - `authorization master (global)` 또는 `authorization dependent by`
   - `early numbering` 또는 `late numbering`
   - Field controls (`readonly`, `mandatory`)
   - CRUD operations with features
   - Validations, Determinations, Actions
   - Side effects 정의
   - Business events 정의
   - Draft actions (Edit, Activate, Discard, Resume, Prepare)
   - Field mapping

6. WHEN Child entity behavior를 정의할 때 THEN SAP 공식 패턴이 적용되어야 합니다:

   - `lock dependent by _Parent`
   - `authorization dependent by _Parent`
   - `late numbering` for child entities
   - Side effects affecting parent fields
   - Association to parent `with draft`

7. WHEN 템플릿 문서를 작성할 때 THEN SAP 공식 워크샵 참조가 포함되어야 합니다:
   - RAP100 워크샵 링크 및 설명
   - RAP110 워크샵 링크 및 설명
   - 각 패턴의 공식 예제 참조

### Requirement 10: SAP Fiori Feature Showcase 패턴 통합 및 사용자 가이드 생성

**User Story:** MCP 서버 사용자로서, SAP Fiori Feature Showcase에서 검증된 UI 어노테이션 패턴을 템플릿에 반영하고, step-by-step 사용자 요구사항 수집 가이드를 통해 비즈니스 요구사항을 체계적으로 분석하고 싶습니다. 이를 통해 Fiori Elements 기능을 완벽히 활용하는 RAP 애플리케이션을 생성할 수 있습니다.

#### Acceptance Criteria

1. WHEN Fiori Feature Showcase를 분석할 때 THEN 다음 카테고리별 패턴이 식별되어야 합니다:

   - General Features (검색, 필터, 정렬 등)
   - List Report Header (타이틀, 액션, KPI 등)
   - List Report Content (컬럼, 라인 아이템, 테이블 설정 등)
   - Object Page General (네비게이션, 레이아웃 등)
   - Object Page Header (헤더 정보, 이미지, 액션 등)
   - Object Page Content (섹션, 필드 그룹, 폼 등)

2. WHEN 템플릿을 개선할 때 THEN Fiori Feature Showcase의 다음 고급 패턴이 지원되어야 합니다:

   - **Search 패턴**: `@Search.searchable`, `@Search.defaultSearchElement`, `@Search.fuzzinessThreshold`
   - **Value Help 패턴**: Dependent Filter, Collective Value Help, useForValidation
   - **Semantic 패턴**: `@Semantics.imageUrl`, `@Semantics.eMail.address`, `@Semantics.telephone.type`
   - **Communication Fields**: Email, Telephone 필드 지원
   - **Timezone 패턴**: `@Semantics.timeZone`, `@Semantics.timeZoneReference`
   - **Stream 패턴**: `@Semantics.largeObject` with mimeType, fileName, acceptableMimeTypes
   - **Side Effects 패턴**: Field affects field, Action affects field, Determine action affects messages
   - **Features Control**: Instance-based dynamic field/action control
   - **Draft Actions**: Edit, Activate, Discard, Resume, Prepare with validations
   - **Default Functions**: GetDefaultsForCreate, GetDefaultsForSelectInstance, GetDefaultsForChild

3. WHEN 사용자 요구사항 수집 가이드를 생성할 때 THEN 다음 구조를 따라야 합니다:

   - **Step 1: 비즈니스 엔티티 식별**
     - 주요 엔티티 및 관계 파악
     - 마스터 데이터 vs 트랜잭션 데이터 구분
   - **Step 2: UI 요구사항 수집**
     - List Report 요구사항 (어떤 컬럼, 필터, 액션이 필요한가?)
     - Object Page 요구사항 (어떤 섹션, 필드 그룹이 필요한가?)
   - **Step 3: 비즈니스 로직 요구사항**
     - Validations (어떤 검증이 필요한가?)
     - Determinations (어떤 자동 계산/설정이 필요한가?)
     - Actions (어떤 비즈니스 액션이 필요한가?)
   - **Step 4: 데이터 모델 요구사항**
     - 필드 타입 및 제약사항
     - 연관 관계 (Association, Composition)
     - Value Help 요구사항
   - **Step 5: 권한 및 보안 요구사항**
     - 필드 레벨 권한
     - 액션 레벨 권한
     - 인스턴스 기반 권한

4. WHEN 가이드를 작성할 때 THEN 각 단계마다 다음 정보가 포함되어야 합니다:

   - 질문 템플릿 (사용자에게 물어볼 질문들)
   - 예제 답변 (Fiori Feature Showcase 기반)
   - 해당 패턴의 템플릿 매핑 (어떤 템플릿에 반영되는가?)
   - 코드 예제 (Fiori Feature Showcase 실제 코드)

5. WHEN Behavior Definition 템플릿을 개선할 때 THEN Fiori Feature Showcase의 다음 패턴이 지원되어야 합니다:

   - `strict ( 2 )` 모드
   - `features : instance` 동적 제어
   - `default function` for create/action/CBA
   - `determine action` with validations
   - `side effects` 정의
   - `factory action` 패턴
   - `deep parameter` 지원
   - `result [1] $self` 패턴

6. WHEN CDS View 템플릿을 개선할 때 THEN Fiori Feature Showcase의 다음 패턴이 지원되어야 합니다:

   - `@ObjectModel.semanticKey` 정의
   - `@ObjectModel.foreignKey.association` 참조
   - `cast ( field as SimpleType preserving type )` 패턴
   - Multiple value help definitions with qualifiers
   - `additionalBinding` for dependent filters
   - `usage: #FILTER` vs `usage: #RESULT`

7. WHEN 가이드 문서를 생성할 때 THEN 다음 형식을 따라야 합니다:

   - Markdown 형식
   - 각 단계별 체크리스트
   - 인터랙티브 질문-답변 형식
   - Fiori Feature Showcase 참조 링크
   - 생성될 아티팩트 미리보기

8. WHEN 템플릿 검증을 수행할 때 THEN Fiori Feature Showcase의 실제 코드와 비교하여 다음을 확인해야 합니다:
   - 모든 주요 어노테이션 포함 여부
   - Behavior 패턴 일치 여부
   - Side effects 정의 정확성
   - Association/Composition 구조 일치성

---

**문서 업데이트일**: 2025-10-20
**업데이트 내용**: Requirement 10 추가 - SAP Fiori Feature Showcase 패턴 통합 및 사용자 요구사항 수집 가이드
