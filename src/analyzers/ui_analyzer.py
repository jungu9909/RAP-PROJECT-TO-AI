"""
UI Annotation Analyzer for SAP RAP Pattern Analysis

This module provides functionality to analyze UI annotations in CDS views
and extract patterns including lineItem, fieldGroup, facet, and headerInfo annotations.
"""

import re
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class UIAnnotationAnalyzer:
    """Analyzer for UI annotations in SAP RAP CDS views."""
    
    def __init__(self):
        """Initialize the UI Annotation Analyzer."""
        self.logger = logger
    
    def analyze(self, file_content: str, file_path: str = "") -> Dict:
        """
        Analyze UI annotations in a CDS view file and extract all patterns.
        
        Args:
            file_content: The content of the CDS view file
            file_path: Optional path to the file for reference
            
        Returns:
            Dictionary containing:
                - file_path: Path to the file
                - entity_name: Name of the entity
                - ui_line_items: List of UI.lineItem annotations
                - ui_field_groups: List of UI.fieldGroup annotations
                - ui_facets: List of UI.facet annotations
                - ui_header_info: UI.headerInfo annotation details
                - patterns: List of detected UI annotation patterns
                - error: Error message if analysis failed (optional)
        """
        result = {
            "file_path": file_path,
            "entity_name": None,
            "ui_line_items": [],
            "ui_field_groups": [],
            "ui_facets": [],
            "ui_header_info": None,
            "patterns": []
        }
        
        try:
            entity_name = self._extract_entity_name(file_content)
            line_items = self._extract_line_items(file_content)
            field_groups = self._extract_field_groups(file_content)
            facets = self._extract_facets(file_content)
            header_info = self._extract_header_info(file_content)
            patterns = self._classify_patterns(line_items, field_groups, facets, header_info)
            
            result.update({
                "entity_name": entity_name,
                "ui_line_items": line_items,
                "ui_field_groups": field_groups,
                "ui_facets": facets,
                "ui_header_info": header_info,
                "patterns": patterns
            })
            
            # Add error if entity name couldn't be extracted
            if entity_name is None:
                result["error"] = "Could not extract entity name from CDS view"
            
        except Exception as e:
            self.logger.error(f"Error analyzing UI annotations: {str(e)}")
            result["error"] = str(e)
        
        return result
    
    def _extract_entity_name(self, content: str) -> Optional[str]:
        """
        Extract the entity name from the CDS view definition.
        
        Args:
            content: The CDS view file content
            
        Returns:
            The entity name or None if not found
        """
        patterns = [
            r'define\s+(?:root\s+)?view\s+entity\s+([A-Za-z0-9_/]+)',
            r'define\s+view\s+([A-Za-z0-9_/]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_line_items(self, content: str) -> List[Dict]:
        """
        Extract UI.lineItem annotations from the CDS view.
        
        UI.lineItem defines columns in list reports.
        Example: @UI.lineItem: [{ position: 10, importance: #HIGH }]
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing lineItem details
        """
        line_items = []
        
        # Pattern to match @UI.lineItem annotations
        # Can be single or array format
        line_item_pattern = r'@UI\.lineItem\s*:\s*(\[[^\]]+\]|\{[^}]+\})'
        
        matches = re.finditer(line_item_pattern, content, re.IGNORECASE)
        
        for match in matches:
            annotation_value = match.group(1).strip()
            
            # Find the field this annotation belongs to
            field_name = self._find_field_for_annotation(content, match.start())
            
            # Parse the annotation value
            parsed_items = self._parse_ui_annotation_array(annotation_value)
            
            for item in parsed_items:
                line_item = {
                    "field": field_name,
                    "position": item.get("position"),
                    "importance": item.get("importance"),
                    "label": item.get("label"),
                    "type": item.get("type"),
                    "criticality": item.get("criticality"),
                    "criticalityRepresentation": item.get("criticalityRepresentation"),
                    "raw_value": annotation_value
                }
                line_items.append(line_item)
        
        return line_items
    
    def _extract_field_groups(self, content: str) -> List[Dict]:
        """
        Extract UI.fieldGroup annotations from the CDS view.
        
        UI.fieldGroup defines field groupings in object pages.
        Example: @UI.fieldGroup: [{ qualifier: 'GeneralData', position: 10 }]
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing fieldGroup details
        """
        field_groups = []
        
        # Pattern to match @UI.fieldGroup annotations
        field_group_pattern = r'@UI\.fieldGroup\s*:\s*(\[[^\]]+\]|\{[^}]+\})'
        
        matches = re.finditer(field_group_pattern, content, re.IGNORECASE)
        
        for match in matches:
            annotation_value = match.group(1).strip()
            
            # Find the field this annotation belongs to
            field_name = self._find_field_for_annotation(content, match.start())
            
            # Parse the annotation value
            parsed_items = self._parse_ui_annotation_array(annotation_value)
            
            for item in parsed_items:
                field_group = {
                    "field": field_name,
                    "qualifier": item.get("qualifier"),
                    "position": item.get("position"),
                    "importance": item.get("importance"),
                    "label": item.get("label"),
                    "hidden": item.get("hidden"),
                    "raw_value": annotation_value
                }
                field_groups.append(field_group)
        
        return field_groups
    
    def _extract_facets(self, content: str) -> List[Dict]:
        """
        Extract UI.facet annotations from the CDS view.
        
        UI.facet defines sections and subsections in object pages.
        Example: @UI.facet: [{ id: 'GeneralData', purpose: #STANDARD, type: #IDENTIFICATION_REFERENCE }]
        
        Args:
            content: The CDS view file content
            
        Returns:
            List of dictionaries containing facet details
        """
        facets = []
        
        # Pattern to match @UI.facet annotations (typically at entity level)
        facet_pattern = r'@UI\.facet\s*:\s*\[([^\]]+(?:\[[^\]]*\][^\]]*)*)\]'
        
        matches = re.finditer(facet_pattern, content, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            annotation_value = match.group(1).strip()
            
            # Parse the facet array - facets can be nested
            parsed_facets = self._parse_facet_array(annotation_value)
            
            for facet_item in parsed_facets:
                facet = {
                    "id": facet_item.get("id"),
                    "purpose": facet_item.get("purpose"),
                    "type": facet_item.get("type"),
                    "label": facet_item.get("label"),
                    "position": facet_item.get("position"),
                    "targetQualifier": facet_item.get("targetQualifier"),
                    "targetElement": facet_item.get("targetElement"),
                    "parentId": facet_item.get("parentId"),
                    "raw_value": str(facet_item)
                }
                facets.append(facet)
        
        return facets
    
    def _extract_header_info(self, content: str) -> Optional[Dict]:
        """
        Extract UI.headerInfo annotation from the CDS view.
        
        UI.headerInfo defines the header information in object pages.
        Example: @UI.headerInfo: { typeName: 'Travel', typeNamePlural: 'Travels', title: { value: 'TravelID' } }
        
        Args:
            content: The CDS view file content
            
        Returns:
            Dictionary containing headerInfo details or None
        """
        # Pattern to match @UI.headerInfo annotation
        header_info_pattern = r'@UI\.headerInfo\s*:\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}'
        
        match = re.search(header_info_pattern, content, re.IGNORECASE | re.DOTALL)
        
        if not match:
            return None
        
        annotation_value = match.group(1).strip()
        
        # Parse the header info structure
        header_info = self._parse_header_info_structure(annotation_value)
        
        return header_info
    
    def _classify_patterns(
        self, 
        line_items: List[Dict], 
        field_groups: List[Dict], 
        facets: List[Dict],
        header_info: Optional[Dict]
    ) -> List[str]:
        """
        Classify the UI annotation patterns found in the view.
        
        Args:
            line_items: List of lineItem annotations
            field_groups: List of fieldGroup annotations
            facets: List of facet annotations
            header_info: HeaderInfo annotation
            
        Returns:
            List of pattern classifications
        """
        patterns = []
        
        # Check for list report pattern
        if line_items:
            patterns.append("list_report")
            
            # Check for advanced list features
            if any(item.get("criticality") for item in line_items):
                patterns.append("list_with_criticality")
            if any(item.get("type") == "#FOR_ACTION" for item in line_items):
                patterns.append("list_with_actions")
        
        # Check for object page pattern
        if field_groups or facets:
            patterns.append("object_page")
            
            # Check for grouped fields
            qualifiers = set(fg.get("qualifier") for fg in field_groups if fg.get("qualifier"))
            if len(qualifiers) > 1:
                patterns.append("object_page_with_groups")
            
            # Check for facet types
            facet_types = set(f.get("type") for f in facets if f.get("type"))
            if "#COLLECTION" in facet_types:
                patterns.append("object_page_with_sections")
            if "#FIELDGROUP_REFERENCE" in facet_types:
                patterns.append("object_page_with_fieldgroups")
            if "#LINEITEM_REFERENCE" in facet_types:
                patterns.append("object_page_with_tables")
        
        # Check for header pattern
        if header_info:
            patterns.append("with_header_info")
            if header_info.get("title"):
                patterns.append("with_dynamic_title")
            if header_info.get("imageUrl"):
                patterns.append("with_header_image")
        
        # Check for full Fiori Elements pattern
        if line_items and field_groups and facets and header_info:
            patterns.append("full_fiori_elements")
        
        return patterns
    
    def _find_field_for_annotation(self, content: str, annotation_pos: int) -> Optional[str]:
        """
        Find the field name that an annotation belongs to.
        
        Looks for the field definition after the annotation.
        
        Args:
            content: The CDS view file content
            annotation_pos: Position of the annotation in the content
            
        Returns:
            The field name or None
        """
        # Look for field definition after the annotation
        # Pattern: field_name as Alias or just field_name
        remaining_content = content[annotation_pos:]
        
        # Find the next field definition (after any other annotations)
        # Skip other annotations and look for the actual field
        field_pattern = r'(?:@[^\n]+\n\s*)*([A-Za-z0-9_.$]+)\s+as\s+([A-Za-z0-9_]+)'
        match = re.search(field_pattern, remaining_content)
        
        if match:
            return match.group(2).strip()  # Return the alias
        
        # Try simpler pattern for fields without alias
        simple_pattern = r'(?:@[^\n]+\n\s*)*([A-Za-z0-9_]+)\s*[,;]'
        match = re.search(simple_pattern, remaining_content)
        
        if match:
            return match.group(1).strip()
        
        return None
    
    def _parse_ui_annotation_array(self, annotation_value: str) -> List[Dict]:
        """
        Parse UI annotation array values.
        
        Handles both single object and array formats:
        - { position: 10, importance: #HIGH }
        - [{ position: 10 }, { position: 20 }]
        
        Args:
            annotation_value: The annotation value string
            
        Returns:
            List of parsed annotation objects
        """
        items = []
        
        # Remove outer brackets if present
        annotation_value = annotation_value.strip()
        if annotation_value.startswith('[') and annotation_value.endswith(']'):
            annotation_value = annotation_value[1:-1].strip()
        
        # Split by top-level commas (not inside braces)
        item_strings = self._split_by_top_level_comma(annotation_value)
        
        for item_str in item_strings:
            item_str = item_str.strip()
            if item_str.startswith('{') and item_str.endswith('}'):
                item_str = item_str[1:-1].strip()
            
            # Parse key-value pairs
            item_dict = self._parse_key_value_pairs(item_str)
            items.append(item_dict)
        
        return items if items else [self._parse_key_value_pairs(annotation_value)]
    
    def _parse_facet_array(self, annotation_value: str) -> List[Dict]:
        """
        Parse UI.facet array values.
        
        Facets can have nested structures and multiple levels.
        
        Args:
            annotation_value: The facet annotation value string
            
        Returns:
            List of parsed facet objects
        """
        facets = []
        
        # Split by top-level objects in the array
        facet_strings = self._split_facet_objects(annotation_value)
        
        for facet_str in facet_strings:
            facet_str = facet_str.strip()
            if facet_str.startswith('{') and facet_str.endswith('}'):
                facet_str = facet_str[1:-1].strip()
            
            # Parse key-value pairs
            facet_dict = self._parse_key_value_pairs(facet_str)
            facets.append(facet_dict)
        
        return facets
    
    def _parse_header_info_structure(self, annotation_value: str) -> Dict:
        """
        Parse UI.headerInfo structure.
        
        HeaderInfo has nested structures like title: { value: 'Field' }
        
        Args:
            annotation_value: The headerInfo annotation value string
            
        Returns:
            Dictionary containing parsed headerInfo
        """
        header_info = {}
        
        # Parse key-value pairs, handling nested structures
        pairs = self._parse_key_value_pairs(annotation_value, handle_nested=True)
        
        return pairs
    
    def _parse_key_value_pairs(self, content: str, handle_nested: bool = False) -> Dict:
        """
        Parse key-value pairs from annotation content.
        
        Args:
            content: The content string with key-value pairs
            handle_nested: Whether to handle nested structures
            
        Returns:
            Dictionary of parsed key-value pairs
        """
        result = {}
        
        # Pattern to match key: value pairs with nested structure support
        # Handles: key: 'value', key: #VALUE, key: 10, key: { nested }
        # Use a more robust pattern that handles nested braces
        i = 0
        while i < len(content):
            # Skip whitespace and commas
            while i < len(content) and content[i] in ' ,\n\t':
                i += 1
            
            if i >= len(content):
                break
            
            # Extract key
            key_match = re.match(r'([A-Za-z0-9_]+)\s*:', content[i:])
            if not key_match:
                i += 1
                continue
            
            key = key_match.group(1)
            i += key_match.end()
            
            # Skip whitespace after colon
            while i < len(content) and content[i] in ' \n\t':
                i += 1
            
            if i >= len(content):
                break
            
            # Extract value
            value = None
            if content[i] == '{':
                # Nested structure - find matching closing brace
                brace_count = 1
                start = i + 1
                i += 1
                while i < len(content) and brace_count > 0:
                    if content[i] == '{':
                        brace_count += 1
                    elif content[i] == '}':
                        brace_count -= 1
                    i += 1
                nested_content = content[start:i-1].strip()
                value = self._parse_key_value_pairs(nested_content, handle_nested=True)
            elif content[i] == "'":
                # String value
                i += 1
                start = i
                while i < len(content) and content[i] != "'":
                    i += 1
                value = content[start:i]
                i += 1  # Skip closing quote
            elif content[i] == '#':
                # Enum value
                match = re.match(r'#[A-Z_]+', content[i:])
                if match:
                    value = match.group(0)
                    i += match.end()
            elif content[i].isdigit():
                # Numeric value
                match = re.match(r'\d+', content[i:])
                if match:
                    value = int(match.group(0))
                    i += match.end()
            else:
                # Identifier value
                match = re.match(r'[A-Za-z0-9_]+', content[i:])
                if match:
                    value = match.group(0)
                    i += match.end()
            
            if value is not None:
                result[key] = value
        
        return result
    
    def _split_by_top_level_comma(self, content: str) -> List[str]:
        """
        Split content by commas that are not inside braces or brackets.
        
        Args:
            content: The content string to split
            
        Returns:
            List of split strings
        """
        items = []
        current_item = []
        brace_depth = 0
        bracket_depth = 0
        
        for char in content:
            if char == '{':
                brace_depth += 1
            elif char == '}':
                brace_depth -= 1
            elif char == '[':
                bracket_depth += 1
            elif char == ']':
                bracket_depth -= 1
            elif char == ',' and brace_depth == 0 and bracket_depth == 0:
                items.append(''.join(current_item).strip())
                current_item = []
                continue
            
            current_item.append(char)
        
        # Add the last item
        if current_item:
            items.append(''.join(current_item).strip())
        
        return [item for item in items if item]
    
    def _split_facet_objects(self, content: str) -> List[str]:
        """
        Split facet array content into individual facet objects.
        
        Args:
            content: The facet array content
            
        Returns:
            List of facet object strings
        """
        facets = []
        current_facet = []
        brace_depth = 0
        
        for char in content:
            if char == '{':
                brace_depth += 1
            elif char == '}':
                brace_depth -= 1
                current_facet.append(char)
                
                # If we've closed all braces, we have a complete facet
                if brace_depth == 0:
                    facets.append(''.join(current_facet).strip())
                    current_facet = []
                continue
            elif char == ',' and brace_depth == 0:
                # Skip commas between facets
                continue
            
            if brace_depth > 0:
                current_facet.append(char)
        
        return [facet for facet in facets if facet]
