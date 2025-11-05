@EndUserText.label: '배치 상태 변경 파라미터'
@AbapCatalog.viewEnhancementCategory: [#NONE]
define abstract entity ZD_BATCHSTATUSPARAMS
{
  @EndUserText.label : '대상 상태'
  @Consumption.valueHelpDefinition: [{
    entity: {
      name: 'ZI_EACODE',
      element: 'CodeValue'
    },
    additionalBinding: [{
      element: 'CodeGroup',
      constant: 'STATUS',
      localConstant: true
    }]
  }]
  target_status : ze_code_value;

  @EndUserText.label : '변경 사유'
  @Semantics.text: true
  reason        : abap.string(256);
}
