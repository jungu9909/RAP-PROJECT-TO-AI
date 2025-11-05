@EndUserText.label: '코드 계층 구조 결과'
@AbapCatalog.viewEnhancementCategory: [#NONE]
define abstract entity ZD_CODEHIERARCHY
{
  @EndUserText.label : '코드 ID'
  code_id        : ze_code_id;

  @EndUserText.label : '코드 그룹'
  code_group     : ze_code_group;

  @EndUserText.label : '코드 값'
  code_value     : ze_code_value;

  @EndUserText.label : '코드명 (한글)'
  code_name_ko   : ze_code_name_ko;

  @EndUserText.label : '코드명 (영문)'
  code_name_en   : ze_code_name_en;

  @EndUserText.label : '상위 코드 ID'
  parent_code_id : ze_code_id;

  @EndUserText.label : '계층 레벨'
  hierarchy_level : abap.int4;

  @EndUserText.label : '계층 경로'
  @Semantics.text: true
  hierarchy_path : abap.string(1000);

  @EndUserText.label : '정렬 순서'
  sort_order     : ze_sort_order;

  @EndUserText.label : '활성화 여부'
  is_active      : ze_is_active;
}
