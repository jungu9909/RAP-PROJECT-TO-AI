@EndUserText.label: 'CODE Test TF'
@AccessControl.authorizationCheck: #NOT_REQUIRED
@ClientHandling.type: #CLIENT_DEPENDENT
@ClientHandling.algorithm: #SESSION_VARIABLE
define table function ZTF_CODE
  with parameters
    p_code_group : ze_code_grp
returns {
  client         : abap.clnt;
  cnt_code_value : abap.int4;
}
implemented by method
  zcl_codesum=>get_cnt;
