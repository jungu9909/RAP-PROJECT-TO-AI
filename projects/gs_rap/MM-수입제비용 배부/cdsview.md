
################################
@EndUserText.label: '수입제비용배부 Service Definition'
define service ZSD_IMPORTEXPENSEALLOC {
  expose ZC_IMPORTEXPENSEREGLIST      as ImportFreightExpense;
  expose zc_mm0012_Supploier_VH       as SupplierVH;
  expose ZC_MM0012_PaymentTerms       as PaymentTermsVH;
  expose ZC_MM0012_TaxCoe_VH          as TaxCodeVH;
  expose ZC_MM0012_DIsType_VH         as DstbtTypeVH;
  expose ZC_MM0012_PurCondtn_VH       as PurchaseConditionVH;
  expose ZC_CREATEDSUPPINVCSDUTY_HEAD as CreateSpplInvDty;
  expose ZC_CREATEDSUPPINVCSDUTY_ITEM as CreateSpplInvDtyItem;
  expose ZC_HBLDETAILWTHDATA          as HBLDetailList;
}
################################
abstract;
strict ( 2 );
with hierarchy;
define behavior for ZA_CONFRIMANDPOSTEXPNSE_IN_H alias ConfirmPostExpenseHead
{
 association selected;
}
define behavior for ZA_CONFRIMANDPOSTEXPNSE_IN_i alias ConfirmPostExpenseItem
{
}
################################
projection;
strict ( 2 );
define behavior for ZC_IMPORTEXPENSEREGLIST //alias <alias_name>
{
  use action confirmAndPostExpense;
}
################################
unmanaged implementation in class zbp_i_importexpensereglist unique;
strict ( 2 );
define behavior for ZI_IMPORTEXPENSEREGLIST //alias <alias_name>
//late numbering
lock master
authorization master ( global, instance )
//etag master <field_name>
{
  field ( readonly ) SupplierInvoice, FiscalYear;
  static action confirmAndPostExpense deep parameter ZA_CONFRIMANDPOSTEXPNSE_IN_H result [0..*] ZA_CONFRIMANDPOSTEXPNSE_OUT;
}
################################
@EndUserText.label: 'Action Confirm And Post Expense In Head'
define root abstract entity ZA_CONFRIMANDPOSTEXPNSE_IN_H
{
  SuplrInvcDeliveryCostCndnType : kschl;
  
  selected : composition [0..*] of ZA_CONFRIMANDPOSTEXPNSE_IN_i;
}
################################
@EndUserText.label: 'Action Confirm And Post Expense In Item'
define abstract entity ZA_CONFRIMANDPOSTEXPNSE_IN_i
{
  SupplierInvoice               : belnr_d;
  FiscalYear                    : gjahr;
  SupplierInvoiceIDByInvcgParty : xblnr;
  PostingDate                   : budat;
  _header                       : association to parent ZA_CONFRIMANDPOSTEXPNSE_IN_H;
}
################################
@EndUserText.label: 'Action Confirm And Post Expense Out'
define abstract entity ZA_CONFRIMANDPOSTEXPNSE_OUT
{
  //PO 번호
  PurchaseOrder                 : ebeln;
  //PO 항목
  PurchaseOrderItem             : ebelp;
  //자재
  PurchaseOrderItemMaterial     : matnr;
  //내역
  PurchaseOrderItemText         : txz01;
  //HBL No.
  SupplierInvoiceIDByInvcgParty : xblnr;
  //단위
  PurchaseOrderQuantityUnit     : bstme;
  //수량
  @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'
  QuantityInPurchaseOrderUnit   : menge_d;
  //가격단위
  PurchaseOrderPriceUnit        : bprme;
  //가격단위 수량
  @Semantics.quantity.unitOfMeasure: 'PurchaseOrderPriceUnit'
  QtyInPurchaseOrderPriceUnit   : bpmng;
  @Semantics.quantity.unitOfMeasure: 'ItemWeightUnit'
  ItemGrossWeight               : brgew;
  ItemWeightUnit                : gewei;
  @Semantics.currencyCode       : true
  DocumentCurrency              : waers;
  @Semantics.amount.currencyCode: 'DocumentCurrency'
  NetPriceAmount                : abap.curr(11,2);
  @Semantics.amount.currencyCode: 'DocumentCurrency'
  SupplierInvoiceItemAmount     : wrbtr;
  @Semantics.amount.currencyCode: 'KorCurrency'
  SupplierInvoiceItemAmountkor  : wrbtr;
  @Semantics.currencyCode       : true
  KorCurrency                   : waers;
  SuplrInvcDeliveryCostCndnType : kschl;
  ConditionRateValue            : abap.dec( 24, 9 );
  AmountInCondition             : abap.dec( 24, 9 );
  AmountInDistribution          : abap.dec( 24, 9 );
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '관세 송장 생성 리스트 헤더'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZC_CREATEDSUPPINVCSDUTY_HEAD
  provider contract transactional_query
  as projection on ZI_CREATEDSUPPINVCSDUTY_HEAD
{
  key id,
      Supplierinvoice,
      Fiscalyear,
      Distributetype,
      Invoicingparty,
      Suplrinvcdeliverycostcndntype,
      Documentcurrency,
      Documentdate,
      Postingdate,
      Supplierinvoiceidbyinvcgparty,
      Documentheadertext,
      Paymentterms,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      Spplytempamount,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      Invoicegrossamount,
      Taxcode,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      taxamountincocodecrcy as Taxamountincocodecrcy,
      InvoiceStatusAndOrigin,
      InvoiceStatusAndOrigin_Text as InvoiceStatusAndOriginText,
      Totalquantity,
      Totalgrossweight,
      Totalamountkor,
      Totaldistributedamount,
      Remainingdistributableamount,
      _Item : redirected to composition child ZC_CREATEDSUPPINVCSDUTY_ITEM
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '관세 송장 생성 리스트 아이템'
@Metadata.ignorePropagatedAnnotations: true
define view entity ZC_CREATEDSUPPINVCSDUTY_ITEM
  as projection on ZI_CREATEDSUPPINVCSDUTY_ITEM
{
  key id,
      ref_head,
      Suppllierinvoice,
      Fiscalyear,
      Purchaseorder,
      Purchaseorderitem,
      Purchaseorderitemmaterial,
      Purchaseorderitemtext,
      Supplierinvoiceidbyinvcgparty,
      Purchaseorderquantityunit,
      @Semantics.quantity.unitOfMeasure : 'purchaseorderquantityunit'
      Quantityinpurchaseorderunit,
      Purchaseorderpriceunit,
      @Semantics.quantity.unitOfMeasure : 'purchaseorderpriceunit'
      Qtyinpurchaseorderpriceunit,
      @Semantics.quantity.unitOfMeasure : 'Itemweightunit'
      Itemgrossweight,
      Itemweightunit,
      Documentcurrency,
      Netpriceamount,
      Supplierinvoiceitemamount,
      Supplierinvoiceitemamountkor,
      Korcurrency,
      Suplrinvcdeliverycostcndntype,
      Conditionratevalue,
      Amountincondition,
      Amountindistribution,
      
      _Head : redirected to parent ZC_CREATEDSUPPINVCSDUTY_HEAD
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'HBL별 상세내역 계산 조회'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZC_HBLDETAILWTHDATA 
    provider contract transactional_query
as projection on ZI_HBLDETAILGROUP
{
    key SupplierInvoice,
    
    key FiscalYear,
    
    key SupplierInvoiceItem,
    
    key PurchaseOrder,
    
    key PurchaseOrderItem,
    
    PurchaseOrderItemText,
    
    SupplierInvoiceIDByInvcgParty,
    
    PurchaseOrderItemMaterial,
    
    PurchaseOrderQuantityUnit,
    
    @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'
    QuantityInPurchaseOrderUnit,
    
    @Semantics.quantity.unitOfMeasure: 'ItemWeightUnit'
    ItemGrossWeight,
    
    ItemWeightUnit,
    
     @Semantics.amount.currencyCode: 'DocumentCurrency'
    NetPriceAmount,
    
    DocumentCurrency,
    
    PurchaseOrderPriceUnit,
    
    @Semantics.quantity.unitOfMeasure: 'PurchaseOrderPriceUnit'
    QtyInPurchaseOrderPriceUnit,
    
    @Semantics.amount.currencyCode: 'DocumentCurrency'
    SupplierInvoiceItemAmount,
    
    PostingDate,
    
    CurrencyKor,
    
    @Semantics.amount.currencyCode: 'CurrencyKor'
    SupplierInvoiceItemAmountkor,
    
    ZFA1,
    
    ZFA1Amount,
    
    ZFA1DutyRate,
    
    ZFB1,
    
    ZFB1Amount,
    
    ZFB1DutyRate,
    
    /* Associations */
    _ItemExit
}
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '수입제비용 등록대상 CDS Consumption view'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define root view entity ZC_IMPORTEXPENSEREGLIST
  provider contract transactional_query
  as projection on ZI_IMPORTEXPENSEREGLIST
{
  key SupplierInvoice,
  key FiscalYear,
      SupplierInvoiceIDByInvcgParty,
      DocumentHeaderText,
      InvoicingParty,
      PostingDate,
      ZFA1,
      ZFB1,
      --IsExist,
      SupplyingCountry
      /* Associations */
      --_SuplrInvcItem
}
where
      Status <> '7'
  and Status <> '8'
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '배부기준 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_MM0012_DIsType_VH 
as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T( p_domain_name : 'ZDOGSMM001210' )
{
    //key domain_name,
    key value_low as DistributeType,
    text as DistributeTypeDescription
} where language = $session.system_language
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '지급조건 Value Help'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_MM0012_PaymentTerms as select from I_PaymentTermsText
{
    key PaymentTerms,
    PaymentTermsName,
    PaymentTermsDescription,
    _PaymentTerms
}
 where Language = $session.system_language
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '배부기준 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_MM0012_PurCondtn_VH 
as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T( p_domain_name : 'ZDOGSMM001240' )
{
    //key domain_name,
    key value_low as PurchaseCondition,
    text as PurchaseConditionDescription
} where language = $session.system_language
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '세금코드 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_MM0012_STATUSORIGIN_VH
as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T( p_domain_name : 'ZDOGSMM001240' )
{
    //key domain_name,
    key value_low as InvoiceStatusAndOrigin,
    text as InvoiceStatusAndOrigin_Text
} 



################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '공급업체 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity zc_mm0012_Supploier_VH
  as select from I_Supplier_VH
{
  key Supplier,
      SupplierName
}
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '세금코드 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_MM0012_TaxCoe_VH as select from I_TaxCodeValueHelp
{
    key TaxCalculationProcedure,
    key TaxCode,
    /* Associations */
    _Text[Language = $session.system_language ].TaxCodeName
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '수입신고 필증(참조) Value Help'
@Metadata.ignorePropagatedAnnotations: true
define view entity ZC_SPLINVCIDINVCGPARTY_VH as select distinct from I_SupplierInvoiceAPI01
{
    key SupplierInvoiceIDByInvcgParty
}
where SupplierInvoiceIDByInvcgParty is not null or SupplierInvoiceIDByInvcgParty <> ''
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '관세 송장 생성 리스트 헤더'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CREATEDSUPPINVCSDUTY_HEAD  //제비용 송장내역
  as select from ztgsmm001220 as Head
  composition of exact one to many ZI_CREATEDSUPPINVCSDUTY_ITEM as _Item
  association [1..1]       to I_SupplierInvoiceAPI01            as _SuppliierInvoice on  Head.supplierinvoice = _SuppliierInvoice.SupplierInvoice
                                                                                     and Head.fiscalyear      = _SuppliierInvoice.FiscalYear
  association [1..1]       to ztgsmm001210                      as _Source           on  Head.supplierinvoice = _Source.targetinoivce
                                                                                     and Head.fiscalyear      = _Source.targetfiscalyear
{
  key id,
      supplierinvoice                                                                                                           as Supplierinvoice,
      fiscalyear                                                                                                                as Fiscalyear,
      distributetype                                                                                                            as Distributetype,
      invoicingparty                                                                                                            as Invoicingparty,
      suplrinvcdeliverycostcndntype                                                                                             as Suplrinvcdeliverycostcndntype,
      documentcurrency                                                                                                          as Documentcurrency,
      documentdate                                                                                                              as Documentdate,
      postingdate                                                                                                               as Postingdate,
      supplierinvoiceidbyinvcgparty                                                                                             as Supplierinvoiceidbyinvcgparty,
      documentheadertext                                                                                                        as Documentheadertext,
      paymentterms                                                                                                              as Paymentterms,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      spplytempamount                                                                                                           as Spplytempamount,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      invoicegrossamount                                                                                                        as Invoicegrossamount,
      taxcode                                                                                                                   as Taxcode,
      @Semantics.amount.currencyCode: 'Documentcurrency'
      taxamountincocodecrcy,
      totalquantity                                                                                                             as Totalquantity,
      totalgrossweight                                                                                                          as Totalgrossweight,
      totalamountkor                                                                                                            as Totalamountkor,
      totaldistributedamount                                                                                                    as Totaldistributedamount,
      remainingdistributableamount                                                                                              as Remainingdistributableamount,
      --@semantics
      case _SuppliierInvoice.SupplierInvoiceStatus
      // posted
         when '5' then
                case
      // posted
                    when _SuppliierInvoice.SupplierInvoiceOrigin != '5' and _SuppliierInvoice.ReverseDocument = '' then cast('5' as abap.char(2))
      // reversed
                    when _SuppliierInvoice.SupplierInvoiceOrigin != '5' then cast('7' as abap.char(2))
      // reversal
                    when _SuppliierInvoice.SupplierInvoiceOrigin = '5'  then cast('8' as abap.char(2))
                    else   cast(_SuppliierInvoice.SupplierInvoiceStatus as rbstat preserving type)
                    end
         else   cast(_SuppliierInvoice.SupplierInvoiceStatus as rbstat preserving type)
      end                                                                                                                       as InvoiceStatusAndOrigin,

      cast ( case $projection.InvoiceStatusAndOrigin when '5' then '전기됨' when '8'  then '취소됨' when '7'  then '취소됨' else '그 외' end as abap.char( 6 ) ) as InvoiceStatusAndOrigin_Text,
      _Item,
      _SuppliierInvoice,
      _Source
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '관세 송장 생성 리스트 아이템'
@Metadata.ignorePropagatedAnnotations: true
define view entity ZI_CREATEDSUPPINVCSDUTY_ITEM
  as select from ztgsmm001231 as item
  association to parent ZI_CREATEDSUPPINVCSDUTY_HEAD as _Head on  $projection.ref_head = _Head.id
{
  key id,
      ref_head,
      suppllierinvoice              as Suppllierinvoice,
      fiscalyear                    as Fiscalyear,
      purchaseorder                 as Purchaseorder,
      purchaseorderitem             as Purchaseorderitem,
      purchaseorderitemmaterial     as Purchaseorderitemmaterial,
      purchaseorderitemtext         as Purchaseorderitemtext,
      supplierinvoiceidbyinvcgparty as Supplierinvoiceidbyinvcgparty,
      purchaseorderquantityunit     as Purchaseorderquantityunit,
      @Semantics.quantity.unitOfMeasure : 'purchaseorderquantityunit'
      quantityinpurchaseorderunit   as Quantityinpurchaseorderunit,
      purchaseorderpriceunit        as Purchaseorderpriceunit,
      @Semantics.quantity.unitOfMeasure : 'purchaseorderpriceunit'
      qtyinpurchaseorderpriceunit   as Qtyinpurchaseorderpriceunit,
      @Semantics.quantity.unitOfMeasure : 'Itemweightunit'
      itemgrossweight               as Itemgrossweight,
      itemweightunit                as Itemweightunit,
      documentcurrency              as Documentcurrency,
      cast(netpriceamount as abap.dec( 11, 2 ) ) as Netpriceamount,
      
      cast(supplierinvoiceitemamount as abap.dec( 11, 2 ) )     as Supplierinvoiceitemamount,
      
      cast(supplierinvoiceitemamountkor as abap.dec( 11, 2 ) )  as Supplierinvoiceitemamountkor,
      korcurrency                   as Korcurrency,
      suplrinvcdeliverycostcndntype as Suplrinvcdeliverycostcndntype,
      conditionratevalue            as Conditionratevalue,
      amountincondition             as Amountincondition,
      amountindistribution          as Amountindistribution,
      
      _Head.InvoiceStatusAndOrigin,
      _Head
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '관세 송장 생성 여부'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CUSTOMSDUTYLISTEXST
  as select from ztgsmm001210
{
  key sorceinoivce     as SupplierInvoice,
  key sorcefiscalyear  as FiscalYear,
      --      suplrinvcdeliverycostcndntype                                          as SuplrinvcdeliverycostcndnType,
      cast ( case when sum ( case when suplrinvcdeliverycostcndntype = 'ZFA1' then 1 else 0 end ) > 0 then 'X'
           else '' end as abap_boolean ) as doneZFA1,
      cast ( case when sum ( case when suplrinvcdeliverycostcndntype = 'ZFB1' then 1 else 0 end ) > 0 then 'X'
           else '' end as abap_boolean ) as doneZFB1           
}
group by
  sorceinoivce,
  sorcefiscalyear
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '송장기준 po, poitem 집계'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_EXISTPOITEMZFA1B1
  as select from I_SupplierInvoiceAPI01 as SupplierInv
  association [1..*] to I_SuplrInvcItemPurOrdRefAPI01 as _SuplrInvcItemPurOrdRef on  SupplierInv.SupplierInvoice = _SuplrInvcItemPurOrdRef.SupplierInvoice
                                                                                 and SupplierInv.FiscalYear      = _SuplrInvcItemPurOrdRef.FiscalYear
  association [1..*] to ZI_PurOrdItmPrcngElement      as _PurOrdItmPrcngElement  on  $projection.purchaseorder     = _PurOrdItmPrcngElement.PurchaseOrder
                                                                                 and $projection.purchaseorderitem = _PurOrdItmPrcngElement.PurchaseOrderItem
{
  key SupplierInvoice,
  key FiscalYear,
  key _SuplrInvcItemPurOrdRef.PurchaseOrder,
  key _SuplrInvcItemPurOrdRef.PurchaseOrderItem
}
group by
  SupplierInvoice,
  FiscalYear,
  _SuplrInvcItemPurOrdRef.PurchaseOrder,
  _SuplrInvcItemPurOrdRef.PurchaseOrderItem
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '송장기준 ZFA1, ZFB1 존재 여부'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_EXISTPOITEMZFA1B1_2 as select from ZI_EXISTPOITEMZFA1B1 as suplinvpoitem
association [1..1] to ZI_PurOrdItmPrcngElement as _PurOrdItm
            on suplinvpoitem.PurchaseOrder = _PurOrdItm.PurchaseOrder
           and suplinvpoitem.PurchaseOrderItem = _PurOrdItm.PurchaseOrderItem
{
    key SupplierInvoice,
    key FiscalYear,
    key PurchaseOrder,
    key PurchaseOrderItem,
    _PurOrdItm.ZFA1, // Make association public
    _PurOrdItm.ZFB1
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '송장기준 ZFA1, ZFB1 존재 여부 최종'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_EXISTPOITEMZFA1B1_3
  as select from ZI_EXISTPOITEMZFA1B1_2 as ZFA1ZFB1
{
  key SupplierInvoice,
  key FiscalYear,
      case when sum ( case when ZFA1 = 'X' then 1 else 0 end ) > 0 then 'X' else '' end as ZFA1,
      case when sum ( case when ZFB1 = 'X' then 1 else 0 end ) > 0 then 'X' else '' end as ZFB1
}
group by
  SupplierInvoice,
  FiscalYear
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'HBL별 상세내역 조회'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_HBLDetail
  as select from I_SuplrInvcItemPurOrdRefAPI01 as Main
  association [1..1] to I_PurchaseOrderItemAPI01       as _POITEM         on  Main.PurchaseOrder     = _POITEM.PurchaseOrder
                                                                          and Main.PurchaseOrderItem = _POITEM.PurchaseOrderItem
  association [1..1] to ztgsmm001210                   as _Source         on  Main.SupplierInvoice = _Source.sorceinoivce
                                                                          and Main.FiscalYear      = _Source.sorcefiscalyear
  association [1..1] to ZI_CREATEDSUPPINVCSDUTY_ITEM   as _CrtInvoiceZFA1 on  $projection.targetinoivce                     = _CrtInvoiceZFA1.Suppllierinvoice
                                                                          and $projection.targetfiscalyear                  = _CrtInvoiceZFA1.Fiscalyear
                                                                          and Main.PurchaseOrder                            = _CrtInvoiceZFA1.Purchaseorder
                                                                          and Main.PurchaseOrderItem                        = _CrtInvoiceZFA1.Purchaseorderitem
                                                                          and _CrtInvoiceZFA1.Suplrinvcdeliverycostcndntype = 'ZFA1'
                                                                          and not(
    _CrtInvoiceZFA1.InvoiceStatusAndOrigin                                                                                  = '7'
    or _CrtInvoiceZFA1.InvoiceStatusAndOrigin                                                                               = '8'
  )
  association [1..1] to ZI_CREATEDSUPPINVCSDUTY_ITEM   as _CrtInvoiceZFB1 on  $projection.targetinoivce                     = _CrtInvoiceZFB1.Suppllierinvoice
                                                                          and $projection.targetfiscalyear                  = _CrtInvoiceZFB1.Fiscalyear
                                                                          and Main.PurchaseOrder                            = _CrtInvoiceZFB1.Purchaseorder
                                                                          and Main.PurchaseOrderItem                        = _CrtInvoiceZFB1.Purchaseorderitem
                                                                          and _CrtInvoiceZFB1.Suplrinvcdeliverycostcndntype = 'ZFB1'
                                                                          and not(
    _CrtInvoiceZFB1.InvoiceStatusAndOrigin                                                                                  = '7'
    or _CrtInvoiceZFB1.InvoiceStatusAndOrigin                                                                               = '8'
  )
  association [0..1] to ZI_EXISTPOITEMZFA1B1_3         as _HasPOItemType  on  Main.SupplierInvoice = _HasPOItemType.SupplierInvoice
                                                                          and Main.FiscalYear      = _HasPOItemType.FiscalYear
  association [0..1] to ZI_SuplrInvcItemPurOrdRefAPI01 as _ItemExit       on  Main.SupplierInvoice = _ItemExit.SupplierInvoice
                                                                          and Main.FiscalYear      = _ItemExit.FiscalYear
{
  key SupplierInvoice,
  key FiscalYear,
  key SupplierInvoiceItem,
  key PurchaseOrder,
  key PurchaseOrderItem,
      _POITEM.PurchaseOrderItemText,
      
      _SupplierInvoiceAPI01.SupplierInvoiceIDByInvcgParty,
      PurchaseOrderItemMaterial,
      PurchaseOrderQuantityUnit,
      @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'
      QuantityInPurchaseOrderUnit,
      @Semantics.quantity.unitOfMeasure: 'ItemWeightUnit'
      _POITEM.ItemGrossWeight,
      _POITEM.ItemWeightUnit,
      @Semantics.amount.currencyCode: 'DocumentCurrency'
      _POITEM.NetPriceAmount,
      _POITEM.DocumentCurrency,
      PurchaseOrderPriceUnit,
      @Semantics.quantity.unitOfMeasure: 'PurchaseOrderPriceUnit'
      QtyInPurchaseOrderPriceUnit,
      @Semantics.amount.currencyCode: 'DocumentCurrency'
      SupplierInvoiceItemAmount,
      _SupplierInvoiceAPI01.PostingDate,
      cast ( 'KRW' as abap.cuky( 5 ) )  as CurrencyKor,
      @Semantics.amount.currencyCode: 'CurrencyKor'
      currency_conversion(
      amount => SupplierInvoiceItemAmount,
      //Source Currency
      source_currency => DocumentCurrency,
      //Targer Currency
      target_currency => cast ( 'KRW' as abap.cuky( 5 ) ),
      //Exchange rate date
      exchange_rate_date => $projection.postingdate,
      //Converted Amount
      error_handling => 'SET_TO_NULL' ) as SupplierInvoiceItemAmountkor,

      --cast ( case when _CrtInvoiceZFA1.Suppllierinvoice <> '' then 'X' else '' end as abap_boolean )                                              as ZFA1,
      --_CrtInvoiceZFA1.Amountindistribution                                                                                                        as ZFA1Amount,
      --cast ( _CrtInvoiceZFA1.Amountindistribution / cast ( $projection.SupplierInvoiceItemAmountkor as abap.dec(24,9) ) * 100 as abap.dec(24,9) ) as ZFA1DutyRate,
      --cast ( case when _CrtInvoiceZFB1.Suppllierinvoice <> '' then 'X' else '' end as abap_boolean )                                              as ZFB1,
      --_CrtInvoiceZFB1.Amountindistribution                                                                                                        as ZFB1Amount,
      --cast ( _CrtInvoiceZFB1.Amountindistribution / cast ( $projection.SupplierInvoiceItemAmountkor as abap.dec(24,9) ) * 100 as abap.dec(24,9) ) as ZFB1DutyRate,
      _ItemExit.EXIST,
      _ItemExit,
      _CrtInvoiceZFA1,
      _CrtInvoiceZFB1,
      _Source.targetinoivce,
      _Source.targetfiscalyear
}
where
  (
       _HasPOItemType.ZFA1 =  'X'
    or _HasPOItemType.ZFB1 =  'X'
  )
  and  _ItemExit.EXIST     <> ''
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'HBL별 상세내역 계산 그룹핑'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_HBLDETAILGROUP as select from ZI_HBLDETAILWTHDATA
{
    key SupplierInvoice,
    
    key FiscalYear,
    
    key SupplierInvoiceItem,
    
    key PurchaseOrder,
    
    key PurchaseOrderItem,
    
    PurchaseOrderItemText,
    
    SupplierInvoiceIDByInvcgParty,
    
    PurchaseOrderItemMaterial,
    
    PurchaseOrderQuantityUnit,
    
    @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'      
    QuantityInPurchaseOrderUnit,
    
    @Semantics.quantity.unitOfMeasure: 'ItemWeightUnit'
    ItemGrossWeight,
    
    ItemWeightUnit,
    
    @Semantics.amount.currencyCode: 'DocumentCurrency'
    NetPriceAmount,
    
    DocumentCurrency,
    PurchaseOrderPriceUnit,
    
    @Semantics.quantity.unitOfMeasure: 'PurchaseOrderPriceUnit'
    QtyInPurchaseOrderPriceUnit,
    
    @Semantics.amount.currencyCode: 'CurrencyKor'
    SupplierInvoiceItemAmount,
    
    PostingDate,
    
    CurrencyKor,
    
    @Semantics.amount.currencyCode: 'CurrencyKor'
    SupplierInvoiceItemAmountkor,
    
    cast( case when sum( case when ZFA1 = 'X' then 1 else 0 end ) > 0 then 'X' else '' end as abap_boolean) as ZFA1,
    
    sum( ZFA1Amount ) as ZFA1Amount,
    
    sum( ZFA1DutyRate ) as ZFA1DutyRate,
    
    cast( case when sum( case when ZFB1 = 'X' then 1 else 0 end ) > 0 then 'X' else '' end as abap_boolean) as ZFB1,
    
    sum( ZFB1Amount ) as ZFB1Amount,
    
    sum( ZFB1DutyRate ) as ZFB1DutyRate,
    /* Associations */
    _ItemExit
} group by SupplierInvoice,
    FiscalYear,
    SupplierInvoiceItem,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseOrderItemText,
    SupplierInvoiceIDByInvcgParty,
    PurchaseOrderItemMaterial,
    PurchaseOrderQuantityUnit,
    QuantityInPurchaseOrderUnit,
    ItemGrossWeight,
    ItemWeightUnit,
    NetPriceAmount,
    DocumentCurrency,
    PurchaseOrderPriceUnit,
    QtyInPurchaseOrderPriceUnit,
    SupplierInvoiceItemAmount,
    PostingDate,
    CurrencyKor,
    SupplierInvoiceItemAmountkor
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'HBL별 상세내역 계산 조회'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_HBLDETAILWTHDATA
  as select from ZI_HBLDetail
{
  key SupplierInvoice,
  key FiscalYear,
  key SupplierInvoiceItem,
  key PurchaseOrder,
  key PurchaseOrderItem,
  
      PurchaseOrderItemText,
      SupplierInvoiceIDByInvcgParty,
      
      PurchaseOrderItemMaterial,
      PurchaseOrderQuantityUnit,
      @Semantics.quantity.unitOfMeasure: 'PurchaseOrderQuantityUnit'
      QuantityInPurchaseOrderUnit,
      @Semantics.quantity.unitOfMeasure: 'ItemWeightUnit'
      ItemGrossWeight,
      ItemWeightUnit,
      @Semantics.amount.currencyCode: 'DocumentCurrency'
      NetPriceAmount,
      DocumentCurrency,
      PurchaseOrderPriceUnit,
      @Semantics.quantity.unitOfMeasure: 'PurchaseOrderPriceUnit'
      QtyInPurchaseOrderPriceUnit,
      @Semantics.amount.currencyCode: 'DocumentCurrency'
      SupplierInvoiceItemAmount,
      PostingDate,
      CurrencyKor,
      @Semantics.amount.currencyCode: 'CurrencyKor'
      SupplierInvoiceItemAmountkor,
      EXIST,
      cast ( case when _CrtInvoiceZFA1.Suppllierinvoice <> '' then 'X' else '' end as abap_boolean )                                                          as ZFA1,
      _CrtInvoiceZFA1.Amountindistribution                                                                                                                    as ZFA1Amount,
      cast ( round( _CrtInvoiceZFA1.Amountindistribution / cast ( $projection.supplierinvoiceitemamountkor as abap.dec(24,9) )  , 2 )as abap.dec(24,2) ) as ZFA1DutyRate,
      cast ( case when _CrtInvoiceZFB1.Suppllierinvoice <> '' then 'X' else '' end as abap_boolean )                                                          as ZFB1,
      _CrtInvoiceZFB1.Amountindistribution                                                                                                                    as ZFB1Amount,
      cast ( round( _CrtInvoiceZFB1.Amountindistribution / cast ( $projection.supplierinvoiceitemamountkor as abap.dec(24,9) )  , 2 )as abap.dec(24,2) ) as ZFB1DutyRate,
      /* Associations */
      _ItemExit
}
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '수입제비용 등록대상 CDS Interface view'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_IMPORTEXPENSEREGLIST
  as select from I_SupplierInvoiceAPI01 as SupplierInv
  association [0..1] to ZI_CUSTOMSDUTYLISTEXST         as _Done          on  _Done.SupplierInvoice = SupplierInv.SupplierInvoice
                                                                         and _Done.FiscalYear      = SupplierInv.FiscalYear
  association [0..1] to ZI_EXISTPOITEMZFA1B1_3         as _HasPOItemType on  SupplierInv.SupplierInvoice = _HasPOItemType.SupplierInvoice
                                                                         and SupplierInv.FiscalYear      = _HasPOItemType.FiscalYear
  association [0..1] to ZI_SuplrInvcItemPurOrdRefAPI01 as _ItemExit      on  SupplierInv.SupplierInvoice = _ItemExit.SupplierInvoice
                                                                         and SupplierInv.FiscalYear      = _ItemExit.FiscalYear
{
  key SupplierInvoice,
  key FiscalYear,
      SupplierInvoiceIDByInvcgParty,
      DocumentHeaderText,
      InvoicingParty,
      PostingDate,
      _Done.doneZFA1      as ZFA1,
      _Done.doneZFB1      as ZFB1,
      _ItemExit.EXIST     as EXIST,
      _HasPOItemType.ZFA1 as HasZFA1,
      _HasPOItemType.ZFB1 as HasZFB1,

      SupplyingCountry,
      
      case SupplierInvoiceStatus
      // posted
         when '5' then
                case
      // posted
                    when SupplierInvoiceOrigin != '5' and ReverseDocument = '' then cast('5' as abap.char(2))
      // reversed
                    when SupplierInvoiceOrigin != '5' then cast('7' as abap.char(2))
      // reversal
                    when SupplierInvoiceOrigin = '5'  then cast('8' as abap.char(2))
                    else   cast(SupplierInvoiceStatus as rbstat preserving type)
                    end
         else   cast(SupplierInvoiceStatus as rbstat preserving type)
      end as Status
}
where
  ( _HasPOItemType.ZFA1 = 'X' or _HasPOItemType.ZFB1 = 'X' ) 
  and _ItemExit.EXIST <> ''
################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Pricing ELment Group By Purchase Order'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_PurOrdItmPrcngElement
  as select from I_PurOrdItmPricingElementAPI01
{
  key PurchaseOrder,
  key PurchaseOrderItem,
      cast ( case when sum ( case when ConditionType = 'ZFA1' then 1 else 0 end ) > 0
                  then 'X'
                  else '' end as abap_boolean ) as ZFA1,
      cast ( case when sum ( case when ConditionType = 'ZFB1' then 1 else 0 end ) > 0
                  then 'X'
                  else '' end as abap_boolean ) as ZFB1
}
group by
  PurchaseOrder,
  PurchaseOrderItem
################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Grping DlvCstTp PurchaseOrder of SupInv'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZI_SuplrInvcItemPurOrdRefAPI01
  as select from I_SuplrInvcItemPurOrdRefAPI01 as Main
{
  key SupplierInvoice,
  key FiscalYear,
      cast (case when sum ( case when SuplrInvcDeliveryCostCndnType = '' then 1 else 0 end ) <= 0 then '' else 'X' end as abap_boolean )  as EXIST
}
group by
  SupplierInvoice,
  FiscalYear
