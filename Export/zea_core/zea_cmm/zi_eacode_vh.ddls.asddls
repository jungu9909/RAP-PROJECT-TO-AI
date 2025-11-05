@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: '공통코드 - Value Help'
@VDM.viewType: #CONSUMPTION
@ObjectModel.resultSet.sizeCategory: #XS
@Search.searchable: true

define view entity ZI_EACODE_VH
  as select from ZI_EACODE
{
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
  key CodeId,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @ObjectModel.text.element: ['CodeNameKo']
      CodeGroup,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      @ObjectModel.text.element: ['CodeNameKo']
      CodeValue,

      @Semantics.text: true
      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      CodeNameKo,

      @Search.defaultSearchElement: true
      @Search.fuzzinessThreshold: 0.90
      CodeNameEn,

      CodeDesc,
      ParentCodeId,
      SortOrder,
      IsSystem,
      IsActive
}
where
  IsActive = 'Y' // Value Help에서는 활성 코드만 표시
