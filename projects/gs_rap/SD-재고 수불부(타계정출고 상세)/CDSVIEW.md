
#################### Service Definition ####################
@EndUserText.label: '재고수불부(타계정출고 상세) Service Definition'
define service ZSD_INVENTORYLEDGER {
  expose ZC_INVENTORYLEDGERREP_EXTACCT as Actlcost;
  expose ZC_MATVAL_UNITPRICE           as ExtAccountValue;
  expose ZC_GLMtValuationClass_Master  as MasterGLAccount;
  expose ZC_MTLEDGERCATEGORY_MASTER    as MasterMaterialType;
  expose ZC_MovementType_Master        as MasterInOutType;
  expose ZC_ExternalAccountTransferOut as ExtAcctMaster;
  expose ZC_ILPRODUCT_VH               as VH_Product;
}

@EndUserText.label: '재고수불부(타계정출고 상세) 기준정보 Service Definition'
define service ZSD_InventoryLegderRep_O4 {
  expose ZC_GLMtValuationClass_Master  as GLVCMaster;
  expose ZC_MTLEDGERCATEGORY_MASTER    as MLCMaster;
  expose ZC_MovementType_Master        as MTMaster;
  expose ZC_ExternalAccountTransferOut as ExtAcctMaster;
}

#################### Behavior Definitions ####################
projection;
strict ( 2 );
use draft;
define behavior for ZC_ExternalAccountTransferOut //alias <alias_name>
{
  use create;
  use update;
  use delete;
  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
####################
projection;
strict ( 2 );
use draft;
define behavior for ZC_GLMtValuationClass_Master //alias <alias_name>
{
  use create;
  use update;
  use delete;

  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
########################################
projection;
strict ( 2 );
use draft;
define behavior for ZC_MovementType_Master //alias <alias_name>
{
  use create;
  use update;
  use delete;
  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
########################################
projection;
strict ( 2 );
use draft;
define behavior for ZC_MovementType_Master //alias <alias_name>
{
  use create;
  use update;
  use delete;
  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
########################################
projection;
strict ( 2 );
use draft;
define behavior for ZC_MTLEDGERCATEGORY_MASTER //alias <alias_name>
{
  use create;
  use update;
  use delete;
  use action Edit;
  use action Activate;
  use action Discard;
  use action Resume;
  use action Prepare;
}
########################################
managed implementation in class zbp_i_externalaccounttransfero unique;
strict ( 2 );
with draft;
define behavior for ZI_ExternalAccountTransferOut alias ExtAcctMaster
with unmanaged save
draft table ztgsco0040d
//persistent table ztgsco0040
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  field ( features : instance ) Goodsmovementtype;
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }
  validation beforesave on save {create;}
}
########################################
managed implementation in class zbp_i_glmtvaluationclass_maste unique;
strict ( 2 );
with draft;
define behavior for ZI_GLMtValuationClass_Master alias GLVCMaster
with unmanaged save
draft table ztgsco0010d
//persistent table ztgsco0010
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  //field ( readonly : update ) Matvaluationclass;
  field ( features : instance ) Matvaluationclass;
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }

  validation beforesave on save { create; }//field Glaccount, Matvaluationclass; }
  // validation에서 crate..랑 field는 OR로 연결됨
}
########################################
managed implementation in class zbp_i_movementtype_master unique;
strict ( 2 );
with draft;
define behavior for ZI_MovementType_Master alias MTMaster
with unmanaged save
draft table ztgsco0020d
//persistent table ztgsco0020
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  field ( features : instance ) Movementtype;
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }
  validation beforesave on save {create; }
}
########################################
managed implementation in class zbp_i_mtledgercategory_master unique;
strict ( 2 );
with draft;
define behavior for ZI_MtLedgerCategory_Master alias MTLCMaster
with unmanaged save
draft table ztgsco0030d
//persistent table ztgsco0030
lock master total etag LastChangedAt
authorization master ( instance )
etag master LastChangedAt
{
  create;
  update;
  delete;
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation beforesave; }
  validation beforesave on save {create;}
}

######################################## Data Definitions ########################################

@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정출고 이동유형 기준정보 Projection View'
@Search.searchable: true
@UI: {
    headerInfo: {
        typeName: '타계정출고 이동유형',
        typeNamePlural: '타계정출고 이동유형',
        title: { type: #STANDARD, value: 'Goodsmovementtype' },
        description: { type: #STANDARD, value: 'Externalaccountname' }
    },
    presentationVariant: [{
     sortOrder: [{ by: 'Goodsmovementtype', direction: #ASC }],
     visualizations: [{type: #AS_LINEITEM}]
    }]
}
define root view entity ZC_ExternalAccountTransferOut  
  provider contract transactional_query
  as projection on ZI_ExternalAccountTransferOut
{
      @UI.facet: [
         {
            id: 'Header',
            purpose: #HEADER,
            type: #FIELDGROUP_REFERENCE,
            targetQualifier: 'FIELD_HEADER'
         },
         {
            id: 'Item',
            label: '타계정출고 이동유형',
            purpose: #STANDARD,
            type: #FIELDGROUP_REFERENCE,
            targetQualifier: 'FIELD_INFO'
         }
        ]
      @UI.hidden: true
  key Id,
      @UI: {
          lineItem: [{ position: 10, label:'이동유형', importance: #HIGH } ],
          fieldGroup: [
            { position: 10, qualifier: 'FIELD_HEADER', label:'이동유형' },
            { position: 10, qualifier: 'FIELD_INFO', label:'이동유형' }
          ],
          selectionField: [{ position: 10 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '이동유형',
        quickInfo: '이동유형'
      }
      Goodsmovementtype,
      @UI: {
          lineItem: [{ position: 20, label:'이동유형명', importance: #HIGH } ],
          fieldGroup: [
            { position: 20, qualifier: 'FIELD_INFO', label:'이동유형명' }
          ]
       }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '이동유형명',
        quickInfo: '이동유형명'
      }
      Externalaccountname,
      /* Associations */
      _History
}
where
  DeleteFlag != 'X'



########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 Projection View'
@Search.searchable: true
@UI: {
    headerInfo: {
        typeName: 'GL-평가클래스',
        typeNamePlural: 'GL-평가클래스',
        title: { type: #STANDARD, value: 'Matvaluationclass' },
        description: { type: #STANDARD, value: 'Matlvaluationclasstext' }
    },
    presentationVariant: [{
     sortOrder: [{ by: 'Glaccount', direction: #ASC }],
     visualizations: [{type: #AS_LINEITEM}]
    }]
}
define root view entity ZC_GLMtValuationClass_Master
  provider contract transactional_query
  as projection on ZI_GLMtValuationClass_Master
{
      @UI.facet: [
         {
            id: 'Header',
            purpose: #HEADER,
            type: #FIELDGROUP_REFERENCE,
            targetQualifier: 'FIELD_HEADER'
         },
         {
            id: 'Item',
            label: 'GL-평가클래스',
            purpose: #STANDARD,
            type: #FIELDGROUP_REFERENCE,
            targetQualifier: 'FIELD_INFO'
         }
        ]
      @UI.hidden: true
  key Id,
      @UI: {
          lineItem: [{ position: 10, label:'평가클래스', importance: #HIGH } ],
          fieldGroup: [
            { position: 10, qualifier: 'FIELD_HEADER', label:'평가클래스' },
            { position: 10, qualifier: 'FIELD_INFO', label:'평가클래스' }
          ],
          selectionField: [{ position: 10 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '평가클래스',
        quickInfo: '평가클래스'
      }
      Matvaluationclass,
      @UI: {
          lineItem: [{ position: 20, label:'평가클래스명', importance: #HIGH } ],
          fieldGroup: [
            { position: 20, qualifier: 'FIELD_INFO', label:'평가클래스명' }
          ]
       }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '평가클래스명',
        quickInfo: '평가클래스명'
      }
      Matlvaluationclasstext,
      @UI: {
          lineItem: [{ position: 30, label:'G/L계정', importance: #HIGH } ],
          fieldGroup: [
            { position: 30, qualifier: 'FIELD_HEADER', label:'G/L계정' },
            { position: 30, qualifier: 'FIELD_INFO', label:'G/L계정' }
          ],
          selectionField: [{ position: 20 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: 'G/L계정',
        quickInfo: 'G/L계정'
      }
      Glaccount,
      @UI: {
          lineItem: [{ position: 40, label:'G/L계정명', importance: #HIGH } ],
          fieldGroup: [
            { position: 40, qualifier: 'FIELD_INFO', label:'G/L계정명' }
          ]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: 'G/L계정명',
        quickInfo: 'G/L계정명'
      }
      Glaccountname,
      /* Associations */
      _History
}
where
  DeleteFlag != 'X'
########################################
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '재고수불부 자재VH'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZC_ILPRODUCT_VH
  as select from I_ProductText
{
  key Product, 
  key Language,
      ProductName,
      /* Associations */
      _Product
}
where
  Language = '3'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '재고수불부(타계정출고 상세) 메인'
@AbapCatalog.viewEnhancementCategory: [#NONE]
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define root view entity ZC_INVENTORYLEDGERREP_EXTACCT
  with parameters
    P_CostingRunType : ckml_run_type,
    P_FiscalPeriod   : fins_fiscalperiod,
    P_FiscalYear     : fis_gjahr_no_conv
  as select from I_ActlCostgMatlValueChainItem(
                 P_CostingRunType : $parameters.P_CostingRunType,
                 P_FiscalPeriod   : $parameters.P_FiscalPeriod,
                 P_FiscalYear     : $parameters.P_FiscalYear ) as Main
  association [1..1] to ZI_GLMtValuationClass_product as _MasterGL    on $projection.Material = _MasterGL.Product
  association [1..1] to I_ProductText                 as _ProductText on $projection.Material = _ProductText.Product
  association [0..1] to ZI_CAL_DATA                   as _Actlcost    on $projection.Material = _Actlcost.Material
{
  key Main.CostEstimate,
  key Main.CurrencyRole,
  key Main.Ledger,
  key Main.FiscalYearPeriod,
  key Main.MaterialLedgerCategory,
  key Main.ProcessCategory,
  key Main.MatlLdgrDocIsCostingRelevant,
  key Main.ProcurementAlternative,
  key Main.ProductionProcess,
  key Main.MovementType,
  key Main.GLAccount,

      $parameters.P_CostingRunType as InputCostingRunType,
      $parameters.P_FiscalPeriod   as InputFiscalPeriod,
      $parameters.P_FiscalYear     as InputFiscalYear,
      _MasterGL.Matvaluationclass  as MaterialValuationClass,
      _MasterGL.Matlvaluationclasstext,
      _MasterGL.Glaccount          as GLAccount_Class,
      _MasterGL.Glaccountname      as GLAccountName_Class,
      _ProductText.ProductName     as ProductName,
      Main.PriceDeterminationControl,
      Main.ValuationArea,
      Main.Material,
      Main.InventoryValuationType,
      Main.SalesOrder,
      Main.SalesOrderItem,
      Main.InventorySpecialStockType,
      Main.Supplier,
      Main.WBSElementExternalID,
      Main.MaterialLedgerCategoryText,
      Main.ProcessCategoryName,
      Main.GoodsMovementTypeName,
      Main.GLAccountName,
      Main.InventorySpecialStockTypeName,
      Main.TotalVltdStockQuantity,
      Main.ValuationQuantityUnit,
      @Semantics.amount.currencyCode: 'Currency'
      Main.InventoryAmtInDspCrcy,
      Main.InvtryTransacAmtInDisplayCrcy,
      Main.PriceDiffAmtInDisplayCrcy,
      Main.ExchRateDiffAmtInDspCurrency,
      Main.Currency,
      Main.ControllingArea,
      Main.ControllingValuationType,
      _Actlcost( P_CostingRunType: $parameters.P_CostingRunType , P_FiscalPeriod: $parameters.P_FiscalPeriod , P_FiscalYear: $parameters.P_FiscalYear ).sum_inventory,

      /* Associations */
      Main._Currency,
      Main._Ledger,
      Main._Plant,
      Main._Product,
      Main._QuantityUnit,
      _MasterGL,
      _ProductText
}
where
      Main.CurrencyRole     = '10'
  and Main.Ledger           = '0L'
  and _ProductText.Language = '3'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정 출고 상세 내역 + 단가'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZC_MATVAL_UNITPRICE
  with parameters
    P_CostingRunType : ckml_run_type,
    P_FiscalPeriod   : fins_fiscalperiod,
    P_FiscalYear     : fis_gjahr_no_conv
  as select from    ZI_JournalMatVal as Main
    left outer join ZI_CalMatVal_UnitPrice(
                    P_CostingRunType : $parameters.P_CostingRunType,
                    P_FiscalPeriod   : $parameters.P_FiscalPeriod,
                    P_FiscalYear     : $parameters.P_FiscalYear
                    )                as _UnitPrice on _UnitPrice.Material = Main.Material
{
  key Main.SourceLedger,
  key Main.CompanyCode,
  key Main.FiscalYear,
  key Main.AccountingDocument,
  key Main.LedgerGLLineItem,
  key Main.Ledger,
  key Main.MaterialDocument,
      Main.GoodsMovementType,
      Main.Material,
      Main.GLAccount,
      Main.ValuationClass,
      Main.IssgOrRcvgMaterial,
      Main.ValuationClass_1,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      Main.AmountInCompanyCodeCurrency,
      @Semantics.quantity.unitOfMeasure: 'BaseUnit'
      Main.Quantity,
      Main.DebitCreditCode,
      Main.CompanyCodeCurrency,
      Main.BaseUnit,
      Main.PostingDate,
      Main.PostingPeriod,
      Main.MaterialLedgerCategory,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      cast(
        round(
            cast( _UnitPrice.Total_unitprice as abap.dec(15,6) )
            * cast( Main.Quantity                as abap.dec(15,6) )
         , 2)  as abap.dec(23,2)
       ) as Price
      //      _UnitPrice.Total_amount as Price
}
where
      Main.DebitCreditCode = 'S'
  and Main.PostingPeriod   = $parameters.P_FiscalPeriod
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '입출고타입 기준정보 Projection View'
@Search.searchable: true
@UI: {
    headerInfo: {
        typeName: '입출고타입',
        typeNamePlural: '입출고타입',
        title: { type: #STANDARD, value: 'Movementtype' },
        description: { type: #STANDARD, value: 'Movementtypename' }
    },
    presentationVariant: [{
     sortOrder: [{ by: 'Movementtype', direction: #ASC }],
     visualizations: [{type: #AS_LINEITEM}]
    }]
}
define root view entity ZC_MovementType_Master
  provider contract transactional_query
  as projection on ZI_MovementType_Master
{
      @UI.facet: [
             {
                id: 'Header',
                purpose: #HEADER,
                type: #FIELDGROUP_REFERENCE,
                targetQualifier: 'FIELD_HEADER'
             },
             {
                id: 'Item',
                label: '입출고타입',
                purpose: #STANDARD,
                type: #FIELDGROUP_REFERENCE,
                targetQualifier: 'FIELD_INFO'
             }
            ]
      @UI.hidden: true
  key Id,
      @UI: {
          lineItem: [{ position: 10, label:'입출고타입', importance: #HIGH } ],
          fieldGroup: [
            { position: 10, qualifier: 'FIELD_HEADER', label:'입출고타입' },
            { position: 10, qualifier: 'FIELD_INFO', label:'입출고타입' }
          ],
          selectionField: [{ position: 10 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '입출고타입',
        quickInfo: '입출고타입'
      }
      Movementtype,
      @UI: {
          lineItem: [{ position: 20, label:'입출고타입명', importance: #HIGH } ],
          fieldGroup: [
            { position: 20, qualifier: 'FIELD_HEADER', label:'입출고타입명' },
            { position: 20, qualifier: 'FIELD_INFO', label:'입출고타입명' }
          ]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '입출고타입명',
        quickInfo: '입출고타입명'
      }
      Movementtypename,
      /* Associations */
      _History,
      _Ledger
}
where
  DeleteFlag != 'X'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '입출고타입 기준정보 ValueHelp View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZC_MOVEMENTTYPE_VH
  as select from ZI_MovementType_Master
{
      @UI.hidden: true
  key Id,
      @EndUserText : {
        label: '입출고타입',
        quickInfo: '입출고타입'
      }
      Movementtype,
      @EndUserText : {
        label: '입출고타입명',
        quickInfo: '입출고타입명'
      }
      Movementtypename
}
where
  DeleteFlag != 'X'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재원장 기준정보 Projection View'
@Search.searchable: true
@UI: {
    headerInfo: {
        typeName: '자재원장',
        typeNamePlural: '자재원장',
        title: { type: #STANDARD, value: 'Materialledgercategory' },
        description: { type: #STANDARD, value: 'Materialledgercategorytext' }
    },
    presentationVariant: [{
     sortOrder: [{ by: 'Movementtype', direction: #ASC }],
     visualizations: [{type: #AS_LINEITEM}]
    }]
}
define root view entity ZC_MTLEDGERCATEGORY_MASTER
  provider contract transactional_query
  as projection on ZI_MtLedgerCategory_Master
{
      @UI.facet: [
           {
              id: 'Header',
              purpose: #HEADER,
              type: #FIELDGROUP_REFERENCE,
              targetQualifier: 'FIELD_HEADER'
           },
           {
              id: 'Item',
              label: '자재원장',
              purpose: #STANDARD,
              type: #FIELDGROUP_REFERENCE,
              targetQualifier: 'FIELD_INFO'
           }
          ]
      @UI.hidden: true
  key Id,
      @UI: {
          lineItem: [{ position: 10, label:'입출고타입', importance: #HIGH } ],
          fieldGroup: [
            { position: 10, qualifier: 'FIELD_HEADER', label:'입출고타입' },
            { position: 10, qualifier: 'FIELD_INFO', label:'입출고타입' }
          ],
          selectionField: [{ position: 10 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '입출고타입',
        quickInfo: '입출고타입'
      }
      @Consumption.valueHelpDefinition: [{
        entity: {
            name : 'ZC_MOVEMENTTYPE_VH',
            element : 'Movementtype'
        },
        additionalBinding: [{
            element: 'Movementtypename',
            localElement: 'Movementtypename',
            usage: #RESULT
        }]
      }]
      Movementtype,
      @UI: {
          lineItem: [{ position: 20, label:'입출고타입명', importance: #HIGH } ],
          fieldGroup: [
            { position: 20, qualifier: 'FIELD_HEADER', label:'입출고타입명' },
            { position: 20, qualifier: 'FIELD_INFO', label:'입출고타입명' }
          ]
       }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '입출고타입명',
        quickInfo: '입출고타입명'
      }
      Movementtypename,
      @UI: {
          lineItem: [{ position: 30, label:'자재원장', importance: #HIGH } ],
          fieldGroup: [
            { position: 30, qualifier: 'FIELD_INFO', label:'자재원장' }
          ],
          selectionField: [{ position: 20 }]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '자재원장',
        quickInfo: '자재원장'
      }
      Materialledgercategory,
      @UI: {
          lineItem: [{ position: 40, label:'자재원장명', importance: #HIGH } ],
          fieldGroup: [
            { position: 40, qualifier: 'FIELD_INFO', label:'자재원장명' }
          ]
        }
      @Search: {
        defaultSearchElement: true,
        fuzzinessThreshold: 0.7,
        ranking: #HIGH
      }
      @EndUserText : {
        label: '자재원장명',
        quickInfo: '자재원장명'
      }
      Materialledgercategorytext,
      @UI: {
          lineItem: [{ position: 50, label:'상세표시여부', importance: #HIGH } ],
          fieldGroup: [
            { position: 50, qualifier: 'FIELD_INFO', label:'상세표시여부' }
          ]
        }
      @EndUserText : {
        label: '상세표시여부',
        quickInfo: '상세표시여부'
      }
      CheckDetailed,
      /* Associations */
      _History,
      _Movement
}
where
  DeleteFlag != 'X'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정출고 단가계산'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CalMatVal_UnitPrice
  with parameters
    P_CostingRunType : ckml_run_type,
    P_FiscalPeriod   : fins_fiscalperiod,
    P_FiscalYear     : fis_gjahr_no_conv
  as select from I_ActlCostgMatlValueChainItem (
                 P_CostingRunType : $parameters.P_CostingRunType,
                 P_FiscalPeriod   : $parameters.P_FiscalPeriod,
                 P_FiscalYear     : $parameters.P_FiscalYear ) as Actlcost
  association [0..1] to ZI_JournalMatVal as _ZI_JournalMatVal on  Actlcost.Material               = _ZI_JournalMatVal.Material
                                                              and _ZI_JournalMatVal.PostingPeriod = $parameters.P_FiscalPeriod
{
  key _ZI_JournalMatVal.Material,
      /* 재고 이전 총 금액*/
      Actlcost.Currency,
      @Semantics.amount.currencyCode: 'Currency'
      case
        when sum(cast(Actlcost.TotalVltdStockQuantity as abap.dec(15,6))) = 0
          then cast(0 as abap.dec(15,6))
        else
          cast(
            sum(cast(Actlcost.InventoryAmtInDspCrcy as abap.dec(15,6))) /
            sum(cast(Actlcost.TotalVltdStockQuantity as abap.dec(15,6)))
            as abap.dec(15,6)
          )
      end as Total_unitprice
}
where
       Actlcost.CurrencyRole             = '10'
  and  Ledger                            = '0L'
  and(
       Actlcost.MaterialLedgerCategory   = 'AB'
    or Actlcost.MaterialLedgerCategory   = 'ZU'
    or Actlcost.MaterialLedgerCategory   = 'VP'
  )
  and  _ZI_JournalMatVal.DebitCreditCode = 'S'
group by
  _ZI_JournalMatVal.Material,
  Currency
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '배분되지않음 계산'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CAL_DATA
with parameters
    P_CostingRunType : ckml_run_type,
    P_FiscalPeriod   : fins_fiscalperiod,
    P_FiscalYear     : fis_gjahr_no_conv
  as select from I_ActlCostgMatlValueChainItem(
                 P_CostingRunType : $parameters.P_CostingRunType,
                 P_FiscalPeriod   : $parameters.P_FiscalPeriod,
                 P_FiscalYear     : $parameters.P_FiscalYear )
{
  key Material,
      Currency,
      @Semantics.amount.currencyCode: 'Currency'
      cast (sum(
        case MaterialLedgerCategory
            when 'AB' then cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'PC' then cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'ZU' then cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'VP' then cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'ND' then cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'VN' then -1 * cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            when 'EB' then -1 * cast(InventoryAmtInDspCrcy as abap.dec(15,2))
            else 0
        end
       ) as abap.curr(15,2) ) as sum_inventory
}
where
      CurrencyRole = '10'
  and Ledger       = '0L'
group by
  Material,
  Currency
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정출고 이동유형 기준정보 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_ExternalAccountTransferOut
  as select from ztgsco0040 as Main
  association [*] to ZI_ExternalAccountTransferOutH as _History on $projection.Id = _History.Refhead
{
  key Main.id                  as Id,
      Main.goodsmovementtype   as Goodsmovementtype,
      Main.externalaccountname as Externalaccountname,
      Main.delete_flag         as DeleteFlag,
      Main.created_by          as CreatedBy,
      Main.created_at          as CreatedAt,
      Main.last_changed_by     as LastChangedBy,
      Main.last_changed_at     as LastChangedAt,
      //Association
      _History
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정출고 이동유형 기준정보 History View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_ExternalAccountTransferOutH
  as select from ztgsco0040h as History
  association [0..*] to ZI_ExternalAccountTransferOut as _Main on $projection.Refhead = _Main.Id
{
  key History.id                  as Id,
      History.refhead             as Refhead,
      History.action              as Action,
      History.goodsmovementtype   as Goodsmovementtype,
      History.externalaccountname as Externalaccountname,
      History.delete_flag         as DeleteFlag,
      History.created_by          as CreatedBy,
      History.created_at          as CreatedAt,
      History.last_changed_by     as LastChangedBy,
      History.last_changed_at     as LastChangedAt,
      //Association
      _Main
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_GLMtValuationClass_Master
  as select from ztgsco0010 as Main
  association [*] to ZI_GLMtValuationClass_Master_H as _History on $projection.Id = _History.Refhead
{
  key id                     as Id,
      matvaluationclass      as Matvaluationclass,
      matlvaluationclasstext as Matlvaluationclasstext,
      glaccount              as Glaccount,
      glaccountname          as Glaccountname,
      delete_flag            as DeleteFlag,
      @Semantics.user.createdBy: true
      created_by             as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at             as CreatedAt,
      @Semantics.user.lastChangedBy: true
      last_changed_by        as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at        as LastChangedAt,
      //Association
      _History
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 Hisotry View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_GLMtValuationClass_Master_H
  as select from ztgsco0010h as Hisotry
  association [0..*] to ZI_GLMtValuationClass_Master as _Main on $projection.Refhead = _Main.Id  
{
  key Hisotry.id                     as Id,
      Hisotry.refhead                as Refhead,
      Hisotry.action                 as Action,
      Hisotry.matvaluationclass      as Matvaluationclass,
      Hisotry.matlvaluationclasstext as Matlvaluationclasstext,
      Hisotry.glaccount              as Glaccount,
      Hisotry.glaccountname          as Glaccountname,
      Hisotry.delete_flag            as DeleteFlag,
      @Semantics.user.createdBy: true
      Hisotry.created_by             as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      Hisotry.created_at             as CreatedAt,
      @Semantics.user.lastChangedBy: true
      Hisotry.last_changed_by        as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      Hisotry.last_changed_at        as LastChangedAt,
      //Association
      _Main
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'G/L 평가클래스 기준정보 + 자재 View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_GLMtValuationClass_product
  as select from ZI_GLMtValuationClass_Master as Main
  association [0..*] to I_ProductValuationBasic as _Product on $projection.Matvaluationclass = _Product.ValuationClass
{
  key Main.Id,
      Main.Matvaluationclass,
      Main.Matlvaluationclasstext,
      Main.Glaccount,
      Main.Glaccountname,
      _Product.Product,
      _Product.ValuationClass,
      Main.DeleteFlag,
      Main.CreatedBy,
      Main.CreatedAt,
      Main.LastChangedBy,
      Main.LastChangedAt,
      /* Associations */
      Main._History,
      _Product
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정 이동유형의 발생 수량 및 표준가 정보 확인'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_JournalMatDoc
  as select from I_JournalEntryItem
  association [0..1] to ZI_MaterialDocumentItem as _I_MaterialDocumentItem_2 on  I_JournalEntryItem.ReferenceDocument     = _I_MaterialDocumentItem_2.MaterialDocument
                                                                             and I_JournalEntryItem.ReferenceDocumentItem = _I_MaterialDocumentItem_2.ExtendedMaterialDocumentItem
{
  key I_JournalEntryItem.SourceLedger                                         as SourceLedger,
  key I_JournalEntryItem.CompanyCode                                          as CompanyCode,
  key I_JournalEntryItem.FiscalYear                                           as FiscalYear,
  key I_JournalEntryItem.AccountingDocument                                   as AccountingDocument,
  key I_JournalEntryItem.LedgerGLLineItem                                     as LedgerGLLineItem,
  key I_JournalEntryItem.Ledger                                               as Ledger,
  key _I_MaterialDocumentItem_2.MaterialDocument                              as MaterialDocument,
  key _I_MaterialDocumentItem_2.MaterialDocumentItem                          as MaterialDocumentItem,
      _I_MaterialDocumentItem_2.Material                                      as Material,
      _I_MaterialDocumentItem_2.GoodsMovementType                             as GoodsMovementType,
      _I_MaterialDocumentItem_2.IssgOrRcvgMaterial                            as IssgOrRcvgMaterial,
      _I_MaterialDocumentItem_2.MaterialDocumentYear                          as MaterialDocumentYear,
      I_JournalEntryItem.GLAccount                                            as GLAccount,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      I_JournalEntryItem.AmountInCompanyCodeCurrency                          as AmountInCompanyCodeCurrency,
      @Semantics.quantity.unitOfMeasure: 'BaseUnit'
      I_JournalEntryItem.Quantity                                             as Quantity,
      I_JournalEntryItem.DebitCreditCode                                      as DebitCreditCode,
      I_JournalEntryItem.CompanyCodeCurrency                                  as CompanyCodeCurrency,
      I_JournalEntryItem.BaseUnit                                             as BaseUnit,
      I_JournalEntryItem.ChartOfAccounts                                      as ChartOfAccounts,
      _I_MaterialDocumentItem_2.PostingDate                                   as PostingDate,
      I_JournalEntryItem.TransactionTypeDetermination                         as TransactionTypeDetermination,
      I_JournalEntryItem.CostEstimate                                         as CostEstimate,
      I_JournalEntryItem.MaterialLedgerCategory                               as MaterialLedgerCategory,
      I_JournalEntryItem.MaterialLedgerProcessType                            as MaterialLedgerProcessType,
      I_JournalEntryItem._LedgerCompanyCodeCrcyRoles.CompanyCodeCurrencyRole  as CompanyCodeCurrencyRole,
      /* Associations */
      I_JournalEntryItem._Ledger                                              as _Ledger,
      I_JournalEntryItem._LedgerText                                          as _LedgerText,
      I_JournalEntryItem._JournalEntry                                        as _JournalEntry,
      I_JournalEntryItem._FiscalYear                                          as _FiscalYear,
      I_JournalEntryItem._CompanyCode                                         as _CompanyCode,
      I_JournalEntryItem._SourceLedger                                        as _SourceLedger,
      I_JournalEntryItem._SourceLedgerText                                    as _SourceLedgerText,
      _I_MaterialDocumentItem_2._MaterialDocumentHeader                       as _MaterialDocumentHeader,
      _I_MaterialDocumentItem_2._MaterialDocumentYear                         as _MaterialDocumentYear,
      I_JournalEntryItem._GLAccountInChartOfAccounts                          as _GLAccountInChartOfAccounts,
      I_JournalEntryItem._GLAcctInChartOfAccountsText                         as _GLAcctInChartOfAccountsText,
      I_JournalEntryItem._DebitCreditCode                                     as _DebitCreditCode,
      I_JournalEntryItem._CompanyCodeCurrency                                 as _CompanyCodeCurrency,
      I_JournalEntryItem._BaseUnit                                            as _BaseUnit,
      I_JournalEntryItem._ChartOfAccounts                                     as _ChartOfAccounts,
      I_JournalEntryItem._ChartOfAccountsText                                 as _ChartOfAccountsText
}
where
      I_JournalEntryItem.SourceLedger                    =  '0L'
  and I_JournalEntryItem.Ledger                          =  '0L'
  and _I_MaterialDocumentItem_2.GoodsMovementIsCancelled <> 'X'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '타계정 출고 상세 내역'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_JournalMatVal
  as select from ZI_JournalMatDoc as ZI_JournalMatDoc
  association [0..1] to I_ProductValuationBasic as _I_ProductValuationBasic   on ZI_JournalMatDoc.Material = _I_ProductValuationBasic.Product
  association [0..1] to I_ProductValuationBasic as _I_ProductValuationBasic_1 on ZI_JournalMatDoc.IssgOrRcvgMaterial = _I_ProductValuationBasic_1.Product
{
  key ZI_JournalMatDoc.SourceLedger                                           as SourceLedger,
  key ZI_JournalMatDoc.CompanyCode                                            as CompanyCode,
  key ZI_JournalMatDoc.FiscalYear                                             as FiscalYear,
  key ZI_JournalMatDoc.AccountingDocument                                     as AccountingDocument,
  key ZI_JournalMatDoc.LedgerGLLineItem                                       as LedgerGLLineItem,
  key ZI_JournalMatDoc.Ledger                                                 as Ledger,
  key ZI_JournalMatDoc.MaterialDocument                                       as MaterialDocument,
      ZI_JournalMatDoc.MaterialDocumentItem                                   as MaterialDocumentItem,
      ZI_JournalMatDoc.MaterialDocumentYear                                   as MaterialDocumentYear,
      ZI_JournalMatDoc.GoodsMovementType                                      as GoodsMovementType,
      ZI_JournalMatDoc.Material                                               as Material,
      ZI_JournalMatDoc.GLAccount                                              as GLAccount,
      _I_ProductValuationBasic.ValuationClass                                 as ValuationClass,
      ZI_JournalMatDoc.IssgOrRcvgMaterial                                     as IssgOrRcvgMaterial,
      _I_ProductValuationBasic_1.ValuationClass                               as ValuationClass_1,
      @Semantics.amount.currencyCode: 'CompanyCodeCurrency'
      ZI_JournalMatDoc.AmountInCompanyCodeCurrency                            as AmountInCompanyCodeCurrency,
      @Semantics.quantity.unitOfMeasure: 'BaseUnit'
      ZI_JournalMatDoc.Quantity                                               as Quantity,
      ZI_JournalMatDoc.DebitCreditCode                                        as DebitCreditCode,
      @ObjectModel.foreignKey.association: '_CompanyCodeCurrency'
      ZI_JournalMatDoc.CompanyCodeCurrency                                    as CompanyCodeCurrency,
      @ObjectModel.foreignKey.association: '_BaseUnit'
      ZI_JournalMatDoc.BaseUnit                                               as BaseUnit,
      ZI_JournalMatDoc.ChartOfAccounts                                        as ChartOfAccounts,
      ZI_JournalMatDoc.PostingDate                                            as PostingDate,
      cast ( concat ( '0', substring(PostingDate, 5, 2) ) as abap.numc( 3 ) ) as PostingPeriod,
      ZI_JournalMatDoc.TransactionTypeDetermination                           as TransactionTypeDetermination,
      case
       when _I_ProductValuationBasic.ValuationClass = _I_ProductValuationBasic_1.ValuationClass
       then 'X'
       else ' '
      end                                                                     as VclassChange,
      ZI_JournalMatDoc.CostEstimate                                           as CostEstimate,
      ZI_JournalMatDoc.MaterialLedgerCategory                                 as MaterialLedgerCategory,
      ZI_JournalMatDoc.MaterialLedgerProcessType                              as MaterialLedgerProcessType,
      ZI_JournalMatDoc.CompanyCodeCurrencyRole                                as CompanyCodeCurrencyRole,
      ZI_JournalMatDoc._MaterialDocumentHeader                                as _MaterialDocumentHeader,
      ZI_JournalMatDoc._Ledger                                                as _Ledger,
      ZI_JournalMatDoc._LedgerText                                            as _LedgerText,
      ZI_JournalMatDoc._JournalEntry                                          as _JournalEntry,
      ZI_JournalMatDoc._FiscalYear                                            as _FiscalYear,
      ZI_JournalMatDoc._CompanyCode                                           as _CompanyCode,
      ZI_JournalMatDoc._SourceLedger                                          as _SourceLedger,
      ZI_JournalMatDoc._SourceLedgerText                                      as _SourceLedgerText,
      ZI_JournalMatDoc._MaterialDocumentYear                                  as _MaterialDocumentYear,
      ZI_JournalMatDoc._GLAccountInChartOfAccounts                            as _GLAccountInChartOfAccounts,
      ZI_JournalMatDoc._GLAcctInChartOfAccountsText                           as _GLAcctInChartOfAccountsText,
      ZI_JournalMatDoc._DebitCreditCode                                       as _DebitCreditCode,
      ZI_JournalMatDoc._CompanyCodeCurrency                                   as _CompanyCodeCurrency,
      ZI_JournalMatDoc._BaseUnit                                              as _BaseUnit,
      ZI_JournalMatDoc._ChartOfAccounts                                       as _ChartOfAccounts,
      ZI_JournalMatDoc._ChartOfAccountsText                                   as _ChartOfAccountsText
}
where
     ZI_JournalMatDoc.GoodsMovementType = '901'
  or ZI_JournalMatDoc.GoodsMovementType = '955'
  or ZI_JournalMatDoc.GoodsMovementType = '953'
  or ZI_JournalMatDoc.GoodsMovementType = '951'
  or ZI_JournalMatDoc.GoodsMovementType = '551'
  or ZI_JournalMatDoc.GoodsMovementType = '701'
  or ZI_JournalMatDoc.GoodsMovementType = '957'
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재 문서 항목'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MaterialDocumentItem 
  as select from I_MaterialDocumentItem_2
{
  key MaterialDocumentYear,
  key MaterialDocument,
  key MaterialDocumentItem,
      Material,
      Plant,
      GoodsMovementType,
      IssgOrRcvgMaterial,
      PostingDate,
      CostCenter,
      GoodsMovementIsCancelled,
      cast(concat('00', I_MaterialDocumentItem_2.MaterialDocumentItem) as abap.numc(6)) as ExtendedMaterialDocumentItem,
      /* Associations */
      _GoodsMovementType,
      _Material,
      _MaterialDocumentHeader,
      _MaterialDocumentYear,
      _Plant
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '입출고타입 기준정보 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MovementType_Master
  as select from ztgsco0020 as Main
  association [*] to ZI_MovementType_Master_H as _History on $projection.Id = _History.Refhead
  association [1..*] to ZI_MtLedgerCategory_Master as _Ledger on $projection.Movementtype = _Ledger.Movementtype
                                                             and $projection.Movementtypename = _Ledger.Movementtypename
{
  key Main.id               as Id,
      Main.movementtype     as Movementtype,
      Main.movementtypename as Movementtypename,
      Main.delete_flag      as DeleteFlag,
      @Semantics.user.createdBy: true
      Main.created_by       as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      Main.created_at       as CreatedAt,
      @Semantics.user.lastChangedBy: true
      Main.last_changed_by  as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      Main.last_changed_at  as LastChangedAt,
      //Association
      _History,
      _Ledger
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '입출고타입 기준정보 History View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MovementType_Master_H
  as select from ztgsco0020h as History
  association [0..*] to ZI_MovementType_Master as _Main on $projection.Refhead = _Main.Id
{
  key History.id               as Id,
      History.refhead          as Refhead,
      History.action           as Action,
      History.movementtype     as Movementtype,
      History.movementtypename as Movementtypename,
      History.delete_flag      as DeleteFlag,
      @Semantics.user.createdBy: true
      History.created_by       as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      History.created_at       as CreatedAt,
      @Semantics.user.lastChangedBy: true
      History.last_changed_by  as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      History.last_changed_at  as LastChangedAt,
      //Association
      _Main
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재원장 기준정보 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MtLedgerCategory_Master
  as select from ztgsco0030 as Main
  association [*] to ZI_MtLedgerCategory_Master_H as _History  on  $projection.Id = _History.Refhead
  association [*] to ZI_MovementType_Master       as _Movement on  $projection.Movementtype     = _Movement.Movementtype
                                                               and $projection.Movementtypename = _Movement.Movementtypename
{
  key Main.id                         as Id,
      Main.movementtype               as Movementtype,
      Main.movementtypename           as Movementtypename,
      Main.materialledgercategory     as Materialledgercategory,
      Main.materialledgercategorytext as Materialledgercategorytext,
      Main.check_detailed             as CheckDetailed,
      Main.delete_flag                as DeleteFlag,
      Main.created_by                 as CreatedBy,
      Main.created_at                 as CreatedAt,
      Main.last_changed_by            as LastChangedBy,
      Main.last_changed_at            as LastChangedAt,
      //Association
      _History,
      _Movement
}
########################################
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재원장 기준정보 History View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MtLedgerCategory_Master_H
  as select from ztgsco0030h as History
  association [0..*] to ZI_MtLedgerCategory_Master as _Main on $projection.Refhead = _Main.Id
{
  key History.id                         as Id,
      History.refhead                    as Refhead,
      History.action                     as Action,
      History.movementtype               as Movementtype,
      History.movementtypename           as Movementtypename,
      History.materialledgercategory     as Materialledgercategory,
      History.materialledgercategorytext as Materialledgercategorytext,
      History.check_detailed             as CheckDetailed,
      History.delete_flag                as DeleteFlag,
      History.created_by                 as CreatedBy,
      History.created_at                 as CreatedAt,
      History.last_changed_by            as LastChangedBy,
      History.last_changed_at            as LastChangedAt,
      //Association
      _Main
}
########################################
