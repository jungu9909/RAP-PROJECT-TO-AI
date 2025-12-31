
# behavior
#########
projection;
strict ( 2 ); //Uncomment this line in order to enable strict mode 2. The strict mode has two variants (strict(1), strict(2)) and is prerequisite to be future proof regarding syntax and to be able to release your BO.
define behavior for ZC_CRITICALITY01 //alias <alias_name>
{
  use create;
  use update;
  use delete;
  use action chkuserdata;
}
#########
projection;
strict ( 2 ); //Uncomment this line in order to enable strict mode 2. The strict mode has two variants (strict(1), strict(2)) and is prerequisite to be future proof regarding syntax and to be able to release your BO.
define behavior for ZC_EMAILRECEIVER01 //alias <alias_name>
{
  use create;
  use update;
  use delete;
}
#########
managed implementation in class zbp_i_criticality unique;
strict ( 2 );
define behavior for ZI_CRITICALITY01 alias criticality
with unmanaged save
//persistent table ztgsmm0010
lock master
authorization master ( instance )
//etag master <field_name>
{
  create;
  update;
  delete;

  field ( readonly, numbering : managed ) Id;
  field ( readonly ) criticality, CreatedAt, CreatedBy, LastChangedAt, LastChangedBy, DeleteFlag, remarks;
  determination criticality_remarks on save { field DaysFrom, DaysTo;}
  static action chkuserdata result [1..*] ZA_ACTION_USERCHK_OUTPUT;
  mapping for ztgsmm0110
    {
      Id            = id;
      Criticality   = criticality;
      DaysFrom      = days_from;
      DaysTo        = days_to;
      Remarks       = remarks;
      CreatedBy     = created_by;
      CreatedAt     = created_at;
      LastChangedBy = last_changed_by;
      LastChangedAt = last_changed_at;
      DeleteFlag    = delete_flag;
    }
}
#########
managed implementation in class zbp_i_emailreceiver unique;
strict ( 2 );
define behavior for ZI_EMAILRECEIVER01 alias mailreceivers
with additional save
persistent table ztgsmm0120
lock master
authorization master ( instance )
//etag master <field_name>
{
  create;
  update;
  delete;
  field ( readonly, numbering : managed ) Id;
  field ( readonly ) CreatedAt, CreatedBy, LastChangedAt, LastChangedBy;
  validation beforesave on save
  {
    create;
    field Userid, Useremail;
  }
  mapping for ztgsmm0120
    {
      Id            = id;
      Userid        = userid;
      Username      = username;
      Useremail     = useremail;
      CreatedBy     = created_by;
      CreatedAt     = created_at;
      LastChangedBy = last_changed_by;
      LastChangedAt = last_changed_at;
    }
}
#########


# Data Definitions
#########
@EndUserText.label: 'abstract view for usercheck action'
define abstract entity ZA_ACTION_USERCHK_OUTPUT
{
  id          : sysuuid_x16;
  criticality : abap.char(1);
  days_from   : abap.int4;
  days_to     : abap.int4;
  remarks     : abap.char(100);
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'managing critically date configuration'
@Metadata.ignorePropagatedAnnotations: true
@Metadata.allowExtensions: true
define root view entity ZC_CRITICALITY01 
    provider contract transactional_query
as projection on ZI_CRITICALITY01
{
    key Id,
    Criticality,
    DaysFrom,
    DaysTo,
    Remarks,
    DeleteFlag,
    CreatedBy,
    CreatedAt,
    LastChangedBy,
    LastChangedAt,    
    /* Associations */
    _History
    
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '최종뷰'
@Metadata.ignorePropagatedAnnotations: true
@Metadata.allowExtensions: true
@Analytics: { dataCategory: #CUBE}
define root view entity ZC_DUEMATLISTFINAL
  with parameters
    @EndUserText.label: '검색기준일'
    p_curr_date : zgsdecm0120
  as select from ZI_DUEMATLISTFINAL( p_curr_date:$parameters.p_curr_date  ) as Main
    association [0..1] to ZI_DUEMATLISTFINAL_SUMBYVIEW as _Show on  Main.material                  = _Show.material
                                                              and Main.batch                     = _Show.batch
                                                              and Main.supplier                  = _Show.supplier
                                                              and Main.InventorySpecialStockType = _Show.InventorySpecialStockType
                                                              and Main.customer                  = _Show.customer
                                                              and Main.materialbaseunit          = _Show.materialbaseunit
                                                              and Main.storagelocation           = _Show.storagelocation
{
  key material,
  key plant,
  key batch,
  key supplier,
  key MatlDocLatestPostgDate,
  key InventorySpecialStockType,
  
  
      storagelocation,
      suppliername,
      manufacturedate,
      shelflifeexpirationdate,
      totalshelflife,
      remaining_days,
      materialbaseunit,
      searchdate,
      progressrate,
      statuscode,
      statustext,
      @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
      @DefaultAggregation: #SUM
      availableStock,
      @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
      @DefaultAggregation: #SUM
      qualityInspectionStock,
      @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
      @DefaultAggregation: #SUM
      blockedStock,
      @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
      @DefaultAggregation: #SUM
      restrictedStock,
      ProductDescription,
      ProductType,
      MaterialTypeName,
      customer,
      customerName,
      
      _Show( p_curr_date: $parameters.p_curr_date ).hasAmount
}
where _Show( p_curr_date: $parameters.p_curr_date ).hasAmount <> ''
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '이메일 수신자 관리 Consumption view'
@Metadata.ignorePropagatedAnnotations: true
@Metadata.allowExtensions: true
define root view entity ZC_EMAILRECEIVER01
  provider contract transactional_query
  as projection on ZI_EMAILRECEIVER01
{
  key Id,
      @UI.hidden: true
      Userid,
      Username,
      Useremail,
      CreatedBy,
      CreatedAt,
      LastChangedBy,
      LastChangedAt,
      /* Associations */
      _History
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재유형 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
define view entity ZC_MATTYPE_VH as select from DDCDS_CUSTOMER_DOMAIN_VALUE_T(p_domain_name : 'ZDOGSMM01140' )
{
    key value_low as ProductType,
    text          as ProductTypeName
} where language = $session.system_language
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재유형 ValueHelp'
@Metadata.ignorePropagatedAnnotations: true
define view entity ZC_ProductType_VH as select from I_ProductTypeText
{
    key ProductType,
    MaterialTypeName,
    /* Associations */
    _ProductType
} where Language = $session.system_language
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '배치 Value Help'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_BATCHVH
  as select from I_MaterialStock_2
{
  key Material,
  key Plant,
  key Batch
}
group by
  Material,
  Plant,
  Batch
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'managing criticality date configuration Interface View'
@Metadata.ignorePropagatedAnnotations: true
@Metadata.allowExtensions: true
define root view entity ZI_CRITICALITY01
  as select from ztgsmm0110 as Main
  association [0..*] to ZI_CRITICALITY_H01 as _History on $projection.Id = _History.Refhead
{
  key Main.id              as Id,

      Main.criticality     as Criticality,
      Main.days_from       as DaysFrom,
      Main.days_to         as DaysTo,
      Main.remarks         as Remarks,
      Main.delete_flag     as DeleteFlag,
      @Semantics.user.createdBy: true
      Main.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      Main.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      Main.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      Main.last_changed_at as LastChangedAt,
      _History
}
where
  delete_flag != 'X'
and created_by = $session.user
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '만료일 관리 History View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CRITICALITY_H01
  as select from ztgsmm0110h as History
  association [0..*] to ZI_CRITICALITY01 as _Main on $projection.Refhead = _Main.Id
{
  key History.id              as Id,
      History.refhead         as Refhead,
      History.action          as Action,
      History.criticality     as Criticality,
      History.days_from       as DaysFrom,
      History.days_to         as DaysTo,
      History.remarks         as Remarks,
      
      @Semantics.user.createdBy: true
      History.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      History.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      History.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      History.last_changed_at as LastChangedAt,
      History.delete_flag     as DeleteFlag,
      //association
      _Main
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '고객 Value Help'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_CustomerVH
  as select from I_Customer_VH
{
  key Customer,
  key CustomerName
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material Due Date List Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_DUEMATLIST01
  as select from    I_Batch
    left outer join ZI_SUMSTOCK01 as _stock on  _stock.Material = I_Batch.Material
                                            and _stock.Plant    = I_Batch.Plant
                                            and _stock.Batch    = I_Batch.Batch
  association [0..1] to I_Product            on  I_Product.Product = I_Batch.Material
  association [0..1] to I_ProductDescription on  I_ProductDescription.Product  = I_Batch.Material
                                             and I_ProductDescription.Language = $session.system_language
  association [0..1] to I_Plant              on  I_Plant.Plant    = I_Batch.Plant
                                             and I_Plant.Language = $session.system_language
  association [0..1] to I_Supplier           on  I_Supplier.Supplier = I_Batch.Supplier
{
  key       I_Batch.Material,
  key       I_Batch.Plant,
  key       I_Batch.Batch,
  key       I_Batch.Supplier,
  key       I_Product.Product,
  key       _stock.MatlDocLatestPostgDate,
            @Semantics.businessDate.at: true
  key       _stock.StorageLocation,
  key       _stock.MaterialBaseUnit,
  key       _stock.Customer,
  key       _stock.InventoryStockType,
  key       _stock.InventorySpecialStockType,
            //250814 노희진::필드 추가
            //producttype 필드 추가
            //I_Batch._Product,
            //자재유형
            I_Batch._Product.ProductType,
            //자재유형 텍스트
            I_Batch._Product._ProductType._Text[1: Language=$session.system_language].MaterialTypeName,
            I_Batch.BatchBySupplier,
            _stock.CustomerName,
            //I_Plant._Customer.CustomerName,
            @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
            _stock.MatlWrhsStkQtyInMatlBaseUnit as MatlWrhsStkQtyInMatlBaseUnit,
            //가용재고
            @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
            case when _stock.InventoryStockType = '01' then _stock.MatlWrhsStkQtyInMatlBaseUnit else null end as AvailableStock,
            //품질검사재고
            @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
            case when _stock.InventoryStockType = '02' then _stock.MatlWrhsStkQtyInMatlBaseUnit else null end as QualityInspectionStock,
            //보류재고
            @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
            case when _stock.InventoryStockType = '07' then _stock.MatlWrhsStkQtyInMatlBaseUnit else null end as BlockedStock,
            //사용제한재고
            @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
            case when _stock.InventoryStockType = '08' then _stock.MatlWrhsStkQtyInMatlBaseUnit else null end as RestrictedStock,
            I_Batch.MatlBatchIsInRstrcdUseStock,
            I_Batch.ShelfLifeExpirationDate,
            I_Batch.ManufactureDate,
            I_Product.BaseUnit,
            I_ProductDescription.ProductDescription,
            I_Plant.PlantName,
            I_Supplier.SupplierName,

            case
            when I_Batch.MatlBatchIsInRstrcdUseStock = 'X' then 'Restricted'
            else 'Unrestricted'
            end                                                                                               as BatchStatus,

            $session.system_date                                                                              as curr_date
}
where
      I_Batch.ShelfLifeExpirationDate     is not initial
  and _stock.MatlWrhsStkQtyInMatlBaseUnit <> 0
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material Due Date List2'
@Metadata.ignorePropagatedAnnotations: true
@Metadata.allowExtensions: true
define root view entity ZI_DUEMATLIST02
  with parameters
    @EndUserText.label: '검색기준일'
    p_curr_date : zgsdecm0120 //사용자 입력 파라미터 정의
 
  as select from ZI_DUEMATLIST01 as Main
  
  association [1..1] to I_StorageLocation  as _storagelocation on  _storagelocation.StorageLocation = Main.StorageLocation
                                                               and _storagelocation.Plant           = Main.Plant
 
  association [1..1] to I_ProductStorage_2 as _pstorage        on  Main.Product = _pstorage.Product
  
 
  association [1..1] to ZI_DUEMATLIST02_TF as _tf              on  Main.Material                  = _tf.material
                                                               and Main.Plant                     = _tf.plant
                                                               and Main.BatchBySupplier           = _tf.BatchBySupplier
                                                               and Main.Batch                     = _tf.batch
                                                               and Main.Supplier                  = _tf.supplier
                                                               and Main.Customer                  = _tf.Customer
                                                               and Main.InventorySpecialStockType = _tf.InventorySpecialStockType
 
{
 
             //자재번호
  key        Material,
             //플랜트 (최종뷰에서 안쓰임)
  key        Plant,
             //배치
  key        Batch,
             //공급업체
  key        Supplier,
 
  key        BatchBySupplier,
 
  key        Customer,
 
  key        InventorySpecialStockType,
 
             @Semantics.businessDate.at: true
  key        MatlDocLatestPostgDate,
 
             //저장장소
             StorageLocation,
 
             //가용재고
             @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
             AvailableStock,
 
             //품질검사재고
             @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
             QualityInspectionStock,
 
             //보류재고
             @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
             BlockedStock,
 
             //사용제한재고
             @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
             RestrictedStock,
 
             SupplierName,
 
             CustomerName,
             //공급업체 배치
             //ZI_DUEMATLIST01.BatchBySupplier,
             //제조일
             ManufactureDate,
             //만료일
             ShelfLifeExpirationDate,
 
             //총셀프라이프일
             _pstorage.TotalShelfLife,
 
             //잔여일
             dats_days_between(  cast($parameters.p_curr_date as abap.dats)  , ShelfLifeExpirationDate) as remaining_days,
 
             //검색기준일
             $parameters.p_curr_date                                                                    as searchDate,
 
             MaterialBaseUnit,
 
             @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
             MatlWrhsStkQtyInMatlBaseUnit,
 
             //진척율
             case
             when _pstorage.TotalShelfLife is null or _pstorage.TotalShelfLife = 0
             then 0
             else
             ( 1 - ( cast( dats_days_between( cast($parameters.p_curr_date as abap.dats), ShelfLifeExpirationDate) as abap.dec(10,2) ) /
                    cast( _pstorage.TotalShelfLife as abap.dec(10,2) ) )
             ) * 100
             end                                                                                        as progressRate,
 
             _tf( p_curr_date: $parameters.p_curr_date ).statuscode,
 
             _tf( p_curr_date: $parameters.p_curr_date ).statustext,
 
             _storagelocation,
             //자재 텍스트
             ProductDescription,
             //자재유형
             ProductType,
             //자재유형 텍스트
             MaterialTypeName
 
 
}
 
where
  _pstorage.TotalShelfLife != 0
 
#########
@EndUserText.label: 'Table Function for CRITICALITY'
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
define table function ZI_DUEMATLIST02_TF
  with parameters
    p_curr_date : zgsdecm0120
returns
{
  client                    : abap.clnt;
  material                  : abap.char(100);
  plant                     : abap.char(100);
  batch                     : abap.char(100);
  supplier                  : abap.char(100);
  BatchBySupplier           : abap.char(15);
  Customer                  : kunnr;
  InventorySpecialStockType : sobkz;
  storagelocation           : abap.char(100);
  remaining_days            : abap.int4;
  statuscode                : abap.char(100);
  statustext                : abap.char(100);
  MatlDocLatestPostgDate    : abap.dats;
}
implemented by method
  zcl_duematlist02=>get_remainingdays;
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Material Due Date Final List Interface'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_DUEMATLISTFINAL
  with parameters
    @EndUserText.label: '검색기준일'
    p_curr_date : zgsdecm0120 //사용자 입력 파라미터 정의
  as select from ZI_SUMSTOCK_TF( p_curr_date:$parameters.p_curr_date  ) as Main
{
  key material,
  key plant,
  key batch,
  key supplier,
  key MatlDocLatestPostgDate,
  key InventorySpecialStockType,
      storagelocation,
      suppliername,
      // batchbysupplier,
      manufacturedate,
      shelflifeexpirationdate,
      totalshelflife,
      remaining_days,
      materialbaseunit,
      searchdate,
      progressrate,
      statuscode,
      statustext,
      @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
      availableStock,
      @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
      qualityInspectionStock,
      @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
      blockedStock,
      @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
      restrictedStock,
      ProductDescription,
      ProductType,
      MaterialTypeName,
      customer,
      customerName //,
      
      //_Show(p_curr_date : $parameters.p_curr_date).hasAmount
}
where
     availableStock != 0
  or availableStock is not null
  
#########
@AbapCatalog.viewEnhancementCategory: [#NONE]
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '만료일 관리 Sum by UI Grouping'
@Metadata.ignorePropagatedAnnotations: true
@ObjectModel.usageType:{
    serviceQuality: #X,
    sizeCategory: #S,
    dataClass: #MIXED
}
define view entity ZI_DUEMATLISTFINAL_SUMBYVIEW 
with parameters p_curr_date  : zgsdecm0120 
as select from ZI_DUEMATLISTFINAL(p_curr_date : $parameters.p_curr_date ) 
{
    key material,
    key batch,
    key supplier,
    key InventorySpecialStockType,
    customer,
    materialbaseunit,
    storagelocation,
    
    cast( case when sum(availableStock) <> 0 or sum(qualityInspectionStock) <> 0
           or sum(blockedStock) <> 0 or sum(restrictedStock) <> 0 then 'X' else '' end as abap_boolean) as hasAmount, 
        @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
    
    sum(availableStock) as totalavailableStock,
    @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
    sum(qualityInspectionStock) as totalqualityInspectionStock,
    @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
    sum(blockedStock) as totalblockedStock,
    @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
    sum(restrictedStock) as totalrestrictedStock
    
} group by material, batch, supplier, InventorySpecialStockType, customer, materialbaseunit, storagelocation
having sum(availableStock) <> 0 
   or sum(qualityInspectionStock) <> 0
   or sum(blockedStock) <> 0
   or sum(restrictedStock) <> 0
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '이메일 수신자 관리 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_EMAILRECEIVER01
  as select from ztgsmm0120 as Main
  association [0..*] to ZI_EMAILRECEIVER_H01 as _History on $projection.Id = _History.Refhead
{
     
  key Main.id              as Id,
      Main.userid          as Userid,
      Main.username        as Username,
      Main.useremail       as Useremail,
      @Semantics.user.createdBy: true
      Main.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      Main.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      Main.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      Main.last_changed_at as LastChangedAt,
      _History
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '이메일 수신자 관리 History View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_EMAILRECEIVER_H01
  as select from ztgsmm0120h as History
  association [0..*] to ZI_EMAILRECEIVER01 as _Main on $projection.Refhead = _Main.Id
{

  key History.id              as Id,
      History.refhead         as Refhead,
      History.action          as Action,
      History.userid          as Userid,
      History.username        as Username,
      History.useremail       as Useremail,

      @Semantics.user.createdBy: true
      History.created_by      as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      History.created_at      as CreatedAt,
      @Semantics.user.lastChangedBy: true
      History.last_changed_by as LastChangedBy,
      @Semantics.systemDateTime.lastChangedAt: true
      History.last_changed_at as LastChangedAt,
      //association
      _Main
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '자재 Value Help'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_MATERIALVH
  as select from I_ProductStdVH
{
  key Product,
      _Text[1: Language=$session.system_language].ProductName
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Product Storage'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_PRODUCTSTORAGE_2
  as select from I_ProductStorage_2
{
  key Product,
      StorageConditions,
      TemperatureConditionInd,
      HazardousMaterialNumber,
      @Semantics.quantity.unitOfMeasure: 'BaseUnit'
      NmbrOfGROrGISlipsToPrintQty,
      LabelType,
      LabelForm,
      MinRemainingShelfLife,
      ProductExpirationDateCode,
      StorageBinInstruction,
      TotalShelfLifeStoragePercent,
      ShelfLifeExpirationDatePeriod,
      ShelfLifeExprtnDateRndngRule,
      AuthorizationGroup,
      IsActiveEntity,
      TotalShelfLife,
      BaseUnit,
      YY1_ENV_HC_REGTARGET_PRD,
      YY1_ENV_HC_TX_ACUTEHUM_PRD,
      YY1_FIRE_DGR_CLASS5_PRD,
      YY1_FIRE_CL4_O1WA400L_PRD,
      YY1_SAFE_AUTHMANUF_PRD,
      YY1_SAFE_ENVMONITOR_PRD,
      YY1_ENV_HC_EMISSIONSUB_PRD,
      YY1_ENV_HC_PROHIBSUB_PRD,
      YY1_ENV_NONHAZCHEM_PRD,
      YY1_FIRE_CL4_O46000L_PRD,
      YY1_FIRE_CL4_O3NW2000L_PRD,
      YY1_ENV_HC_AUTHSUB_PRD,
      YY1_ENV_HC_RESTRSUB_PRD,
      YY1_SAFE_ALLOWSTD_PRD,
      YY1_ENV_HC_PRIORITYCTR_PRD,
      YY1_FIRE_NONDANGEROUS_PRD,
      YY1_ENV_HAZCHEM_PRD,
      YY1_FIRE_CL4_ALCOL400L_PRD,
      YY1_ENV_HC_TX_CHRONICH_PRD,
      YY1_FIRE_DGR_CLASS4_PRD,
      YY1_FIRE_DGR_CLASS6_PRD,
      YY1_ENV_HC_TX_ECOHAZ_PRD,
      YY1_FIRE_CL4_O2WA2000L_PRD,
      YY1_FIRE_DGR_CLASS1_PRD,
      YY1_SAFE_INSPECTIONTAR_PRD,
      YY1_ENV_HC_CMRSUB_PRD,
      YY1_SAFE_PSMTARGET_PRD,
      YY1_FIRE_CL4_O3WA4000L_PRD,
      YY1_ENV_HC_TOXIC_PRD,
      YY1_FIRE_CL4_OGN10000L_PRD,
      YY1_FIRE_CL4_O2NW1000L_PRD,
      YY1_FIRE_CL4_O1NW200L_PRD,
      YY1_SAFE_EXPOSURESTD_PRD,
      YY1_FIRE_CL4_SPFLNW50L_PRD,
      YY1_SAFE_CTRLSUB_PRD,
      YY1_FIRE_DGR_CLASS3_PRD,
      YY1_ENV_HC_ACDNTPRESUB_PRD,
      YY1_SAFE_PROHIBMANUF_PRD,
      YY1_SAFE_SPECIALCTRL_PRD,
      YY1_FIRE_DGR_CLASS2_PRD,
      /* Associations */
      _BaseUnitOfMeasure,
      _LabelForm,
      _LabelType,
      _Product,
      _ProductExpirationDateCode,
      _ShelfLifeExpirationDatePeriod,
      _ShelfLifeExprtnDateRndngRule,
      _StorageBinInstruction,
      _StorageCondition,
      _TemperatureConditionInd,
      _TemperatureConditionText
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '저장장소 Value Help'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_STORAGELOCATIONVH
  as select from I_StorageLocation
{
  key StorageLocation,
      StorageLocationName
}
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Sum of Stock 01 Interface View'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_SUMSTOCK01
  as select from I_MaterialStock_2
{
  key Material,
  key Plant,
  key StorageLocation,
  key Batch,
  key MaterialBaseUnit,
  key Customer,
  key InventorySpecialStockType,
      //250818 월 필드 추가
      @Semantics.businessDate.at: true
  key MatlDocLatestPostgDate,
  key InventoryStockType,
      _Customer.CustomerName,
      @Semantics.quantity.unitOfMeasure: 'MaterialBaseUnit'
      @Aggregation.default: #SUM
      sum( MatlWrhsStkQtyInMatlBaseUnit ) as MatlWrhsStkQtyInMatlBaseUnit



}
where
     InventoryStockType = '01'
  or InventoryStockType = '02'
  or InventoryStockType = '07'
  or InventoryStockType = '08'
group by
  Material,
  Plant,
  StorageLocation,
  Batch,
  MaterialBaseUnit,
  InventorySpecialStockType,
  Customer,
  InventoryStockType,
  MatlDocLatestPostgDate,
  _Customer.CustomerName
#########
@EndUserText.label: 'Table Function for 재고타입별 수량합계 계산'
@ClientHandling.algorithm: #SESSION_VARIABLE
@ClientHandling.type: #CLIENT_DEPENDENT
define table function ZI_SUMSTOCK_TF
  with parameters
    p_curr_date : zgsdecm0120
returns
{
  client                    : abap.clnt;
  material                  : abap.char(100);
  plant                     : abap.char(100);
  storagelocation           : abap.char(100);
  batch                     : abap.char(100);
  supplier                  : abap.char(100);
  suppliername              : abap.char(100);
  manufacturedate           : abap.dats;
  shelflifeexpirationdate   : abap.dats;
  totalshelflife            : abap.int4;
  remaining_days            : abap.int4;
  materialbaseunit          : abap.unit( 3 );
  searchdate                : abap.dats;
  progressrate              : abap.dec( 10, 2 );
  statuscode                : abap.char(100);
  statustext                : abap.char(100);
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  availableStock            : abap.quan( 31,14 );
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  qualityInspectionStock    : abap.quan( 31,14 );
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  blockedStock              : abap.quan( 31,14 );
  @Semantics.quantity.unitOfMeasure: 'materialbaseunit'
  restrictedStock           : abap.quan( 31,14 );
  MatlDocLatestPostgDate    : abap.dats;
  ProductDescription        : abap.char(100);
  ProductType               : abap.char(10);
  MaterialTypeName          : abap.char(100);
  customer                  : abap.char(100);
  customerName              : abap.char(100);
  InventorySpecialStockType : abap.char(10);
}
implemented by method
  zcl_duematlist02=>get_sumstock;
#########
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: '공급업체 Value Help'
@Metadata.ignorePropagatedAnnotations: true
define root view entity ZI_SUPPLIERVH
  as select from I_Supplier
{
  key Supplier,
      SupplierName
}
## Matadata Extensions
#########
@Metadata.layer: #CUSTOMER
@UI: {
  headerInfo: {
        typeName: '만료일 관리',
        typeNamePlural: '만료일 관리'
  },
  presentationVariant: [ {
    sortOrder: [ { by: 'Id', direction: #ASC } ],
    visualizations: [ { type: #AS_LINEITEM } ]
  } ]
}
annotate entity ZC_CRITICALITY01
    with 
{
  @UI.facet: [ {
      id: 'managingCriticality',
      label: '만료일 관리',
      type: #IDENTIFICATION_REFERENCE,
      position: 10
    } ]
  @UI.hidden: true
  Id;
  @EndUserText.label: 'criticality'
  @UI.lineItem: [{ position: 10, label: 'criticality', type: #FOR_ACTION, dataAction: 'PUSHDOWN:chkuserdata'}]
  @UI.identification: [{ position: 10, label: 'criticality' }]
  @UI.selectionField: [{ position: 10 }]
  Criticality;
  @EndUserText.label: 'from date'
  @UI.lineItem: [{ position: 20, label: 'from date' }]
  @UI.identification: [{ position: 20, label: 'from date' }]
  @UI.selectionField: [{ position: 20 }]
  DaysFrom;
  @EndUserText.label: 'to date'
  @UI.lineItem: [{ position: 30, label: 'to date' }]
  @UI.identification: [{ position: 30, label: 'to date' }]
  @UI.selectionField: [{ position: 30 }]
  DaysTo;
  @EndUserText.label: 'remarks'
  @UI.lineItem: [{ position: 40, label: 'remarks' }]
  @UI.identification: [{ position: 40, label: 'remarks' }]
  @UI.selectionField: [{ position: 40 }]
  Remarks;

}
#########
@Metadata.layer: #CUSTOMER
@UI: {
  headerInfo: {
        typeName: '자재 만료일 관리 최종뷰',
        typeNamePlural: '자재 만료일 관리 최종뷰'
  },
  presentationVariant: [ {
    sortOrder: [ { by: 'material', direction: #ASC } ],
    visualizations: [ { type: #AS_LINEITEM } ]
  } ]
}
annotate entity ZC_DUEMATLISTFINAL with
{
  @UI.facet: [{ id: 'Material',
                  purpose: #STANDARD,
                  type: #IDENTIFICATION_REFERENCE,
                  label: 'Material',
                  position: 10}
                   ]
  @UI:{ lineItem: [{ position: 10 }],
        identification: [{ position: 10 }],
        selectionField: [{ position: 10 }]
        }
  @EndUserText.label: '자재'
  @Consumption.valueHelpDefinition: [{
      entity: { name: 'ZI_MATERIALVH', element: 'Product' }
  }]
  material;
  @EndUserText.label: '자재명'
  @UI.lineItem: [{ position: 20 }]
  @UI.selectionField: [{position: 20}]
  ProductDescription;
  @EndUserText.label: '배치'
  @UI.lineItem: [{ position: 30 }]
  @UI.selectionField: [{position: 30}]
  @Consumption.valueHelpDefinition: [{
     entity: { name: 'ZI_BATCHVH', element: 'Batch' }
  }]
  batch;
  @EndUserText.label: '저장장소'
  @UI.lineItem: [{ position: 31 }]
  @UI.selectionField: [{position: 31}]
  @Consumption.valueHelpDefinition: [{
      entity: { name: 'ZI_STORAGELOCATIONVH', element: 'StorageLocation' }
  }]
  storagelocation;
  @EndUserText.label: '특별재고타입'
  @UI.lineItem: [{ position: 35 }]
  InventorySpecialStockType;
  @EndUserText.label: '고객'
  @UI.lineItem: [{ position: 40 }]
  @UI.selectionField: [{position: 40}]
  @Consumption.valueHelpDefinition: [{
      entity: { name: 'ZI_CustomerVH', element: 'Customer' }
  }]
  customer;
  @EndUserText.label: '고객명'
  @UI.lineItem: [{ position: 41 }]
  customerName;
  @EndUserText.label: '총셀프라이프일'
  @UI.lineItem: [{ position: 50 }]
  @UI.selectionField: [{position: 80}]
  totalshelflife;
  @EndUserText.label: '제조일'
  @UI.lineItem: [{ position: 60 }]
  @UI.selectionField: [{position: 60}]
  manufacturedate;
  @EndUserText.label: '만료일'
  @UI.lineItem: [{ position: 70 }]
  @UI.identification: [{ position: 70 }]
  @UI.selectionField: [{position: 70}]
  shelflifeexpirationdate;
  @EndUserText.label: '잔여일'
  @UI.lineItem: [{ position: 80 }]
  @UI.selectionField: [{position: 80}]
  remaining_days;
  //  @EndUserText.label: '검색기준일'
  //  @UI.lineItem: [{ position: 110 }]
  //  @UI.selectionField: [{position: 100, exclude: true }]
  //  searchdate;
  @EndUserText.label: '가용재고'
  @UI.lineItem: [{ position: 120 }]
  @UI.selectionField: [{position: 120}]
  availableStock;
  @EndUserText.label: '품질검사재고'
  @UI.lineItem: [{ position: 130 }]
  @UI.selectionField: [{position: 130}]
  qualityInspectionStock;
  @EndUserText.label: '보류재고'
  @UI.lineItem: [{ position: 140 }]
  @UI.selectionField: [{position: 140}]
  blockedStock;
  @EndUserText.label: '사용제한재고'
  @UI.lineItem: [{ position: 150 }]
  @UI.selectionField: [{position: 150}]
  restrictedStock;
  @EndUserText.label: '자재유형'
  @UI.lineItem: [{ position: 01 }]
  @UI.selectionField: [{position: 160}]
      @Consumption.valueHelpDefinition: [{
      entity: { name: 'ZC_MATTYPE_VH', element: 'ProductType' }
  }]
  ProductType;
  @EndUserText.label: '자재유형내역'
  @UI.lineItem: [{ position: 02 }]
  @UI.selectionField: [{position: 170}]
  MaterialTypeName;

  @EndUserText.label: '문서의전기일'
  @UI.lineItem: [{ position: 180 }]
  @UI.selectionField: [{position: 180}]
  MatlDocLatestPostgDate;

  @EndUserText.label: '만료일범위'
  @UI.lineItem: [{ position: 160, hidden:true }]
  statustext;
  @EndUserText.label: '진척률'
  @UI.lineItem: [{ position: 170, hidden:true }]
  progressrate;
  @EndUserText.label: '기본단위'
  @UI.lineItem: [{ position: 190, hidden: true }]
  materialbaseunit;
  //
  //  @EndUserText.label: '재고수량'
  //  @UI.lineItem: [{ position: 180 }]
  //  @UI.selectionField: [{position: 180}]
  //  matlwrhsstkqtyinmatlbaseunit;
  @EndUserText.label: '중요도'
  @UI.lineItem: [{ position: 90, hidden: true }]
  statuscode;
  // 250710 기준 미사용 처리
  @UI.hidden: true
  plant;
//  @UI.hidden: true
//  @EndUserText.label: '공급업체 배치'
//  batchbysupplier;
  @UI.hidden: true
  @EndUserText.label: '공급업체'
  @UI.lineItem: [{ position: 40 }]
  @UI.selectionField: [{position: 30}]
  @Consumption.valueHelpDefinition: [{
      entity: { name: 'ZI_SUPPLIERVH', element: 'Supplier' }
  }]
  supplier;
  @UI.hidden: true
  @EndUserText.label: '공급업체명'
  @UI.lineItem: [{ position: 50 }]
  suppliername;
}
#########
@Metadata.layer: #CUSTOMER
@UI: {
  headerInfo: {
        typeName: '이메일 수신자 관리',
        typeNamePlural: '이메일 수신자 관리'
  },
  presentationVariant: [ {
    sortOrder: [ { by: 'Id', direction: #ASC } ],
    visualizations: [ { type: #AS_LINEITEM } ]
  } ]
}
annotate entity ZC_EMAILRECEIVER01 with
{
  @UI.facet: [ {
        id: 'id',
        label: '이메일 수신자 관리',
        type: #IDENTIFICATION_REFERENCE,
        position: 10
      } ]
  @UI.hidden: true
  Id;
  @EndUserText.label: '유저 아이디'
  @UI.lineItem: [{ position: 10, label: '유저 아이디'}]
  @UI.identification: [{ position: 10, label: '유저 아이디' }]
  @UI.selectionField: [{ position: 10 }]
  Userid;
  @EndUserText.label: '유저 이름'
  @UI.lineItem: [{ position: 20, label: '유저 이름' }]
  @UI.identification: [{ position: 20, label: '유저 이름' }]
  @UI.selectionField: [{ position: 20 }]
  Username;
  @EndUserText.label: '유저 이메일'
  @UI.lineItem: [{ position: 30, label: '유저 이메일' }]
  @UI.identification: [{ position: 30, label: '유저 이메일' }]
  @UI.selectionField: [{ position: 30 }]
  Useremail;
}
