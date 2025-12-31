

CLASS zcl_salesplanvsactual DEFINITION
  PUBLIC
  FINAL
  CREATE PRIVATE .
  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb .
    CLASS-METHODS:
      get_instance
        RETURNING VALUE(ro_instance) TYPE REF TO zcl_salesplanvsactual,
      get_salesperuser FOR TABLE FUNCTION zi_salesplanvsactual_tf,
      get_inventorydata FOR TABLE FUNCTION ZI_Inventory_TF,
      get_sumtarriff FOR TABLE FUNCTION zi_tariffreturn_tf,
      get_sumplanned FOR TABLE FUNCTION zi_plannedunion_tf,
      get_rownumber2 FOR TABLE FUNCTION zi_rownum2_tf.
  PROTECTED SECTION.
  PRIVATE SECTION.
ENDCLASS.


CLASS ZCL_SALESPLANVSACTUAL IMPLEMENTATION.

  METHOD get_instance.
    CREATE OBJECT ro_instance.
  ENDMETHOD.

  METHOD get_inventorydata BY DATABASE FUNCTION
FOR HDB LANGUAGE SQLSCRIPT
   OPTIONS READ-ONLY
   USING zi_actualmovementdates ZI_InventoryPrice.
    declare la_dist_dates nvarchar( 100 ) array;
    declare dates_length int;
    declare i int;
    declare lt_result table (
            client nvarchar(3),
            CurrencyRole nvarchar( 2 ),
            companycode nvarchar(10),
            FiscalYear nvarchar(4),
            FiscalPeriod nvarchar(3),
            Material nvarchar(100),
            CostEstimate nvarchar(12),
            ActualPrice decimal(11,2),
            ledger nvarchar(2),
            currency nvarchar( 5 ),
            MaterialPriceUnitQty nvarchar( 10 )
    );
     lt_dates = SELECT * FROM zi_actualmovementdates( salesplan_input => :salesplan_input )
     WHERE ActualGoodsMovementDate != '';
     --1)SELECT DISTINCT dates
     lt_dist_dats = SELECT DISTINCT * FROM :lt_dates WHERE salesplan = :salesplan_input;
     --2)distinct dates array
     la_dist_dates = array_agg( :lt_dist_dats.ActualGoodsMovementDate );
     --3)array length
     dates_length = cardinality(:la_dist_dates);
    --4)PUT all the DATA into lt_result
    for i in 1..:dates_length do
    lt_Result =
        select * from :lt_result
        union all
        select  session_context('CLIENT') as client,
                CurrencyRole,
                companycode,
                FiscalYear,
                FiscalPeriod,
                material,
                CostEstimate,
                ActualPrice,
                ledger,
                currency,
                MaterialPriceUnitQty
        from
        zi_inventoryprice( P_CalendarDate => :la_dist_dates[ :i ]);
--if current month inventoryprice does not exist
        IF ( select COUNT(*) FROM zi_inventoryprice( P_CalendarDate => :la_dist_dates[:i] ) ) = 0 then
        lt_result =
        SELECT * FROM :lt_result
        UNION ALL
                    SELECT session_context('CLIENT') AS client,
                            CurrencyRole,
                            companycode,
                            FiscalYear,
                            FiscalPeriod,
                            material,
                            CostEstimate,
                            ActualPrice,
                            ledger,
                            currency,
                            MaterialPriceUnitQty
                     from zi_inventoryprice( P_CalendarDate => add_months( to_date(:la_dist_dates[:i], 'YYYYMMDD'), -1 )
     );
         END if;
    END for;
    RETURN select distinct * from :lt_result;
  endmethod.

  METHOD get_rownumber2
   BY DATABASE FUNCTION FOR HDB
   LANGUAGE SQLSCRIPT
   OPTIONS READ-ONLY
   USING ZI_DeliveryPerformance.
    lt_deliverydata = select * from zi_deliveryperformance ;
    lt_deliverydata_row = SELECT OutboundDelivery,
                                 OutboundDeliveryItem,
                                 BillingDocument,
                                 billingdocumentitem,
                                 SalesPlanPeriodName,
                                 SalesOrganization,
                                 DistributionChannel,
                                 Division,
                                 SoldToParty,
                                 ShipToParty,
                                 Product,
                                 BillToParty,
                                 PayerParty,
                                 ActualGoodsMovementDate,
                                 Batch,
                                 AccountingExchangeRate_Billing,
                                 AccountingExchangeRate_Sales,
                                 BaseUnit,
                                 ActualDeliveredQtyInBaseUnit,
                                 ActualDeliveredAmount,
                                 BillingQuantityUnit,
                                 BillingQuantity,
                                 TransactionCurrency,
                                 BillingAmount,
                                 CompanyCodeCurrency,
                                 BillingAmount_Krw,
                                 SalesActualQty,
                                 SalesActualAmount,
                                 SalesActualCogs,
                                 SalesActualRevenue,
                                 inputflag,
                                 ROW_NUMBER( ) OVER (
                                                      PARTITION by SalesPlanPeriodName, SoldToParty, Product
                                                      ORDER BY OutboundDelivery
                                                  ) as RowNo
                        from :lt_deliverydata;
      RETURN select session_context('CLIENT') as client,
                 OutboundDelivery,
                 OutboundDeliveryItem,
                 BillingDocument,
                 billingdocumentitem,
                 SalesPlanPeriodName,
                 SalesOrganization,
                 DistributionChannel,
                 Division,
                 SoldToParty,
                 ShipToParty,
                 Product,
                 BillToParty,
                 PayerParty,
                 ActualGoodsMovementDate,
                 Batch,
                 AccountingExchangeRate_Billing,
                 AccountingExchangeRate_Sales,
                 BaseUnit,
                 ActualDeliveredQtyInBaseUnit,
                 ActualDeliveredAmount,
                 BillingQuantityUnit,
                 BillingQuantity,
                 TransactionCurrency,
                 BillingAmount,
                 CompanyCodeCurrency,
                 BillingAmount_Krw,
                 SalesActualQty,
                 SalesActualAmount,
                 SalesActualCogs,
                 SalesActualRevenue,
                 inputflag,
                 rowno
          from :lt_deliverydata_row;
  ENDMETHOD.

  METHOD get_salesperuser BY DATABASE FUNCTION
   FOR HDB LANGUAGE
   SQLSCRIPT OPTIONS READ-ONLY
   USING zi_salesplanvsactual ZI_SalesPlanCreatedByUser.
    --temporary table
       declare lt_PreFin table (
            client                         nvarchar(3),     -- abap.clnt
            SalesPlanPeriodName             nvarchar(6),            -- datum
            SalesOrganization               nvarchar(4),     -- vkorg
            DistributionChannel              nvarchar(2),     -- vtweg
            OrganizationDivision             nvarchar(2),     -- spart
            SoldToParty                      nvarchar(10),    -- kunnr
            ShipToParty                      nvarchar(10),    -- kunnr
            Product                          nvarchar(18),    -- matnr
            OutboundDelivery                  nvarchar(10),    -- abap.numc(10)
            OutboundDeliveryItem               nvarchar(6),     -- abap.numc(6)
            gubun                             nvarchar(1),     -- abap.char(1)
            DisplayCurrency                   nvarchar(5),     -- waers
            SalesPlanQty                      decimal(19,2),   -- abap.curr(19,2)
            SalesPlanAmoun                    decimal(19,2),   -- abap.curr(19,2)
            SalesPlanCogs                     decimal(19,2),   -- abap.curr(19,2)
            SalesPlanRevenue                   decimal(19,2),   -- abap.curr(19,2)
            AdditionalCustomerGroup1           nvarchar(3),     -- abap.char(3)
            AdditionalCustomerGroup2           nvarchar(3),     -- abap.char(3)
            AdditionalCustomerGroup3           nvarchar(3),     -- abap.char(3)
            AdditionalCustomerGroup4           nvarchar(3),     -- abap.char(3)
            AdditionalCustomerGroup5           nvarchar(3),     -- abap.char(3)
            ProductName                        nvarchar(40),    -- text40
            BaseUnit                           nvarchar(3),     -- meins
            ProductGroup                       nvarchar(9),     -- matkl
            ExternalProductGroup                 nvarchar(18),    -- abap.char(18)
            ManufacturerNumber                   nvarchar(10),    -- lifnr
            ProductType                         nvarchar(4),     -- abap.char(4)
            SizeOrDimensionText                  nvarchar(32),    -- abap.char(32)
            ProductManufacturerNumber             nvarchar(40),    -- abap.char(40)
            FirstSalesSpecProductGroup            nvarchar(3),     -- abap.char(3)
            SecondSalesSpecProductGroup           nvarchar(3),     -- abap.char(3)
            ThirdSalesSpecProductGroup            nvarchar(3),     -- abap.char(3)
            FourthSalesSpecProductGroup           nvarchar(3),     -- abap.char(3)
            FifthSalesSpecProductGroup            nvarchar(3),     -- abap.char(3)
            TemperatureConditionInd               nvarchar(2),     -- abap.char(2)
            ProductMinControlTemperature          decimal(5,2),     -- /scmtms/temp_control_min
            ProductMaxControlTemperature          decimal(5,2),     -- /scmtms/temp_control_max
            ProductControlTemperatureUnit          nvarchar(3),     -- /scmtms/temp_uom
            TotalShelfLife                         decimal(4,0),    -- abap.dec(4,0)
            ActualGoodsMovementDate                nvarchar(20),            -- datum
            Batch                                  nvarchar(10),    -- abap.char(10)
            BillingDocument                        nvarchar(10),    -- vbeln
            BillingDocumentItem                    nvarchar(6),     -- posnr
            AccountingExchangeRate_Billing         decimal(23,2),     -- abap.dec(9,5)
            AccountingExchangeRate_Sales           decimal(23,2),     -- abap.dec(9,5)
            ActualDeliveredQtyInBaseUnit           decimal(23,2),    -- abap.quan(13,3)
            ActualDeliveredAmount                  decimal(23,2),    -- abap.quan(13,3)
            BillingQuantity                        decimal(23,2),    -- fkimg (quan)
            BillingAmount                          decimal(23,2),    -- abap.curr(15,2)
            BillingAmount_Krw                      decimal(23,2),    -- abap.curr(23,2)
            SalesActualQty                         decimal(23,2),    -- abap.quan(11,2)
            SalesActualAmount                      decimal(23,2),    -- abap.dec(11,2)
            SalesActualCogs                        decimal(23,2),    -- abap.quan(13,3)
            SalesActualRevenue                     decimal(23,2),    -- abap.quan(13,3)
            PayerParty                             nvarchar(10),     -- kunnr
            BillToParty                            nvarchar(10),     -- kunnr
            BillingQuantityUnit                    nvarchar(3),      -- meins
            TransactionCurrency                    nvarchar(5),      -- waerk
            CompanyCodeCurrency                     nvarchar(5),      -- waers
            DeliveryNoteProcMinDelivQty              decimal(23,2),     -- abap.quan(13,2)
            SalesPlan                               nvarchar(40),
            RowNo                                    nvarchar(4)
*            SalesOrder                             nvarchar(100),
*            SalesOrderItem                         nvarchar(100),
*            CreationDate                           nvarchar(100),
*            DeliveryType                           nvarchar(10)
        );
        DECLARE la_createdbyuser nvarchar( 12 ) array;
        declare la_salesplan nvarchar( 40 ) array;
        --for LOOP variable
        declare i integer;
        DECLARE array_length int;
        --user table
       lt_users = SELECT * FROM zi_salesplancreatedbyuser( salesplan_input => :salesplan_input );
        --base table
        --lt_SalesData = select * from zi_salesplanvsactual(P_SalesPlan => :P_SalesPlan , P_CreatedByUser => :P_CreatedByUser );
        --variable array
        la_CreatedByUser = array_agg ( :lt_users.CreatedByUser );
        la_SalesPlan = array_agg ( :lt_users.SalesPlan );
        --array size manually
        array_length = cardinality(:la_CreatedByUser);
     FOR i IN 1 .. :array_length do
            lt_PreFin =
                  select * from :lt_PreFin
                  union all
                  select
                 session_context('CLIENT') as client
                ,SalesPlanPeriodName
                ,SalesOrganization
                ,DistributionChannel
                ,OrganizationDivision
                ,SoldToParty
                ,ShipToParty
                ,Product
                ,OutboundDelivery
                ,OutboundDeliveryItem
                ,gubun
                ,DisplayCurrency
                ,SalesPlanQty
                ,SalesPlanAmoun
                ,SalesPlanCogs
                ,SalesPlanRevenue
                ,AdditionalCustomerGroup1
                ,AdditionalCustomerGroup2
                ,AdditionalCustomerGroup3
                ,AdditionalCustomerGroup4
                ,AdditionalCustomerGroup5
                ,ProductName
                ,BaseUnit
                ,ProductGroup
                ,ExternalProductGroup
                ,ManufacturerNumber
                ,ProductType
                ,SizeOrDimensionText
                ,ProductManufacturerNumber
                ,FirstSalesSpecProductGroup
                ,SecondSalesSpecProductGroup
                ,ThirdSalesSpecProductGroup
                ,FourthSalesSpecProductGroup
                ,FifthSalesSpecProductGroup
                ,TemperatureConditionInd
                ,ProductMinControlTemperature
                ,ProductMaxControlTemperature
                ,ProductControlTemperatureUnit
                ,TotalShelfLife
                ,ActualGoodsMovementDate
                ,Batch
                ,BillingDocument
                ,BillingDocumentItem
                ,AccountingExchangeRate_Billing
                ,AccountingExchangeRate_Sales
                ,ActualDeliveredQtyInBaseUnit
                ,ActualDeliveredAmount
                ,BillingQuantity
                ,BillingAmount
                ,BillingAmount_Krw
                ,SalesActualQty
                ,SalesActualAmount
                ,SalesActualCogs
                ,SalesActualRevenue
                ,PayerParty
                ,BillToParty
                ,BillingQuantityUnit
                ,TransactionCurrency
                ,CompanyCodeCurrency
                ,DeliveryNoteProcMinDelivQty
                ,SalesPlan
                ,RowNo
*                ,cast('' as nvarchar(100)) as SalesOrder
*                ,cast('' as nvarchar(100)) as SalesOrderItem
*                ,cast('' as nvarchar(100)) as CreationDate
*                ,cast('' as nvarchar(10)) as DeliveryType
                    from zi_salesplanvsactual(
                          P_SalesPlan      => :la_SalesPlan[:i],
                          P_CreatedByUser  => :la_CreatedByUser[:i]
                        );
          END for;
    RETURN select * from :lt_PreFin;
  ENDMETHOD.

  METHOD get_sumplanned BY DATABASE FUNCTION
  FOR HDB LANGUAGE
  SQLSCRIPT OPTIONS READ-ONLY
  USING zi_plannedunion.
    lt_planned = select * from zi_plannedunion( p_salesplan => :p_salesplan, p_createdbyuser => :p_createdbyuser );
    lt_planned_sum = SELECT SDDocument,
                            SDDocumentItem,
                            SalesPlanPeriodName,
                            SalesOrganization,
                            DistributionChannel,
                            OrganizationDivision,
                            SoldToParty,
                            ShipToParty,
                            Product,
                            sum( SalesPlanQty ) as SUM_SalesPlanQty,
                            sum( SalesPlanAmoun ) as SUM_SalesPlanAmoun,
                            sum( SalesPlanCogs ) AS SUM_SalesPlanCogs,
                            sum( SalesPlanRevenue ) AS SUM_SalesPlanRevenue,
                            DisplayCurrency
                       from :lt_planned
                       group by SDDocument,
                            SDDocumentItem,
                            SalesPlanPeriodName,
                            SalesOrganization,
                            DistributionChannel,
                            OrganizationDivision,
                            SoldToParty,
                            ShipToParty,
                            Product,
                            DisplayCurrency
                            ;
      RETURN select  session_context ('CLIENT') as client,
                            SDDocument,
                            SDDocumentItem,
                            SalesPlanPeriodName,
                            SalesOrganization,
                            DistributionChannel,
                            OrganizationDivision,
                            SoldToParty,
                            ShipToParty,
                            Product,
                            SUM_SalesPlanQty AS SalesPlanQty,
                            SUM_SalesPlanAmoun AS SalesPlanAmoun,
                            SUM_SalesPlanCogs AS SalesPlanCogs,
                            SUM_SalesPlanRevenue AS SalesPlanRevenue,
                            DisplayCurrency
           FROM :lt_planned_sum;
  ENDMETHOD.

  METHOD get_sumtarriff BY DATABASE FUNCTION
  FOR HDB LANGUAGE SQLSCRIPT
  OPTIONS READ-ONLY
  USING zi_tariffreturn.
    lt_tarriff = select * from zi_tariffreturn;
    lt_tarriff_sum = SELECT SourceLedger,
                              CompanyCode,
                              FiscalYear,
                              AccountingDocument,
                              LedgerGLLineItem,
                              FiscalYearPeriod,
                              Product,
                              Customer,
                              SUM(AmountInCompanyCodeCurrency) AS SalesActualtariffReturn,
                              CompanyCodeCurrency
                      FROM :lt_tarriff
                      GROUP BY SourceLedger,
                               CompanyCode,
                               FiscalYear,
                               AccountingDocument,
                               LedgerGLLineItem,
                               FiscalYearPeriod,
                               Product,
                               Customer,
                               CompanyCodeCurrency;
       return select session_context ('CLIENT') as client,
                     SourceLedger,
                     CompanyCode,
                     FiscalYear,
                     AccountingDocument,
                     LedgerGLLineItem,
                     FiscalYearPeriod,
                     Product,
                     Customer,
                     SalesActualtariffReturn,
                     CompanyCodeCurrency,
                     concat(FiscalYear,RIGHT(FiscalYearPeriod, 2)) as SalesPlanPeriodName
       from :lt_tarriff_sum;
  ENDMETHOD.
ENDCLASS.


