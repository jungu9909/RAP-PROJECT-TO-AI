@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Team Value Help (Active Only)'
@VDM.viewType: #CONSUMPTION

define view entity ZI_TEAM_STDVH
  as select from ZI_TEAM as _Source
{
      // Key Field with Text Association
      @Search.defaultSearchElement: true
      @ObjectModel.text.element: ['TeamName']
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
  key TeamID,

      // Text Field
      @Search.fuzzinessThreshold: 0.8
      @Semantics.text: true
      @UI.lineItem: [{ position: 20, importance: #HIGH }]
      @UI.selectionField: [{ position: 10 }]
      TeamName,
      // Additional Display Fields
      @Search.defaultSearchElement: true
      @ObjectModel.text.element: ['SportName']
      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZI_SPORT_STDVH', element: 'SportID' }
      }]
      @UI.lineItem: [{ position: 30, importance: #HIGH }]
      @UI.selectionField: [{ position: 20 }]
      @EndUserText.label: 'Sport'
      SportID,
      @UI.lineItem: [{ position: 40, importance: #MEDIUM }]
      SportName,
      @UI.lineItem: [{ position: 50, importance: #MEDIUM }]
      @UI.selectionField: [{ position: 40 }]
      @EndUserText.label: 'Status'
      Status,
      @UI.lineItem: [{ position: 60, importance: #LOW }]
      @UI.selectionField: [{ position: 50 }]
      @EndUserText.label: 'Team Type'
      TeamType
}
where
  Status = 'A'
