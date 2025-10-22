# Value Help 상세 설계

## Value Help 전용 CDS Views

### 1. ZI_EACODE_VH (공통코드 Value Help)

공통코드 선택을 위한 Value Help View입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
  key CodeId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      CodeValue,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      CodeNameKo,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #LOW
      CodeNameEn,

      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsActive
}
where
  IsActive = 'Y'
```

### 2. ZI_EACODE_BY_GROUP_VH (코드 그룹별 Value Help)

특정 코드 그룹에 속한 코드만 표시하는 컨텍스트 기반 Value Help입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '코드 그룹별 공통코드 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_BY_GROUP_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
  key CodeId,

      @Consumption.filter.mandatory: true
      CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      CodeValue,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      CodeNameKo,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #LOW
      CodeNameEn,

      CodeDesc,
      SortOrder,
      IsActive
}
where
  IsActive = 'Y'
```

### 3. ZI_EACODE_TREE_VH (계층형 코드 Value Help)

부모-자식 관계를 가진 계층형 코드를 표시하는 Value Help입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '계층형 공통코드 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_TREE_VH
  as select from ZI_EACODE as Code
  association [0..1] to ZI_EACODE as _Parent on Code.ParentCodeId = _Parent.CodeId
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
  key Code.CodeId,

      Code.CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      Code.CodeValue,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #MEDIUM
      @Semantics.text: true
      Code.CodeNameKo,

      Code.CodeNameEn,
      Code.CodeDesc,
      Code.ParentCodeId,

      @Semantics.text: true
      _Parent.CodeNameKo as ParentCodeName,

      Code.SortOrder,
      Code.IsActive
}
where
  Code.IsActive = 'Y'
```

### 4. ZI_SETTING_CATEGORY_VH (설정 카테고리 Value Help)

시스템 설정 카테고리 선택을 위한 Value Help입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '설정 카테고리 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_SETTING_CATEGORY_VH
  as select from ZI_SETTING
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @Semantics.text: true
  key SettingCategory,

      count(*) as CategoryCount
}
where
  IsActive = 'Y'
group by
  SettingCategory
```

### 5. ZI_FISCAL_YEAR_VH (회계연도 Value Help)

회계연도 선택을 위한 Value Help입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '회계연도 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_FISCAL_YEAR_VH
  as select from ZI_FISCAL_YEAR
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
  key FiscalYearId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @Semantics.text: true
      FiscalYear,

      StartDate,
      EndDate,
      FiscalStatus,
      IsCurrent,

      @Semantics.text: true
      Description
}
```

### 6. ZI_CURRENT_FISCAL_YEAR_VH (현재 회계연도 Value Help)

현재 활성화된 회계연도만 표시하는 Value Help입니다.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '현재 회계연도 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_CURRENT_FISCAL_YEAR_VH
  as select from ZI_FISCAL_YEAR
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
  key FiscalYearId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.8
      @Search.ranking: #HIGH
      @Semantics.text: true
      FiscalYear,

      StartDate,
      EndDate,
      FiscalStatus,

      @Semantics.text: true
      Description
}
where
  FiscalStatus = 'OPEN'
  or FiscalStatus = 'CURRENT'
```

## Value Help 어노테이션 적용 예시

### ZC_EACODE에 Value Help 적용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_EACODE_BY_GROUP_VH',
      element: 'CodeValue'
    },
    additionalBinding: [
      { localElement: 'CodeGroup', element: 'CodeGroup', usage: #FILTER },
      { localElement: 'CodeValue', element: 'CodeValue' }
    ],
    presentationVariant: [
      {
        sortOrder: [
          { by: 'SortOrder', direction: #ASC },
          { by: 'CodeValue', direction: #ASC }
        ],
        visualizations: [
          { type: #AS_LINEITEM }
        ]
      }
    ]
  }
]
CodeValue;
```

### ZC_SETTING에 Value Help 적용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_EACODE_BY_GROUP_VH',
      element: 'CodeValue'
    },
    additionalBinding: [
      { localElement: 'SettingType', element: 'CodeValue' },
      { element: 'CodeGroup', constantValue: 'SETTING_TYPE' }
    ]
  }
]
SettingType;
```

## Value Help 사용 시나리오

### 시나리오 1: 단순 Value Help (코드 그룹 선택)

사용자가 코드 그룹 필드를 클릭하면:

1. ZI_EACODE_VH에서 모든 활성 코드 그룹 목록 표시
2. 한글/영문 검색 가능
3. 코드 그룹 기준 오름차순 정렬

### 시나리오 2: 컨텍스트 기반 Value Help (코드 값 선택)

사용자가 코드 값 필드를 클릭하면:

1. 이미 선택된 코드 그룹을 기준으로 필터링
2. ZI_EACODE_BY_GROUP_VH에서 해당 그룹의 코드만 표시
3. 정렬 순서 → 코드 값 기준 정렬

### 시나리오 3: 계층형 Value Help (상위 코드 선택)

사용자가 상위 코드 필드를 클릭하면:

1. ZI_EACODE_TREE_VH에서 계층 구조 표시
2. 상위 코드 이름과 함께 표시
3. 현재 코드 그룹 내의 코드만 표시

### 시나리오 4: 도메인 고정값 Value Help (설정 타입 선택)

사용자가 설정 타입 필드를 클릭하면:

1. ZI_EACODE_BY_GROUP_VH에서 'SETTING_TYPE' 그룹의 코드 표시
2. STRING, NUMBER, BOOLEAN, JSON 옵션 표시
3. 한글 이름으로 표시

### 시나리오 5: 동적 필터링 Value Help (회계연도 선택)

사용자가 회계연도 필드를 클릭하면:

1. ZI_CURRENT_FISCAL_YEAR_VH에서 OPEN 또는 CURRENT 상태의 회계연도만 표시
2. 최신 연도부터 표시
3. 회계연도 설명과 함께 표시

## Value Help 성능 최적화

### 1. 인덱스 활용

```sql
-- ZEA_CODE 테이블 인덱스
CREATE INDEX zea_code~001 ON zea_code (code_group, is_active);
CREATE INDEX zea_code~002 ON zea_code (code_group, code_value, is_active);
CREATE INDEX zea_code~003 ON zea_code (parent_code_id, is_active);
```

### 2. Result Set Size 제한

```abap
@ObjectModel.resultSet.sizeCategory: #XS  // 최대 100건
@ObjectModel.resultSet.sizeCategory: #S   // 최대 1,000건
@ObjectModel.resultSet.sizeCategory: #M   // 최대 10,000건
```

### 3. 검색 최적화

```abap
@Search.defaultSearchElement: true        // 기본 검색 필드
@Search.fuzzinessThreshold: 0.8          // 유사도 임계값 (0.0 ~ 1.0)
@Search.ranking: #HIGH                    // 검색 우선순위
```

## Value Help 테스트 체크리스트

- [ ] 모든 Value Help가 검색 가능한가?
- [ ] 한글과 영문 모두 검색되는가?
- [ ] 컨텍스트 기반 필터링이 작동하는가?
- [ ] 정렬 순서가 올바른가?
- [ ] 대량 데이터에서 성능이 양호한가?
- [ ] Value Help 팝업의 컬럼 구성이 직관적인가?
- [ ] 선택한 값이 올바르게 필드에 반영되는가?
- [ ] 필수 필드에서 Value Help 사용 시 유효성 검증이 작동하는가?

## Value Help 다국어 지원

### 텍스트 어노테이션 활용

```abap
@Semantics.text: true
CodeNameKo,

@Semantics.language: 'KO'
CodeNameKo,

@Semantics.language: 'EN'
CodeNameEn,
```

### 다국어 검색 지원

```abap
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.8
@Search.ranking: #MEDIUM
CodeNameKo,

@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.8
@Search.ranking: #LOW
CodeNameEn,
```

사용자가 한글 또는 영문으로 검색하면 두 필드 모두에서 검색이 수행됩니다.

## Value Help 에러 처리

### 1. Value Help 데이터 없음

```abap
IF lt_value_help IS INITIAL.
  APPEND VALUE #(
    %tky = ls_entity-%tky
    %msg = new_message_with_text(
      severity = if_abap_behv_message=>severity-information
      text = '선택 가능한 데이터가 없습니다'
    )
  ) TO reported-entity.
ENDIF.
```

### 2. 필수 필터 누락

```abap
@Consumption.filter.mandatory: true
CodeGroup,
```

사용자가 필수 필터를 제공하지 않으면 Value Help가 열리지 않습니다.

### 3. 권한 없음

```abap
@AccessControl.authorizationCheck: #CHECK
```

사용자가 권한이 없는 데이터는 Value Help에 표시되지 않습니다.

## Value Help 모범 사례

1. **명확한 컬럼 레이블**: 사용자가 이해하기 쉬운 한글 레이블 사용
2. **적절한 컬럼 수**: 3~5개 컬럼이 가장 이상적
3. **정렬 순서**: 사용자가 가장 자주 찾는 순서로 정렬
4. **검색 필드**: 가장 중요한 필드를 기본 검색 필드로 설정
5. **컨텍스트 필터링**: 불필요한 데이터는 미리 필터링
6. **성능 고려**: 대량 데이터는 페이지네이션 적용
7. **일관성**: 유사한 필드는 동일한 Value Help 패턴 사용
8. **접근성**: 키보드만으로도 Value Help 사용 가능하도록 설계

## 다른 모듈에서 Value Help 재사용

### 예시: 예산 모듈에서 공통코드 Value Help 사용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_EACODE_BY_GROUP_VH',
      element: 'CodeValue'
    },
    additionalBinding: [
      { localElement: 'BudgetType', element: 'CodeValue' },
      { element: 'CodeGroup', constantValue: 'BUDGET_TYPE' }
    ]
  }
]
BudgetType;
```

### 예시: 분개 모듈에서 회계연도 Value Help 사용

```abap
@Consumption.valueHelpDefinition: [
  {
    entity: {
      name: 'ZI_CURRENT_FISCAL_YEAR_VH',
      element: 'FiscalYear'
    }
  }
]
FiscalYear;
```

## Value Help UI 커스터마이징

### Metadata Extension에서 Value Help 컬럼 정의

```abap
@Metadata.layer: #CORE
annotate view ZC_EACODE with
{
  @EndUserText.label: '코드 그룹'
  @Consumption.valueHelpDefinition: [
    {
      entity: {
        name: 'ZI_EACODE_VH',
        element: 'CodeGroup'
      },
      presentationVariant: [
        {
          sortOrder: [
            { by: 'CodeGroup', direction: #ASC }
          ],
          visualizations: [
            { type: #AS_LINEITEM }
          ]
        }
      ]
    }
  ]
  CodeGroup;
}
```

## Value Help 개발 가이드라인

### 1. Value Help View 명명 규칙

- 기본 Value Help: `ZI_{ENTITY}_VH`
- 컨텍스트 기반: `ZI_{ENTITY}_BY_{CONTEXT}_VH`
- 필터링된 View: `ZI_{FILTER}_{ENTITY}_VH`

### 2. 필수 어노테이션

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '{설명}'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
```

### 3. 검색 필드 설정

```abap
@Search.defaultSearchElement: true
@Search.fuzzinessThreshold: 0.8
@Search.ranking: #HIGH
```

### 4. 텍스트 필드 설정

```abap
@Semantics.text: true
CodeNameKo,
```

### 5. 필터 설정

```abap
@Consumption.filter.mandatory: true
CodeGroup,
```

## Value Help 문서화

각 Value Help View에는 다음 정보를 문서화해야 합니다:

1. **목적**: Value Help의 사용 목적
2. **사용 위치**: 어떤 필드에서 사용되는지
3. **필터 조건**: 적용되는 필터 조건
4. **정렬 순서**: 기본 정렬 순서
5. **검색 필드**: 검색 가능한 필드 목록
6. **성능 고려사항**: 대량 데이터 처리 방법
