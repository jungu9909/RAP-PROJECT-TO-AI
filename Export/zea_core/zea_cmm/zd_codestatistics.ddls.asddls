@EndUserText.label: '코드 통계 결과'
@AbapCatalog.viewEnhancementCategory: [#NONE]
define abstract entity ZD_CODESTATISTICS
{
  @EndUserText.label : '코드 그룹'
  code_group     : ze_code_group;

  @EndUserText.label : '총 코드 수'
  total_count    : abap.int4;

  @EndUserText.label : '활성 코드 수'
  active_count   : abap.int4;

  @EndUserText.label : '비활성 코드 수'
  inactive_count : abap.int4;

  @EndUserText.label : '시스템 코드 수'
  system_count   : abap.int4;

  @EndUserText.label : '사용자 코드 수'
  user_count     : abap.int4;

  @EndUserText.label : '활성 비율 (%)'
  active_percent : abap.dec(5,2);
}
