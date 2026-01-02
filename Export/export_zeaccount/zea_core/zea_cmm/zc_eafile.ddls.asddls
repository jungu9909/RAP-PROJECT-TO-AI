@Metadata.allowExtensions: true
@Metadata.ignorePropagatedAnnotations: true
@EndUserText: {
  label: 'Core Data File Service Entity'
}
@ObjectModel: {
  sapObjectNodeType.name: 'ZFILE'
}
@AccessControl.authorizationCheck: #MANDATORY
define root view entity ZC_EAFILE
  provider contract transactional_query
  as projection on ZR_EAFILE
  association [1..1] to ZR_EAFILE as _BaseEntity on $projection.FileID = _BaseEntity.FileID
{
  key FileID,
  FileName,
  FileTypeCodeID,
  FileSize,
  FilePath,
  MimeType,
  EntityType,
  EntityID,
  Version,
  IsVirusScanned,
  IsActive,
  @Semantics: {
    user.createdBy: true
  }
  CreatedBy,
  @Semantics: {
    systemDateTime.createdAt: true
  }
  CreatedAt,
  @Semantics: {
    user.lastChangedBy: true
  }
  LastChangedBy,
  @Semantics: {
    systemDateTime.lastChangedAt: true
  }
  LastChangedAt,
  @Semantics: {
    systemDateTime.localInstanceLastChangedAt: true
  }
  LocalLastChangedAt,
  _BaseEntity
}
