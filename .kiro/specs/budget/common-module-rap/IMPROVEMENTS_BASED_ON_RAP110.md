# Common Module RAP 설계 보완점 (RAP100/110 공식 워크샵 기준)

## 📋 문서 정보

- **작성일**: 2025-10-22
- **기준**: SAP 공식 RAP100, RAP110 워크샵
- **대상**: .kiro/specs/budget/common-module-rap/design.md
- **검토자**: Claude Code (RAP Skills 업데이트 후)

---

## 🎯 Executive Summary

현재 Common Module RAP 설계는 **기본 구조는 양호**하나, SAP 공식 RAP100/RAP110 워크샵의 고급 패턴과 비교 시 **다음 영역에서 보완이 필요**합니다:

| 영역                | 현재 상태 | 목표 상태 | 우선순위    |
| ------------------- | --------- | --------- | ----------- |
| Interface View 설계 | ⚠️ 오류   | ✅ 정확   | 🔴 Critical |
| Numbering 전략      | ❌ 누락   | ✅ 정의   | 🔴 Critical |
| Side Effects        | ❌ 없음   | ✅ 구현   | 🔴 Critical |
| Advanced Actions    | ⚠️ 부족   | ✅ 완전   | 🟠 High     |
| Functions           | ❌ 없음   | ✅ 구현   | 🟠 High     |
| Business Events     | ❌ 없음   | ✅ 구현   | 🟠 High     |
| Value Help 최적화   | 🟡 양호   | ✅ 최적   | 🟡 Medium   |
| OData Streams       | ❌ 대안만 | ✅ 표준   | 🟡 Medium   |

---

## 🔴 CRITICAL: 즉시 수정 필요

### 1. Interface View 설계 오류 ⭐⭐⭐⭐⭐

#### ❌ 현재 설계 (design.md:56-68)

```markdown
#### 1. Interface View (ZI\_\*) - 데이터 계층

- **금지사항**:
  - Association 정의 금지 // ❌ 이것은 잘못된 정보입니다!
```

#### 🚨 문제점

**공식 RAP100/110 워크샵에 따르면 Interface View에서 Association 정의는 필수입니다!**

#### ✅ 올바른 설계 (RAP100/110 기준)

**@VDM.viewType 3가지 패턴:**

##### 1) BASIC Interface View

```abap
@VDM.viewType:#BASIC
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
define view entity ZI_EACODE
  as select from zea_code

  // ✅ Association 정의 가능! (Text, Value Help, 참조 엔티티)
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId

  // ✅ Text association (다국어 지원)
  association [0..*] to ZI_EACODE_TEXT as _Text
    on $projection.CodeId = _Text.CodeId
{
  key code_id as CodeId,

  // ✅ @ObjectModel.text.element 사용 가능
  @ObjectModel.text.element: ['CodeNameKo']
  code_value as CodeValue,

  // ✅ @Semantics 어노테이션
  @Semantics.text: true
  code_name_ko as CodeNameKo,

  parent_code_id as ParentCodeId,

  // ✅ Association 노출
  _ParentCode,
  _Text
}
```

**허용사항:**

- ✅ Association 정의 (Text, Value Help, 참조)
- ✅ @ObjectModel.text.element
- ✅ @Semantics 어노테이션
- ✅ 필드명 변환 (snake_case → PascalCase)

**금지사항:**

- ❌ Composition (Root View에서만)
- ❌ Draft 관련 (Root View에서만)
- ❌ Behavior 연결 (Root View에서만)

##### 2) COMPOSITE Interface View (복잡한 비즈니스 로직)

```abap
@VDM.viewType:#COMPOSITE
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 인터페이스 뷰'
define view entity ZI_SETTING
  as select from zea_setting

  // ✅ 다중 Association
  association [1..1] to ZI_SETTING_TEXT as _Text
    on  $projection.SettingKey = _Text.SettingKey
    and _Text.Language = $session.system_language  // ✅ 세션 변수

  association [0..1] to ZI_EACODE as _TypeCode
    on  _TypeCode.CodeGroup = 'SETTING_TYPE'
    and _TypeCode.CodeValue = $projection.SettingType
{
  key setting_id as SettingId,

  // ✅ Calculated fields
  @Semantics.text: true
  _Text.SettingName as SettingName,

  // ✅ CASE expression
  case setting_type
    when 'STRING' then '문자열'
    when 'NUMBER' then '숫자'
    when 'BOOLEAN' then '부울'
    when 'JSON' then 'JSON'
    else '알 수 없음'
  end as SettingTypeText,

  // ✅ CAST
  cast('DEFAULT' as abap.char(10)) as DefaultCategory,

  // ✅ CONCAT
  concat_with_space(_Text.SettingName, concat('(', concat(setting_key, ')')), 1) as FullName,

  setting_key as SettingKey,
  setting_value as SettingValue,
  setting_type as SettingType,

  // ✅ Associations 노출
  _Text,
  _TypeCode
}
```

**허용사항:**

- ✅ 모든 BASIC 기능
- ✅ Calculated fields (CASE, CAST, CONCAT)
- ✅ WHERE 절
- ✅ JOIN (다중 테이블)
- ✅ Aggregation (SUM, AVG, COUNT)
- ✅ 세션 변수 ($session.\*)

##### 3) CONSUMPTION Interface View (Value Help 전용)

```abap
@VDM.viewType:#CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Value Help'
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  @Search.ranking: #HIGH
  key CodeId,

  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  @Search.ranking: #HIGH
  CodeValue,

  @Semantics.text: true
  CodeNameKo,

  SortOrder
}
where IsActive = 'Y'
```

#### 📝 수정 필요 사항

**design.md 56-94라인 전체를 다음과 같이 수정:**

````markdown
### RAP 3-Layer 아키텍처 원칙 (공식 RAP100/110 기준)

#### 1. Interface View (ZI\_\*) - 데이터 모델 계층

Interface View는 @VDM.viewType에 따라 3가지 패턴으로 구분됩니다.

**Pattern A: @VDM.viewType:#BASIC (기본 - 가장 많이 사용)**

**목적**: 단일 테이블 매핑 + 기본 Association

**허용사항**:

- ✅ Association 정의 (Text, Value Help, 참조 엔티티)
- ✅ @ObjectModel.text.element
- ✅ @Semantics 어노테이션 (user.createdBy, systemDateTime.createdAt 등)
- ✅ 필드명 변환 (snake_case → PascalCase)

**금지사항**:

- ❌ Composition (Root View에서만 정의)
- ❌ Draft 관련 어노테이션
- ❌ Behavior 연결
- ❌ Calculated fields (COMPOSITE에서 사용)
- ❌ WHERE 절 (COMPOSITE 또는 CONSUMPTION에서)

**사용 시기**: 단일 테이블 기본 매핑 (90% 케이스)

---

**Pattern B: @VDM.viewType:#COMPOSITE (복합)**

**목적**: 복잡한 비즈니스 로직, 다중 테이블 JOIN

**허용사항**:

- ✅ BASIC의 모든 기능
- ✅ Calculated fields (CASE, CAST, CONCAT)
- ✅ WHERE 절
- ✅ 다중 테이블 JOIN
- ✅ Aggregation (SUM, AVG, COUNT, MAX, MIN)
- ✅ 세션 변수 ($session.system_language, $session.user)

**사용 시기**:

- 다중 테이블 JOIN 필요
- 복잡한 계산 필드 필요
- 비즈니스 로직이 복잡한 경우

---

**Pattern C: @VDM.viewType:#CONSUMPTION (Value Help 전용)**

**목적**: Value Help 최적화

**허용사항**:

- ✅ UNION
- ✅ Domain 고정값 조회
- ✅ Aggregation
- ✅ WHERE 절 (필터링)
- ✅ @Search 어노테이션

**사용 시기**: Value Help 전용 View

---

#### 📚 각 패턴별 상세 예제 코드

이 섹션에서는 각 @VDM.viewType 패턴의 실제 구현 예제를 제공합니다.

##### 예제 1: BASIC Pattern - 공통코드 (ZI_EACODE)

**파일**: `zi_eacode.ddls.asddls`

```abap
@VDM.viewType: #BASIC
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - 인터페이스 뷰'
@ObjectModel.dataCategory: #TEXT
define view entity ZI_EACODE
  as select from zea_code

  // ✅ Text Association (다국어 지원)
  association [0..*] to ZI_EACODE_TEXT as _Text
    on $projection.CodeId = _Text.CodeId

  // ✅ Parent Code Association (계층 구조)
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId

  // ✅ Value Help Association
  association [0..1] to ZI_EACODE_VH as _CodeGroupVH
    on  _CodeGroupVH.CodeGroup = 'CODE_GROUP'
    and _CodeGroupVH.CodeValue = $projection.CodeGroup
{
      // Key Fields
  key code_id                                                as CodeId,

      // Business Fields
      @ObjectModel.text.element: ['CodeNameKo']
      code_group                                             as CodeGroup,

      @ObjectModel.text.element: ['CodeNameKo']
      code_value                                             as CodeValue,

      @Semantics.text: true
      code_name_ko                                           as CodeNameKo,

      @Semantics.text: true
      code_name_en                                           as CodeNameEn,

      code_description                                       as CodeDescription,

      // Hierarchy Fields
      parent_code_id                                         as ParentCodeId,
      @Semantics.text: true
      _ParentCode.CodeNameKo                                 as ParentCodeName,

      // System Fields
      @Semantics.quantity.unitOfMeasure: 'SortOrderUnit'
      sort_order                                             as SortOrder,
      cast( '' as abap.unit( 3 ) )                           as SortOrderUnit,

      @Semantics.boolean: true
      cast( case is_system
        when 'X' then 'true'
        else 'false'
      end as abap_boolean preserving type )                  as IsSystem,

      @Semantics.boolean: true
      cast( case is_active
        when 'Y' then 'true'
        else 'false'
      end as abap_boolean preserving type )                  as IsActive,

      // Administrative Fields
      @Semantics.user.createdBy: true
      created_by                                             as CreatedBy,

      @Semantics.systemDateTime.createdAt: true
      created_at                                             as CreatedAt,

      @Semantics.user.lastChangedBy: true
      last_changed_by                                        as LastChangedBy,

      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at                                        as LastChangedAt,

      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at                                  as LocalLastChangedAt,

      // Associations
      _Text,
      _ParentCode,
      _CodeGroupVH
}
```
````

**특징**:

- ✅ 단일 테이블 매핑
- ✅ Association 3개 정의 (Text, Parent, Value Help)
- ✅ @ObjectModel.text.element 사용
- ✅ @Semantics 어노테이션 풍부하게 사용
- ✅ CAST를 통한 타입 변환 (boolean, unit)
- ❌ Composition 없음 (Root View에서만)
- ❌ WHERE 절 없음 (COMPOSITE에서 사용)

---

##### 예제 2: BASIC Pattern - 시스템 설정 (ZI_SETTING)

**파일**: `zi_setting.ddls.asddls`

```abap
@VDM.viewType: #BASIC
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 - 인터페이스 뷰'
define view entity ZI_SETTING
  as select from zea_setting

  // ✅ Association to Code (Setting Type)
  association [0..1] to ZI_EACODE as _SettingType
    on  _SettingType.CodeGroup = 'SETTING_TYPE'
    and _SettingType.CodeValue = $projection.SettingType

  // ✅ Association to Code (Setting Category)
  association [0..1] to ZI_EACODE as _SettingCategory
    on  _SettingCategory.CodeGroup = 'SETTING_CATEGORY'
    and _SettingCategory.CodeValue = $projection.SettingCategory
{
      // Key Fields
  key setting_id                as SettingId,

      // Business Fields
      @ObjectModel.text.element: ['SettingName']
      setting_key               as SettingKey,

      @Semantics.text: true
      setting_name              as SettingName,

      setting_value             as SettingValue,

      @ObjectModel.text.element: ['SettingTypeName']
      setting_type              as SettingType,
      _SettingType.CodeNameKo   as SettingTypeName,

      @ObjectModel.text.element: ['SettingCategoryName']
      setting_category          as SettingCategory,
      _SettingCategory.CodeNameKo as SettingCategoryName,

      setting_description       as SettingDescription,

      // System Fields
      @Semantics.boolean: true
      cast( case is_editable
        when 'X' then 'true'
        else 'false'
      end as abap_boolean preserving type ) as IsEditable,

      @Semantics.boolean: true
      cast( case is_encrypted
        when 'X' then 'true'
        else 'false'
      end as abap_boolean preserving type ) as IsEncrypted,

      // Administrative Fields
      @Semantics.user.createdBy: true
      created_by                as CreatedBy,

      @Semantics.systemDateTime.createdAt: true
      created_at                as CreatedAt,

      @Semantics.user.lastChangedBy: true
      last_changed_by           as LastChangedBy,

      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at           as LastChangedAt,

      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at     as LocalLastChangedAt,

      // Associations
      _SettingType,
      _SettingCategory
}
```

**특징**:

- ✅ 단일 테이블 매핑
- ✅ 동일 Association 타입을 2번 사용 (Type, Category)
- ✅ Association을 통한 텍스트 필드 노출
- ✅ Boolean 타입 변환

---

##### 예제 3: COMPOSITE Pattern - 시스템 설정 확장 (ZI_SETTING_EXTENDED)

**파일**: `zi_setting_extended.ddls.asddls`

```abap
@VDM.viewType: #COMPOSITE
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '시스템 설정 확장 - 인터페이스 뷰'
define view entity ZI_SETTING_EXTENDED
  as select from zea_setting

  // ✅ Text Association (세션 언어 필터링)
  association [0..1] to ZI_SETTING_TEXT as _Text
    on  $projection.SettingId = _Text.SettingId
    and _Text.Language        = $session.system_language

  // ✅ Association to Code
  association [0..1] to ZI_EACODE as _TypeCode
    on  _TypeCode.CodeGroup = 'SETTING_TYPE'
    and _TypeCode.CodeValue = $projection.SettingType

  // ✅ Association to History (1:N)
  association [0..*] to ZI_SETTING_HISTORY as _History
    on $projection.SettingId = _History.SettingId
{
  key setting_id                                             as SettingId,

      // ✅ Calculated Field: Full Name
      concat_with_space(
        _Text.SettingName,
        concat( '(', concat( setting_key, ')' ) ),
        1
      )                                                      as FullName,

      // ✅ CASE Expression: Type Text
      case setting_type
        when 'STRING'  then '문자열'
        when 'NUMBER'  then '숫자'
        when 'BOOLEAN' then '부울'
        when 'JSON'    then 'JSON'
        else '알 수 없음'
      end                                                    as SettingTypeText,

      // ✅ CAST: Default Category
      cast( 'DEFAULT' as abap.char(10) )                     as DefaultCategory,

      // ✅ Calculated Field: Value Length
      cast( length( setting_value ) as abap.int4 )           as ValueLength,

      // ✅ Calculated Field: Is Long Value
      cast( case
        when length( setting_value ) > 100 then 'true'
        else 'false'
      end as abap_boolean preserving type )                  as IsLongValue,

      // ✅ Calculated Field: Days Since Modified
      dats_days_between(
        cast( last_changed_at as abap.dats ),
        cast( $session.system_date as abap.dats )
      )                                                      as DaysSinceModified,

      // ✅ Calculated Field: Modified This Month
      cast( case
        when substring( cast( last_changed_at as abap.char(8) ), 1, 6 )
           = substring( cast( $session.system_date as abap.char(8) ), 1, 6 )
        then 'true'
        else 'false'
      end as abap_boolean preserving type )                  as ModifiedThisMonth,

      // Original Fields
      setting_key                                            as SettingKey,
      _Text.SettingName                                      as SettingName,
      setting_value                                          as SettingValue,
      setting_type                                           as SettingType,
      setting_category                                       as SettingCategory,
      setting_description                                    as SettingDescription,

      is_editable                                            as IsEditable,
      is_encrypted                                           as IsEncrypted,

      // Administrative Fields
      @Semantics.user.createdBy: true
      created_by                                             as CreatedBy,

      @Semantics.systemDateTime.createdAt: true
      created_at                                             as CreatedAt,

      @Semantics.user.lastChangedBy: true
      last_changed_by                                        as LastChangedBy,

      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at                                        as LastChangedAt,

      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at                                  as LocalLastChangedAt,

      // Associations
      _Text,
      _TypeCode,
      _History
}
```

**특징**:

- ✅ BASIC의 모든 기능
- ✅ CONCAT, CONCAT_WITH_SPACE 사용
- ✅ CASE 표현식 (다중 조건)
- ✅ LENGTH, SUBSTRING 함수
- ✅ DATS_DAYS_BETWEEN (날짜 계산)
- ✅ $session.system_language, $session.system_date 사용
- ✅ 복잡한 비즈니스 로직 표현

---

##### 예제 4: COMPOSITE Pattern - 다중 테이블 JOIN (ZI_CODE_WITH_USAGE)

**파일**: `zi_code_with_usage.ddls.asddls`

```abap
@VDM.viewType: #COMPOSITE
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 사용 현황 - 인터페이스 뷰'
define view entity ZI_CODE_WITH_USAGE
  as select from zea_code as Code

    // ✅ LEFT OUTER JOIN: Parent Code
    left outer join zea_code as ParentCode
      on Code.parent_code_id = ParentCode.code_id

    // ✅ LEFT OUTER JOIN: Usage Statistics (Aggregation)
    left outer join (
      select
        code_id,
        count(*) as usage_count
      from zea_log
      where log_type = 'CODE_USAGE'
      group by code_id
    ) as UsageStats
      on Code.code_id = UsageStats.code_id

  // ✅ Association
  association [0..1] to ZI_EACODE as _ParentCodeDetails
    on $projection.ParentCodeId = _ParentCodeDetails.CodeId
{
  key Code.code_id                                           as CodeId,

      // ✅ Fields from Main Table
      Code.code_group                                        as CodeGroup,
      Code.code_value                                        as CodeValue,
      Code.code_name_ko                                      as CodeNameKo,
      Code.code_name_en                                      as CodeNameEn,

      // ✅ Fields from Joined Table
      Code.parent_code_id                                    as ParentCodeId,
      ParentCode.code_name_ko                                as ParentCodeName,

      // ✅ Calculated Field: Full Path
      concat_with_space(
        coalesce( ParentCode.code_name_ko, '' ),
        concat( ' > ', Code.code_name_ko ),
        1
      )                                                      as FullPath,

      // ✅ Aggregated Field
      cast( coalesce( UsageStats.usage_count, 0 ) as abap.int4 ) as UsageCount,

      // ✅ Calculated Field: Is Popular
      cast( case
        when coalesce( UsageStats.usage_count, 0 ) > 100 then 'true'
        else 'false'
      end as abap_boolean preserving type )                  as IsPopular,

      // ✅ Calculated Field: Usage Level
      case
        when coalesce( UsageStats.usage_count, 0 ) = 0    then 'UNUSED'
        when coalesce( UsageStats.usage_count, 0 ) < 10   then 'LOW'
        when coalesce( UsageStats.usage_count, 0 ) < 100  then 'MEDIUM'
        else 'HIGH'
      end                                                    as UsageLevel,

      Code.sort_order                                        as SortOrder,
      Code.is_system                                         as IsSystem,
      Code.is_active                                         as IsActive,

      // Administrative Fields
      @Semantics.user.createdBy: true
      Code.created_by                                        as CreatedBy,

      @Semantics.systemDateTime.createdAt: true
      Code.created_at                                        as CreatedAt,

      @Semantics.user.lastChangedBy: true
      Code.last_changed_by                                   as LastChangedBy,

      @Semantics.systemDateTime.lastChangedAt: true
      Code.last_changed_at                                   as LastChangedAt,

      // Association
      _ParentCodeDetails
}
```

**특징**:

- ✅ 다중 테이블 JOIN (LEFT OUTER JOIN)
- ✅ Subquery with Aggregation (COUNT, GROUP BY)
- ✅ COALESCE (NULL 처리)
- ✅ 복잡한 CASE 표현식
- ✅ 계산된 필드 (UsageCount, IsPopular, UsageLevel)

---

##### 예제 5: COMPOSITE Pattern - WHERE 절 필터링 (ZI_ACTIVE_CODES)

**파일**: `zi_active_codes.ddls.asddls`

```abap
@VDM.viewType: #COMPOSITE
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '활성 공통코드 - 인터페이스 뷰'
define view entity ZI_ACTIVE_CODES
  as select from ZI_EACODE

  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId
{
  key CodeId,

      CodeGroup,
      CodeValue,
      CodeNameKo,
      CodeNameEn,
      CodeDescription,

      ParentCodeId,
      _ParentCode.CodeNameKo as ParentCodeName,

      // ✅ Calculated Field: Display Name
      concat_with_space(
        CodeNameKo,
        concat( '(', concat( CodeValue, ')' ) ),
        1
      )                      as DisplayName,

      SortOrder,
      IsSystem,
      IsActive,

      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      LocalLastChangedAt,

      // Association
      _ParentCode
}
// ✅ WHERE Clause: Active Codes Only
where
      IsActive = 'Y'
  and IsSystem = ''  // Non-system codes only
```

**특징**:

- ✅ WHERE 절 필터링
- ✅ Interface View 참조 (ZI_EACODE)
- ✅ 다중 조건 (AND)

---

##### 예제 6: CONSUMPTION Pattern - Value Help (ZI_EACODE_VH)

**파일**: `zi_eacode_vh.ddls.asddls`

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Value Help'

// ✅ Search Configuration
@Search.searchable: true

// ✅ Result Set Size (Performance Optimization)
@ObjectModel.resultSet.sizeCategory: #XS

define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
      // ✅ Search Configuration per Field
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
  key CodeId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
      CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
      CodeValue,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.80
      @Search.ranking: #MEDIUM
      CodeNameKo,

      @Semantics.text: true
      CodeNameEn,

      // ✅ Display Field (not searchable)
      concat_with_space(
        CodeNameKo,
        concat( '(', concat( CodeValue, ')' ) ),
        1
      ) as DisplayName,

      SortOrder,
      IsActive
}
// ✅ WHERE Clause: Active Only
where
  IsActive = 'Y'
```

**특징**:

- ✅ @VDM.viewType:#CONSUMPTION
- ✅ @Search.searchable: true
- ✅ @Search.defaultSearchElement per field
- ✅ @Search.fuzzinessThreshold (0.80-0.90)
- ✅ @Search.ranking (#HIGH, #MEDIUM, #LOW)
- ✅ @ObjectModel.resultSet.sizeCategory: #XS
- ✅ WHERE 절 (활성 코드만)

---

##### 예제 7: CONSUMPTION Pattern - Value Help with Group Filter (ZI_EACODE_BY_GROUP_VH)

**파일**: `zi_eacode_by_group_vh.ddls.asddls`

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 Value Help (그룹별)'

@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS

define view entity ZI_EACODE_BY_GROUP_VH
  as select from ZI_EACODE
{
      // ✅ Filter Field (not displayed in dropdown)
      @Consumption.filter.mandatory: true
      @Search.defaultSearchElement: false
  key CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
  key CodeValue,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.80
      @Search.ranking: #MEDIUM
      CodeNameKo,

      @Semantics.text: true
      CodeNameEn,

      // ✅ Calculated Display Field
      concat_with_space(
        CodeValue,
        concat( '-', CodeNameKo ),
        1
      ) as ValueWithName,

      SortOrder,
      IsActive
}
where
  IsActive = 'Y'
```

**특징**:

- ✅ @Consumption.filter.mandatory: true (필수 필터)
- ✅ 그룹별 필터링 지원
- ✅ 검색 가능 필드와 필터 필드 분리

---

##### 예제 8: CONSUMPTION Pattern - Domain Fixed Values (ZI_SETTING_TYPE_VH)

**파일**: `zi_setting_type_vh.ddls.asddls`

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '설정 타입 Value Help'

@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS

define view entity ZI_SETTING_TYPE_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
  key CodeValue as SettingType,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.80
      @Search.ranking: #MEDIUM
      CodeNameKo as SettingTypeName,

      @Semantics.text: true
      CodeNameEn as SettingTypeNameEn,

      SortOrder
}
// ✅ WHERE Clause: Fixed Group
where
      CodeGroup = 'SETTING_TYPE'
  and IsActive  = 'Y'
```

**특징**:

- ✅ 특정 코드 그룹만 조회 (Domain Fixed Values)
- ✅ 필드명 변경 (CodeValue → SettingType)
- ✅ 간단한 구조

---

##### 예제 9: CONSUMPTION Pattern - UNION (ZI_ALL_ENTITIES_VH)

**파일**: `zi_all_entities_vh.ddls.asddls`

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '전체 엔티티 Value Help'

@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #M

define view entity ZI_ALL_ENTITIES_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
  key CodeId                                as EntityId,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.80
      @Search.ranking: #MEDIUM
      CodeNameKo                            as EntityName,

      cast( 'CODE' as abap.char(20) )       as EntityType,

      IsActive
}
where
  IsActive = 'Y'

// ✅ UNION: Combine Multiple Entities
union select from ZI_SETTING
{
  key SettingId                             as EntityId,

      @Semantics.text: true
      SettingName                           as EntityName,

      cast( 'SETTING' as abap.char(20) )    as EntityType,

      cast( 'Y' as abap.char(1) )           as IsActive
}

union select from ZI_FISCAL_YEAR
{
  key FiscalYearId                          as EntityId,

      @Semantics.text: true
      cast( FiscalYear as abap.char(100) )  as EntityName,

      cast( 'FISCAL_YEAR' as abap.char(20) ) as EntityType,

      cast( 'Y' as abap.char(1) )           as IsActive
}
where
  IsCurrent = 'X'
```

**특징**:

- ✅ UNION (여러 엔티티 결합)
- ✅ CAST를 통한 타입 통일
- ✅ EntityType 구분자 추가
- ✅ 각 UNION 절마다 WHERE 조건 가능

---

##### 예제 10: CONSUMPTION Pattern - Aggregation (ZI_CODE_STATISTICS_VH)

**파일**: `zi_code_statistics_vh.ddls.asddls`

```abap
@VDM.viewType: #CONSUMPTION
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 통계 Value Help'

@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #S

define view entity ZI_CODE_STATISTICS_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @Search.ranking: #HIGH
  key CodeGroup,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.80
      @Search.ranking: #MEDIUM
      max( CodeNameKo )                                      as CodeGroupName,

      // ✅ Aggregation Functions
      @Semantics.quantity.unitOfMeasure: 'CountUnit'
      count(*)                                               as TotalCount,

      @Semantics.quantity.unitOfMeasure: 'CountUnit'
      count( distinct CodeValue )                            as UniqueCodeCount,

      @Semantics.quantity.unitOfMeasure: 'CountUnit'
      sum( case when IsActive = 'Y' then 1 else 0 end )      as ActiveCount,

      @Semantics.quantity.unitOfMeasure: 'CountUnit'
      sum( case when IsSystem = 'X' then 1 else 0 end )      as SystemCount,

      cast( '' as abap.unit(3) )                             as CountUnit,

      // ✅ Calculated Field: Active Percentage
      cast(
        division(
          sum( case when IsActive = 'Y' then 1 else 0 end ) * 100,
          count(*),
          2
        ) as abap.dec(5,2)
      )                                                      as ActivePercentage
}
// ✅ GROUP BY
group by
  CodeGroup
```

**특징**:

- ✅ Aggregation Functions (COUNT, SUM, MAX, AVG)
- ✅ COUNT(DISTINCT ...)
- ✅ CASE 표현식 in Aggregation
- ✅ DIVISION 함수 (나눗셈)
- ✅ GROUP BY 절
- ✅ @Semantics.quantity.unitOfMeasure

---

#### 📋 패턴 선택 가이드

| 요구사항               | 추천 패턴   | 예제      |
| ---------------------- | ----------- | --------- |
| 단일 테이블 기본 매핑  | BASIC       | 예제 1, 2 |
| 복잡한 계산 필드 필요  | COMPOSITE   | 예제 3    |
| 다중 테이블 JOIN       | COMPOSITE   | 예제 4    |
| 필터링된 데이터 뷰     | COMPOSITE   | 예제 5    |
| Value Help (기본)      | CONSUMPTION | 예제 6    |
| Value Help (필터 포함) | CONSUMPTION | 예제 7    |
| Domain 고정값          | CONSUMPTION | 예제 8    |
| 여러 엔티티 통합       | CONSUMPTION | 예제 9    |
| 통계/집계 데이터       | CONSUMPTION | 예제 10   |

---

#### 2. Root View (ZR\_\*) - 비즈니스 로직 계층

**목적**: Behavior Definition 연결, Composition 정의

**책임**:

- ✅ Interface View 참조 (테이블 직접 참조 금지!)
- ✅ Composition 정의 (부모-자식 강한 결합)
- ✅ Association 추가 정의 가능
- ✅ Behavior Definition 연결
- ✅ @ObjectModel.representativeKey (업데이트된 어노테이션)

**원칙**:

- 반드시 Interface View를 참조
- Composition은 이 레벨에서만 정의

---

#### 3. Consumption View (ZC\_\*) - 프레젠테이션 계층

**목적**: UI 노출 및 OData 서비스

**책임**:

- ✅ Root View Projection
- ✅ UI 노출용 필드 선택
- ✅ @Search 어노테이션
- ✅ "redirected to" 구문으로 연관관계 리디렉션

**원칙**:

- 새로운 Association 정의 금지
- Root View의 Association을 redirected to로만 사용

````

---

### 2. Numbering 전략 누락 ⭐⭐⭐⭐

#### ❌ 현재 설계

- Numbering 전략 언급 없음
- UUID만 가정

#### 🚨 문제점

공통코드는 **사용자 친화적 키**가 필요합니다.

- 예: `BUDGET_TYPE`, `STATUS_OPEN` (의미 있는 키)
- UUID: `550e8400-e29b-41d4-a716-446655440000` (사용자가 이해 불가)

#### ✅ 권장 해결책

##### Option 1: External Numbering (사용자가 직접 입력) - 추천!

```abap
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;
// early numbering 없음 = External Numbering

define behavior for ZR_EACODE alias Code
persistent table zea_code
draft table zeacode_d
lock master total etag LastChangedAt
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  // 생성 시 입력 가능, 수정 시 readonly
  field ( readonly : update ) CodeId;
  field ( mandatory ) CodeId, CodeGroup, CodeValue;
}
````

**장점:**

- 사용자가 의미 있는 ID 입력 가능
- 관리 용이
- 검색 친화적

**단점:**

- 중복 검증 필요
- 사용자 입력 의존

##### Option 2: Early Numbering (UUID + Draft 처리)

```abap
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;
early numbering;  // ⬅️ 추가

define behavior for ZR_EACODE
{
  field ( readonly ) CodeId;
}
```

**Implementation (RAP110 패턴):**

```abap
CLASS lhc_eacode DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS earlynumbering_create FOR NUMBERING
      IMPORTING entities FOR CREATE eacode.
ENDCLASS.

CLASS lhc_eacode IMPLEMENTATION.
  METHOD earlynumbering_create.
    " 1. Ensure ID is not set yet (idempotent - for draft)
    DATA(entities_wo_id) = entities.
    DELETE entities_wo_id WHERE CodeId IS NOT INITIAL.
    CHECK entities_wo_id IS NOT INITIAL.

    " 2. Check both active and draft tables
    SELECT MAX( code_id ) FROM zea_code INTO @DATA(max_active).
    SELECT MAX( code_id ) FROM zeacode_d INTO @DATA(max_draft).

    " 3. Use the higher value
    DATA(max_id) = COND #( WHEN max_draft > max_active
                           THEN max_draft
                           ELSE max_active ).

    " 4. Assign sequential IDs
    LOOP AT entities_wo_id INTO DATA(entity).
      max_id += 1.
      entity-CodeId = |{ max_id ALPHA = IN }|.  " Zero-padded: 0000000001

      APPEND VALUE #(
        %cid = entity-%cid
        %key = entity-%key
        %is_draft = entity-%is_draft
      ) TO mapped-eacode.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

**장점:**

- 자동 ID 생성
- Draft 환경 안전
- 중복 불가

**단점:**

- ID가 숫자 기반
- 의미 없음

#### 📝 수정 필요

**design.md에 새 섹션 추가 (Behavior Definitions 섹션 앞에):**

```markdown
## Numbering Strategy

### Overview

Common Module entities require different numbering strategies based on business requirements.

| Entity          | Strategy        | Reason                                            |
| --------------- | --------------- | ------------------------------------------------- |
| ZEA_CODE        | External        | User-friendly, meaningful IDs (e.g., BUDGET_TYPE) |
| ZEA_SETTING     | External        | Meaningful keys (e.g., DEFAULT_LANGUAGE)          |
| ZEA_FISCAL_YEAR | External        | Year-based (e.g., 2024, 2025)                     |
| ZEA_FILE        | Early Numbering | UUID for security                                 |
| ZEA_LOG         | Early Numbering | Sequential log entries                            |

### Implementation

#### 1. External Numbering (공통코드, 시스템 설정, 회계연도)

[위의 Option 1 코드 삽입]

#### 2. Early Numbering (첨부파일, 로그)

[위의 Option 2 코드 삽입]
```

---

### 3. Side Effects 누락 ⭐⭐⭐⭐

#### ❌ 현재 설계

Side Effects 정의 없음

#### 🚨 문제점

Draft 사용 시 UI 자동 갱신 불가능

- 코드 그룹 변경 → 유효성 재검증 안 됨
- 설정 값 변경 → UI 갱신 안 됨

#### ✅ 해결책

##### Base Behavior (ZR_EACODE.bdef)

```abap
managed implementation in class zbp_r_eacode unique;
strict ( 2 );
with draft;

define behavior for ZR_EACODE alias Code
{
  create;
  update;
  delete;

  validation validateCodeGroup on save { field CodeGroup; }
  validation validateCodeValue on save { field CodeValue; }

  // ⬇️ Side Effects 추가
  side effects
  {
    // Field → Field: 코드 그룹 변경 시 코드 값 갱신
    field CodeGroup affects field CodeValue;

    // Determine Action → Messages: 유효성 검증 후 메시지 갱신
    determine action validateCodeGroup
      executed on field CodeGroup
      affects messages;

    // Multiple Fields → Field: 이름 변경 시 표시명 갱신
    field ( CodeNameKo, CodeNameEn ) affects field CodeValue;
  }

  draft action Edit;

  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare
  {
    validation validateCodeGroup;
    validation validateCodeValue;
  }
}
```

##### Projection Behavior (ZC_EACODE.bdef)

```abap
projection;
strict ( 2 );

define behavior for ZC_EACODE alias Code
{
  use create;
  use update;
  use delete;

  use action setActive;
  use action setInactive;

  // ⬇️ Base의 Side Effects 노출
  use side effects;

  use draft;
}
```

##### Base Behavior with Child Entity (ZR_SETTING + ZR_SETTING_HISTORY)

```abap
define behavior for ZR_SETTING alias Setting
{
  create;
  update;
  delete;

  association _History { create; with draft; }

  side effects
  {
    // Field → Field: 설정 타입 변경 시 설정 값 검증
    field SettingType affects field SettingValue;
  }
}

define behavior for ZR_SETTING_HISTORY alias History
{
  update;
  delete;

  association _Setting;

  // Child → Parent: 이력 생성 시 부모 변경일시 갱신
  side effects
  {
    field ChangeDescription affects field _Setting.LastChangedAt;
  }
}
```

#### 📝 수정 필요

**design.md의 모든 Behavior Definition에 Side Effects 섹션 추가**

---

## 🟠 HIGH: 우선 추가 권장

### 4. Advanced Actions 추가 ⭐⭐⭐

#### ⚠️ 현재 설계

```abap
action ( features : instance ) setActive result [1] $self;
action ( features : instance ) setInactive result [1] $self;
```

#### 🚨 부족한 부분

- Factory Action (복사) 없음
- Action with Parameter 없음

#### ✅ 추가 권장

##### 1) Factory Action - 공통코드 복사

**BDEF:**

```abap
define behavior for ZR_EACODE
{
  factory action copyCode [1];
}
```

**Implementation (RAP110 Ex6 패턴):**

```abap
METHOD copyCode.
  " 1. Remove instances with initial %cid
  READ TABLE keys WITH KEY %cid = '' INTO DATA(key_with_initial_cid).
  ASSERT key_with_initial_cid IS INITIAL.

  " 2. Read source data
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      ALL FIELDS WITH CORRESPONDING #( keys )
    RESULT DATA(lt_codes)
    FAILED failed.

  " 3. Prepare for creation
  DATA codes TYPE TABLE FOR CREATE zr_eacode\\eacode.

  LOOP AT lt_codes INTO DATA(code).
    APPEND VALUE #(
      %cid = keys[ KEY entity %key = code-%key ]-%cid
      %is_draft = keys[ KEY entity %key = code-%key ]-%param-%is_draft
      %data = CORRESPONDING #( code EXCEPT CodeId )
    ) TO codes ASSIGNING FIELD-SYMBOL(<new_code>).

    " 4. Modify copied data
    <new_code>-CodeValue = <new_code>-CodeValue && '_COPY'.
    <new_code>-CodeNameKo = <new_code>-CodeNameKo && ' (복사본)'.
    <new_code>-IsSystem = abap_false.  " 복사본은 시스템 코드 아님
  ENDLOOP.

  " 5. Create new instances
  MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      CREATE FIELDS ( CodeGroup CodeValue CodeNameKo CodeNameEn
                      ParentCodeId SortOrder IsSystem IsActive )
      WITH codes
    MAPPED DATA(mapped_create).

  " 6. Return mapped instances
  mapped-eacode = mapped_create-eacode.
ENDMETHOD.
```

##### 2) Action with Parameter - 일괄 상태 변경

**Abstract Entity:**

```cds
@EndUserText.label: 'Batch Status Parameters'
define abstract entity ZD_BatchStatusParams
{
  is_active : abap_boolean;
  reason : abap.string(200);
}
```

**BDEF:**

```abap
action batchSetStatus parameter ZD_BatchStatusParams result [1] $self;
```

**Implementation:**

```abap
METHOD batchSetStatus.
  DATA codes_for_update TYPE TABLE FOR UPDATE zr_eacode.

  " 1. Validate parameter
  DATA(keys_with_valid_param) = keys.

  LOOP AT keys_with_valid_param ASSIGNING FIELD-SYMBOL(<key>)
    WHERE %param-reason IS INITIAL.

    APPEND VALUE #( %tky = <key>-%tky ) TO failed-eacode.
    APPEND VALUE #(
      %tky = <key>-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '사유는 필수 입력입니다.'
      )
      %element-CodeNameKo = if_abap_behv=>mk-on
      %op-%action-batchSetStatus = if_abap_behv=>mk-on
    ) TO reported-eacode.

    DELETE keys_with_valid_param.
  ENDLOOP.

  CHECK keys_with_valid_param IS NOT INITIAL.

  " 2. Read entities
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      FIELDS ( IsSystem IsActive )
      WITH CORRESPONDING #( keys_with_valid_param )
    RESULT DATA(lt_codes).

  " 3. Filter out system codes
  LOOP AT lt_codes INTO DATA(code) WHERE IsSystem = abap_true.
    APPEND VALUE #( %tky = code-%tky ) TO failed-eacode.
    APPEND VALUE #(
      %tky = code-%tky
      %msg = new_message_with_text(
        severity = if_abap_behv_message=>severity-error
        text = '시스템 코드는 상태를 변경할 수 없습니다.'
      )
    ) TO reported-eacode.
  ENDLOOP.

  DELETE lt_codes WHERE IsSystem = abap_true.
  CHECK lt_codes IS NOT INITIAL.

  " 4. Prepare update
  LOOP AT lt_codes INTO code.
    DATA(target_status) =
      keys_with_valid_param[ KEY draft %tky = code-%tky ]-%param-is_active.

    APPEND VALUE #(
      %tky = code-%tky
      IsActive = COND #( WHEN target_status = abap_true THEN 'Y' ELSE 'N' )
    ) TO codes_for_update.
  ENDLOOP.

  " 5. Update
  MODIFY ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      UPDATE FIELDS ( IsActive )
      WITH codes_for_update.

  " 6. Read result
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      ALL FIELDS WITH CORRESPONDING #( lt_codes )
    RESULT DATA(lt_updated_codes).

  " 7. Return result
  result = VALUE #(
    FOR updated_code IN lt_updated_codes (
      %tky = updated_code-%tky
      %param = updated_code
    )
  ).
ENDMETHOD.
```

##### 3) Metadata Extension - Actions 배치

```abap
@Metadata.layer: #CORE
annotate view ZC_EACODE with
{
  @UI: {
    lineItem: [
      { position: 10, importance: #HIGH },
      // ⬇️ Factory Action (List Report)
      { type: #FOR_ACTION, dataAction: 'copyCode', label: '복사' }
    ],
    identification: [
      { position: 10 },
      // ⬇️ Actions (Object Page)
      { type: #FOR_ACTION, dataAction: 'setActive', label: '활성화' },
      { type: #FOR_ACTION, dataAction: 'setInactive', label: '비활성화' },
      { type: #FOR_ACTION, dataAction: 'batchSetStatus', label: '일괄 상태 변경' }
    ]
  }
  CodeGroup;
}
```

---

### 5. Functions 추가 (RAP110 신규 기능) ⭐⭐⭐

#### ❌ 현재 설계

Functions 없음

#### ✅ 추가 권장

##### Function 1: getCodeHierarchy (계층 구조 조회)

**Abstract Entity for Result:**

```cds
@EndUserText.label: 'Code Hierarchy Result'
define abstract entity ZD_CodeHierarchy
{
  CodeId : abap.char(36);
  CodeGroup : abap.char(20);
  CodeValue : abap.char(20);
  CodeNameKo : abap.char(100);
  Level : abap.int4;
  ParentCodeId : abap.char(36);
  Path : abap.string(500);
}
```

**BDEF:**

```abap
define behavior for ZR_EACODE
{
  // Read-only operation
  function getCodeHierarchy result [0..*] ZD_CodeHierarchy;
}
```

**Implementation (FOR READ):**

```abap
METHOD getCodeHierarchy FOR READ
  IMPORTING keys FOR FUNCTION eacode~getCodeHierarchy RESULT result.

  " 1. Read all codes in the same group
  READ ENTITIES OF zr_eacode IN LOCAL MODE
    ENTITY eacode
      FIELDS ( CodeGroup CodeValue CodeNameKo ParentCodeId )
      WITH CORRESPONDING #( keys )
    RESULT DATA(lt_root_codes).

  CHECK lt_root_codes IS NOT INITIAL.

  DATA(code_group) = lt_root_codes[ 1 ]-CodeGroup.

  " 2. Get all codes in group
  SELECT * FROM zi_eacode
    WHERE code_group = @code_group
      AND is_active = 'Y'
    INTO TABLE @DATA(lt_all_codes).

  " 3. Build hierarchy
  DATA lt_hierarchy TYPE TABLE OF zd_codehierarchy.

  LOOP AT lt_all_codes INTO DATA(code) WHERE parent_code_id IS INITIAL.
    APPEND VALUE #(
      CodeId = code-code_id
      CodeGroup = code-code_group
      CodeValue = code-code_value
      CodeNameKo = code-code_name_ko
      Level = 1
      Path = code-code_value
    ) TO lt_hierarchy.

    " Recursively add children
    DATA(children) = get_children(
      iv_parent_id = code-code_id
      iv_level = 2
      iv_path = code-code_value
      it_all_codes = lt_all_codes
    ).

    APPEND LINES OF children TO lt_hierarchy.
  ENDLOOP.

  " 4. Return result
  result = CORRESPONDING #( lt_hierarchy ).
ENDMETHOD.

" Helper method
METHOD get_children.
  DATA lt_result TYPE TABLE OF zd_codehierarchy.

  LOOP AT it_all_codes INTO DATA(code)
    WHERE parent_code_id = iv_parent_id.

    DATA(current_path) = iv_path && ' > ' && code-code_value.

    APPEND VALUE #(
      CodeId = code-code_id
      CodeGroup = code-code_group
      CodeValue = code-code_value
      CodeNameKo = code-code_name_ko
      Level = iv_level
      ParentCodeId = code-parent_code_id
      Path = current_path
    ) TO lt_result.

    " Recursive call
    DATA(grandchildren) = get_children(
      iv_parent_id = code-code_id
      iv_level = iv_level + 1
      iv_path = current_path
      it_all_codes = it_all_codes
    ).

    APPEND LINES OF grandchildren TO lt_result.
  ENDLOOP.

  rv_result = lt_result.
ENDMETHOD.
```

##### Function 2: calculateStatistics (통계 조회)

**Abstract Entity:**

```cds
@EndUserText.label: 'Code Statistics'
define abstract entity ZD_CodeStatistics
{
  CodeGroup : abap.char(20);
  TotalCodes : abap.int4;
  ActiveCodes : abap.int4;
  InactiveCodes : abap.int4;
  SystemCodes : abap.int4;
}
```

**BDEF:**

```abap
function calculateStatistics result [0..*] ZD_CodeStatistics;
```

**Implementation:**

```abap
METHOD calculateStatistics FOR READ
  IMPORTING keys FOR FUNCTION eacode~calculateStatistics RESULT result.

  " Read-only operation - no data modification
  SELECT code_group,
         count(*) as total,
         count( CASE WHEN is_active = 'Y' THEN 1 END ) as active,
         count( CASE WHEN is_active = 'N' THEN 1 END ) as inactive,
         count( CASE WHEN is_system = 'X' THEN 1 END ) as system
    FROM zi_eacode
    GROUP BY code_group
    INTO TABLE @DATA(lt_stats).

  result = VALUE #(
    FOR stat IN lt_stats (
      CodeGroup = stat-code_group
      TotalCodes = stat-total
      ActiveCodes = stat-active
      InactiveCodes = stat-inactive
      SystemCodes = stat-system
    )
  ).
ENDMETHOD.
```

---

### 6. Business Events 추가 ⭐⭐⭐

#### ❌ 현재 설계

로그 테이블만 있음

#### ✅ 추가 권장

##### Event 1: setting_changed (시스템 설정 변경)

**Abstract Entity:**

```cds
@EndUserText.label: 'Setting Changed Event'
define abstract entity ZD_SettingChangedParams
{
  SettingKey : abap.char(50);
  OldValue : abap.string(0);
  NewValue : abap.string(0);
  SettingType : abap.char(20);
  ChangedBy : abap.char(12);
  ChangedAt : abp_locinst_lastchange_tstmpl;
}
```

**BDEF:**

```abap
managed with additional save with full data;
strict ( 2 );
with draft;

define behavior for ZR_SETTING
{
  create;
  update;
  delete;

  // ⬇️ Business Event
  event setting_changed parameter ZD_SettingChangedParams;
}
```

**Implementation (save_modified in Saver Class):**

```abap
CLASS lsc_setting DEFINITION INHERITING FROM cl_abap_behavior_saver.
  PROTECTED SECTION.
    METHODS save_modified REDEFINITION.
ENDCLASS.

CLASS lsc_setting IMPLEMENTATION.
  METHOD save_modified.
    " Raise event when setting value changes
    IF update-setting IS NOT INITIAL.

      " Read old values (before save)
      SELECT setting_key, setting_value, setting_type
        FROM zea_setting
        FOR ALL ENTRIES IN @update-setting
        WHERE setting_id = @update-setting-SettingId
        INTO TABLE @DATA(lt_old_settings).

      " Raise event
      RAISE ENTITY EVENT zr_setting~setting_changed
        FROM VALUE #(
          FOR setting IN update-setting
          WHERE ( %control-SettingValue EQ if_abap_behv=>mk-on )
            LET old_setting = lt_old_settings[ setting_key = setting-SettingKey ]
            IN (
              %key = setting-%key
              SettingKey = setting-SettingKey
              OldValue = old_setting-setting_value
              NewValue = setting-SettingValue
              SettingType = setting-SettingType
              ChangedBy = sy-uname
              ChangedAt = cl_abap_context_info=>get_system_time( )
            )
        ).
    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

##### Event Handler (Local Consumption)

**Event Handler Class:**

```abap
CLASS zcl_setting_event_handler DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC
  FOR EVENTS OF zr_setting.

  PUBLIC SECTION.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.
```

**Local Types (Event Handler Implementation):**

```abap
CLASS lhe_setting DEFINITION INHERITING FROM cl_abap_behavior_event_handler.
  PRIVATE SECTION.
    METHODS on_setting_changed FOR ENTITY EVENT
      IMPORTING setting FOR zr_setting~setting_changed.
ENDCLASS.

CLASS lhe_setting IMPLEMENTATION.
  METHOD on_setting_changed.
    " Close active modify phase
    cl_abap_tx=>save( ).

    " Process each event
    LOOP AT setting INTO DATA(ls_setting).
      " Log to audit table
      INSERT zea_setting_audit FROM @( VALUE #(
        audit_id = cl_system_uuid=>create_uuid_x16_static( )
        setting_key = ls_setting-%param-SettingKey
        old_value = ls_setting-%param-OldValue
        new_value = ls_setting-%param-NewValue
        changed_by = ls_setting-%param-ChangedBy
        changed_at = ls_setting-%param-ChangedAt
      ) ).

      " Send notification (email, webhook, etc.)
      " ...
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

---

## 🟡 MEDIUM: 개선 권장

### 7. Value Help 최적화 ⭐⭐

#### 개선 1: @VDM.viewType:#CONSUMPTION 사용

**현재:**

```abap
define view entity ZI_EACODE_VH
  as select from ZI_EACODE  // ❌ Interface View 직접 사용
```

**개선:**

```abap
@VDM.viewType:#CONSUMPTION  // ⬅️ Value Help 전용
@Search.searchable: true
@ObjectModel.resultSet.sizeCategory: #XS
define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90  // ⬅️ 0.8 → 0.90 (더 정확)
  @Search.ranking: #HIGH
  key CodeId,

  @Search.defaultSearchElement: true
  @Search.fuzzinessThreshold: 0.90
  @Search.ranking: #HIGH
  CodeValue,

  @Semantics.text: true
  CodeNameKo,

  SortOrder,
  IsActive
}
where IsActive = 'Y'
```

#### 개선 2: presentationVariant 추가

**Consumption View:**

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
    // ⬇️ 추가: 정렬 및 시각화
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

---

### 8. OData Streams 적용 (첨부파일) ⭐⭐

#### ❌ 현재 설계

```markdown
| 첨부파일 관리 | GOS (Generic Object Services) 또는 커스텀 구현 |
```

#### ✅ 권장: OData Streams (RAP100 Ex2 표준)

**Table 수정:**

```abap
define table zea_file {
  key client      : abap.clnt not null;
  key file_id     : sysuuid_x16 not null;

  file_name       : abap.char(255) not null;

  // ⬇️ OData Streams 필드
  mime_type       : abap.char(100) not null;
  file_content    : rawstring;  // 바이너리 데이터

  entity_type     : abap.char(30);
  entity_id       : sysuuid_x16;

  @Semantics.user.createdBy: true
  created_by      : abp_creation_user;
  @Semantics.systemDateTime.createdAt: true
  created_at      : abp_creation_tstmpl;
}
```

**Interface View:**

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '첨부파일 - 인터페이스 뷰'
define view entity ZI_FILE
  as select from zea_file
{
  key file_id as FileId,

  file_name as FileName,

  // ⬇️ OData Streams 어노테이션
  @Semantics.mimeType: true
  mime_type as MimeType,

  @Semantics.largeObject: {
    mimeType: 'MimeType',              // ⚠️ Case-sensitive!
    fileName: 'FileName',              // ⚠️ Case-sensitive!
    acceptableMimeTypes: [
      'image/png',
      'image/jpeg',
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'application/vnd.ms-excel',
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    ],
    contentDispositionPreference: #ATTACHMENT  // or #INLINE for images
  }
  file_content as FileContent,

  entity_type as EntityType,
  entity_id as EntityId,

  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt
}
```

**Metadata Extension:**

```abap
@Metadata.layer: #CORE
@UI: {
  headerInfo: {
    typeName: '첨부파일',
    typeNamePlural: '첨부파일 목록',
    title: { type: #STANDARD, value: 'FileName' },
    imageUrl: 'FileContent'  // ⬇️ 이미지 미리보기
  }
}
annotate view ZC_FILE with
{
  @UI: {
    lineItem: [{ position: 10, importance: #HIGH }],
    identification: [{ position: 10 }]
  }
  FileName;

  // ⬇️ Object Page에서만 표시
  @UI.identification: [{ position: 20 }]
  FileContent;

  // ⬇️ 기술 필드 숨김
  @UI.hidden: true
  MimeType;
}
```

**장점:**

- ✅ SAP 표준 방식
- ✅ Fiori Elements 자동 지원
- ✅ 업로드/다운로드 자동 처리
- ✅ 바이러스 스캔 통합 가능
- ✅ 별도 구현 불필요

**vs GOS:**

- GOS: 복잡한 설정, 별도 인프라 필요
- OData Streams: RAP 네이티브, 간단

---

## 📋 체크리스트 및 액션 아이템

### 🔴 Critical (즉시 수정)

- [x] **Interface View 설계 문서 수정** (design.md:56-94)

  - [x] @VDM.viewType 3가지 패턴 추가

  - [x] Association 허용 명시

  - [x] 각 패턴별 예제 코드

- [x] **Numbering 전략 문서 추가** (design.md, Behavior Definitions 앞)

  - [x] External vs Early Numbering 비교표

  - [x] 각 엔티티별 추천 전략

  - [x] 구현 예제 코드

- [x] **Side Effects 구현**

  - [x] ZR_EACODE.bdef에 side effects 추가

  - [x] ZR_SETTING.bdef에 side effects 추가

  - [x] ZC\_\*.bdef에 `use side effects;` 추가

### 🟠 High (우선 추가)

- [ ] **Advanced Actions 구현**

  - [ ] copyCode factory action 추가
  - [ ] batchSetStatus action with parameter 추가
  - [ ] Metadata Extension에 action 버튼 배치

- [ ] **Functions 구현**

  - [ ] getCodeHierarchy function 추가
  - [ ] calculateStatistics function 추가

- [ ] **Business Events 구현**
  - [ ] setting_changed event 정의
  - [ ] Event handler class 생성
  - [ ] Local event consumption 구현

### 🟡 Medium (개선)

- [ ] **Value Help 최적화**

  - [ ] @VDM.viewType:#CONSUMPTION 적용
  - [ ] fuzzinessThreshold 0.90으로 변경
  - [ ] presentationVariant 추가

- [ ] **OData Streams 적용**
  - [ ] ZEA_FILE 테이블 수정
  - [ ] ZI_FILE에 @Semantics.largeObject 추가
  - [ ] Metadata Extension 개선

---

## 📚 참고 자료

### SAP 공식 워크샵

- **RAP100** (Beginner): Basic RAP development
- **RAP110** (Intermediate): Advanced RAP features
  - Exercise 9: Side Effects
  - Exercise 10: Functions
  - Exercise 11: Business Events
- **RAP400**: ABAP Unit Testing (향후 참고)

### 업데이트된 Skills

- `sap-cds-generator`: CDS View 생성 패턴
- `sap-behavior-impl`: Validation, Determination, Actions
- `sap-rap-advanced`: Early Numbering, Side Effects, Business Events, Functions
- `sap-metadata-extension`: UI Annotations
- `sap-odata-streams`: Large Objects 처리

---

## 🎯 우선순위 요약

| 순위 | 작업                     | 예상 시간 | 영향도       |
| ---- | ------------------------ | --------- | ------------ |
| 1    | Interface View 설계 수정 | 2시간     | 🔴 매우 높음 |
| 2    | Numbering 전략 추가      | 3시간     | 🔴 매우 높음 |
| 3    | Side Effects 구현        | 4시간     | 🔴 높음      |
| 4    | Advanced Actions 추가    | 6시간     | 🟠 높음      |
| 5    | Functions 구현           | 4시간     | 🟠 중간      |
| 6    | Business Events 구현     | 5시간     | 🟠 중간      |
| 7    | Value Help 최적화        | 2시간     | 🟡 낮음      |
| 8    | OData Streams 적용       | 3시간     | 🟡 낮음      |

**총 예상 시간: 29시간 (약 4일)**

---

**문서 끝**
