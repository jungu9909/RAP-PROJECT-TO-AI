@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
@ObjectModel.semanticKey: ['TravelID']
@UI.headerInfo: { typeName: 'Travel', typeNamePlural: 'Travels' }
define root view entity ZI_TRAVEL_M
  as select from /dmo/travel as Travel
  association [0..1] to /DMO/I_Agency as _Agency
    on $projection.AgencyID = _Agency.AgencyID
  association [0..1] to /DMO/I_Customer as _Customer
    on $projection.CustomerID = _Customer.CustomerID
{
  key travel_id as TravelID,
      agency_id as AgencyID,
      customer_id as CustomerID,
      begin_date as BeginDate,
      end_date as EndDate,
      booking_fee as BookingFee,
      total_price as TotalPrice,
      currency_code as CurrencyCode,
      description as Description,
      status as Status,
      
      // Associations
      _Agency,
      _Customer
}
