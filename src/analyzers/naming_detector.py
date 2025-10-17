"""
Naming Convention Detector for SAP RAP Pattern Analysis

This module provides functionality to detect and analyze naming conventions
across SAP RAP projects, including entity prefixes, view naming patterns,
field naming patterns, and consistency scoring.
"""

import re
from typing import Dict, List, Optional
from collections import Counter, defaultdict
import logging

logger = logging.getLogger(__name__)


class NamingConventionDetector:
    """Detector for naming conventions in SAP RAP projects."""
    
    def __init__(self):
        """Initialize the Naming Convention Detector."""
        self.logger = logger
    
    def detect_patterns(self, files: List[Dict]) -> Dict:
        """
        Detect naming convention patterns across multiple files.
        
        Analyzes entity names, view types, field names, and other identifiers
        to determine the naming conventions used in the project.
        
        Args:
            files: List of dictionaries containing file analysis results.
                   Each dict should have keys like 'entity_name', 'view_type',
                   'fields', 'file_path', etc.
                   
        Returns:
            Dictionary containing:
                - entity_prefix: Detected entity prefix pattern
                - view_naming: Detected view naming convention
                - field_naming: Detected field naming convention
                - consistency_score: Overall consistency score (0.0 to 1.0)
                - entity_patterns: Detailed entity naming patterns
                - field_patterns: Detailed field naming patterns
                - recommendations: List of recommendations for improvement
        """
        result = {
            "entity_prefix": "unknown",
            "view_naming": "unknown",
            "field_naming": "unknown",
            "consistency_score": 0.0,
            "entity_patterns": {},
            "field_patterns": {},
            "recommendations": []
        }
        
        if not files:
            result["recommendations"].append("No files provided for analysis")
            return result
        
        try:
            # Detect entity prefix patterns
            entity_patterns = self._detect_entity_prefix_patterns(files)
            
            # Detect view naming conventions
            view_naming = self._detect_view_naming_convention(files)
            
            # Detect field naming conventions
            field_patterns = self._detect_field_naming_patterns(files)
            
            # Calculate consistency score
            consistency_score = self._calculate_consistency_score(
                entity_patterns, view_naming, field_patterns, files
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                entity_patterns, view_naming, field_patterns, consistency_score
            )
            
            result.update({
                "entity_prefix": entity_patterns.get("dominant_pattern", "unknown"),
                "view_naming": view_naming.get("convention", "unknown"),
                "field_naming": field_patterns.get("dominant_pattern", "unknown"),
                "consistency_score": consistency_score,
                "entity_patterns": entity_patterns,
                "field_patterns": field_patterns,
                "view_naming_details": view_naming,
                "recommendations": recommendations
            })
            
        except Exception as e:
            self.logger.error(f"Error detecting naming patterns: {str(e)}")
            result["error"] = str(e)
        
        return result
    
    def _detect_entity_prefix_patterns(self, files: List[Dict]) -> Dict:
        """
        Detect entity prefix patterns from file analysis results.
        
        Common patterns:
        - SAP standard: I_*, C_*, P_*
        - Custom Z: ZI_*, ZC_*, ZP_*
        - Namespace: /NAMESPACE/I_*, /NAMESPACE/C_*
        - Custom without Z: Custom_*, MY_*
        
        Args:
            files: List of file analysis results
            
        Returns:
            Dictionary with pattern statistics and dominant pattern
        """
        entity_names = []
        
        # Extract entity names from files
        for file_data in files:
            entity_name = file_data.get("entity_name")
            if entity_name:
                entity_names.append(entity_name)
        
        if not entity_names:
            return {
                "dominant_pattern": "unknown",
                "patterns": {},
                "total_entities": 0
            }
        
        # Classify each entity name
        pattern_counts = Counter()
        pattern_examples = defaultdict(list)
        prefix_counts = Counter()
        
        for entity_name in entity_names:
            pattern = self._classify_entity_pattern(entity_name)
            pattern_counts[pattern] += 1
            pattern_examples[pattern].append(entity_name)
            
            # Extract prefix (first part before underscore or slash)
            prefix = self._extract_entity_prefix(entity_name)
            if prefix:
                prefix_counts[prefix] += 1
        
        # Determine dominant pattern
        dominant_pattern = pattern_counts.most_common(1)[0][0] if pattern_counts else "unknown"
        
        # Calculate pattern distribution
        total = len(entity_names)
        pattern_distribution = {
            pattern: {
                "count": count,
                "percentage": round((count / total) * 100, 2),
                "examples": pattern_examples[pattern][:5]  # Limit examples
            }
            for pattern, count in pattern_counts.items()
        }
        
        # Get most common prefixes
        top_prefixes = dict(prefix_counts.most_common(10))
        
        return {
            "dominant_pattern": dominant_pattern,
            "patterns": pattern_distribution,
            "total_entities": total,
            "common_prefixes": top_prefixes,
            "consistency": round(pattern_counts.most_common(1)[0][1] / total, 2) if pattern_counts else 0.0
        }
    
    def _detect_view_naming_convention(self, files: List[Dict]) -> Dict:
        """
        Detect view naming conventions based on view types and entity names.
        
        Conventions:
        - Interface views: I_* or ZI_*
        - Consumption views: C_* or ZC_*
        - Projection views: P_* or ZP_*
        - Mixed or inconsistent
        
        Args:
            files: List of file analysis results
            
        Returns:
            Dictionary with convention details
        """
        view_types = defaultdict(list)
        naming_matches = defaultdict(int)
        
        for file_data in files:
            entity_name = file_data.get("entity_name")
            view_type = file_data.get("view_type")
            
            if not entity_name or not view_type:
                continue
            
            view_types[view_type].append(entity_name)
            
            # Check if naming matches view type
            entity_upper = entity_name.upper()
            
            if view_type == "basic" or view_type == "composite":
                if "I_" in entity_upper or entity_upper.startswith("I_"):
                    naming_matches["interface_correct"] += 1
                else:
                    naming_matches["interface_incorrect"] += 1
            
            elif view_type == "consumption":
                if "C_" in entity_upper or entity_upper.startswith("C_"):
                    naming_matches["consumption_correct"] += 1
                else:
                    naming_matches["consumption_incorrect"] += 1
        
        # Determine convention
        total_views = len(files)
        correct_matches = naming_matches.get("interface_correct", 0) + naming_matches.get("consumption_correct", 0)
        
        if total_views == 0:
            convention = "unknown"
            consistency = 0.0
        else:
            consistency = round(correct_matches / total_views, 2)
            
            if consistency >= 0.9:
                convention = "strict_sap_standard"
            elif consistency >= 0.7:
                convention = "mostly_sap_standard"
            elif consistency >= 0.5:
                convention = "mixed"
            else:
                convention = "custom"
        
        return {
            "convention": convention,
            "consistency": consistency,
            "view_type_distribution": {
                vtype: len(entities) for vtype, entities in view_types.items()
            },
            "naming_matches": dict(naming_matches),
            "total_views": total_views
        }
    
    def _detect_field_naming_patterns(self, files: List[Dict]) -> Dict:
        """
        Detect field naming patterns from file analysis results.
        
        Common patterns:
        - PascalCase: TravelID, CustomerName
        - camelCase: travelId, customerName
        - snake_case: travel_id, customer_name
        - UPPER_CASE: TRAVEL_ID, CUSTOMER_NAME
        - Mixed or inconsistent
        
        Args:
            files: List of file analysis results
            
        Returns:
            Dictionary with field naming pattern statistics
        """
        all_fields = []
        
        # Extract field names from files
        for file_data in files:
            fields = file_data.get("fields", [])
            for field in fields:
                field_name = field.get("name") or field.get("alias")
                if field_name and not field.get("is_association", False):
                    # Skip association fields (starting with _)
                    if not field_name.startswith("_"):
                        all_fields.append(field_name)
        
        if not all_fields:
            return {
                "dominant_pattern": "unknown",
                "patterns": {},
                "total_fields": 0
            }
        
        # Classify each field name
        pattern_counts = Counter()
        pattern_examples = defaultdict(list)
        
        for field_name in all_fields:
            pattern = self._classify_field_pattern(field_name)
            pattern_counts[pattern] += 1
            if len(pattern_examples[pattern]) < 5:  # Limit examples
                pattern_examples[pattern].append(field_name)
        
        # Determine dominant pattern
        dominant_pattern = pattern_counts.most_common(1)[0][0] if pattern_counts else "unknown"
        
        # Calculate pattern distribution
        total = len(all_fields)
        pattern_distribution = {
            pattern: {
                "count": count,
                "percentage": round((count / total) * 100, 2),
                "examples": pattern_examples[pattern]
            }
            for pattern, count in pattern_counts.items()
        }
        
        return {
            "dominant_pattern": dominant_pattern,
            "patterns": pattern_distribution,
            "total_fields": total,
            "consistency": round(pattern_counts.most_common(1)[0][1] / total, 2) if pattern_counts else 0.0
        }
    
    def _calculate_consistency_score(
        self,
        entity_patterns: Dict,
        view_naming: Dict,
        field_patterns: Dict,
        files: List[Dict]
    ) -> float:
        """
        Calculate overall consistency score based on all naming patterns.
        
        The score is a weighted average of:
        - Entity prefix consistency (40%)
        - View naming consistency (30%)
        - Field naming consistency (30%)
        
        Args:
            entity_patterns: Entity pattern analysis results
            view_naming: View naming analysis results
            field_patterns: Field pattern analysis results
            files: Original file list for context
            
        Returns:
            Consistency score between 0.0 and 1.0
        """
        # Get individual consistency scores
        entity_consistency = entity_patterns.get("consistency", 0.0)
        view_consistency = view_naming.get("consistency", 0.0)
        field_consistency = field_patterns.get("consistency", 0.0)
        
        # Calculate weighted average
        weights = {
            "entity": 0.4,
            "view": 0.3,
            "field": 0.3
        }
        
        consistency_score = (
            entity_consistency * weights["entity"] +
            view_consistency * weights["view"] +
            field_consistency * weights["field"]
        )
        
        return round(consistency_score, 2)
    
    def _generate_recommendations(
        self,
        entity_patterns: Dict,
        view_naming: Dict,
        field_patterns: Dict,
        consistency_score: float
    ) -> List[str]:
        """
        Generate recommendations for improving naming consistency.
        
        Args:
            entity_patterns: Entity pattern analysis results
            view_naming: View naming analysis results
            field_patterns: Field pattern analysis results
            consistency_score: Overall consistency score
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Overall consistency recommendations
        if consistency_score >= 0.9:
            recommendations.append("Excellent naming consistency! Keep following the established patterns.")
        elif consistency_score >= 0.7:
            recommendations.append("Good naming consistency overall, but there's room for improvement.")
        elif consistency_score >= 0.5:
            recommendations.append("Moderate naming consistency. Consider standardizing naming conventions.")
        else:
            recommendations.append("Low naming consistency. Strongly recommend establishing and enforcing naming standards.")
        
        # Entity prefix recommendations
        entity_consistency = entity_patterns.get("consistency", 0.0)
        if entity_consistency < 0.8:
            dominant = entity_patterns.get("dominant_pattern", "unknown")
            recommendations.append(
                f"Entity naming is inconsistent. Consider standardizing on '{dominant}' pattern for all entities."
            )
            
            # Check for mixed patterns
            patterns = entity_patterns.get("patterns", {})
            if len(patterns) > 2:
                recommendations.append(
                    f"Multiple entity naming patterns detected ({len(patterns)}). "
                    "Consolidate to 1-2 patterns for better consistency."
                )
        
        # View naming recommendations
        view_convention = view_naming.get("convention", "unknown")
        view_consistency = view_naming.get("consistency", 0.0)
        
        if view_consistency < 0.8:
            if view_convention == "custom":
                recommendations.append(
                    "View naming doesn't follow SAP standard conventions (I_* for interface, C_* for consumption). "
                    "Consider adopting SAP naming standards for better clarity."
                )
            else:
                recommendations.append(
                    "View naming is inconsistent with view types. "
                    "Ensure interface views use I_* prefix and consumption views use C_* prefix."
                )
        
        # Field naming recommendations
        field_consistency = field_patterns.get("consistency", 0.0)
        if field_consistency < 0.8:
            dominant_field = field_patterns.get("dominant_pattern", "unknown")
            recommendations.append(
                f"Field naming is inconsistent. Standardize on '{dominant_field}' pattern for all fields."
            )
            
            # Check for mixed case patterns
            patterns = field_patterns.get("patterns", {})
            if "PascalCase" in patterns and "camelCase" in patterns:
                recommendations.append(
                    "Mixed PascalCase and camelCase detected. Choose one convention and apply consistently."
                )
            if "snake_case" in patterns and ("PascalCase" in patterns or "camelCase" in patterns):
                recommendations.append(
                    "Mixed snake_case and camelCase/PascalCase detected. "
                    "SAP RAP typically uses PascalCase for CDS fields."
                )
        
        # Best practice recommendations
        if consistency_score >= 0.7:
            recommendations.append(
                "Document your naming conventions in a team style guide for new developers."
            )
        
        return recommendations
    
    def _classify_entity_pattern(self, entity_name: str) -> str:
        """
        Classify an entity name into a naming pattern category.
        
        Args:
            entity_name: The entity name to classify
            
        Returns:
            Pattern classification string
        """
        entity_upper = entity_name.upper()
        
        # Check for namespace pattern
        if entity_name.startswith('/'):
            if '/I_' in entity_upper:
                return "namespace_interface"
            elif '/C_' in entity_upper:
                return "namespace_consumption"
            else:
                return "namespace_other"
        
        # Check for custom Z patterns
        if entity_upper.startswith('ZI_'):
            return "custom_z_interface"
        elif entity_upper.startswith('ZC_'):
            return "custom_z_consumption"
        elif entity_upper.startswith('ZP_'):
            return "custom_z_projection"
        elif entity_upper.startswith('Z'):
            return "custom_z_other"
        
        # Check for SAP standard patterns
        if entity_upper.startswith('I_'):
            return "sap_interface"
        elif entity_upper.startswith('C_'):
            return "sap_consumption"
        elif entity_upper.startswith('P_'):
            return "sap_projection"
        
        # Other patterns
        return "other"
    
    def _extract_entity_prefix(self, entity_name: str) -> Optional[str]:
        """
        Extract the prefix from an entity name.
        
        Args:
            entity_name: The entity name
            
        Returns:
            The prefix or None
        """
        # Handle namespace
        if entity_name.startswith('/'):
            # Extract namespace and prefix: /NAMESPACE/PREFIX_
            match = re.match(r'(/[^/]+/[A-Z]+_)', entity_name)
            if match:
                return match.group(1)
        
        # Extract prefix before first underscore
        match = re.match(r'^([A-Z]+_)', entity_name.upper())
        if match:
            return match.group(1)
        
        return None
    
    def _classify_field_pattern(self, field_name: str) -> str:
        """
        Classify a field name into a naming pattern category.
        
        Args:
            field_name: The field name to classify
            
        Returns:
            Pattern classification string
        """
        # Check for UPPER_CASE
        if field_name.isupper() and '_' in field_name:
            return "UPPER_CASE"
        
        # Check for snake_case
        if field_name.islower() and '_' in field_name:
            return "snake_case"
        
        # Check for PascalCase (starts with uppercase)
        if field_name[0].isupper() and not '_' in field_name:
            # Check if it has mixed case
            if any(c.islower() for c in field_name):
                return "PascalCase"
            else:
                return "UPPERCASE"
        
        # Check for camelCase (starts with lowercase)
        if field_name[0].islower() and not '_' in field_name:
            # Check if it has mixed case
            if any(c.isupper() for c in field_name):
                return "camelCase"
            else:
                return "lowercase"
        
        # Mixed or other
        if '_' in field_name and any(c.isupper() for c in field_name):
            return "Mixed_Case"
        
        return "other"
