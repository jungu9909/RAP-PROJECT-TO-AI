"""
Tests for CDS View Analyzer
"""

import pytest
from pathlib import Path
from src.analyzers import CDSViewAnalyzer


@pytest.fixture
def cds_analyzer():
    """Create a CDSViewAnalyzer instance for testing."""
    return CDSViewAnalyzer()


@pytest.fixture
def sample_basic_view():
    """Load sample basic CDS view content."""
    fixture_path = Path(__file__).parent / "fixtures" / "sample_cds_view.cds"
    with open(fixture_path, 'r', encoding='utf-8') as f:
        return f.read()


@pytest.fixture
def sample_consumption_view():
    """Load sample consumption CDS view content."""
    fixture_path = Path(__file__).parent / "fixtures" / "sample_consumption_view.cds"
    with open(fixture_path, 'r', encoding='utf-8') as f:
        return f.read()


class TestCDSViewAnalyzer:
    """Test suite for CDSViewAnalyzer class."""
    
    def test_analyze_basic_view(self, cds_analyzer, sample_basic_view):
        """Test analyzing a basic CDS view."""
        result = cds_analyzer.analyze(sample_basic_view, "test_view.cds")
        
        assert result is not None
        assert result["entity_name"] == "ZI_TRAVEL_M"
        assert result["view_type"] == "basic"
        assert result["file_path"] == "test_view.cds"
        assert "error" not in result
    
    def test_analyze_consumption_view(self, cds_analyzer, sample_consumption_view):
        """Test analyzing a consumption CDS view."""
        result = cds_analyzer.analyze(sample_consumption_view, "consumption_view.cds")
        
        assert result is not None
        assert result["entity_name"] == "ZC_TRAVEL_M"
        assert result["view_type"] == "consumption"
        assert "error" not in result
    
    def test_extract_entity_name(self, cds_analyzer, sample_basic_view):
        """Test entity name extraction."""
        entity_name = cds_analyzer._extract_entity_name(sample_basic_view)
        
        assert entity_name == "ZI_TRAVEL_M"
    
    def test_extract_annotations(self, cds_analyzer, sample_basic_view):
        """Test annotation extraction."""
        annotations = cds_analyzer.extract_annotations(sample_basic_view)
        
        assert len(annotations) > 0
        
        # Check for specific annotations
        annotation_names = [ann["name"] for ann in annotations]
        assert "EndUserText.label" in annotation_names
        assert "AccessControl.authorizationCheck" in annotation_names
        assert "Metadata.allowExtensions" in annotation_names
    
    def test_extract_ui_annotations(self, cds_analyzer, sample_consumption_view):
        """Test UI annotation extraction from consumption view."""
        annotations = cds_analyzer.extract_annotations(sample_consumption_view)
        
        # Check for UI annotations
        ui_annotations = [ann for ann in annotations if ann["name"].startswith("UI")]
        assert len(ui_annotations) > 0
    
    def test_extract_associations(self, cds_analyzer, sample_basic_view):
        """Test association extraction."""
        associations = cds_analyzer.extract_associations(sample_basic_view)
        
        assert len(associations) == 2
        
        # Check first association
        agency_assoc = next((a for a in associations if a["alias"] == "_Agency"), None)
        assert agency_assoc is not None
        assert agency_assoc["cardinality"] == "0..1"
        assert agency_assoc["target_entity"] == "/DMO/I_Agency"
        assert agency_assoc["on_condition"] is not None
    
    def test_extract_fields(self, cds_analyzer, sample_basic_view):
        """Test field extraction."""
        fields = cds_analyzer._extract_fields(sample_basic_view)
        
        assert len(fields) > 0
        
        # Check for key field
        travel_id = next((f for f in fields if f["name"] == "TravelID"), None)
        assert travel_id is not None
        assert travel_id["is_key"] is True
        
        # Check for regular field
        agency_id = next((f for f in fields if f["name"] == "AgencyID"), None)
        assert agency_id is not None
        assert agency_id["source"] == "agency_id"
        
        # Check for association reference
        agency_assoc = next((f for f in fields if f["name"] == "_Agency"), None)
        assert agency_assoc is not None
        assert agency_assoc["is_association"] is True
    
    def test_detect_view_type_basic(self, cds_analyzer):
        """Test view type detection for basic views."""
        content = "define root view entity ZI_TEST as select from test"
        view_type = cds_analyzer._detect_view_type(content, "ZI_TEST")
        
        assert view_type == "basic"
    
    def test_detect_view_type_consumption(self, cds_analyzer):
        """Test view type detection for consumption views."""
        content = "define view entity ZC_TEST as projection on ZI_TEST"
        view_type = cds_analyzer._detect_view_type(content, "ZC_TEST")
        
        assert view_type == "consumption"
    
    def test_detect_naming_pattern_custom_z(self, cds_analyzer):
        """Test naming pattern detection for custom Z entities."""
        pattern = cds_analyzer._detect_naming_pattern("ZI_TRAVEL_M")
        assert pattern == "custom_z"
        
        pattern = cds_analyzer._detect_naming_pattern("ZC_TRAVEL_M")
        assert pattern == "custom_z"
    
    def test_detect_naming_pattern_sap_standard(self, cds_analyzer):
        """Test naming pattern detection for SAP standard entities."""
        pattern = cds_analyzer._detect_naming_pattern("I_Product")
        assert pattern == "sap_standard"
        
        pattern = cds_analyzer._detect_naming_pattern("C_SalesOrder")
        assert pattern == "sap_standard"
    
    def test_detect_naming_pattern_namespace(self, cds_analyzer):
        """Test naming pattern detection for namespace entities."""
        pattern = cds_analyzer._detect_naming_pattern("/DMO/I_Travel")
        assert pattern == "namespace"
    
    def test_analyze_with_invalid_content(self, cds_analyzer):
        """Test analyzer handles invalid content gracefully."""
        result = cds_analyzer.analyze("invalid content", "invalid.cds")
        
        assert result is not None
        assert result["entity_name"] is None
        assert "error" in result
    
    def test_extract_annotations_with_parameters(self, cds_analyzer):
        """Test annotation parameter extraction."""
        content = """
        @UI.lineItem: [{ position: 10, importance: #HIGH }]
        @UI.fieldGroup: [{ qualifier: 'Test', position: 20 }]
        define view entity TEST
        """
        
        annotations = cds_analyzer.extract_annotations(content)
        
        # Check that annotations are extracted
        assert len(annotations) > 0
    
    def test_extract_multiple_associations(self, cds_analyzer):
        """Test extraction of multiple associations."""
        content = """
        define view entity TEST
          as select from table1
          association [0..1] to Entity1 as _Assoc1
            on $projection.Field1 = _Assoc1.Field1
          association [1..*] to Entity2 as _Assoc2
            on $projection.Field2 = _Assoc2.Field2
        {
          key field1
        }
        """
        
        associations = cds_analyzer.extract_associations(content)
        
        assert len(associations) == 2
        assert associations[0]["cardinality"] == "0..1"
        assert associations[1]["cardinality"] == "1..*"
    
    def test_full_analysis_workflow(self, cds_analyzer, sample_basic_view):
        """Test complete analysis workflow."""
        result = cds_analyzer.analyze(sample_basic_view, "ZI_TRAVEL_M.cds")
        
        # Verify all components are present
        assert result["entity_name"] == "ZI_TRAVEL_M"
        assert result["view_type"] == "basic"
        assert result["naming_pattern"] == "custom_z"
        assert len(result["annotations"]) > 0
        assert len(result["associations"]) > 0
        assert len(result["fields"]) > 0
        assert result["file_path"] == "ZI_TRAVEL_M.cds"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
