"""
CDS View Generator for SAP RAP Pattern Analyzer.

This module provides functionality to generate CDS (Core Data Services) views
based on table designs, following SAP RAP best practices and naming conventions.
"""

import re
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CDSField:
    """Represents a field in a CDS view."""
    source_name: str
    cds_name: str
    data_type: Optional[str] = None
    is_key: bool = False
    description: str = ""
    ui_hidden: bool = False
    search_default_element: bool = False
    value_help_definition: Optional[Dict] = None


@dataclass
class CDSAssociation:
    """Represents an association in a CDS view."""
    alias: str
    target_entity: str
    cardinality: str = "0..1"
    source_field: str = ""
    target_field: str = ""
    description: str = ""


@dataclass
class CDSView:
    """Represents a complete CDS view definition."""
    view_name: str
    view_type: str  # "interface" or "consumption"
    code: str
    annotations: List[Dict]
    associations: List[CDSAssociation]
    dependencies: List[str]
    description: str = ""


class CDSViewGenerator:
    """
    Generates CDS views (Interface and Consumption) based on table designs,
    following SAP RAP patterns and best practices.
    """

    def __init__(self, patterns: Optional[Dict] = None, templates: Optional[Dict] = None):
        """
        Initialize the CDS View Generator.
        
        Args:
            patterns: Optional dictionary of analyzed patterns for reference
            templates: Optional dictionary of template strings (if not using TemplateManager)
        """
        self.patterns = patterns or {}
        self.templates = templates or {}
        
        # Import TemplateManager if available
        try:
            from .template_manager import TemplateManager
            self.template_manager = TemplateManager()
            logger.info("TemplateManager initialized successfully")
        except Exception as e:
            logger.warning(f"Could not initialize TemplateManager: {e}")
            self.template_manager = None

    def generate_interface_view(
        self,
        table_design: Dict,
        naming_prefix: str = "ZI",
        include_associations: bool = True,
        associations: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Generate an Interface view (ZI_*) from a table design.
        
        Interface views provide a direct projection on database tables
        with basic annotations and associations.
        
        Args:
            table_design: Table design dictionary from TableDesigner
            naming_prefix: Prefix for view name (default: ZI)
            include_associations: Whether to include associations (default: True)
            associations: Optional list of association dictionaries to include
            
        Returns:
            Dictionary containing view information
        """
        logger.info(f"Generating interface view for table: {table_design.get('table_name', 'Unknown')}")
        
        try:
            # Generate view name
            table_name = table_design.get("table_name", "")
            view_name = self._generate_view_name(table_name, naming_prefix)
            
            # Convert table fields to CDS fields
            cds_fields = self._convert_table_fields_to_cds(
                table_design.get("fields", [])
            )
            
            # Extract associations from relationships or use provided associations
            if include_associations:
                if associations:
                    # Convert provided associations to CDSAssociation objects
                    associations_list = [self._dict_to_association(a) for a in associations]
                else:
                    # Extract from table design relationships
                    associations_list = self._extract_associations(
                        table_design.get("relationships", [])
                    )
            else:
                associations_list = []
            
            # Prepare context for template rendering
            context = {
                "entity": {
                    "view_name": view_name,
                    "table_name": table_name,
                    "description": table_design.get("description", ""),
                    "fields": [self._field_to_dict(f) for f in cds_fields],
                    "associations": [self._association_to_dict(a) for a in associations_list]
                }
            }
            
            # Generate code using template
            code = self._render_interface_view_template(context)
            
            # Prepare annotations
            annotations = [
                {"name": "AccessControl.authorizationCheck", "value": "#CHECK"},
                {"name": "EndUserText.label", "value": table_design.get("description", "")}
            ]
            
            result = {
                "view_name": view_name,
                "view_type": "interface",
                "code": code,
                "annotations": annotations,
                "associations": [self._association_to_dict(a) for a in associations_list],
                "dependencies": [table_name] + [a.target_entity for a in associations_list]
            }
            
            logger.info(f"Successfully generated interface view: {view_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating interface view: {str(e)}")
            raise

    def generate_consumption_view(
        self,
        interface_view: Dict,
        ui_requirements: Optional[Dict] = None,
        naming_prefix: str = "ZC",
        include_ui_annotations: bool = True,
        include_value_help: bool = True
    ) -> Dict:
        """
        Generate a Consumption view (ZC_*) with UI annotations.
        
        Consumption views are projections on interface views with
        UI annotations for Fiori Elements applications.
        
        Args:
            interface_view: Interface view dictionary from generate_interface_view
            ui_requirements: Optional UI requirements and annotations
            naming_prefix: Prefix for view name (default: ZC)
            include_ui_annotations: Whether to include UI annotations (default: True)
            include_value_help: Whether to include value help definitions (default: True)
            
        Returns:
            Dictionary containing view information
        """
        logger.info(f"Generating consumption view for: {interface_view.get('view_name', 'Unknown')}")
        
        try:
            # Generate consumption view name
            interface_name = interface_view.get("view_name", "")
            view_name = interface_name.replace("ZI_", f"{naming_prefix}_")
            
            # Parse interface view code to extract fields
            cds_fields = self._parse_fields_from_interface(interface_view)
            
            # Add UI annotations to fields
            cds_fields = self._add_ui_annotations_to_fields(
                cds_fields,
                ui_requirements or {}
            )
            
            # Extract associations
            associations = interface_view.get("associations", [])
            
            # Prepare context for template rendering
            context = {
                "entity": {
                    "view_name": view_name,
                    "interface_view": interface_name,
                    "description": interface_view.get("annotations", [{}])[1].get("value", ""),
                    "fields": [self._field_to_dict(f) for f in cds_fields],
                    "associations": associations,
                    "search_enabled": ui_requirements.get("search_enabled", True) if ui_requirements else True
                }
            }
            
            # Generate code using template
            code = self._render_consumption_view_template(context)
            
            # Prepare annotations
            annotations = [
                {"name": "AccessControl.authorizationCheck", "value": "#CHECK"},
                {"name": "EndUserText.label", "value": context["entity"]["description"]},
                {"name": "Metadata.allowExtensions", "value": "true"}
            ]
            
            if context["entity"]["search_enabled"]:
                annotations.append({"name": "Search.searchable", "value": "true"})
            
            # Add UI annotations
            ui_annotations = self._generate_ui_annotations(cds_fields, ui_requirements or {})
            annotations.extend(ui_annotations)
            
            result = {
                "view_name": view_name,
                "view_type": "consumption",
                "code": code,
                "annotations": annotations,
                "associations": associations,
                "dependencies": [interface_name],
                "ui_annotations": ui_annotations
            }
            
            logger.info(f"Successfully generated consumption view: {view_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating consumption view: {str(e)}")
            raise

    def add_associations(
        self,
        view_code: str,
        relationships: List[Dict]
    ) -> str:
        """
        Add associations to an existing CDS view code.
        
        Args:
            view_code: Existing CDS view code
            relationships: List of relationship dictionaries
            
        Returns:
            Updated CDS view code with associations
        """
        logger.debug(f"Adding {len(relationships)} associations to view")
        
        if not relationships:
            return view_code
        
        try:
            # Find the position to insert associations (after "as select from" line)
            select_pattern = r'(as select from \w+)'
            match = re.search(select_pattern, view_code)
            
            if not match:
                logger.warning("Could not find 'as select from' pattern in view code")
                return view_code
            
            insert_pos = match.end()
            
            # Generate association code
            association_lines = []
            for rel in relationships:
                assoc = self._relationship_to_association(rel)
                assoc_code = self._format_association_code(assoc)
                association_lines.append(assoc_code)
            
            # Insert associations
            before = view_code[:insert_pos]
            after = view_code[insert_pos:]
            
            associations_block = "\n" + "\n".join(association_lines)
            updated_code = before + associations_block + after
            
            # Also add association references in the field list
            updated_code = self._add_association_references(updated_code, relationships)
            
            logger.debug("Successfully added associations to view")
            return updated_code
            
        except Exception as e:
            logger.error(f"Error adding associations: {str(e)}")
            return view_code

    def add_value_help(
        self,
        view_code: str,
        field: Dict,
        value_help_config: Optional[Dict] = None
    ) -> str:
        """
        Add value help annotation to a field in CDS view code.
        
        Args:
            view_code: Existing CDS view code
            field: Field dictionary with name and properties
            value_help_config: Optional value help configuration
            
        Returns:
            Updated CDS view code with value help annotation
        """
        field_name = field.get("cds_name") or field.get("field_name", "")
        logger.debug(f"Adding value help for field: {field_name}")
        
        if not field_name:
            logger.warning("Field name not provided for value help")
            return view_code
        
        try:
            # Generate value help annotation
            value_help_annotation = self._generate_value_help_annotation(
                field,
                value_help_config
            )
            
            if not value_help_annotation:
                return view_code
            
            # Find the field definition in the code
            field_pattern = rf'(\s+)(key\s+)?({field_name})'
            match = re.search(field_pattern, view_code, re.IGNORECASE)
            
            if not match:
                logger.warning(f"Could not find field '{field_name}' in view code")
                return view_code
            
            # Insert annotation before the field
            insert_pos = match.start()
            indent = match.group(1)
            
            annotation_line = f"{indent}{value_help_annotation}\n"
            
            updated_code = view_code[:insert_pos] + annotation_line + view_code[insert_pos:]
            
            logger.debug(f"Successfully added value help for field: {field_name}")
            return updated_code
            
        except Exception as e:
            logger.error(f"Error adding value help: {str(e)}")
            return view_code

    def _generate_view_name(self, table_name: str, prefix: str) -> str:
        """Generate CDS view name from table name."""
        # Remove Z_ or Y_ prefix from table name
        clean_name = re.sub(r'^[ZY]_', '', table_name)
        
        # Generate view name with new prefix
        view_name = f"{prefix}_{clean_name}"
        
        logger.debug(f"Generated view name: {table_name} -> {view_name}")
        return view_name

    def _convert_table_fields_to_cds(self, table_fields: List) -> List[CDSField]:
        """Convert table fields to CDS fields."""
        cds_fields = []
        
        for field in table_fields:
            # Handle both dict and object types
            if hasattr(field, '__dict__'):
                field_dict = field.__dict__
            else:
                field_dict = field
            
            field_name = field_dict.get("field_name", "")
            
            # Convert field name to CamelCase for CDS
            cds_name = self._to_camel_case(field_name)
            
            cds_field = CDSField(
                source_name=field_name.lower(),
                cds_name=cds_name,
                data_type=field_dict.get("data_type"),
                is_key=field_dict.get("is_key", False),
                description=field_dict.get("description", ""),
                search_default_element=field_dict.get("is_key", False)
            )
            
            cds_fields.append(cds_field)
        
        return cds_fields

    def _to_camel_case(self, snake_str: str) -> str:
        """Convert snake_case to CamelCase."""
        components = snake_str.split('_')
        return ''.join(x.title() for x in components)

    def _extract_associations(self, relationships: List[Dict]) -> List[CDSAssociation]:
        """Extract associations from table relationships."""
        associations = []
        
        for rel in relationships:
            assoc = self._relationship_to_association(rel)
            associations.append(assoc)
        
        return associations

    def _relationship_to_association(self, relationship: Dict) -> CDSAssociation:
        """Convert a relationship dictionary to a CDSAssociation."""
        target_table = relationship.get("target_table", "")
        
        # Generate association alias
        alias = f"_{self._to_camel_case(target_table.replace('Z_', '').replace('Y_', ''))}"
        
        # Generate target entity name (assume ZI_ prefix)
        target_entity = f"ZI_{target_table.replace('Z_', '').replace('Y_', '')}"
        
        return CDSAssociation(
            alias=alias,
            target_entity=target_entity,
            cardinality=relationship.get("cardinality", "0..1"),
            source_field="",  # Will be inferred
            target_field="",  # Will be inferred
            description=relationship.get("description", "")
        )

    def _dict_to_association(self, assoc_dict: Dict) -> CDSAssociation:
        """Convert an association dictionary to a CDSAssociation object."""
        # Handle both formats: with 'name' or 'alias'
        alias = assoc_dict.get("alias") or assoc_dict.get("name", "")
        target = assoc_dict.get("target") or assoc_dict.get("target_entity", "")
        
        # If alias doesn't start with underscore, add it
        if alias and not alias.startswith("_"):
            alias = f"_{alias}"
        
        return CDSAssociation(
            alias=alias,
            target_entity=target,
            cardinality=assoc_dict.get("cardinality", "0..1"),
            source_field=assoc_dict.get("source_field", ""),
            target_field=assoc_dict.get("target_field", ""),
            description=assoc_dict.get("description", "")
        )

    def _field_to_dict(self, field: CDSField) -> Dict:
        """Convert CDSField to dictionary for template rendering."""
        return {
            "source_name": field.source_name,
            "cds_name": field.cds_name,
            "data_type": field.data_type,
            "is_key": field.is_key,
            "description": field.description,
            "ui_hidden": field.ui_hidden,
            "search_default_element": field.search_default_element
        }

    def _association_to_dict(self, assoc: CDSAssociation) -> Dict:
        """Convert CDSAssociation to dictionary for template rendering."""
        return {
            "alias": assoc.alias,
            "target_entity": assoc.target_entity,
            "cardinality": assoc.cardinality,
            "source_field": assoc.source_field,
            "target_field": assoc.target_field,
            "description": assoc.description
        }

    def _render_interface_view_template(self, context: Dict) -> str:
        """Render interface view template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("interface_view.cds", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")
        
        # Fallback: generate code manually
        return self._generate_interface_view_code_fallback(context)

    def _render_consumption_view_template(self, context: Dict) -> str:
        """Render consumption view template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("consumption_view.cds", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")
        
        # Fallback: generate code manually
        return self._generate_consumption_view_code_fallback(context)

    def _generate_interface_view_code_fallback(self, context: Dict) -> str:
        """Generate interface view code without template."""
        entity = context["entity"]
        lines = []
        
        lines.append("@AccessControl.authorizationCheck: #CHECK")
        lines.append(f"@EndUserText.label: '{entity['description']}'")
        lines.append(f"define root view entity {entity['view_name']}")
        lines.append(f"  as select from {entity['table_name']}")
        
        # Add associations
        if entity.get("associations"):
            for assoc in entity["associations"]:
                lines.append(f"  association [{assoc['cardinality']}] to {assoc['target_entity']} as {assoc['alias']}")
                if assoc.get("source_field") and assoc.get("target_field"):
                    lines.append(f"    on $projection.{assoc['source_field']} = {assoc['alias']}.{assoc['target_field']}")
        
        lines.append("{")
        
        # Add fields
        for field in entity["fields"]:
            key_marker = "key " if field["is_key"] else ""
            comment = f" // {field['description']}" if field.get("description") else ""
            lines.append(f"  {key_marker}{field['source_name']} as {field['cds_name']},{comment}")
        
        # Add association references
        if entity.get("associations"):
            lines.append("")
            lines.append("  // Associations")
            for assoc in entity["associations"]:
                lines.append(f"  {assoc['alias']}")
        
        lines.append("}")
        lines.append("")
        
        return "\n".join(lines)

    def _generate_consumption_view_code_fallback(self, context: Dict) -> str:
        """Generate consumption view code without template."""
        entity = context["entity"]
        lines = []
        
        lines.append("@AccessControl.authorizationCheck: #CHECK")
        lines.append(f"@EndUserText.label: '{entity['description']}'")
        lines.append("@Metadata.allowExtensions: true")
        
        if entity.get("search_enabled"):
            lines.append("@Search.searchable: true")
        
        lines.append(f"define root view entity {entity['view_name']}")
        lines.append(f"  as projection on {entity['interface_view']}")
        lines.append("{")
        
        # Add fields
        for field in entity["fields"]:
            key_marker = "key " if field["is_key"] else ""
            annotations = []
            
            if field.get("ui_hidden"):
                annotations.append("@UI.hidden: true")
            if field.get("search_default_element"):
                annotations.append("@Search.defaultSearchElement: true")
            
            annotation_str = " ".join(annotations)
            if annotation_str:
                annotation_str = " " + annotation_str
            
            comment = f" // {field['description']}" if field.get("description") else ""
            lines.append(f"  {key_marker}{field['cds_name']}{annotation_str},{comment}")
        
        # Add association references
        if entity.get("associations"):
            lines.append("")
            lines.append("  // Associations")
            for assoc in entity["associations"]:
                lines.append(f"  {assoc['alias']}")
        
        lines.append("}")
        lines.append("")
        
        return "\n".join(lines)

    def _parse_fields_from_interface(self, interface_view: Dict) -> List[CDSField]:
        """Parse fields from interface view code."""
        code = interface_view.get("code", "")
        fields = []
        
        # Extract field definitions from code
        field_pattern = r'(key\s+)?(\w+)\s+as\s+(\w+)'
        matches = re.finditer(field_pattern, code)
        
        for match in matches:
            is_key = bool(match.group(1))
            source_name = match.group(2)
            cds_name = match.group(3)
            
            field = CDSField(
                source_name=source_name,
                cds_name=cds_name,
                is_key=is_key
            )
            fields.append(field)
        
        return fields

    def _add_ui_annotations_to_fields(
        self,
        fields: List[CDSField],
        ui_requirements: Dict
    ) -> List[CDSField]:
        """Add UI annotations to fields based on requirements."""
        # Hide technical fields
        technical_fields = ["Client", "CreatedBy", "CreatedAt", "LastChangedBy", "LastChangedAt", "LocalLastChangedAt"]
        
        for field in fields:
            if field.cds_name in technical_fields:
                field.ui_hidden = True
            
            # Mark key fields as search default
            if field.is_key and field.cds_name not in technical_fields:
                field.search_default_element = True
        
        return fields

    def _generate_ui_annotations(
        self,
        fields: List[CDSField],
        ui_requirements: Dict
    ) -> List[Dict]:
        """Generate UI annotations for consumption view."""
        annotations = []
        
        # Generate UI.headerInfo
        key_fields = [f for f in fields if f.is_key and not f.ui_hidden]
        if key_fields:
            header_info = {
                "name": "UI.headerInfo",
                "value": {
                    "typeName": ui_requirements.get("type_name", "Entry"),
                    "typeNamePlural": ui_requirements.get("type_name_plural", "Entries"),
                    "title": {
                        "type": "#STANDARD",
                        "value": key_fields[0].cds_name
                    }
                }
            }
            annotations.append(header_info)
        
        return annotations

    def _format_association_code(self, assoc: CDSAssociation) -> str:
        """Format association code for insertion."""
        code = f"  association [{assoc.cardinality}] to {assoc.target_entity} as {assoc.alias}"
        
        if assoc.source_field and assoc.target_field:
            code += f"\n    on $projection.{assoc.source_field} = {assoc.alias}.{assoc.target_field}"
        
        return code

    def _add_association_references(self, view_code: str, relationships: List[Dict]) -> str:
        """Add association references to field list."""
        # Find the closing brace of the field list
        closing_brace_pattern = r'(\n\})'
        match = re.search(closing_brace_pattern, view_code)
        
        if not match:
            return view_code
        
        insert_pos = match.start()
        
        # Generate association references
        assoc_lines = ["\n  \n  // Associations"]
        for rel in relationships:
            assoc = self._relationship_to_association(rel)
            assoc_lines.append(f"  {assoc.alias}")
        
        assoc_block = "\n".join(assoc_lines) + "\n"
        
        updated_code = view_code[:insert_pos] + assoc_block + view_code[insert_pos:]
        
        return updated_code

    def _generate_value_help_annotation(
        self,
        field: Dict,
        value_help_config: Optional[Dict]
    ) -> str:
        """Generate value help annotation for a field."""
        if not value_help_config:
            # Generate default value help based on field name
            field_name = field.get("cds_name", "")
            
            # Common value help patterns
            if "Code" in field_name or "Type" in field_name:
                return f"@Consumption.valueHelpDefinition: [{{ entity: {{ name: 'I_ValueHelp', element: '{field_name}' }} }}]"
        
        # Use provided configuration
        entity_name = value_help_config.get("entity", "")
        element_name = value_help_config.get("element", "")
        
        if entity_name and element_name:
            return f"@Consumption.valueHelpDefinition: [{{ entity: {{ name: '{entity_name}', element: '{element_name}' }} }}]"
        
        return ""
