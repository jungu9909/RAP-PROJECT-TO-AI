@EndUserText.label: 'Travel Consumption View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
@UI.headerInfo: {
  typeName: 'Travel',
  typeNamePlural: 'Travels',
  title: { type: #STANDARD, value: 'TravelID' }
}
@UI.presentationVariant: [{
  sortOrder: [{ by: 'TravelID', direction: #DESC }],
  visualizations: [{type: #AS_LINEITEM}]
}]
define view entity ZC_TRAVEL_M
  as projection on ZI_TRAVEL_M
{
  key TravelID,
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
      @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 10 }]
      AgencyID,
      
      @UI.lineItem: [{ position: 20, importance: #HIGH }]
      @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 20 }]
      CustomerID,
      
      @UI.lineItem: [{ position: 30 }]
      BeginDate,
      
      @UI.lineItem: [{ position: 40 }]
      EndDate,
      
      @UI.lineItem: [{ position: 50 }]
      TotalPrice,
      
      CurrencyCode,
      Description,
      Status,
      
      // Associations
      _Agency,
      _Customer
}
