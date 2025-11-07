@AccessControl.authorizationCheck: #MANDATORY
@Metadata.allowExtensions: true
@ObjectModel.sapObjectNodeType.name: 'ZFILE'
@EndUserText.label: '###GENERATED Core Data Service Entity'
define root view entity ZR_EAFILE
  as select from ZEA_FILE
{
  key file_id as FileID,
  file_name as FileName,
  file_type_code_id as FileTypeCodeID,
  file_size as FileSize,
  file_path as FilePath,
  mime_type as MimeType,
  entity_type as EntityType,
  entity_id as EntityID,
  version as Version,
  is_virus_scanned as IsVirusScanned,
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
