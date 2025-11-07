
@EndUserText.label : 'Stamp Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgscm0100 {
  created_by      : abp_creation_user;
  created_at      : abp_creation_tstmpl;
  last_changed_by : abp_lastchange_user;
  last_changed_at : abp_lastchange_tstmpl;
}
#########
@EndUserText.label : '만료일 criticality 관리 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsmm0110 {
  criticality : abap.char(1);
  days_from   : abap.int4;
  days_to     : abap.int4;
  remarks     : abap.char(100);
  delete_flag : abap_boolean;
}
#########
@EndUserText.label : '이메일 수신자 관리 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsmm0120 {
  userid    : abap.char(30);
  username  : abap.char(30);
  useremail : abap.char(30);
}
