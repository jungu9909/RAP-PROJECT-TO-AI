
Table
#########
@EndUserText.label : '만료일 관리 databse table'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0110 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgscm0100;
  include zsgsmm0110;
}
#########
@EndUserText.label : '만료일 관리 히스토리 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0110h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zgsdecm0110;
  include zsgsmm0110;
  include zsgscm0100;
}
#########
@EndUserText.label : '이메일 수신자 관리 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0120 {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  include zsgsmm0120;
  include zsgscm0100;
}
#########
@EndUserText.label : '이메일 수신자 관리 히스토리 테이블'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0120h {
  key client : abap.clnt not null;
  key id     : sysuuid_x16 not null;
  refhead    : sysuuid_x16;
  action     : zgsdecm0110;
  include zsgsmm0120;
  include zsgscm0100;
}
#########
@EndUserText.label : 'application job database table'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm0130 {
  key client     : abap.clnt not null;
  key identifier : sysuuid_x16 not null;
  mail_subject   : abap.char(200);
  mail_content   : abap.char(1000);
  mail_receiver  : abap.char(1000);
  send_status    : abap.char(10);
  status_detail  : abap.char(1000);
  jobdate        : abap.dats;
  jobtime        : abap.tims;
}
#########
