@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '공통코드 - 인터페이스 뷰'
@VDM.viewType: #BASIC
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZI_EACODE
  as select from zea_code

  // Association to Parent Code
  association [0..1] to ZI_EACODE as _ParentCode
    on $projection.ParentCodeId = _ParentCode.CodeId
{
  key code_id               as CodeId,

  @ObjectModel.text.element: ['CodeNameKo']
  code_group                as CodeGroup,

  @ObjectModel.text.element: ['CodeNameKo']
  code_value                as CodeValue,

  @Semantics.text: true
  code_name_ko              as CodeNameKo,

  code_name_en              as CodeNameEn,
  code_desc                 as CodeDesc,
  parent_code_id            as ParentCodeId,
  sort_order                as SortOrder,
  is_system                 as IsSystem,
  is_active                 as IsActive,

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
  _ParentCode
}
