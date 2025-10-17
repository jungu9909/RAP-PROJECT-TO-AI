"""
Behavior Generator for SAP RAP Pattern Analyzer.

This module provides functionality to generate Behavior Definitions and
Behavior Implementations for SAP RAP applications, following best practices
and standard patterns.
"""

import re
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ValidationDefinition:
    """Represents a validation in behavior definition."""
    name: str
    field: str
    on_save: bool = True
    on_create: bool = True
    on_update: bool = True
    description: str = ""
    error_message: str = ""


@dataclass
class DeterminationDefinition:
    """Represents a determination in behavior definition."""
    name: str
    field: str
    on_modify: bool = True
    on_save: bool = False
    on_create: bool = True
    on_update: bool = False
    description: str = ""
    target_fields: List[str] = field(default_factory=list)


@dataclass
class ActionDefinition:
    """Represents an action in behavior definition."""
    name: str
    internal: bool = False
    parameter: Optional[str] = None
    result: Optional[str] = None
    description: str = ""
    update_fields: List[str] = field(default_factory=list)


@dataclass
class BehaviorDefinition:
    """Represents a complete behavior definition."""
    entity_name: str
    alias: str
    scenario: str  # "managed" or "unmanaged"
    code: str
    validations: List[ValidationDefinition]
    determinations: List[DeterminationDefinition]
    actions: List[ActionDefinition]
    features: Dict[str, bool]


@dataclass
class BehaviorImplementation:
    """Represents a behavior implementation class."""
    class_name: str
    entity_name: str
    code: str
    methods: List[str]


class BehaviorGenerator:
    """
    Generates Behavior Definitions and Implementations for SAP RAP applications,
    following best practices and standard patterns.
    """

    def __init__(self, patterns: Optional[Dict] = None, templates: Optional[Dict] = None):
        """
        Initialize the Behavior Generator.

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

    def generate_behavior_definition(
        self,
        cds_view: Dict,
        scenario: str = "managed",
        include_validations: bool = True,
        include_determinations: bool = True,
        include_actions: bool = False,
        requirements: Optional[Dict] = None
    ) -> Dict:
        """
        Generate a Behavior Definition for a CDS view.

        Args:
            cds_view: CDS view dictionary from CDSViewGenerator
            scenario: "managed" or "unmanaged" (default: "managed")
            include_validations: Whether to include validation definitions
            include_determinations: Whether to include determination definitions
            include_actions: Whether to include action definitions
            requirements: Optional business requirements for generating behavior

        Returns:
            Dictionary containing behavior definition information
        """
        logger.info(f"Generating behavior definition for: {cds_view.get('view_name', 'Unknown')}")

        try:
            view_name = cds_view.get("view_name", "")

            # Generate alias (remove prefix)
            alias = self._generate_alias(view_name)

            # Generate implementation class name
            impl_class = self._generate_implementation_class_name(view_name)

            # Infer persistent table from view
            persistent_table = self._infer_persistent_table(cds_view)

            # Generate draft table name if needed
            draft_table = None
            with_draft = scenario == "managed" and requirements and requirements.get("enable_draft", True)
            if with_draft:
                draft_table = self._generate_draft_table_name(persistent_table)

            # Determine features
            features = self._determine_features(scenario, requirements or {})

            # Generate validations
            validations = []
            if include_validations:
                validations = self._generate_validations(cds_view, requirements or {})

            # Generate determinations
            determinations = []
            if include_determinations:
                determinations = self._generate_determinations(cds_view, requirements or {})

            # Generate actions
            actions = []
            if include_actions:
                actions = self._generate_actions(requirements or {})

            # Parse fields for mapping
            field_mappings = self._generate_field_mappings(cds_view)

            # Identify readonly and mandatory fields
            readonly_fields = self._identify_readonly_fields(cds_view)
            mandatory_fields = self._identify_mandatory_fields(cds_view, requirements or {})

            # Prepare context for template rendering
            context = {
                "behavior": {
                    "entity_name": view_name,
                    "alias": alias,
                    "scenario": scenario,
                    "implementation_class": impl_class,
                    "persistent_table": persistent_table,
                    "draft_table": draft_table,
                    "with_draft": with_draft,
                    "etag_master": "LocalLastChangedAt" if features.get("etag") else None,
                    "lock_master": "total etag LastChangedAt" if features.get("lock") else None,
                    "authorization_master": "global" if features.get("authorization") else None,
                    "create_enabled": features.get("create", True),
                    "update_enabled": features.get("update", True),
                    "delete_enabled": features.get("delete", True),
                    "associations": None,  # TODO: Extract from CDS view
                    "mapping": True,  # Always include mapping for clarity
                    "field_mappings": field_mappings,
                    "fields": len(readonly_fields) > 0 or len(mandatory_fields) > 0,
                    "readonly_fields": readonly_fields,
                    "readonly_except": False,
                    "mandatory_fields": mandatory_fields,
                    "validations": [self._validation_to_dict(v) for v in validations],
                    "determinations": [self._determination_to_dict(d) for d in determinations],
                    "actions": [self._action_to_dict(a) for a in actions]
                }
            }

            # Generate code using template
            code = self._render_behavior_definition_template(context)

            result = {
                "entity_name": view_name,
                "alias": alias,
                "scenario": scenario,
                "implementation_class": impl_class,
                "code": code,
                "validations": [self._validation_to_dict(v) for v in validations],
                "determinations": [self._determination_to_dict(d) for d in determinations],
                "actions": [self._action_to_dict(a) for a in actions],
                "features": features,
                "persistent_table": persistent_table,
                "draft_table": draft_table
            }

            logger.info(f"Successfully generated behavior definition for: {view_name}")
            return result

        except Exception as e:
            logger.error(f"Error generating behavior definition: {str(e)}")
            raise

    def generate_behavior_implementation(
        self,
        behavior_definition: Dict,
        include_method_implementations: bool = True
    ) -> Dict:
        """
        Generate a Behavior Implementation class based on behavior definition.

        Args:
            behavior_definition: Behavior definition dictionary from generate_behavior_definition
            include_method_implementations: Whether to include method body templates

        Returns:
            Dictionary containing behavior implementation information
        """
        logger.info(f"Generating behavior implementation for: {behavior_definition.get('entity_name', 'Unknown')}")

        try:
            class_name = behavior_definition.get("implementation_class", "")
            entity_name = behavior_definition.get("entity_name", "")
            alias = behavior_definition.get("alias", "")

            # Convert validations, determinations, actions to implementation format
            validations = self._prepare_validations_for_implementation(
                behavior_definition.get("validations", []),
                entity_name,
                alias
            )

            determinations = self._prepare_determinations_for_implementation(
                behavior_definition.get("determinations", []),
                entity_name,
                alias
            )

            actions = self._prepare_actions_for_implementation(
                behavior_definition.get("actions", []),
                entity_name,
                alias
            )

            # Check if early numbering is needed
            early_numbering = None
            if behavior_definition.get("scenario") == "managed":
                early_numbering = self._prepare_early_numbering(
                    entity_name,
                    alias,
                    behavior_definition
                )

            # Check if lock master method is needed
            lock_master = None
            if behavior_definition.get("features", {}).get("lock"):
                lock_master = {
                    "method_name": "lock",
                    "description": "Lock entities for concurrent access control"
                }

            # Prepare context for template rendering
            context = {
                "class": {
                    "name": class_name,
                    "entity_name": entity_name,
                    "alias": alias,
                    "validations": validations if include_method_implementations else [],
                    "determinations": determinations if include_method_implementations else [],
                    "actions": actions if include_method_implementations else [],
                    "early_numbering": early_numbering if include_method_implementations else None,
                    "lock_master": lock_master if include_method_implementations else None
                }
            }

            # Generate code using template
            code = self._render_behavior_implementation_template(context)

            # Collect all method names
            methods = []
            if validations:
                methods.extend([v["method_name"] for v in validations])
            if determinations:
                methods.extend([d["method_name"] for d in determinations])
            if actions:
                methods.extend([a["method_name"] for a in actions])
            if early_numbering:
                methods.append(early_numbering["method_name"])
            if lock_master:
                methods.append(lock_master["method_name"])

            result = {
                "class_name": class_name,
                "entity_name": entity_name,
                "code": code,
                "methods": methods,
                "validations": validations,
                "determinations": determinations,
                "actions": actions
            }

            logger.info(f"Successfully generated behavior implementation: {class_name}")
            return result

        except Exception as e:
            logger.error(f"Error generating behavior implementation: {str(e)}")
            raise

    def generate_validation_method(
        self,
        validation: ValidationDefinition,
        entity_name: str,
        alias: str
    ) -> str:
        """
        Generate a validation method implementation.

        Args:
            validation: Validation definition
            entity_name: Entity name
            alias: Entity alias

        Returns:
            Validation method code as string
        """
        logger.debug(f"Generating validation method: {validation.name}")

        validation_dict = self._validation_to_dict(validation)
        validation_dict["entity_name"] = entity_name
        validation_dict["alias"] = alias
        validation_dict["method_name"] = self._to_snake_case(validation.name)
        validation_dict["fields"] = validation.field

        # Generate method code
        lines = []
        lines.append(f"  METHOD {validation_dict['method_name']}.")
        lines.append(f"    \" Validation: {validation.description}")
        lines.append("")
        lines.append("    \" Read entities to validate")
        lines.append(f"    READ ENTITIES OF {entity_name} IN LOCAL MODE")
        lines.append(f"      ENTITY {alias}")
        lines.append(f"        FIELDS ( {validation.field} ) WITH CORRESPONDING #( keys )")
        lines.append("      RESULT DATA(lt_entities).")
        lines.append("")
        lines.append("    LOOP AT lt_entities INTO DATA(ls_entity).")
        lines.append(f"      \" TODO: Implement validation logic for {validation.field}")
        lines.append(f"      IF ls_entity-{validation.field} IS INITIAL.")
        lines.append("        APPEND VALUE #(")
        lines.append("          %tky = ls_entity-%tky")
        lines.append("          %msg = new_message_with_text(")
        lines.append("            severity = if_abap_behv_message=>severity-error")
        lines.append(f"            text     = '{validation.error_message or 'Invalid ' + validation.field}'")
        lines.append("          )")
        lines.append(f"          %element-{validation.field} = if_abap_behv=>mk-on")
        lines.append(f"        ) TO reported-{alias.lower()}.")
        lines.append("")
        lines.append(f"        APPEND VALUE #( %tky = ls_entity-%tky ) TO failed-{alias.lower()}.")
        lines.append("      ENDIF.")
        lines.append("    ENDLOOP.")
        lines.append("")
        lines.append("  ENDMETHOD.")

        return "\n".join(lines)

    def generate_determination_method(
        self,
        determination: DeterminationDefinition,
        entity_name: str,
        alias: str
    ) -> str:
        """
        Generate a determination method implementation.

        Args:
            determination: Determination definition
            entity_name: Entity name
            alias: Entity alias

        Returns:
            Determination method code as string
        """
        logger.debug(f"Generating determination method: {determination.name}")

        method_name = self._to_snake_case(determination.name)
        target_fields = " ".join(determination.target_fields) if determination.target_fields else determination.field

        lines = []
        lines.append(f"  METHOD {method_name}.")
        lines.append(f"    \" Determination: {determination.description}")
        lines.append("")
        lines.append("    \" Read entities")
        lines.append(f"    READ ENTITIES OF {entity_name} IN LOCAL MODE")
        lines.append(f"      ENTITY {alias}")
        lines.append(f"        FIELDS ( {determination.field} ) WITH CORRESPONDING #( keys )")
        lines.append("      RESULT DATA(lt_entities).")
        lines.append("")
        lines.append("    \" Modify entities with determined values")
        lines.append(f"    MODIFY ENTITIES OF {entity_name} IN LOCAL MODE")
        lines.append(f"      ENTITY {alias}")
        lines.append(f"        UPDATE FIELDS ( {target_fields} )")
        lines.append("        WITH VALUE #(")
        lines.append("          FOR ls_entity IN lt_entities (")
        lines.append("            %tky = ls_entity-%tky")
        lines.append(f"            \" TODO: Set determined values for {target_fields}")
        lines.append("          )")
        lines.append("        ).")
        lines.append("")
        lines.append("  ENDMETHOD.")

        return "\n".join(lines)

    def generate_action_method(
        self,
        action: ActionDefinition,
        entity_name: str,
        alias: str
    ) -> str:
        """
        Generate an action method implementation.

        Args:
            action: Action definition
            entity_name: Entity name
            alias: Entity alias

        Returns:
            Action method code as string
        """
        logger.debug(f"Generating action method: {action.name}")

        method_name = self._to_snake_case(action.name)
        update_fields = " ".join(action.update_fields) if action.update_fields else "Status"

        lines = []
        lines.append(f"  METHOD {method_name}.")
        lines.append(f"    \" Action: {action.description}")
        lines.append("")
        lines.append("    \" Read entities")
        lines.append(f"    READ ENTITIES OF {entity_name} IN LOCAL MODE")
        lines.append(f"      ENTITY {alias}")
        lines.append("        ALL FIELDS WITH CORRESPONDING #( keys )")
        lines.append("      RESULT DATA(lt_entities).")
        lines.append("")
        lines.append("    LOOP AT lt_entities INTO DATA(ls_entity).")
        lines.append(f"      \" TODO: Implement action logic for {action.name}")
        lines.append("")
        lines.append("      \" Update entity")
        lines.append(f"      MODIFY ENTITIES OF {entity_name} IN LOCAL MODE")
        lines.append(f"        ENTITY {alias}")
        lines.append(f"          UPDATE FIELDS ( {update_fields} )")
        lines.append("          WITH VALUE #( (")
        lines.append("            %tky = ls_entity-%tky")
        lines.append("            \" Add updated fields here")
        lines.append("          ) ).")
        lines.append("")
        lines.append("      \" Set result")
        lines.append("      APPEND VALUE #(")
        lines.append("        %tky = ls_entity-%tky")
        lines.append("        %param = ls_entity")
        lines.append("      ) TO result.")
        lines.append("    ENDLOOP.")
        lines.append("")
        lines.append("  ENDMETHOD.")

        return "\n".join(lines)

    def generate_early_numbering(
        self,
        entity_name: str,
        alias: str,
        key_field: str = "Id",
        number_range: str = "01",
        object_name: str = "ZRAP"
    ) -> str:
        """
        Generate an early numbering method implementation.

        Args:
            entity_name: Entity name
            alias: Entity alias
            key_field: Key field to populate
            number_range: Number range ID
            object_name: Number range object name

        Returns:
            Early numbering method code as string
        """
        logger.debug(f"Generating early numbering method for entity: {entity_name}")

        lines = []
        lines.append("  METHOD earlynumbering_create.")
        lines.append("    \" Early Numbering: Assign unique IDs during create")
        lines.append("")
        lines.append(f"    DATA(lv_number_range) = '{number_range}'.")
        lines.append("")
        lines.append("    LOOP AT entities INTO DATA(ls_entity).")
        lines.append("      TRY.")
        lines.append("          cl_numberrange_runtime=>number_get(")
        lines.append("            EXPORTING")
        lines.append("              nr_range_nr = lv_number_range")
        lines.append(f"              object      = '{object_name}'")
        lines.append("              quantity    = 1")
        lines.append("            IMPORTING")
        lines.append("              number      = DATA(lv_number)")
        lines.append("          ).")
        lines.append("")
        lines.append("          APPEND VALUE #(")
        lines.append("            %cid = ls_entity-%cid")
        lines.append(f"            {key_field} = lv_number")
        lines.append(f"          ) TO mapped-{alias.lower()}.")
        lines.append("")
        lines.append("        CATCH cx_number_ranges INTO DATA(lx_number_range).")
        lines.append("          APPEND VALUE #(")
        lines.append("            %cid = ls_entity-%cid")
        lines.append("            %msg = new_message_with_text(")
        lines.append("              severity = if_abap_behv_message=>severity-error")
        lines.append("              text     = lx_number_range->get_text( )")
        lines.append("            )")
        lines.append(f"          ) TO reported-{alias.lower()}.")
        lines.append("")
        lines.append(f"          APPEND VALUE #( %cid = ls_entity-%cid ) TO failed-{alias.lower()}.")
        lines.append("      ENDTRY.")
        lines.append("    ENDLOOP.")
        lines.append("")
        lines.append("  ENDMETHOD.")

        return "\n".join(lines)

    # Helper methods

    def _generate_alias(self, view_name: str) -> str:
        """Generate alias from view name."""
        # Remove ZI_ or ZC_ prefix and convert to CamelCase
        clean_name = re.sub(r'^Z[IC]_', '', view_name)
        return clean_name

    def _generate_implementation_class_name(self, view_name: str) -> str:
        """Generate implementation class name from view name."""
        # Convert ZI_ENTITY to ZBP_I_ENTITY or ZC_ENTITY to ZBP_C_ENTITY
        if view_name.startswith("ZI_"):
            return view_name.replace("ZI_", "ZBP_I_")
        elif view_name.startswith("ZC_"):
            return view_name.replace("ZC_", "ZBP_C_")
        else:
            return f"ZBP_{view_name}"

    def _infer_persistent_table(self, cds_view: Dict) -> str:
        """Infer persistent table name from CDS view."""
        # Try to extract from dependencies
        dependencies = cds_view.get("dependencies", [])
        if dependencies:
            # First dependency is usually the base table
            return dependencies[0]

        # Try to parse from code
        code = cds_view.get("code", "")
        match = re.search(r'select from\s+(\w+)', code, re.IGNORECASE)
        if match:
            return match.group(1)

        # Fallback: generate from view name
        view_name = cds_view.get("view_name", "")
        return view_name.replace("ZI_", "Z_").replace("ZC_", "Z_")

    def _generate_draft_table_name(self, table_name: str) -> str:
        """Generate draft table name from base table."""
        return f"{table_name}_D"

    def _determine_features(self, scenario: str, requirements: Dict) -> Dict[str, bool]:
        """Determine which features to enable."""
        features = {
            "create": requirements.get("enable_create", True),
            "update": requirements.get("enable_update", True),
            "delete": requirements.get("enable_delete", True),
            "etag": requirements.get("enable_etag", True),
            "lock": requirements.get("enable_lock", scenario == "managed"),
            "authorization": requirements.get("enable_authorization", True),
            "draft": requirements.get("enable_draft", scenario == "managed")
        }
        return features

    def _generate_validations(self, cds_view: Dict, requirements: Dict) -> List[ValidationDefinition]:
        """Generate validations based on CDS view and requirements."""
        validations = []

        # Extract mandatory validations from requirements
        required_fields = requirements.get("required_fields", [])
        for field_name in required_fields:
            validation = ValidationDefinition(
                name=f"validate{self._to_pascal_case(field_name)}",
                field=self._to_pascal_case(field_name),
                description=f"Validate that {field_name} is provided",
                error_message=f"{field_name} is required"
            )
            validations.append(validation)

        return validations

    def _generate_determinations(self, cds_view: Dict, requirements: Dict) -> List[DeterminationDefinition]:
        """Generate determinations based on CDS view and requirements."""
        determinations = []

        # Add default determination for timestamps if managed scenario
        determination = DeterminationDefinition(
            name="setDefaultValues",
            field="CreatedAt",
            on_create=True,
            on_update=False,
            description="Set default values for new entries",
            target_fields=["CreatedAt", "CreatedBy"]
        )
        determinations.append(determination)

        return determinations

    def _generate_actions(self, requirements: Dict) -> List[ActionDefinition]:
        """Generate actions based on requirements."""
        actions = []

        # Extract actions from requirements
        action_specs = requirements.get("actions", [])
        for action_spec in action_specs:
            if isinstance(action_spec, str):
                action = ActionDefinition(
                    name=action_spec,
                    description=f"Execute {action_spec} action"
                )
            else:
                action = ActionDefinition(
                    name=action_spec.get("name", ""),
                    internal=action_spec.get("internal", False),
                    parameter=action_spec.get("parameter"),
                    result=action_spec.get("result"),
                    description=action_spec.get("description", "")
                )
            actions.append(action)

        return actions

    def _generate_field_mappings(self, cds_view: Dict) -> List[Dict]:
        """Generate field mappings for behavior definition."""
        mappings = []

        # Try to parse fields from code
        code = cds_view.get("code", "")
        field_pattern = r'(\w+)\s+as\s+(\w+)'
        matches = re.finditer(field_pattern, code, re.IGNORECASE)

        for match in matches:
            db_field = match.group(1)
            cds_field = match.group(2)
            mappings.append({
                "cds_field": cds_field,
                "db_field": db_field
            })

        return mappings

    def _identify_readonly_fields(self, cds_view: Dict) -> List[str]:
        """Identify readonly fields (technical fields)."""
        readonly_fields = [
            "CreatedBy",
            "CreatedAt",
            "LastChangedBy",
            "LastChangedAt",
            "LocalLastChangedAt"
        ]
        return readonly_fields

    def _identify_mandatory_fields(self, cds_view: Dict, requirements: Dict) -> List[str]:
        """Identify mandatory fields."""
        # Extract from requirements
        required_fields = requirements.get("required_fields", [])
        return [self._to_pascal_case(f) for f in required_fields]

    def _validation_to_dict(self, validation: ValidationDefinition) -> Dict:
        """Convert ValidationDefinition to dictionary."""
        return {
            "name": validation.name,
            "field": validation.field,
            "create": validation.on_create,
            "update": validation.on_update,
            "description": validation.description,
            "error_message": validation.error_message
        }

    def _determination_to_dict(self, determination: DeterminationDefinition) -> Dict:
        """Convert DeterminationDefinition to dictionary."""
        return {
            "name": determination.name,
            "field": determination.field,
            "modify": determination.on_modify,
            "save": determination.on_save,
            "create": determination.on_create,
            "update": determination.on_update,
            "description": determination.description
        }

    def _action_to_dict(self, action: ActionDefinition) -> Dict:
        """Convert ActionDefinition to dictionary."""
        return {
            "name": action.name,
            "internal": action.internal,
            "parameter": action.parameter,
            "result": action.result,
            "description": action.description,
            "update_fields": " ".join(action.update_fields) if action.update_fields else ""
        }

    def _prepare_validations_for_implementation(
        self,
        validations: List[Dict],
        entity_name: str,
        alias: str
    ) -> List[Dict]:
        """Prepare validations for implementation template."""
        result = []
        for val in validations:
            result.append({
                "method_name": self._to_snake_case(val["name"]),
                "description": val.get("description", ""),
                "field": val.get("field", ""),
                "fields": val.get("field", ""),
                "error_message": val.get("error_message", f"Invalid {val.get('field', 'value')}")
            })
        return result

    def _prepare_determinations_for_implementation(
        self,
        determinations: List[Dict],
        entity_name: str,
        alias: str
    ) -> List[Dict]:
        """Prepare determinations for implementation template."""
        result = []
        for det in determinations:
            result.append({
                "method_name": self._to_snake_case(det["name"]),
                "description": det.get("description", ""),
                "field": det.get("field", ""),
                "fields": det.get("field", ""),
                "target_fields": det.get("target_fields", det.get("field", "")),
                "target_field": det.get("field", ""),
                "logic": "\" TODO: Implement logic\""
            })
        return result

    def _prepare_actions_for_implementation(
        self,
        actions: List[Dict],
        entity_name: str,
        alias: str
    ) -> List[Dict]:
        """Prepare actions for implementation template."""
        result = []
        for act in actions:
            result.append({
                "method_name": self._to_snake_case(act["name"]),
                "name": act["name"],
                "description": act.get("description", ""),
                "update_fields": act.get("update_fields", "Status"),
                "target_status": "COMPLETED"
            })
        return result

    def _prepare_early_numbering(
        self,
        entity_name: str,
        alias: str,
        behavior_def: Dict
    ) -> Optional[Dict]:
        """Prepare early numbering configuration."""
        # Check if entity has an ID field that needs numbering
        # This is typically needed for managed scenarios
        return {
            "method_name": "earlynumbering_create",
            "description": "Assign unique IDs during create",
            "number_range": "01",
            "object": "ZRAP",
            "key_field": "Id"
        }

    def _to_snake_case(self, pascal_str: str) -> str:
        """Convert PascalCase or camelCase to snake_case."""
        # Insert underscore before capital letters (except first)
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', pascal_str)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

    def _to_pascal_case(self, snake_str: str) -> str:
        """Convert snake_case to PascalCase."""
        components = snake_str.split('_')
        return ''.join(x.title() for x in components)

    def _render_behavior_definition_template(self, context: Dict) -> str:
        """Render behavior definition template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("behavior_definition.bdef", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")

        # Fallback: generate code manually
        return self._generate_behavior_definition_code_fallback(context)

    def _render_behavior_implementation_template(self, context: Dict) -> str:
        """Render behavior implementation template."""
        if self.template_manager:
            try:
                return self.template_manager.render_template("behavior_implementation.abap", context)
            except Exception as e:
                logger.warning(f"Template rendering failed, using fallback: {e}")

        # Fallback: generate code manually
        return self._generate_behavior_implementation_code_fallback(context)

    def _generate_behavior_definition_code_fallback(self, context: Dict) -> str:
        """Generate behavior definition code without template (fallback)."""
        beh = context["behavior"]
        lines = []

        # Header
        scenario = beh["scenario"]
        impl_class = beh["implementation_class"]
        lines.append(f"{scenario} implementation in class {impl_class} unique;")
        lines.append("strict ( 2 );")

        if beh.get("with_draft"):
            lines.append("with draft;")

        lines.append("")

        # Entity definition
        lines.append(f"define behavior for {beh['entity_name']} alias {beh['alias']}")

        if beh.get("persistent_table"):
            lines.append(f"persistent table {beh['persistent_table']}")

        if beh.get("draft_table"):
            lines.append(f"draft table {beh['draft_table']}")

        if beh.get("etag_master"):
            lines.append(f"etag master {beh['etag_master']}")

        if beh.get("lock_master"):
            lines.append(f"lock master {beh['lock_master']}")

        lines.append("{")

        # CRUD operations
        if beh.get("create_enabled"):
            lines.append("  create;")
        if beh.get("update_enabled"):
            lines.append("  update;")
        if beh.get("delete_enabled"):
            lines.append("  delete;")

        # Field controls
        if beh.get("readonly_fields"):
            lines.append("")
            lines.append("  field ( readonly )")
            for i, field in enumerate(beh["readonly_fields"]):
                comma = ";" if i == len(beh["readonly_fields"]) - 1 else ","
                lines.append(f"   {field}{comma}")

        if beh.get("mandatory_fields"):
            lines.append("")
            lines.append("  field ( mandatory )")
            for i, field in enumerate(beh["mandatory_fields"]):
                comma = ";" if i == len(beh["mandatory_fields"]) - 1 else ","
                lines.append(f"   {field}{comma}")

        # Validations
        if beh.get("validations"):
            lines.append("")
            for val in beh["validations"]:
                create_str = "create; " if val.get("create") else ""
                update_str = "update; " if val.get("update") else ""
                lines.append(f"  validation {val['name']} on save {{ {create_str}{update_str}field {val['field']}; }}")

        # Determinations
        if beh.get("determinations"):
            lines.append("")
            for det in beh["determinations"]:
                trigger = "modify" if det.get("modify") else "save"
                create_str = "create; " if det.get("create") else ""
                update_str = "update; " if det.get("update") else ""
                lines.append(f"  determination {det['name']} on {trigger} {{ {create_str}{update_str}field {det['field']}; }}")

        # Actions
        if beh.get("actions"):
            lines.append("")
            for act in beh["actions"]:
                internal_str = "internal " if act.get("internal") else ""
                param_str = f" parameter {act['parameter']}" if act.get("parameter") else ""
                result_str = f" result [1] {act['result']}" if act.get("result") else ""
                lines.append(f"  {internal_str}action {act['name']}{param_str}{result_str};")

        lines.append("}")
        lines.append("")

        return "\n".join(lines)

    def _generate_behavior_implementation_code_fallback(self, context: Dict) -> str:
        """Generate behavior implementation code without template (fallback)."""
        cls = context["class"]
        lines = []

        # Class definition
        lines.append(f"CLASS {cls['name']} DEFINITION PUBLIC ABSTRACT FINAL FOR BEHAVIOR OF {cls['entity_name']}.")
        lines.append("ENDCLASS.")
        lines.append("")
        lines.append(f"CLASS {cls['name']} IMPLEMENTATION.")

        # Validations
        if cls.get("validations"):
            lines.append("")
            for val in cls["validations"]:
                lines.append(f"  METHOD {val['method_name']}.")
                lines.append(f"    \" {val['description']}")
                lines.append("    \" TODO: Implement validation")
                lines.append("  ENDMETHOD.")

        # Determinations
        if cls.get("determinations"):
            lines.append("")
            for det in cls["determinations"]:
                lines.append(f"  METHOD {det['method_name']}.")
                lines.append(f"    \" {det['description']}")
                lines.append("    \" TODO: Implement determination")
                lines.append("  ENDMETHOD.")

        # Actions
        if cls.get("actions"):
            lines.append("")
            for act in cls["actions"]:
                lines.append(f"  METHOD {act['method_name']}.")
                lines.append(f"    \" {act['description']}")
                lines.append("    \" TODO: Implement action")
                lines.append("  ENDMETHOD.")

        lines.append("")
        lines.append("ENDCLASS.")
        lines.append("")

        return "\n".join(lines)
