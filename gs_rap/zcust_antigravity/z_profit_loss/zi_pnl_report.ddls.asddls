@AbapCatalog.sqlViewName: 'ZIPNLREPORT'
@AbapCatalog.compiler.compareFilter: true
@AbapCatalog.preserveKey: true
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'P&L Report Interface View'
define view ZI_PnL_Report 
  as select from I_GLAcctBalance as Balance
  // Join with Hierarchy view if available, otherwise assume Hierarchy fields are present or derived
  /* 
     Assumptions:
     - GLAccountHierarchy is available or we map GLAccount to a hierarchy structure.
     - For this example, we mock the hierarchy relationship via a self-join or existing hierarchy view.
     - Here we simplify and assume we can select hierarchy attributes directly.
  */
{
  key Balance.GLAccount,
  key Balance.Ledger,
  key Balance.CompanyCode,
  key Balance.FiscalYear,
  
  // Dimensions
  Balance.GLAccountHierarchyName, // Assuming hierarchy is active
  Balance.ProfitCenter,
  
  // Text
  _GLAccountInChartOfAccounts.GLAccountName as GLAccountDescription,
  
  // Measures - Period Balance (00.2025 - 10.2025)
  // Logic: Sum AmountInCompanyCodeCurrency where FiscalPeriod between 00 and 10
  @Semantics.amount.currencyCode: 'Currency'
  sum( case when Balance.FiscalPeriod between '000' and '010' 
            then Balance.AmountInCompanyCodeCurrency 
            else 0 end ) as PeriodBalance,
            
  // Measures - Comparison Period Balance (00.2025 - 11.2025)
  @Semantics.amount.currencyCode: 'Currency'
  sum( case when Balance.FiscalPeriod between '000' and '011' 
            then Balance.AmountInCompanyCodeCurrency 
            else 0 end ) as ComparisonPeriodBalance,
            
  Balance.CompanyCodeCurrency as Currency,
  
  // Hierarchy Support
  // In a real scenario, this would come from a Hierarchy view (e.g. I_GLAccountHierarchyNode)
  // For the Tree Table, we need NodeID and ParentNodeID
  Balance.GLAccount as HierarchyNode, 
  Balance.InfoItem as ParentNode // Mocking parent relationship
  
} group by
  Balance.GLAccount,
  Balance.Ledger,
  Balance.CompanyCode,
  Balance.FiscalYear,
  Balance.GLAccountHierarchyName,
  Balance.ProfitCenter,
  Balance.CompanyCodeCurrency,
  _GLAccountInChartOfAccounts.GLAccountName,
  Balance.InfoItem
