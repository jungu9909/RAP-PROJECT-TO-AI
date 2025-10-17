"""
CDS View Analyzer for SAP RAP Pattern Analysis

This module provides functionality to analyze CDS (Core Data Services) view files
and extract patterns including annotations, associations, fields, and view types.
"""

import re
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class CDSViewAnalyzer:
    """Analyzer for CDS view files in SAP RAP projects."""
    
    def __init__(self):
        """Initialize the CDS View Analyzer."""
        self.logger = logger
    
    def analyze(self, file_content: str, file_path: str = "") -> Dict:
        """
        Analyze a CDS view file and extract all patterns.
        
        Args:
            file_content: The content of the CDS view file
            file_path: Optional path to the file for reference
            
        Returns:
            Dictionary containing:
                - entity_name: Name of the CDS entity
                - view_type: Type of view (basic, composite, consumption)
                - annotations: List of annotations found
                - associations: List of associations/relationships
                - fields: List of fields with their properties
                - naming_pattern: Detected naming pattern
                - error: Error message if analysis failed (optional)
        """
        result = {
            "file_path": file_path,
            "entity_name": None,
            "view_type": "unknown",
            "annotations": [],
            "associations": [],
            "fields": [],
            "naming_pattern": "unknown"
        }
        
        try:
            entity_name = self._extract_entity_name(file_content)
            view_type = self._detect_view_type(file_content, entity_name)
            annotations = self.extract_annotations(file_content)
            associations = self.extract_associations(file_content)
            fields = self._extract_fields(file_content)
            naming_pattern = self._detect_naming_pattern(entity_name)
            
            result.update({
                "entity_name": entity_name,
                "view_type": view_type,
                "annotations": annotations,
                "associations": associations,
                "fields": fields,
                "naming_pattern": naming_pattern
            })
            
            # Add error if entity name couldn't be extracted (indicates invalid CDS)
            if entity_name is None:
                result["error"] = "Could not extract entity name from CDS view"
            
        except Exception as e:
            self.logger.error(f"Error analyzing CDS view: {str(e)}")
            result["error"] = str(e)
        
        return result
    
    def extract_annotations(self, content: str) -> List[Dict]:
        """
        Extract annotations from CDS view content.
        
        Annotations in CDS views start with @ and can have values and parameters.
        Examples: @EndUserText.label, @UI.lineItem, @ObjectModel.semanticKey
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing annotation details
        """
        annotations = []
        
        # Pattern to match annotations: @Name.SubName: 'value' or @Name: #VALUE
        # Supports multi-line annotations and various value formats
        annotation_pattern = r'@([A-Za-z_][A-Za-z0-9_.]*)\s*:\s*([^\n]+)'
        
        matches = re.finditer(annotation_pattern, content)
        
        for match in matches:
            name = match.group(1).strip()
            value = match.group(2).strip()
            
            # Clean up the value (remove trailing commas, semicolons)
            value = value.rstrip(',;').strip()
            
            # Parse parameters if present (e.g., for complex annotations)
            parameters = self._parse_annotation_parameters(value)
            
            annotation = {
                "name": name,
                "value": value,
                "parameters": parameters
            }
            
            annotations.append(annotation)
        
        return annotations

    def extract_associations(self, content: str) -> List[Dict]:
        """
        Extract associations (relationships) from CDS view content.
        
        Associations define relationships between entities.
        Example: association [0..1] to /DMO/I_Agency as _Agency
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing association details
        """
        associations = []
        
        # Pattern to match associations with cardinality and target entity
        # association [cardinality] to TargetEntity as _Alias
        association_pattern = r'association\s*(\[[^\]]+\])?\s*to\s+([A-Za-z0-9_/]+)\s+as\s+(_?[A-Za-z0-9_]+)'
        
        matches = re.finditer(association_pattern, content, re.IGNORECASE)
        
        for match in matches:
            cardinality = match.group(1).strip('[]').strip() if match.group(1) else None
            target_entity = match.group(2).strip()
            alias = match.group(3).strip()
            
            # Try to extract the ON condition if present
            on_condition = self._extract_on_condition(content, alias)
            
            association = {
                "cardinality": cardinality,
                "target_entity": target_entity,
                "alias": alias,
                "on_condition": on_condition
            }
            
            associations.append(association)
        
        return associations
    
    def _extract_entity_name(self, content: str) -> Optional[str]:
        """
        Extract the entity name from the CDS view definition.
        
        Looks for patterns like:
        - define view entity EntityName
        - define root view entity EntityName
        - define view EntityName
        
        Args:
            content: The CDS view file content
            
        Returns:
            The entity name or None if not found
        """
        # Pattern for entity definition
        patterns = [
            r'define\s+(?:root\s+)?view\s+entity\s+([A-Za-z0-9_/]+)',
            r'define\s+view\s+([A-Za-z0-9_/]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _detect_view_type(self, content: str, entity_name: Optional[str]) -> str:
        """
        Detect the type of CDS view based on naming conventions and content.
        
        View types:
        - basic: Basic interface views (usually start with I_ or ZI_)
        - composite: Composite views that combine multiple sources
        - consumption: Consumption views for UI (usually start with C_ or ZC_)
        
        Args:
            content: The CDS view file content
            entity_name: The extracted entity name
            
        Returns:
            The detected view type
        """
        if not entity_name:
            return "unknown"
        
        # Check naming conventions
        entity_upper = entity_name.upper()
        
        # Consumption views typically start with C_ or ZC_ and have UI annotations
        if (entity_upper.startswith('C_') or entity_upper.startswith('ZC_') or 
            entity_upper.startswith('/DMO/C_')):
            return "consumption"
        
        # Interface/Basic views typically start with I_ or ZI_
        if (entity_upper.startswith('I_') or entity_upper.startswith('ZI_') or 
            entity_upper.startswith('/DMO/I_')):
            # Check if it's a root view (basic) or has multiple data sources (composite)
            if 'define root view' in content.lower():
                return "basic"
            # Count number of data sources
            select_from_count = len(re.findall(r'select\s+from', content, re.IGNORECASE))
            join_count = len(re.findall(r'\s+join\s+', content, re.IGNORECASE))
            
            if select_from_count > 1 or join_count > 0:
                return "composite"
            return "basic"
        
        # Default to basic if no clear pattern
        return "basic"
    
    def _extract_fields(self, content: str) -> List[Dict]:
        """
        Extract field definitions from the CDS view.
        
        Fields are defined in the SELECT clause between { and }
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing field details
        """
        fields = []
        
        # Find the field definition block - look for the last { } block which contains fields
        # This should be after the select/projection statement
        # Use a more specific pattern that looks for the field block after select/from/projection
        select_pattern = r'(?:select\s+from|projection\s+on)[^{]*\{([^}]*)\}'
        field_block_match = re.search(select_pattern, content, re.DOTALL | re.IGNORECASE)
        
        if not field_block_match:
            # Fallback: try to find any field block
            field_block_pattern = r'\{([^}]+)\}(?!.*\{)'  # Last { } block
            field_block_match = re.search(field_block_pattern, content, re.DOTALL)
        
        if not field_block_match:
            return fields
        
        field_block = field_block_match.group(1)
        
        # Remove comments
        field_block = re.sub(r'//.*?$', '', field_block, flags=re.MULTILINE)
        field_block = re.sub(r'/\*.*?\*/', '', field_block, flags=re.DOTALL)
        
        # Split by comma to get individual fields
        field_lines = field_block.split(',')
        
        for line in field_lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if it's a key field
            is_key = False
            if line.lower().startswith('key '):
                is_key = True
                line = line[4:].strip()  # Remove 'key ' prefix
            
            # Check if it's an association reference (starts with _)
            if line.startswith('_'):
                association_name = line.strip()
                fields.append({
                    "name": association_name,
                    "source": None,
                    "alias": association_name,
                    "is_key": False,
                    "is_association": True
                })
                continue
            
            # Parse field: source_field as Alias or just field_name
            field_pattern = r'^([A-Za-z0-9_.$]+)(?:\s+as\s+([A-Za-z0-9_]+))?'
            field_match = re.search(field_pattern, line, re.IGNORECASE)
            
            if field_match:
                source = field_match.group(1).strip()
                alias = field_match.group(2).strip() if field_match.group(2) else source
                
                fields.append({
                    "name": alias,
                    "source": source,
                    "alias": alias,
                    "is_key": is_key,
                    "is_association": False
                })
        
        return fields
    
    def _detect_naming_pattern(self, entity_name: Optional[str]) -> str:
        """
        Detect the naming pattern/convention used for the entity.
        
        Common patterns:
        - SAP standard: I_EntityName, C_EntityName
        - Custom Z: ZI_EntityName, ZC_EntityName
        - Namespace: /NAMESPACE/I_EntityName
        
        Args:
            entity_name: The entity name
            
        Returns:
            Description of the naming pattern
        """
        if not entity_name:
            return "unknown"
        
        entity_upper = entity_name.upper()
        
        if entity_upper.startswith('/'):
            # Namespace pattern
            return "namespace"
        elif entity_upper.startswith('ZI_') or entity_upper.startswith('ZC_'):
            # Custom Z pattern
            return "custom_z"
        elif entity_upper.startswith('I_') or entity_upper.startswith('C_'):
            # SAP standard pattern
            return "sap_standard"
        elif entity_upper.startswith('Z'):
            # Generic Z custom
            return "custom"
        else:
            return "other"
    
    def _parse_annotation_parameters(self, value: str) -> Dict[str, str]:
        """
        Parse parameters from annotation values.
        
        Some annotations have structured parameters like:
        { element: 'Field', importance: #HIGH }
        
        Args:
            value: The annotation value string
            
        Returns:
            Dictionary of parsed parameters
        """
        parameters = {}
        
        # Check if value contains structured parameters (enclosed in {})
        if '{' in value and '}' in value:
            param_match = re.search(r'\{([^}]+)\}', value)
            if param_match:
                param_str = param_match.group(1)
                # Split by comma and parse key: value pairs
                param_pairs = param_str.split(',')
                for pair in param_pairs:
                    if ':' in pair:
                        key, val = pair.split(':', 1)
                        parameters[key.strip()] = val.strip().strip("'\"")
        
        return parameters
    
    def _extract_on_condition(self, content: str, alias: str) -> Optional[str]:
        """
        Extract the ON condition for an association.
        
        Args:
            content: The CDS view file content
            alias: The association alias to find the condition for
            
        Returns:
            The ON condition string or None
        """
        # Look for "on" clause after the association definition
        pattern = rf'as\s+{re.escape(alias)}[^{{]*?on\s+([^\n{{]+)'
        match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
        
        if match:
            condition = match.group(1).strip()
            # Clean up the condition (remove trailing content)
            condition = re.split(r'[{;]', condition)[0].strip()
            return condition
        
        return None
