@Metadata.allowExtensions: true
@Metadata.ignorePropagatedAnnotations: true
@Endusertext: {
  Label: '###GENERATED Core Data Service Entity'
}
@Objectmodel: {
  Sapobjectnodetype.Name: 'ZCODE'
}
@AccessControl.authorizationCheck: #MANDATORY
define root view entity ZC_EACODE
  provider contract TRANSACTIONAL_QUERY
  as projection on ZR_EACODE
  association [1..1] to ZR_EACODE as _BaseEntity on $projection.CODEID = _BaseEntity.CODEID
{
  key CodeID,
  CodeGroup,
  CodeValue,
  CodeNameKo,
  CodeNameEn,
  CodeDesc,
  ParentCodeID,
  SortOrder,
  IsSystem,
  IsActive,
  @Semantics: {
    User.Createdby: true
  }
  CreatedBy,
  @Semantics: {
    Systemdatetime.Createdat: true
  }
  CreatedAt,
  @Semantics: {
    User.Lastchangedby: true
  }
  LastChangedBy,
  @Semantics: {
    Systemdatetime.Lastchangedat: true
  }
  LastChangedAt,
  @Semantics: {
    Systemdatetime.Localinstancelastchangedat: true
  }
  LocalLastChangedAt,
  _BaseEntity
}
