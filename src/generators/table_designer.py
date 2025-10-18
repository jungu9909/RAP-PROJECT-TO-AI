"""
Table Designer for SAP RAP Pattern Analyzer.

This module provides functionality to design database tables based on parsed
business requirements, following SAP naming conventions and best practices.
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TableField:
    """Represents a table field with SAP-specific properties."""
    field_name: str
    data_type: str
    length: Optional[int] = None
    decimals: Optional[int] = 0
    is_key: bool = False
    is_not_null: bool = False
    description: str = ""
    default_value: Optional[str] = None
    is_client_field: bool = False
    is_audit_field: bool = False


@dataclass
class TableDesign:
    """Represents a complete table design."""
    table_name: str
    description: str
    fields: List[TableField]
    keys: List[str]
    indexes: List[Dict] = None
    relationships: List[Dict] = None
    
    def __post_init__(self):
        if self.indexes is None:
            self.indexes = []
        if self.relationships is None:
            self.relationships = []


class TableDesigner:
    """
    Designs database tables based on parsed business requirements,
    following SAP naming conventions and best practices.
    """

    def __init__(self, patterns: Optional[Dict] = None):
        """
        Initialize the table designer.
        
        Args:
            patterns: Optional dictionary of analyzed patterns for reference
        """
        self.patterns = patterns or {}
        
        # SAP standard field definitions
        self.standard_fields = {
            "client": TableField(
                field_name="CLIENT",
                data_type="CLNT",
                length=3,
                is_key=True,
                is_not_null=True,
                description="Client",
                is_client_field=True
            ),
            "created_by": TableField(
                field_name="CREATED_BY",
                data_type="SYUNAME",
                length=12,
                is_not_null=True,
                description="Created By",
                is_audit_field=True
            ),
            "created_at": TableField(
                field_name="CREATED_AT",
                data_type="TIMESTAMPL",
                length=21,
                is_not_null=True,
                description="Created At",
                is_audit_field=True
            ),
            "last_changed_by": TableField(
                field_name="LAST_CHANGED_BY",
                data_type="SYUNAME",
                length=12,
                is_not_null=True,
                description="Last Changed By",
                is_audit_field=True
            ),
            "last_changed_at": TableField(
                field_name="LAST_CHANGED_AT",
                data_type="TIMESTAMPL",
                length=21,
                is_not_null=True,
                description="Last Changed At",
                is_audit_field=True
            ),
            "local_last_changed_at": TableField(
                field_name="LOCAL_LAST_CHANGED_AT",
                data_type="TIMESTAMPL",
                length=21,
                is_not_null=True,
                description="Local Last Changed At",
                is_audit_field=True
            )
        }

    def design_tables(
        self,
        entities: List[Dict],
        naming_prefix: str = "Z",
        include_audit_fields: bool = True,
        table_name_override: str = None
    ) -> List[TableDesign]:
        """
        Convert entities to table designs following SAP conventions.

        Args:
            entities: List of entity dictionaries from RequirementsParser
            naming_prefix: Prefix for table names (Z or Y)
            include_audit_fields: Whether to include audit fields
            table_name_override: Override table name (if provided, use this instead of auto-generation)

        Returns:
            List of TableDesign objects
        """
        logger.info(f"Designing tables for {len(entities)} entities")

        tables = []

        for entity in entities:
            try:
                table_design = self._design_single_table(
                    entity, naming_prefix, include_audit_fields, table_name_override
                )
                tables.append(table_design)
                logger.debug(f"Designed table: {table_design.table_name}")

            except Exception as e:
                logger.error(f"Error designing table for entity {entity.get('name', 'unknown')}: {str(e)}")
                continue

        # Add relationships between tables
        self._add_table_relationships(tables, entities)

        logger.info(f"Successfully designed {len(tables)} tables")
        return tables

    def generate_table_name(self, entity_name: str, prefix: str = "Z") -> str:
        """
        Generate SAP-compliant table name following naming conventions.
        
        Args:
            entity_name: Original entity name
            prefix: Prefix (Z or Y for customer tables)
            
        Returns:
            SAP-compliant table name
        """
        # Clean and normalize entity name
        clean_name = re.sub(r'[^a-zA-Z0-9가-힣]', '', entity_name)
        
        # Convert Korean to English approximation if needed
        name_mapping = {
            '공통코드': 'COMMON_CODE',
            '코드그룹': 'CODE_GROUP',
            '코드': 'CODE',
            '그룹': 'GROUP',
            '마스터': 'MASTER',
            '사용자': 'USER',
            '권한': 'AUTH',
            '메뉴': 'MENU',
            '프로그램': 'PROGRAM',
            '화면': 'SCREEN',
            '보고서': 'REPORT',
            '인터페이스': 'INTERFACE',
            '배치': 'BATCH',
            '로그': 'LOG',
            '이력': 'HISTORY',
            '설정': 'CONFIG',
            '파라미터': 'PARAM'
        }
        
        # Try to find Korean mapping
        english_name = name_mapping.get(clean_name, clean_name)
        
        # If still Korean, create abbreviation
        if re.search(r'[가-힣]', english_name):
            # Create abbreviation from Korean characters
            english_name = self._create_abbreviation(clean_name)
        
        # Ensure uppercase and proper length
        english_name = english_name.upper()

        # Ensure prefix ends with underscore
        if not prefix.endswith('_'):
            prefix = prefix + '_'

        # SAP table names are max 16 characters including prefix
        max_length = 16 - len(prefix)
        if len(english_name) > max_length:
            english_name = english_name[:max_length]

        table_name = f"{prefix}{english_name}"

        logger.debug(f"Generated table name: {entity_name} -> {table_name}")
        return table_name

    def add_standard_fields(
        self,
        fields: List[TableField],
        include_audit_fields: bool = True
    ) -> List[TableField]:
        """
        Add standard SAP fields to the field list.
        
        Args:
            fields: Existing field list
            include_audit_fields: Whether to include audit fields
            
        Returns:
            Field list with standard fields added
        """
        result_fields = []
        
        # Add client field first (always required in SAP)
        result_fields.append(self.standard_fields["client"])
        
        # Add existing fields
        result_fields.extend(fields)
        
        # Add audit fields if requested
        if include_audit_fields:
            result_fields.extend([
                self.standard_fields["created_by"],
                self.standard_fields["created_at"],
                self.standard_fields["last_changed_by"],
                self.standard_fields["last_changed_at"],
                self.standard_fields["local_last_changed_at"]
            ])
        
        logger.debug(f"Added standard fields, total fields: {len(result_fields)}")
        return result_fields

    def generate_ddl_code(self, table_design: TableDesign) -> str:
        """
        Generate DDL-style table definition code.
        
        Args:
            table_design: TableDesign object
            
        Returns:
            DDL code as string
        """
        logger.debug(f"Generating DDL code for table: {table_design.table_name}")
        
        ddl_lines = []
        
        # Table header
        ddl_lines.append(f"@EndUserText.label : '{table_design.description}'")
        ddl_lines.append(f"@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE")
        ddl_lines.append(f"@AbapCatalog.tableCategory : #TRANSPARENT")
        ddl_lines.append(f"@AbapCatalog.deliveryClass : #A")
        ddl_lines.append(f"@AbapCatalog.dataMaintenance : #RESTRICTED")
        ddl_lines.append("")
        ddl_lines.append(f"define table {table_design.table_name} {{")
        ddl_lines.append("")
        
        # Fields
        max_field_name_length = max(len(field.field_name) for field in table_design.fields)
        max_type_length = max(len(self._format_field_type(field)) for field in table_design.fields)
        
        for i, field in enumerate(table_design.fields):
            field_def = self._format_field_definition(
                field, max_field_name_length, max_type_length
            )
            
            # Add comma except for last field
            if i < len(table_design.fields) - 1:
                field_def += ";"
            
            ddl_lines.append(f"  {field_def}")
        
        ddl_lines.append("")
        ddl_lines.append("}")
        ddl_lines.append("")
        
        # Add key definition comment
        if table_design.keys:
            ddl_lines.append(f"// Primary Key: {', '.join(table_design.keys)}")
        
        # Add relationships comment
        if table_design.relationships:
            ddl_lines.append("// Relationships:")
            for rel in table_design.relationships:
                ddl_lines.append(f"//   {rel.get('type', 'FK')} -> {rel.get('target_table', 'Unknown')}")
        
        ddl_code = "\n".join(ddl_lines)
        logger.debug(f"Generated DDL code ({len(ddl_lines)} lines)")
        
        return ddl_code

    def _design_single_table(
        self,
        entity: Dict,
        naming_prefix: str,
        include_audit_fields: bool,
        table_name_override: str = None
    ) -> TableDesign:
        """Design a single table from an entity."""
        entity_name = entity.get("name", "Unknown")
        entity_description = entity.get("description", f"{entity_name} Table")

        # Use override table name if provided, otherwise generate
        if table_name_override:
            table_name = table_name_override.upper()
            logger.info(f"Using override table name: {table_name}")
        else:
            table_name = self.generate_table_name(entity_name, naming_prefix)
        
        # Convert attributes to table fields
        fields = []
        keys = []
        
        for attr in entity.get("attributes", []):
            field = self._convert_attribute_to_field(attr)
            fields.append(field)
            
            if field.is_key:
                keys.append(field.field_name)
        
        # Add standard fields
        fields = self.add_standard_fields(fields, include_audit_fields)
        
        # Ensure client is in keys
        if "CLIENT" not in keys:
            keys.insert(0, "CLIENT")
        
        # Create table design
        table_design = TableDesign(
            table_name=table_name,
            description=entity_description,
            fields=fields,
            keys=keys
        )
        
        return table_design

    def _convert_attribute_to_field(self, attribute: Dict) -> TableField:
        """Convert an attribute dictionary to a TableField."""
        field_name = self._normalize_field_name(attribute.get("name", ""))
        data_type = attribute.get("data_type", "CHAR")
        length = attribute.get("length", 20)
        is_key = attribute.get("is_key", False)
        is_mandatory = attribute.get("is_mandatory", False)
        description = attribute.get("description", "")
        
        return TableField(
            field_name=field_name,
            data_type=data_type,
            length=length,
            is_key=is_key,
            is_not_null=is_mandatory,
            description=description
        )

    def _normalize_field_name(self, field_name: str) -> str:
        """Normalize field name to SAP conventions."""
        # Korean to English mapping for common field names (order matters - longer matches first)
        field_mapping = {
            # UUIDs
            'UUID': 'UUID',
            'GUID': 'GUID',
            # Code-related (longer patterns first)
            '코드그룹': 'CODE_GROUP',
            '그룹코드': 'GROUP_CODE',
            '코드값': 'CODE_VALUE',
            '값코드': 'VALUE_CODE',
            '코드명': 'CODE_NAME',
            '그룹명': 'GROUP_NAME',
            '코드': 'CODE',
            # Other common fields
            '설명': 'DESCRIPTION',
            '정렬순서': 'SORT_ORDER',
            '순서': 'SORT_ORDER',
            '사용여부': 'ACTIVE_FLAG',
            '활성여부': 'ACTIVE_FLAG',
            '시작일': 'VALID_FROM',
            '종료일': 'VALID_TO',
            '생성자': 'CREATED_BY',
            '생성일시': 'CREATED_AT',
            '수정자': 'LAST_CHANGED_BY',
            '수정일시': 'LAST_CHANGED_AT'
        }
        
        # Try direct mapping first (exact match)
        if field_name in field_mapping:
            return field_mapping[field_name]

        # Clean and convert
        clean_name = re.sub(r'[^a-zA-Z0-9가-힣]', '_', field_name)

        # Convert Korean characters (longer patterns first to avoid partial matches)
        sorted_mappings = sorted(field_mapping.items(), key=lambda x: len(x[0]), reverse=True)
        for korean, english in sorted_mappings:
            clean_name = clean_name.replace(korean, english)
        
        # If still contains Korean, create abbreviation
        if re.search(r'[가-힣]', clean_name):
            clean_name = self._create_abbreviation(clean_name)
        
        # Ensure uppercase and proper format
        clean_name = clean_name.upper()
        clean_name = re.sub(r'_+', '_', clean_name)  # Remove multiple underscores
        clean_name = clean_name.strip('_')  # Remove leading/trailing underscores
        
        # SAP field names are max 30 characters
        if len(clean_name) > 30:
            clean_name = clean_name[:30]
        
        return clean_name

    def _create_abbreviation(self, text: str) -> str:
        """Create abbreviation from Korean text."""
        # Simple abbreviation strategy: take first character of each word
        words = re.split(r'[^가-힣a-zA-Z0-9]+', text)
        abbreviation = ""
        
        for word in words:
            if word:
                if re.search(r'[가-힣]', word):
                    # For Korean, take first character and convert to romanization
                    first_char = word[0]
                    # Simple romanization mapping (extend as needed)
                    romanization = {
                        '공': 'GONG', '통': 'TONG', '코': 'CO', '드': 'DE',
                        '그': 'GR', '룹': 'UP', '명': 'NAME', '설': 'DESC',
                        '사': 'SA', '용': 'YONG', '자': 'JA', '관': 'GWAN',
                        '리': 'RI', '시': 'SI', '스': 'SYS', '템': 'TEM'
                    }
                    abbreviation += romanization.get(first_char, first_char)
                else:
                    abbreviation += word[:3].upper()  # Take first 3 chars for English
        
        return abbreviation[:10]  # Limit abbreviation length

    def _add_table_relationships(self, tables: List[TableDesign], entities: List[Dict]):
        """Add relationships between tables based on entity relationships."""
        entity_to_table = {
            entity.get("name", ""): table for entity, table in zip(entities, tables)
        }
        
        for entity, table in zip(entities, tables):
            relationships = entity.get("relationships", [])
            
            for rel in relationships:
                target_entity = rel.get("target_entity", "")
                target_table = entity_to_table.get(target_entity)
                
                if target_table:
                    relationship = {
                        "type": rel.get("type", "FK"),
                        "target_table": target_table.table_name,
                        "cardinality": rel.get("cardinality", "0..1")
                    }
                    table.relationships.append(relationship)

    def _format_field_type(self, field: TableField) -> str:
        """Format field type for DDL output."""
        if field.data_type in ["CHAR", "NUMC"]:
            return f"{field.data_type}({field.length})"
        elif field.data_type == "CURR":
            return f"{field.data_type}({field.length},{field.decimals or 2})"
        elif field.data_type == "QUAN":
            return f"{field.data_type}({field.length},{field.decimals or 3})"
        else:
            return field.data_type

    def _format_field_definition(
        self,
        field: TableField,
        max_name_length: int,
        max_type_length: int
    ) -> str:
        """Format a complete field definition for DDL."""
        key_marker = "key " if field.is_key else "    "
        field_name = field.field_name.ljust(max_name_length)
        field_type = self._format_field_type(field).ljust(max_type_length)
        
        definition = f"{key_marker}{field_name} : {field_type}"
        
        # Add not null constraint
        if field.is_not_null:
            definition += " not null"
        
        # Add default value if specified
        if field.default_value:
            definition += f" default '{field.default_value}'"
        
        # Add comment with description
        if field.description:
            definition += f" // {field.description}"
        
        return definition