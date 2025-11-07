
@EndUserText.label : '송장 생성 이력'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm001210 {
  key client                    : abap.clnt not null;
  key id                        : sysuuid_x16 not null;
  sorceinoivce                  : vbeln;
  targetinoivce                 : vbeln;
  sorcefiscalyear               : gjahr;
  targetfiscalyear              : gjahr;
  suplrinvcdeliverycostcndntype : kschl;
  include zsgscm0000;
}
################################
@EndUserText.label : '관세 송장 생성 리스트 헤더'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm001220 {
  key client                    : abap.clnt not null;
  key id                        : sysuuid_x16 not null;
  supplierinvoice               : vbeln not null;
  fiscalyear                    : gjahr not null;
  distributetype                : zdegsmm001210;
  invoicingparty                : lifnr;
  suplrinvcdeliverycostcndntype : kschl;
  documentcurrency              : waers;
  documentdate                  : bldat;
  postingdate                   : budat;
  supplierinvoiceidbyinvcgparty : xblnr;
  documentheadertext            : bktxt;
  paymentterms                  : dzterm;
  @Semantics.amount.currencyCode : 'ztgsmm001230.documentcurrency'
  spplytempamount               : rmwwr;
  @Semantics.amount.currencyCode : 'ztgsmm001230.documentcurrency'
  invoicegrossamount            : rmwwr;
  taxcode                       : mwskz;
  @Semantics.amount.currencyCode : 'ztgsmm001230.documentcurrency'
  taxamountincocodecrcy         : abap.curr(13,2);
  totalquantity                 : abap.dec(13,3);
  totalgrossweight              : abap.dec(13,3);
  totalamountkor                : abap.dec(23,2);
  totaldistributedamount        : abap.dec(13,2);
  remainingdistributableamount  : abap.dec(13,2);
  include zsgscm0000;
}
################################
@EndUserText.label : '관세 송장 생성 리스트 아이템'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm001230 {
  key client                    : abap.clnt not null;
  key id                        : sysuuid_x16 not null;
  ref_head                      : sysuuid_x16;
  suppllierinvoice              : vbeln not null;
  fiscalyear                    : gjahr not null;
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
  @Semantics.amount.currencyCode : 'ztgsmm001230.documentcurrency'
  supplierinvoiceitemamount     : wrbtr;
  @Semantics.amount.currencyCode : 'ztgsmm001230.korcurrency'
  supplierinvoiceitemamountkor  : wrbtr;
  korcurrency                   : waers;
  suplrinvcdeliverycostcndntype : kschl;
  conditionratevalue            : abap.dec(24,9);
  amountincondition             : abap.dec(24,9);
  amountindistribution          : abap.dec(24,9);
  include zsgscm0000;
}
################################
@EndUserText.label : '관세 송장 생성 리스트 아이템'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table ztgsmm001231 {
  key client                    : abap.clnt not null;
  key id                        : sysuuid_x16 not null;
  ref_head                      : sysuuid_x16;
  suppllierinvoice              : vbeln not null;
  fiscalyear                    : gjahr not null;
  purchaseorder                 : ebeln not null;
  purchaseorderitem             : ebelp not null;
  purchaseorderitemmaterial     : matnr;
  purchaseorderitemtext         : txz01;
  supplierinvoiceidbyinvcgparty : xblnr;
  purchaseorderquantityunit     : bstme;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001231.purchaseorderquantityunit'
  quantityinpurchaseorderunit   : menge_d;
  purchaseorderpriceunit        : bprme;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001231.purchaseorderpriceunit'
  qtyinpurchaseorderpriceunit   : bpmng;
  @Semantics.quantity.unitOfMeasure : 'ztgsmm001231.itemweightunit'
  itemgrossweight               : brgew;
  itemweightunit                : gewei;
  documentcurrency              : waers;
  @Semantics.amount.currencyCode : 'ztgsmm001231.documentcurrency'
  netpriceamount                : abap.curr(11,2);
  @Semantics.amount.currencyCode : 'ztgsmm001231.documentcurrency'
  supplierinvoiceitemamount     : wrbtr;
  @Semantics.amount.currencyCode : 'ztgsmm001231.korcurrency'
  supplierinvoiceitemamountkor  : wrbtr;
  korcurrency                   : waers;
  suplrinvcdeliverycostcndntype : kschl;
  conditionratevalue            : abap.dec(11,2);
  amountincondition             : abap.dec(11,2);
  amountindistribution          : abap.dec(11,2);
  include zsgscm0000;
}
################################
