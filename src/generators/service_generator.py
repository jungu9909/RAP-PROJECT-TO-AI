"""
Service Generator for SAP RAP Pattern Analyzer.

This module provides functionality to generate Service Definitions and
Service Bindings for SAP RAP applications, following best practices
and standard patterns.
"""

import re
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ServiceEntity:
    """Represents an entity exposed in a service."""
    view_name: str
    alias: Optional[str] = None
    description: str = ""


@dataclass
class ServiceDefinition:
    """Represents a complete service definition."""
    name: str
    code: str
    entities: List[ServiceEntity]
    associations: List[ServiceEntity]
    description: str = ""
    expose_associations: bool = True


@dataclass
class ServiceBinding:
    """Represents a service binding."""
    name: str
    code: str
    service_name: str
    binding_type: str  # odata_v2_ui, odata_v4_ui, odata_v2_web_api, odata_v4_web_api
    app_type: Optional[str] = None  # list_report, object_page, freestyle
    description: str = ""


class ServiceGenerator:
    """
    Generates Service Definitions and Bindings for SAP RAP applications,
    following best practices and standard patterns.
    """

    def __init__(self, patterns: Optional[Dict] = None, templates: Optional[Dict] = None):
        """
        Initialize the Service Generator.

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

    def generate_service_definition(
        self,
        cds_views: List[Dict],
        service_name: Optional[str] = None,
        expose_associations: bool = True,
        description: Optional[str] = None
    ) -> Dict:
        """
        Generate a Service Definition for exposing CDS views.

        Args:
            cds_views: List of CDS view dictionaries to expose
            service_name: Optional service name (auto-generated if not provided)
            expose_associations: Whether to expose associated entities
            description: Optional service description

        Returns:
            Dictionary containing service definition information
        """
        logger.info(f"Generating service definition for {len(cds_views)} CDS views")

        try:
            # Generate service name if not provided
            if not service_name:
                service_name = self._generate_service_name(cds_views)

            # Generate description if not provided
            if not description:
                description = self._generate_service_description(cds_views)

            # Process entities
            entities = self._process_entities(cds_views)

            # Extract associations
            associations = []
            if expose_associations:
                associations = self._extract_associations(cds_views)

            # Prepare context for template rendering
            context = {
                "service": {
                    "name": service_name,
                    "description": description,
                    "entities": [self._entity_to_dict(e) for e in entities],
                    "expose_associations": expose_associations,
                    "associations": [self._entity_to_dict(a) for a in associations]
                }
            }

            # Generate code using template
            code = self._render_service_definition_template(context)

            result = {
                "name": service_name,
                "code": code,
                "entities": [self._entity_to_dict(e) for e in entities],
                "associations": [self._entity_to_dict(a) for a in associations],
                "description": description,
                "expose_associations": expose_associations
            }

            logger.info(f"Successfully generated service definition: {service_name}")
            return result

        except Exception as e:
            logger.error(f"Error generating service definition: {str(e)}")
            raise

    def generate_service_binding(
        self,
        service_definition: Dict,
        binding_type: str = "odata_v4_ui",
        app_type: Optional[str] = "list_report",
        binding_name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Dict:
        """
        Generate a Service Binding for a service definition.

        Args:
            service_definition: Service definition dictionary from generate_service_definition
            binding_type: Type of binding (odata_v2_ui, odata_v4_ui, odata_v2_web_api, odata_v4_web_api)
            app_type: Fiori app type (list_report, object_page, freestyle, None for Web API)
            binding_name: Optional binding name (auto-generated if not provided)
            description: Optional binding description

        Returns:
            Dictionary containing service binding information
        """
        logger.info(f"Generating service binding for: {service_definition.get('name', 'Unknown')}")

        try:
            service_name = service_definition.get("name", "")

            # Generate binding name if not provided
            if not binding_name:
                binding_name = self._generate_binding_name(service_name, binding_type)

            # Generate description if not provided
            if not description:
                description = self._generate_binding_description(service_name, binding_type, app_type)

            # Validate binding type
            valid_types = ["odata_v2_ui", "odata_v4_ui", "odata_v2_web_api", "odata_v4_web_api"]
            if binding_type not in valid_types:
                raise ValueError(f"Invalid binding type: {binding_type}. Must be one of {valid_types}")

            # Validate app type
            if app_type:
                valid_app_types = ["list_report", "object_page", "freestyle"]
                if app_type not in valid_app_types:
                    raise ValueError(f"Invalid app type: {app_type}. Must be one of {valid_app_types}")

            # Determine if app_type should be included (only for UI bindings)
            include_app_type = binding_type in ["odata_v2_ui", "odata_v4_ui"] and app_type is not None

            # Prepare context for template rendering
            context = {
                "binding": {
                    "name": binding_name,
                    "description": description,
                    "service_name": service_name,
                    "type": binding_type,
                    "app_type": app_type if include_app_type else None
                }
            }

            # Generate code using template
            code = self._render_service_binding_template(context)

            result = {
                "name": binding_name,
                "code": code,
                "service_name": service_name,
                "binding_type": binding_type,
                "app_type": app_type if include_app_type else None,
                "description": description
            }

            logger.info(f"Successfully generated service binding: {binding_name}")
            return result

        except Exception as e:
            logger.error(f"Error generating service binding: {str(e)}")
            raise

    # Helper methods

    def _generate_service_name(self, cds_views: List[Dict]) -> str:
        """Generate service name from CDS views."""
        if not cds_views:
            return "Z_SERVICE"

        # Use the first view name as basis
        first_view = cds_views[0].get("view_name", "")

        # Extract base name (remove ZI_/ZC_ prefix)
        base_name = re.sub(r'^Z[IC]_', '', first_view)

        # Generate service name
        service_name = f"Z_UI_{base_name}_O4"

        logger.debug(f"Generated service name: {service_name}")
        return service_name

    def _generate_service_description(self, cds_views: List[Dict]) -> str:
        """Generate service description from CDS views."""
        if not cds_views:
            return "Service Definition"

        # Try to extract description from first view
        first_view = cds_views[0]
        annotations = first_view.get("annotations", [])

        for annotation in annotations:
            if annotation.get("name") == "EndUserText.label":
                return f"{annotation.get('value', '')} Service"

        # Fallback
        return f"{first_view.get('view_name', 'Entity')} Service"

    def _process_entities(self, cds_views: List[Dict]) -> List[ServiceEntity]:
        """Process CDS views into service entities."""
        entities = []

        for view in cds_views:
            view_name = view.get("view_name", "")

            # Generate alias (remove prefix)
            alias = self._generate_entity_alias(view_name)

            # Extract description
            description = ""
            annotations = view.get("annotations", [])
            for annotation in annotations:
                if annotation.get("name") == "EndUserText.label":
                    description = annotation.get("value", "")
                    break

            entity = ServiceEntity(
                view_name=view_name,
                alias=alias,
                description=description
            )
            entities.append(entity)

        return entities

    def _extract_associations(self, cds_views: List[Dict]) -> List[ServiceEntity]:
        """Extract associations from CDS views."""
        associations = []
        seen_entities = set()

        for view in cds_views:
            view_associations = view.get("associations", [])

            for assoc in view_associations:
                # Handle both dict and object types
                if hasattr(assoc, '__dict__'):
                    assoc_dict = assoc.__dict__
                else:
                    assoc_dict = assoc

                target_entity = assoc_dict.get("target_entity", "")

                if target_entity and target_entity not in seen_entities:
                    seen_entities.add(target_entity)

                    # Generate alias
                    alias = self._generate_entity_alias(target_entity)

                    entity = ServiceEntity(
                        view_name=target_entity,
                        alias=alias,
                        description=""
                    )
                    associations.append(entity)

        return associations

    def _generate_entity_alias(self, view_name: str) -> str:
        """Generate entity alias from view name."""
        # Remove ZI_/ZC_ prefix
        alias = re.sub(r'^Z[IC]_', '', view_name)
        return alias

    def _generate_binding_name(self, service_name: str, binding_type: str) -> str:
        """Generate binding name from service name."""
        # Replace _O4 suffix based on binding type
        if binding_type == "odata_v2_ui":
            binding_name = service_name.replace("_O4", "_O2")
        elif binding_type == "odata_v4_ui":
            binding_name = service_name  # Keep _O4
        elif binding_type == "odata_v2_web_api":
            binding_name = service_name.replace("_O4", "_API_O2")
        elif binding_type == "odata_v4_web_api":
            binding_name = service_name.replace("_O4", "_API_O4")
        else:
            binding_name = service_name

        logger.debug(f"Generated binding name: {binding_name}")
        return binding_name

    def _generate_binding_description(
        self,
        service_name: str,
        binding_type: str,
        app_type: Optional[str]
    ) -> str:
        """Generate binding description."""
        type_desc = {
            "odata_v2_ui": "OData V2 UI",
            "odata_v4_ui": "OData V4 UI",
            "odata_v2_web_api": "OData V2 Web API",
            "odata_v4_web_api": "OData V4 Web API"
        }.get(binding_type, "Service")

        app_desc = {
            "list_report": "List Report",
            "object_page": "Object Page",
            "freestyle": "Freestyle"
        }.get(app_type, "") if app_type else ""

        if app_desc:
            return f"{app_desc} - {type_desc} Binding"
        else:
            return f"{type_desc} Binding"

    def _entity_to_dict(self, entity: ServiceEntity) -> Dict:
        """Convert ServiceEntity to dictionary for template rendering."""
        return {
            "view_name": entity.view_name,
            "alias": entity.alias,
            "description": entity.description
        }

    def _render_service_definition_template(self, context: Dict) -> str:
        """Render service definition template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("service_definition.srvd", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")

        # Fallback: generate code manually
        return self._generate_service_definition_code_fallback(context)

    def _render_service_binding_template(self, context: Dict) -> str:
        """Render service binding template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("service_binding.srvb", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")

        # Fallback: generate code manually
        return self._generate_service_binding_code_fallback(context)

    def _generate_service_definition_code_fallback(self, context: Dict) -> str:
        """Generate service definition code without template (fallback)."""
        service = context["service"]
        lines = []

        lines.append(f"@EndUserText.label: '{service['description']}'")
        lines.append(f"define service {service['name']} {{")

        # Add entities
        for entity in service["entities"]:
            alias_str = f" as {entity['alias']}" if entity.get("alias") else ""
            lines.append(f"  expose {entity['view_name']}{alias_str};")

        # Add associations
        if service.get("expose_associations") and service.get("associations"):
            for assoc in service["associations"]:
                alias_str = f" as {assoc['alias']}" if assoc.get("alias") else ""
                lines.append(f"  expose {assoc['view_name']}{alias_str};")

        lines.append("}")
        lines.append("")

        return "\n".join(lines)

    def _generate_service_binding_code_fallback(self, context: Dict) -> str:
        """Generate service binding code without template (fallback)."""
        binding = context["binding"]
        lines = []

        lines.append(f"@EndUserText.label: '{binding['description']}'")
        lines.append(f"define service binding {binding['name']} {{")
        lines.append(f"  service: {binding['service_name']};")

        # Binding type
        type_map = {
            "odata_v2_ui": "ODATA_V2_UI",
            "odata_v4_ui": "ODATA_V4_UI",
            "odata_v2_web_api": "ODATA_V2_WEB_API",
            "odata_v4_web_api": "ODATA_V4_WEB_API"
        }
        type_value = type_map.get(binding["type"], "ODATA_V4_UI")
        lines.append(f"  binding type: {type_value};")

        # App type (only for UI bindings)
        if binding.get("app_type"):
            app_map = {
                "list_report": "LIST_REPORT",
                "object_page": "OBJECT_PAGE",
                "freestyle": "FREESTYLE"
            }
            app_value = app_map.get(binding["app_type"], "LIST_REPORT")
            lines.append(f"  app type: {app_value};")

        lines.append("}")
        lines.append("")

        return "\n".join(lines)
