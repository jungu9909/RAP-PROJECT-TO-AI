@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Player Value Help'
@VDM.viewType: #CONSUMPTION

define view entity ZI_PLAYER_STDVH
  as select from ZI_PLAYER as _Source
{
      // Key Field with Text Association
      @Search.defaultSearchElement: true
      @ObjectModel.text.element: ['PlayerName']
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
  key PlayerID,

      // Text Field
      @Search.fuzzinessThreshold: 0.8
      @Semantics.text: true
      @UI.lineItem: [{ position: 20, importance: #HIGH }]
      @UI.selectionField: [{ position: 10 }]
      PlayerName,
      // Additional Display Fields
      @UI.lineItem: [{ position: 30, importance: #LOW }]
      @EndUserText.label: 'First Name'
      FirstName,
      @UI.lineItem: [{ position: 40, importance: #LOW }]
      @EndUserText.label: 'Last Name'
      LastName,
      @Search.defaultSearchElement: true
      @ObjectModel.text.element: ['TeamName']
      @Consumption.valueHelpDefinition: [{
        entity: { name: 'ZI_TEAM_STDVH', element: 'TeamID' }
      }]
      @UI.lineItem: [{ position: 50, importance: #HIGH }]
      @UI.selectionField: [{ position: 40 }]
      @EndUserText.label: 'Team'
      TeamID,
      @UI.lineItem: [{ position: 60, importance: #MEDIUM }]
      TeamName,
      @UI.lineItem: [{ position: 70, importance: #LOW }]
      @EndUserText.label: 'Jersey Number'
      JerseyNumber,
      @UI.lineItem: [{ position: 80, importance: #MEDIUM }]
      @UI.selectionField: [{ position: 70 }]
      @EndUserText.label: 'Position'
      Pposition
}
