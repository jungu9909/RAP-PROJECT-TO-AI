"""
Behavior Definition Analyzer for SAP RAP Pattern Analysis

This module provides functionality to analyze behavior definition files
and extract patterns including behavior type, actions, validations, determinations, and features.
"""

import re
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class BehaviorDefinitionAnalyzer:
    """Analyzer for behavior definition files in SAP RAP projects."""
    
    def __init__(self):
        """Initialize the Behavior Definition Analyzer."""
        self.logger = logger
    
    def analyze(self, file_content: str, file_path: str = "") -> Dict:
        """
        Analyze a behavior definition file and extract all patterns.
        
        Args:
            file_content: The content of the behavior definition file
            file_path: Optional path to the file for reference
            
        Returns:
            Dictionary containing:
                - file_path: Path to the file
                - entity_name: Name of the entity
                - behavior_type: Type of behavior (managed, unmanaged, projection, abstract)
                - actions: List of actions defined
                - validations: List of validations defined
                - determinations: List of determinations defined
                - features: List of features enabled (draft, etag, lock, etc.)
                - error: Error message if analysis failed (optional)
        """
        result = {
            "file_path": file_path,
            "entity_name": None,
            "behavior_type": "unknown",
            "actions": [],
            "validations": [],
            "determinations": [],
            "features": []
        }
        
        try:
            entity_name = self._extract_entity_name(file_content)
            behavior_type = self._detect_behavior_type(file_content)
            actions = self._extract_actions(file_content)
            validations = self._extract_validations(file_content)
            determinations = self._extract_determinations(file_content)
            features = self._extract_features(file_content)
            
            result.update({
                "entity_name": entity_name,
                "behavior_type": behavior_type,
                "actions": actions,
                "validations": validations,
                "determinations": determinations,
                "features": features
            })
            
            # Add error if entity name couldn't be extracted
            if entity_name is None:
                result["error"] = "Could not extract entity name from behavior definition"
            
        except Exception as e:
            self.logger.error(f"Error analyzing behavior definition: {str(e)}")
            result["error"] = str(e)
        
        return result
    
    def _extract_entity_name(self, content: str) -> Optional[str]:
        """
        Extract the entity name from the behavior definition.
        
        Looks for patterns like:
        - managed implementation in class zbp_i_entity unique;
        - unmanaged implementation in class zbp_i_entity unique;
        - define behavior for EntityName
        
        Args:
            content: The behavior definition file content
            
        Returns:
            The entity name or None if not found
        """
        # Pattern for "define behavior for EntityName"
        define_pattern = r'define\s+behavior\s+for\s+([A-Za-z0-9_/]+)'
        match = re.search(define_pattern, content, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Alternative pattern for managed/unmanaged with entity reference
        # Look for the entity name after "for" keyword
        for_pattern = r'\bfor\s+([A-Za-z0-9_/]+)'
        match = re.search(for_pattern, content, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        return None
    
    def _detect_behavior_type(self, content: str) -> str:
        """
        Detect the type of behavior definition.
        
        Behavior types:
        - managed: Managed implementation with automatic CRUD operations
        - unmanaged: Unmanaged implementation with custom logic
        - projection: Projection behavior (for consumption views)
        - abstract: Abstract behavior definition
        
        Args:
            content: The behavior definition file content
            
        Returns:
            The detected behavior type
        """
        content_lower = content.lower()
        
        # Check for explicit keywords - order matters!
        # Check unmanaged first before managed to avoid substring match
        if 'unmanaged implementation' in content_lower or 'unmanaged;' in content_lower:
            return "unmanaged"
        elif 'managed implementation' in content_lower or 'managed;' in content_lower:
            return "managed"
        elif 'projection;' in content_lower or ('define behavior for' in content_lower and 'use' in content_lower):
            return "projection"
        elif 'abstract;' in content_lower:
            return "abstract"
        
        # If no explicit keyword, try to infer from content
        # Managed behaviors typically have "persistent table" or "lock master"
        if 'persistent table' in content_lower or 'lock master' in content_lower:
            return "managed"
        
        return "unknown"
    
    def _extract_actions(self, content: str) -> List[Dict]:
        """
        Extract action definitions from the behavior definition.
        
        Actions can be:
        - Standard actions: action actionName;
        - Actions with parameters: action actionName parameter $self;
        - Factory actions: factory action createAction;
        - Internal actions: internal action internalAction;
        
        Args:
            content: The behavior definition file content
            
        Returns:
            List of dictionaries containing action details
        """
        actions = []
        
        # Pattern to match action definitions
        # Matches: [internal] [factory] action ActionName [parameter ...] [result ...];
        action_pattern = r'(internal\s+)?(factory\s+)?action\s+([A-Za-z0-9_]+)([^;]*);'
        
        matches = re.finditer(action_pattern, content, re.IGNORECASE)
        
        for match in matches:
            is_internal = match.group(1) is not None
            is_factory = match.group(2) is not None
            action_name = match.group(3).strip()
            action_details = match.group(4).strip() if match.group(4) else ""
            
            # Parse parameters and result
            parameters = self._parse_action_parameters(action_details)
            result_type = self._parse_action_result(action_details)
            
            action = {
                "name": action_name,
                "is_internal": is_internal,
                "is_factory": is_factory,
                "parameters": parameters,
                "result": result_type
            }
            
            actions.append(action)
        
        return actions
    
    def _extract_validations(self, content: str) -> List[Dict]:
        """
        Extract validation definitions from the behavior definition.
        
        Validations are defined as:
        - validation ValidationName on save { field Field1, Field2; }
        - validation ValidationName on save { create; update; }
        
        Args:
            content: The behavior definition file content
            
        Returns:
            List of dictionaries containing validation details
        """
        validations = []
        
        # Pattern to match validation definitions
        # validation ValidationName on save|modify { ... }
        validation_pattern = r'validation\s+([A-Za-z0-9_]+)\s+on\s+(save|modify)([^}]*)\}'
        
        matches = re.finditer(validation_pattern, content, re.IGNORECASE)
        
        for match in matches:
            validation_name = match.group(1).strip()
            trigger = match.group(2).strip().lower()
            validation_body = match.group(3).strip() if match.group(3) else ""
            
            # Extract fields or operations from the validation body
            fields = self._extract_validation_fields(validation_body)
            operations = self._extract_validation_operations(validation_body)
            
            validation = {
                "name": validation_name,
                "trigger": trigger,
                "fields": fields,
                "operations": operations
            }
            
            validations.append(validation)
        
        return validations
    
    def _extract_determinations(self, content: str) -> List[Dict]:
        """
        Extract determination definitions from the behavior definition.
        
        Determinations are defined as:
        - determination DeterminationName on save { field Field1; }
        - determination DeterminationName on modify { create; }
        
        Args:
            content: The behavior definition file content
            
        Returns:
            List of dictionaries containing determination details
        """
        determinations = []
        
        # Pattern to match determination definitions
        # determination DeterminationName on save|modify { ... }
        determination_pattern = r'determination\s+([A-Za-z0-9_]+)\s+on\s+(save|modify)([^}]*)\}'
        
        matches = re.finditer(determination_pattern, content, re.IGNORECASE)
        
        for match in matches:
            determination_name = match.group(1).strip()
            trigger = match.group(2).strip().lower()
            determination_body = match.group(3).strip() if match.group(3) else ""
            
            # Extract fields or operations from the determination body
            fields = self._extract_validation_fields(determination_body)
            operations = self._extract_validation_operations(determination_body)
            
            determination = {
                "name": determination_name,
                "trigger": trigger,
                "fields": fields,
                "operations": operations
            }
            
            determinations.append(determination)
        
        return determinations
    
    def _extract_features(self, content: str) -> List[str]:
        """
        Extract enabled features from the behavior definition.
        
        Common features:
        - draft: use draft;
        - etag: etag master LocalLastChangedAt; or use etag;
        - lock: lock master;
        - authorization: authorization master ( instance );
        - numbering: numbering managed;
        - strict: strict ( 2 );
        
        Args:
            content: The behavior definition file content
            
        Returns:
            List of feature names
        """
        features = []
        content_lower = content.lower()
        
        # Check for draft
        if 'use draft' in content_lower or 'with draft' in content_lower:
            features.append("draft")
        
        # Check for etag (both "etag master" and "use etag")
        if re.search(r'etag\s+master', content_lower) or 'use etag' in content_lower:
            features.append("etag")
        
        # Check for lock
        if re.search(r'lock\s+master', content_lower):
            features.append("lock")
        
        # Check for authorization
        if re.search(r'authorization\s+master', content_lower):
            features.append("authorization")
        
        # Check for numbering
        if re.search(r'numbering\s+managed', content_lower):
            features.append("numbering")
        
        # Check for strict mode
        if re.search(r'strict\s*\(', content_lower):
            features.append("strict")
        
        # Check for persistent table
        if 'persistent table' in content_lower:
            features.append("persistent_table")
        
        # Check for early numbering
        if 'early numbering' in content_lower:
            features.append("early_numbering")
        
        # Check for late numbering
        if 'late numbering' in content_lower:
            features.append("late_numbering")
        
        # Check for side effects
        if 'side effects' in content_lower:
            features.append("side_effects")
        
        return features
    
    def _parse_action_parameters(self, action_details: str) -> Optional[str]:
        """
        Parse parameters from action details.
        
        Args:
            action_details: The action details string
            
        Returns:
            Parameter specification or None
        """
        # Look for "parameter" keyword
        param_match = re.search(r'parameter\s+([A-Za-z0-9_$]+)', action_details, re.IGNORECASE)
        if param_match:
            return param_match.group(1).strip()
        return None
    
    def _parse_action_result(self, action_details: str) -> Optional[str]:
        """
        Parse result type from action details.
        
        Args:
            action_details: The action details string
            
        Returns:
            Result type specification or None
        """
        # Look for "result" keyword
        result_match = re.search(r'result\s+\[([^\]]+)\]', action_details, re.IGNORECASE)
        if result_match:
            return result_match.group(1).strip()
        return None
    
    def _extract_validation_fields(self, validation_body: str) -> List[str]:
        """
        Extract field names from validation/determination body.
        
        Args:
            validation_body: The validation body content
            
        Returns:
            List of field names
        """
        fields = []
        
        # Look for "field FieldName" or "field Field1, Field2, Field3" patterns
        field_pattern = r'field\s+([A-Za-z0-9_,\s]+)[;]'
        matches = re.finditer(field_pattern, validation_body, re.IGNORECASE)
        
        for match in matches:
            field_list = match.group(1).strip()
            # Split by comma to handle multiple fields
            for field in field_list.split(','):
                field = field.strip()
                if field:
                    fields.append(field)
        
        return fields
    
    def _extract_validation_operations(self, validation_body: str) -> List[str]:
        """
        Extract operations from validation/determination body.
        
        Operations can be: create, update, delete
        
        Args:
            validation_body: The validation body content
            
        Returns:
            List of operation names
        """
        operations = []
        validation_lower = validation_body.lower()
        
        if 'create' in validation_lower:
            operations.append("create")
        if 'update' in validation_lower:
            operations.append("update")
        if 'delete' in validation_lower:
            operations.append("delete")
        
        return operations
