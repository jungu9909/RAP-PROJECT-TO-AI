@AccessControl.authorizationCheck: #MANDATORY
@Metadata.allowExtensions: true
@ObjectModel.sapObjectNodeType.name: 'ZCODE'
@EndUserText.label: '###GENERATED Core Data Service Entity'
define root view entity ZR_EACODE
  as select from ZEA_CODE
{
  key code_id as CodeID,
  code_group as CodeGroup,
  code_value as CodeValue,
  code_name_ko as CodeNameKo,
  code_name_en as CodeNameEn,
  code_desc as CodeDesc,
  parent_code_id as ParentCodeID,
  sort_order as SortOrder,
  is_system as IsSystem,
  is_active as IsActive,
  @Semantics.user.createdBy: true
  created_by as CreatedBy,
  @Semantics.systemDateTime.createdAt: true
  created_at as CreatedAt,
  @Semantics.user.lastChangedBy: true
  last_changed_by as LastChangedBy,
  @Semantics.systemDateTime.lastChangedAt: true
  last_changed_at as LastChangedAt,
  @Semantics.systemDateTime.localInstanceLastChangedAt: true
  local_last_changed_at as LocalLastChangedAt
}
