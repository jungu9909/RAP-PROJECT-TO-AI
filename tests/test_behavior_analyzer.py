"""
Tests for BehaviorDefinitionAnalyzer

This module contains unit tests for the behavior definition analyzer functionality.
"""

import pytest
from src.analyzers.behavior_analyzer import BehaviorDefinitionAnalyzer


@pytest.fixture
def analyzer():
    """Create a BehaviorDefinitionAnalyzer instance for testing."""
    return BehaviorDefinitionAnalyzer()


@pytest.fixture
def sample_managed_behavior():
    """Sample managed behavior definition."""
    return """
managed implementation in class zbp_i_travel_m unique;
strict ( 2 );

define behavior for ZI_TRAVEL_M alias Travel
persistent table /dmo/travel
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;
  
  field ( readonly ) TravelID, LocalLastChangedAt;
  field ( mandatory ) AgencyID, CustomerID;
  
  action acceptTravel result [1] $self;
  action rejectTravel;
  internal action recalculateTotalPrice;
  
  validation validateAgency on save { field AgencyID; create; }
  validation validateCustomer on save { field CustomerID; }
  
  determination calculateTotalPrice on modify { field BookingFee, CurrencyCode; }
  determination setInitialStatus on save { create; }
  
  association _Booking { create; }
}
"""


@pytest.fixture
def sample_unmanaged_behavior():
    """Sample unmanaged behavior definition."""
    return """
unmanaged implementation in class zbp_i_custom unique;

define behavior for ZI_CUSTOM_ENTITY alias CustomEntity
{
  create;
  update ( features : instance );
  delete;
  
  action processData parameter ZI_PROCESS_PARAM result [0..*] ZI_RESULT;
  
  validation checkData on save { field DataField; }
}
"""


@pytest.fixture
def sample_projection_behavior():
    """Sample projection behavior definition."""
    return """
projection;

define behavior for ZC_TRAVEL_M alias TravelProjection
use etag
{
  use create;
  use update;
  use delete;
  
  use action acceptTravel;
  use action rejectTravel;
  
  use association _Booking;
}
"""


def test_analyzer_initialization(analyzer):
    """Test that the analyzer initializes correctly."""
    assert analyzer is not None
    assert analyzer.logger is not None


def test_analyze_managed_behavior(analyzer, sample_managed_behavior):
    """Test analyzing a managed behavior definition."""
    result = analyzer.analyze(sample_managed_behavior, "test_managed.bdef")
    
    assert result["file_path"] == "test_managed.bdef"
    assert result["entity_name"] == "ZI_TRAVEL_M"
    assert result["behavior_type"] == "managed"
    assert "error" not in result or result["error"] is None
    
    # Check features
    assert "lock" in result["features"]
    assert "authorization" in result["features"]
    assert "etag" in result["features"]
    assert "persistent_table" in result["features"]
    assert "strict" in result["features"]
    
    # Check actions
    assert len(result["actions"]) == 3
    action_names = [a["name"] for a in result["actions"]]
    assert "acceptTravel" in action_names
    assert "rejectTravel" in action_names
    assert "recalculateTotalPrice" in action_names
    
    # Check internal action
    internal_actions = [a for a in result["actions"] if a["is_internal"]]
    assert len(internal_actions) == 1
    assert internal_actions[0]["name"] == "recalculateTotalPrice"
    
    # Check action with result
    accept_action = next(a for a in result["actions"] if a["name"] == "acceptTravel")
    assert accept_action["result"] == "1"
    
    # Check validations
    assert len(result["validations"]) == 2
    validation_names = [v["name"] for v in result["validations"]]
    assert "validateAgency" in validation_names
    assert "validateCustomer" in validation_names
    
    # Check validation details
    agency_validation = next(v for v in result["validations"] if v["name"] == "validateAgency")
    assert agency_validation["trigger"] == "save"
    assert "AgencyID" in agency_validation["fields"]
    assert "create" in agency_validation["operations"]
    
    # Check determinations
    assert len(result["determinations"]) == 2
    determination_names = [d["name"] for d in result["determinations"]]
    assert "calculateTotalPrice" in determination_names
    assert "setInitialStatus" in determination_names
    
    # Check determination details
    calc_determination = next(d for d in result["determinations"] if d["name"] == "calculateTotalPrice")
    assert calc_determination["trigger"] == "modify"
    assert "BookingFee" in calc_determination["fields"]
    assert "CurrencyCode" in calc_determination["fields"]


def test_analyze_unmanaged_behavior(analyzer, sample_unmanaged_behavior):
    """Test analyzing an unmanaged behavior definition."""
    result = analyzer.analyze(sample_unmanaged_behavior, "test_unmanaged.bdef")
    
    assert result["entity_name"] == "ZI_CUSTOM_ENTITY"
    assert result["behavior_type"] == "unmanaged"
    
    # Check actions with parameters and result
    assert len(result["actions"]) == 1
    action = result["actions"][0]
    assert action["name"] == "processData"
    assert action["parameters"] == "ZI_PROCESS_PARAM"
    assert action["result"] == "0..*"
    
    # Check validations
    assert len(result["validations"]) == 1
    assert result["validations"][0]["name"] == "checkData"


def test_analyze_projection_behavior(analyzer, sample_projection_behavior):
    """Test analyzing a projection behavior definition."""
    result = analyzer.analyze(sample_projection_behavior, "test_projection.bdef")
    
    assert result["entity_name"] == "ZC_TRAVEL_M"
    assert result["behavior_type"] == "projection"
    assert "etag" in result["features"]


def test_extract_entity_name(analyzer):
    """Test entity name extraction."""
    content1 = "define behavior for ZI_TEST_ENTITY alias Test"
    assert analyzer._extract_entity_name(content1) == "ZI_TEST_ENTITY"
    
    content2 = "managed implementation in class zbp_test unique;\ndefine behavior for /DMO/I_TRAVEL"
    assert analyzer._extract_entity_name(content2) == "/DMO/I_TRAVEL"


def test_detect_behavior_type(analyzer):
    """Test behavior type detection."""
    managed_content = "managed implementation in class zbp_test unique;"
    assert analyzer._detect_behavior_type(managed_content) == "managed"
    
    unmanaged_content = "unmanaged implementation in class zbp_test unique;"
    assert analyzer._detect_behavior_type(unmanaged_content) == "unmanaged"
    
    projection_content = "projection; define behavior for ZC_TEST"
    assert analyzer._detect_behavior_type(projection_content) == "projection"


def test_extract_actions_with_factory(analyzer):
    """Test extracting factory actions."""
    content = """
    factory action createFromTemplate parameter ZI_TEMPLATE;
    action normalAction;
    """
    actions = analyzer._extract_actions(content)
    
    assert len(actions) == 2
    factory_action = next(a for a in actions if a["name"] == "createFromTemplate")
    assert factory_action["is_factory"] is True
    assert factory_action["parameters"] == "ZI_TEMPLATE"


def test_extract_features_comprehensive(analyzer):
    """Test extracting all types of features."""
    content = """
    use draft;
    etag master LastChangedAt;
    lock master;
    authorization master ( instance );
    numbering managed;
    strict ( 2 );
    persistent table /dmo/table;
    early numbering;
    side effects { field Field1 affects field Field2; }
    """
    features = analyzer._extract_features(content)
    
    assert "draft" in features
    assert "etag" in features
    assert "lock" in features
    assert "authorization" in features
    assert "numbering" in features
    assert "strict" in features
    assert "persistent_table" in features
    assert "early_numbering" in features
    assert "side_effects" in features


def test_extract_validations_with_multiple_fields(analyzer):
    """Test extracting validations with multiple fields."""
    content = """
    validation validateDates on save { 
        field StartDate, EndDate, BookingDate; 
        create; 
        update; 
    }
    """
    validations = analyzer._extract_validations(content)
    
    assert len(validations) == 1
    validation = validations[0]
    assert validation["name"] == "validateDates"
    assert "StartDate" in validation["fields"]
    assert "EndDate" in validation["fields"]
    assert "BookingDate" in validation["fields"]
    assert "create" in validation["operations"]
    assert "update" in validation["operations"]


def test_analyze_empty_content(analyzer):
    """Test analyzing empty or invalid content."""
    result = analyzer.analyze("", "empty.bdef")
    
    assert result["entity_name"] is None
    assert result["behavior_type"] == "unknown"
    assert "error" in result


def test_analyze_with_exception_handling(analyzer):
    """Test that exceptions are properly caught and reported."""
    # This should not raise an exception
    result = analyzer.analyze(None, "invalid.bdef")
    
    assert "error" in result
    assert result["error"] is not None


def test_extract_determinations_on_modify(analyzer):
    """Test extracting determinations with modify trigger."""
    content = """
    determination updateTimestamp on modify { 
        field DataField1, DataField2; 
        update; 
    }
    """
    determinations = analyzer._extract_determinations(content)
    
    assert len(determinations) == 1
    determination = determinations[0]
    assert determination["name"] == "updateTimestamp"
    assert determination["trigger"] == "modify"
    assert "DataField1" in determination["fields"]
    assert "update" in determination["operations"]


def test_parse_action_parameters_and_result(analyzer):
    """Test parsing action parameters and results."""
    details1 = "parameter $self result [1] $self"
    assert analyzer._parse_action_parameters(details1) == "$self"
    assert analyzer._parse_action_result(details1) == "1"
    
    details2 = "parameter ZI_PARAM result [0..*] ZI_RESULT"
    assert analyzer._parse_action_parameters(details2) == "ZI_PARAM"
    assert analyzer._parse_action_result(details2) == "0..*"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
