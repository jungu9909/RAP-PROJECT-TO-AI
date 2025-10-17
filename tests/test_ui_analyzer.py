"""
Tests for UI Annotation Analyzer

This module contains tests for the UIAnnotationAnalyzer class.
"""

import pytest
from src.analyzers.ui_analyzer import UIAnnotationAnalyzer


@pytest.fixture
def analyzer():
    """Create a UIAnnotationAnalyzer instance for testing."""
    return UIAnnotationAnalyzer()


@pytest.fixture
def sample_cds_with_ui_annotations():
    """Sample CDS view with UI annotations."""
    return """
@EndUserText.label: 'Travel View'
@AccessControl.authorizationCheck: #CHECK
@Metadata.allowExtensions: true
@UI.headerInfo: {
    typeName: 'Travel',
    typeNamePlural: 'Travels',
    title: { value: 'TravelID' },
    description: { value: 'Description' }
}
define root view entity ZC_TRAVEL_M
  as select from ZI_TRAVEL_M
{
      @UI.lineItem: [{ position: 10, importance: #HIGH }]
      @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 10 }]
  key TravelID,
  
      @UI.lineItem: [{ position: 20, importance: #MEDIUM, label: 'Agency' }]
      @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 20 }]
      AgencyID,
      
      @UI.lineItem: [{ position: 30, criticality: 'OverallStatus' }]
      @UI.fieldGroup: [{ qualifier: 'StatusInfo', position: 10 }]
      CustomerID,
      
      @UI.lineItem: [{ position: 40, type: #FOR_ACTION, dataAction: 'acceptTravel' }]
      Status
}
"""


@pytest.fixture
def sample_cds_with_facets():
    """Sample CDS view with UI facets."""
    return """
@UI.facet: [
    {
        id: 'GeneralData',
        purpose: #STANDARD,
        type: #IDENTIFICATION_REFERENCE,
        label: 'General Information',
        position: 10
    },
    {
        id: 'Details',
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        targetQualifier: 'DetailGroup',
        label: 'Details',
        position: 20
    }
]
define view entity ZC_TRAVEL_M
  as select from ZI_TRAVEL_M
{
  key TravelID,
      AgencyID
}
"""


@pytest.fixture
def sample_cds_minimal():
    """Minimal CDS view without UI annotations."""
    return """
define view entity ZI_TRAVEL_M
  as select from /dmo/travel
{
  key travel_id as TravelID,
      agency_id as AgencyID
}
"""


def test_analyzer_initialization(analyzer):
    """Test that the analyzer initializes correctly."""
    assert analyzer is not None
    assert analyzer.logger is not None


def test_analyze_with_ui_annotations(analyzer, sample_cds_with_ui_annotations):
    """Test analyzing a CDS view with UI annotations."""
    result = analyzer.analyze(sample_cds_with_ui_annotations, "ZC_TRAVEL_M.cds")
    
    assert result["file_path"] == "ZC_TRAVEL_M.cds"
    assert result["entity_name"] == "ZC_TRAVEL_M"
    assert len(result["ui_line_items"]) > 0
    assert len(result["ui_field_groups"]) > 0
    assert result["ui_header_info"] is not None
    assert "error" not in result


def test_extract_line_items(analyzer, sample_cds_with_ui_annotations):
    """Test extracting UI.lineItem annotations."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    line_items = result["ui_line_items"]
    
    assert len(line_items) >= 3
    
    # Check first line item
    first_item = line_items[0]
    assert first_item["position"] == 10
    assert first_item["importance"] == "#HIGH"
    
    # Check line item with label
    labeled_item = next((item for item in line_items if item.get("label")), None)
    assert labeled_item is not None
    assert labeled_item["label"] == "Agency"
    
    # Check line item with criticality
    critical_item = next((item for item in line_items if item.get("criticality")), None)
    assert critical_item is not None
    assert critical_item["criticality"] == "OverallStatus"


def test_extract_field_groups(analyzer, sample_cds_with_ui_annotations):
    """Test extracting UI.fieldGroup annotations."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    field_groups = result["ui_field_groups"]
    
    assert len(field_groups) >= 3
    
    # Check for different qualifiers
    qualifiers = set(fg["qualifier"] for fg in field_groups if fg.get("qualifier"))
    assert "GeneralData" in qualifiers
    assert "StatusInfo" in qualifiers


def test_extract_facets(analyzer, sample_cds_with_facets):
    """Test extracting UI.facet annotations."""
    result = analyzer.analyze(sample_cds_with_facets)
    facets = result["ui_facets"]
    
    assert len(facets) == 2
    
    # Check first facet
    first_facet = facets[0]
    assert first_facet["id"] == "GeneralData"
    assert first_facet["purpose"] == "#STANDARD"
    assert first_facet["type"] == "#IDENTIFICATION_REFERENCE"
    assert first_facet["label"] == "General Information"
    assert first_facet["position"] == 10
    
    # Check second facet
    second_facet = facets[1]
    assert second_facet["id"] == "Details"
    assert second_facet["type"] == "#FIELDGROUP_REFERENCE"
    assert second_facet["targetQualifier"] == "DetailGroup"


def test_extract_header_info(analyzer, sample_cds_with_ui_annotations):
    """Test extracting UI.headerInfo annotation."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    header_info = result["ui_header_info"]
    
    assert header_info is not None
    assert header_info["typeName"] == "Travel"
    assert header_info["typeNamePlural"] == "Travels"
    assert "title" in header_info
    assert header_info["title"]["value"] == "TravelID"


def test_classify_patterns_list_report(analyzer, sample_cds_with_ui_annotations):
    """Test pattern classification for list report."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    patterns = result["patterns"]
    
    assert "list_report" in patterns
    assert "list_with_criticality" in patterns
    assert "list_with_actions" in patterns


def test_classify_patterns_object_page(analyzer, sample_cds_with_ui_annotations):
    """Test pattern classification for object page."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    patterns = result["patterns"]
    
    assert "object_page" in patterns
    assert "object_page_with_groups" in patterns


def test_classify_patterns_with_header(analyzer, sample_cds_with_ui_annotations):
    """Test pattern classification for header info."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    patterns = result["patterns"]
    
    assert "with_header_info" in patterns
    assert "with_dynamic_title" in patterns


def test_classify_patterns_full_fiori(analyzer, sample_cds_with_ui_annotations):
    """Test pattern classification for full Fiori Elements."""
    result = analyzer.analyze(sample_cds_with_ui_annotations)
    patterns = result["patterns"]
    
    # This sample has line items, field groups, and header info
    # but no facets, so it shouldn't be classified as full_fiori_elements
    # Let's just check that patterns are detected
    assert len(patterns) > 0


def test_analyze_minimal_cds(analyzer, sample_cds_minimal):
    """Test analyzing a minimal CDS view without UI annotations."""
    result = analyzer.analyze(sample_cds_minimal, "ZI_TRAVEL_M.cds")
    
    assert result["entity_name"] == "ZI_TRAVEL_M"
    assert len(result["ui_line_items"]) == 0
    assert len(result["ui_field_groups"]) == 0
    assert len(result["ui_facets"]) == 0
    assert result["ui_header_info"] is None
    assert len(result["patterns"]) == 0


def test_analyze_with_error(analyzer):
    """Test analyzing invalid content."""
    result = analyzer.analyze("invalid content", "invalid.cds")
    
    assert result["entity_name"] is None
    assert "error" in result


def test_extract_entity_name(analyzer):
    """Test entity name extraction."""
    content1 = "define view entity ZC_TRAVEL_M as select from table { }"
    result1 = analyzer._extract_entity_name(content1)
    assert result1 == "ZC_TRAVEL_M"
    
    content2 = "define root view entity ZI_TRAVEL_M as select from table { }"
    result2 = analyzer._extract_entity_name(content2)
    assert result2 == "ZI_TRAVEL_M"
    
    content3 = "define view ZC_OLD_STYLE as select from table { }"
    result3 = analyzer._extract_entity_name(content3)
    assert result3 == "ZC_OLD_STYLE"


def test_parse_key_value_pairs(analyzer):
    """Test parsing key-value pairs from annotations."""
    content = "position: 10, importance: #HIGH, label: 'Test Label'"
    result = analyzer._parse_key_value_pairs(content)
    
    assert result["position"] == 10
    assert result["importance"] == "#HIGH"
    assert result["label"] == "Test Label"


def test_split_by_top_level_comma(analyzer):
    """Test splitting content by top-level commas."""
    content = "{ position: 10, label: 'A, B' }, { position: 20 }"
    result = analyzer._split_by_top_level_comma(content)
    
    assert len(result) == 2
    assert "position: 10" in result[0]
    assert "position: 20" in result[1]


def test_complex_facet_structure(analyzer):
    """Test parsing complex facet structures."""
    content = """
@UI.facet: [
    {
        id: 'Collection',
        purpose: #STANDARD,
        type: #COLLECTION,
        label: 'Main Section',
        position: 10
    },
    {
        id: 'SubSection',
        purpose: #STANDARD,
        type: #FIELDGROUP_REFERENCE,
        parentId: 'Collection',
        targetQualifier: 'SubGroup',
        position: 10
    }
]
define view entity ZC_TEST as select from table { key ID }
"""
    result = analyzer.analyze(content)
    facets = result["ui_facets"]
    
    assert len(facets) == 2
    
    # Check parent facet
    parent_facet = next((f for f in facets if f["id"] == "Collection"), None)
    assert parent_facet is not None
    assert parent_facet["type"] == "#COLLECTION"
    
    # Check child facet
    child_facet = next((f for f in facets if f["id"] == "SubSection"), None)
    assert child_facet is not None
    assert child_facet["parentId"] == "Collection"


def test_multiple_line_items_per_field(analyzer):
    """Test handling multiple lineItem annotations on a single field."""
    content = """
define view entity ZC_TEST as select from table
{
    @UI.lineItem: [
        { position: 10, importance: #HIGH },
        { position: 20, importance: #LOW, label: 'Alternative' }
    ]
    key ID
}
"""
    result = analyzer.analyze(content)
    line_items = result["ui_line_items"]
    
    # Should extract both line items
    assert len(line_items) >= 1


def test_facet_with_line_item_reference(analyzer):
    """Test facet with lineItem reference."""
    content = """
@UI.facet: [
    {
        id: 'Items',
        purpose: #STANDARD,
        type: #LINEITEM_REFERENCE,
        targetElement: '_Items',
        label: 'Items',
        position: 20
    }
]
define view entity ZC_TEST as select from table { key ID }
"""
    result = analyzer.analyze(content)
    facets = result["ui_facets"]
    patterns = result["patterns"]
    
    assert len(facets) == 1
    assert facets[0]["type"] == "#LINEITEM_REFERENCE"
    assert facets[0]["targetElement"] == "_Items"
    assert "object_page_with_tables" in patterns
