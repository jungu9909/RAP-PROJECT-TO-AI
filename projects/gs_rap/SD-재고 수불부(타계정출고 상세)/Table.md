

########################################
@EndUserText.label : 'G/L 평가클래스 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0010;
  include zsgscm0000;
}
########################################
@EndUserText.label : ''
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010d {
  key mandt              : mandt not null;
  key id                 : sysuuid_x16 not null;
  matvaluationclass      : abap.char(4);
  matlvaluationclasstext : abap.char(50);
  glaccount              : abap.char(10);
  glaccountname          : abap.char(50);
  deleteflag             : abap_boolean;
  createdby              : abp_creation_user;
  createdat              : abp_creation_tstmpl;
  lastchangedby          : abp_lastchange_user;
  lastchangedat          : abp_lastchange_tstmpl;
  "%admin"               : include sych_bdl_draft_admin_inc;
}
########################################
@EndUserText.label : 'G/L 평가클래스 기준정보 HTBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0010h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zdegscm00010;
  include zsgsco0010;
  include zsgscm0000;
}
########################################
@EndUserText.label : '입출고타입 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0020 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0020;
  include zsgscm0000;
}
########################################
@EndUserText.label : ''
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0020d {
  key mandt        : mandt not null;
  key id           : sysuuid_x16 not null;
  movementtype     : abap.char(4);
  movementtypename : abap.char(80);
  deleteflag       : abap_boolean;
  createdby        : abp_creation_user;
  createdat        : abp_creation_tstmpl;
  lastchangedby    : abp_lastchange_user;
  lastchangedat    : abp_lastchange_tstmpl;
  "%admin"         : include sych_bdl_draft_admin_inc;
}
########################################
@EndUserText.label : '입출고타입 기준정보 HTBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0020h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zdegscm00010;
  include zsgsco0020;
  include zsgscm0000;
}
########################################
@EndUserText.label : '자재원장타입 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0030 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0030;
  include zsgscm0000;
}
########################################
@EndUserText.label : ''
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0030d {
  key mandt                  : mandt not null;
  key id                     : sysuuid_x16 not null;
  movementtype               : abap.char(4);
  movementtypename           : abap.char(80);
  materialledgercategory     : abap.char(6);
  materialledgercategorytext : abap.char(80);
  checkdetailed              : abap_boolean;
  deleteflag                 : abap_boolean;
  createdby                  : abp_creation_user;
  createdat                  : abp_creation_tstmpl;
  lastchangedby              : abp_lastchange_user;
  lastchangedat              : abp_lastchange_tstmpl;
  "%admin"                   : include sych_bdl_draft_admin_inc;
}
########################################
@EndUserText.label : '자재원장타입 기준정보 HTBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0030h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zdegscm00010;
  include zsgsco0030;
  include zsgscm0000;
}
########################################
@EndUserText.label : '타계정출고 이동유형 기준정보 TBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0040 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsco0040;
  include zsgscm0000;
}
########################################
@EndUserText.label : ''
@AbapCatalog.enhancement.category : #EXTENSIBLE_ANY
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0040d {
  key mandt           : mandt not null;
  key id              : sysuuid_x16 not null;
  goodsmovementtype   : abap.char(3);
  externalaccountname : abap.char(50);
  deleteflag          : abap_boolean;
  createdby           : abp_creation_user;
  createdat           : abp_creation_tstmpl;
  lastchangedby       : abp_lastchange_user;
  lastchangedat       : abp_lastchange_tstmpl;
  "%admin"            : include sych_bdl_draft_admin_inc;
}
########################################
@EndUserText.label : '타계정출고 이동유형 기준정보 HTBL'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsco0040h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zdegscm00010;
  include zsgsco0040;
  include zsgscm0000;
}
########################################

