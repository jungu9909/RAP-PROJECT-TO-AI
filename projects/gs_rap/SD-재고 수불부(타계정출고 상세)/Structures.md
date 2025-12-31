
########################################
@EndUserText.label : 'G/L 평가클래스 기준정보 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsco0010 {
  matvaluationclass      : abap.char(4);
  matlvaluationclasstext : abap.char(50);
  glaccount              : abap.char(10);
  glaccountname          : abap.char(50);
  delete_flag            : abap_boolean;
}
########################################
@EndUserText.label : '입출고타입 기준정보 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsco0020 {
  movementtype     : abap.char(4);
  movementtypename : abap.char(80);
  delete_flag      : abap_boolean;
}
########################################
@EndUserText.label : '자재원장타입 기준정보 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsco0030 {
  movementtype               : abap.char(4);
  movementtypename           : abap.char(80);
  materialledgercategory     : abap.char(6);
  materialledgercategorytext : abap.char(80);
  check_detailed             : abap_boolean;
  delete_flag                : abap_boolean;
}
########################################
@EndUserText.label : '타계정출고 이동유형 기준정보 Structure'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsco0040 {
  goodsmovementtype   : abap.char(3);
  externalaccountname : abap.char(50);
  delete_flag         : abap_boolean;
}
