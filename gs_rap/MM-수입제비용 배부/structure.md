
@EndUserText.label : '관세 송장 생성 리스트 아이템'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsmm001230 {
  purchaseorder                 : ebeln not null;
  purchaseorderitem             : ebelp not null;
  purchaseorderitemmaterial     : matnr;
  purchaseorderitemtext         : txz01;
  supplierinvoiceidbyinvcgparty : xblnr;
  purchaseorderquantityunit     : bstme;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001230.purchaseorderquantityunit'
  quantityinpurchaseorderunit   : menge_d;
  purchaseorderpriceunit        : bprme;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001230.purchaseorderpriceunit'
  qtyinpurchaseorderpriceunit   : bpmng;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001230.itemweightunit'
  itemgrossweight               : brgew;
  itemweightunit                : gewei;
  documentcurrency              : waers;
  @Semantics.amount.currencyCode : 'ztgsmm001230.documentcurrency'
  netpriceamount                : abap.curr(11,2);
  @AbapCatalog.decfloat.outputStyle : #NORMAL
  supplierinvoiceitemamount     : abap.decfloat16;
  @AbapCatalog.decfloat.outputStyle : #NORMAL
  supplierinvoiceitemamountkor  : abap.decfloat16;
  korcurrency                   : waers;
  suplrinvcdeliverycostcndntype : kschl;
  @AbapCatalog.decfloat.outputStyle : #NORMAL
  amountindistribution          : abap.decfloat16;
  @AbapCatalog.decfloat.outputStyle : #NORMAL
  conditionratevalue            : abap.decfloat16;
  @AbapCatalog.decfloat.outputStyle : #NORMAL
  amountincondition             : abap.decfloat16;
}
################################
@EndUserText.label : '송장 키'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
define structure zsgsmm001260 {
  supplierinvoice : re_belnr;
  fiscalyear      : gjahr;
}
################################
