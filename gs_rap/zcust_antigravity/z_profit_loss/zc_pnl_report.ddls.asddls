@EndUserText.label: 'P&L Report Consumption View'
@AccessControl.authorizationCheck: #NOT_REQUIRED
@Metadata.allowExtensions: true
@UI.headerInfo: { 
    typeName: 'Profit and Loss Item', 
    typeNamePlural: 'Profit and Loss Items',
    title: { type: #STANDARD, value: 'GLAccountDescription' }
}
define root view entity ZC_PnL_Report 
  provider contract transactional_query
  as projection on ZI_PnL_Report
{
    @UI.facet: [ { id: 'General', 
                   purpose: #STANDARD, 
                   type: #IDENTIFICATION_REFERENCE, 
                   label: 'General Information', 
                   position: 10 } ]

    @UI.lineItem: [ { position: 10, label: 'G/L Account' } ]
    @UI.selectionField: [ { position: 10 } ]
    @Hierarchy.recurse.parent: 'ParentNode'
    key GLAccount,
    
    @UI.lineItem: [ { position: 20, label: 'G/L Description' } ]
    GLAccountDescription,
    
    @UI.lineItem: [ { position: 30, label: 'Period Balance' } ]
    PeriodBalance,
    
    @UI.lineItem: [ { position: 40, label: 'Comp. Period Balance' } ]
    ComparisonPeriodBalance,
    
    @UI.lineItem: [ { position: 50, label: 'Absolute Difference' } ]
    @Semantics.amount.currencyCode: 'Currency'
    PeriodBalance - ComparisonPeriodBalance as AbsoluteDifference,
    
    @UI.lineItem: [ { position: 60, label: 'Relative Difference %' } ]
    case when ComparisonPeriodBalance <> 0 
         then ( cast(PeriodBalance as abap.fltp) - cast(ComparisonPeriodBalance as abap.fltp) ) / cast(ComparisonPeriodBalance as abap.fltp) * 100
         else 0 
    end as RelativeDifference,
    
    @UI.hidden: true
    Currency,
    
    @UI.hidden: true
    HierarchyNode,
    
    @UI.hidden: true
    ParentNode,
    
    @UI.selectionField: [ { position: 20 } ]
    Ledger,
    
    @UI.selectionField: [ { position: 30 } ]
    CompanyCode,
    
    @UI.selectionField: [ { position: 40 } ]
    FiscalYear
}
