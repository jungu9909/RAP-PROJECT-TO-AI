"""
Requirements Parser for SAP RAP Pattern Analyzer.

This module provides functionality to parse natural language business requirements
and convert them into structured data for RAP code generation.
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Entity:
    """Represents a business entity extracted from requirements."""
    name: str
    description: str
    attributes: List[Dict]
    relationships: List[Dict]


@dataclass
class Attribute:
    """Represents an entity attribute."""
    name: str
    description: str
    data_type: str
    length: Optional[int] = None
    is_key: bool = False
    is_mandatory: bool = False


class RequirementsParser:
    """
    Parses natural language business requirements into structured data
    for RAP code generation.
    """

    def __init__(self):
        """Initialize the requirements parser."""
        self.entity_keywords = [
            '테이블', '엔티티', '객체', '데이터', '정보', '관리',
            '코드', '그룹', '마스터', '트랜잭션',
            # English keywords
            'table', 'entity', 'object', 'data', 'information', 'management',
            'code', 'group', 'master', 'transaction', 'record'
        ]

        self.attribute_keywords = [
            '필드', '속성', '컬럼', '항목', '값', '데이터',
            '코드', '명', '설명', '번호', '일자', '시간',
            # English keywords
            'field', 'attribute', 'column', 'property', 'value', 'data',
            'code', 'name', 'description', 'number', 'date', 'time'
        ]

        self.relationship_keywords = [
            '관계', '연관', '참조', '속한다', '포함', '연결',
            '외래키', 'FK', '부모', '자식',
            # English keywords
            'relationship', 'association', 'reference', 'belongs', 'contains', 'link',
            'foreign key', 'FK', 'parent', 'child'
        ]

        # ABAP data type mapping (order matters - more specific patterns first)
        self.data_type_patterns = {
            # UUID patterns (most specific first)
            r'(?i:^uuid$|^guid$)': ('RAW', 16),
            # Korean patterns
            r'코드그룹': ('CHAR', 10),
            r'코드값|코드': ('CHAR', 10),
            r'코드명': ('CHAR', 40),
            r'번호': ('CHAR', 10),
            r'명|이름|제목': ('CHAR', 40),
            r'설명|내용|비고': ('CHAR', 255),
            r'일자|날짜': ('DATS', 8),
            r'시간': ('TIMS', 6),
            r'금액|가격|비용': ('CURR', 15),
            r'수량|개수': ('QUAN', 13),
            r'정렬순서|순서|순번': ('NUMC', 3),
            r'사용여부|활성여부|플래그|여부': ('CHAR', 1),
            r'이메일': ('CHAR', 50),
            r'전화번호': ('CHAR', 20),
            r'주소': ('CHAR', 100),
            # English patterns (case-insensitive)
            r'(?i:\bcode_group\b)': ('CHAR', 10),
            r'(?i:\bcode_value\b)': ('CHAR', 10),
            r'(?i:\bcode_name\b)': ('CHAR', 40),
            r'(?i:\bcode\b|\bid\b|\bnumber\b|\bkey\b)': ('CHAR', 10),
            r'(?i:\bname\b|\btitle\b)': ('CHAR', 40),
            r'(?i:\bdescription\b|\bnote\b|\bcomment\b|\bremarks\b)': ('CHAR', 255),
            r'(?i:\bdate\b)': ('DATS', 8),
            r'(?i:\btime\b)': ('TIMS', 6),
            r'(?i:\bamount\b|\bprice\b|\bcost\b)': ('CURR', 15),
            r'(?i:\bquantity\b|\bqty\b|\bcount\b)': ('QUAN', 13),
            r'(?i:\bsort_order\b|\border\b|\bsequence\b)': ('NUMC', 3),
            r'(?i:\bactive\b|\bflag\b|\bindicator\b|\bstatus\b|\benabled\b)': ('CHAR', 1),
            r'(?i:\bemail\b)': ('CHAR', 50),
            r'(?i:\bphone\b|\btelephone\b)': ('CHAR', 20),
            r'(?i:\baddress\b)': ('CHAR', 100),
            r'(?i:\bcurrency\b)': ('CHAR', 3)
        }

    def parse(self, requirements: str) -> Dict:
        """
        Parse natural language requirements into structured data.

        Args:
            requirements: Natural language business requirements text

        Returns:
            Dictionary containing parsed entities, business rules, and UI requirements
        """
        logger.info("Starting requirements parsing")

        try:
            # Clean and normalize the input text
            normalized_text = self._normalize_text(requirements)

            # NEW: Extract fields from parentheses first (highest priority)
            fields_in_parens = self._extract_fields_from_parentheses(normalized_text)

            # Extract entities from the text
            entities = self.extract_entities(normalized_text, fields_from_parens=fields_in_parens)

            # Extract business rules
            business_rules = self._extract_business_rules(normalized_text)

            # Extract UI requirements
            ui_requirements = self._extract_ui_requirements(normalized_text)

            result = {
                "entities": [
                    {
                        "name": entity.name,
                        "description": entity.description,
                        "attributes": entity.attributes,
                        "relationships": entity.relationships
                    }
                    for entity in entities
                ],
                "business_rules": business_rules,
                "ui_requirements": ui_requirements
            }

            logger.info(f"Successfully parsed {len(entities)} entities")
            return result

        except Exception as e:
            logger.error(f"Error parsing requirements: {str(e)}")
            raise

    def _extract_fields_from_parentheses(self, text: str) -> List[str]:
        """
        Extract field names from parentheses or field lists in requirements text.

        Example 1: "테이블 생성 (UUID, 코드그룹, 코드값)" -> ['UUID', '코드그룹', '코드값']
        Example 2: "table with fields for ID, name, price" -> ['ID', 'name', 'price']

        Args:
            text: Requirements text

        Returns:
            List of field names
        """
        fields = []

        # Method 1: Find content in parentheses
        paren_pattern = r'\(([^)]+)\)'
        matches = re.findall(paren_pattern, text)

        for match in matches:
            # Split by comma or Korean conjunctions
            field_list = re.split(r'[,、，]\s*|(?:및|과|와)\s+', match)

            for field_name in field_list:
                field_name = field_name.strip()
                if field_name and len(field_name) > 0:
                    fields.append(field_name)

        # Method 2: Extract from "with fields for ..." or "with ... fields" patterns
        if not fields:
            field_patterns = [
                r'with\s+fields?\s+for\s+([^.]+)',
                r'with\s+([^.]+)\s+fields?',
                r'containing\s+fields?\s*:?\s*([^.]+)',
                r'includes?\s+fields?\s*:?\s*([^.]+)',
            ]

            for pattern in field_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    field_text = match.group(1).strip()
                    # Split by comma and 'and'
                    field_list = re.split(r',\s*(?:and\s+)?|\s+and\s+', field_text)

                    for field_name in field_list:
                        field_name = field_name.strip()
                        # Remove common prefixes
                        field_name = re.sub(r'^(?:a|an|the)\s+', '', field_name, flags=re.IGNORECASE)
                        if field_name and len(field_name) > 1 and len(field_name) < 50:
                            fields.append(field_name)
                    break

        logger.debug(f"Extracted fields from text: {fields}")
        return fields

    def extract_entities(self, text: str, fields_from_parens: List[str] = None) -> List[Entity]:
        """
        Extract business entities from the requirements text.

        Args:
            text: Normalized requirements text
            fields_from_parens: Fields extracted from parentheses

        Returns:
            List of Entity objects
        """
        if fields_from_parens is None:
            fields_from_parens = []

        entities = []

        # Remove parentheses content for entity name extraction
        text_without_parens = re.sub(r'\([^)]+\)', '', text)

        # IMPROVED: Better Korean entity patterns
        entity_patterns = [
            # "공통코드 관리를 위한 테이블" -> "공통코드"
            r'([가-힣a-zA-Z0-9]+(?:코드|그룹|정보|데이터))\s*(?:관리|테이블|엔티티)',
            # "테이블 생성" 앞에 나오는 명사
            r'([가-힣a-zA-Z0-9]+)\s*(?:테이블|엔티티|객체)\s*(?:생성|관리|을|를)',
            # "~을/를 위한"
            r'([가-힣a-zA-Z0-9]+)\s*(?:을|를)\s*위한',
        ]

        # English patterns
        english_entity_patterns = [
            r'(?:create|design|build|need)\s+(?:a|an)?\s*(\w+)\s+(?:table|entity|master)',
            r'(\w+)\s+(?:table|entity|master)',
            r'(?:table|entity)\s+(?:for|to\s+manage)\s+(\w+)',
        ]

        # Try to extract entity name
        entity_name = None
        entity_description = text_without_parens.strip()

        # Try Korean patterns
        for pattern in entity_patterns:
            match = re.search(pattern, text_without_parens, re.IGNORECASE)
            if match:
                potential_name = match.group(1).strip()
                # Avoid common words
                if potential_name not in ['테이블', '위한', '관리', '생성', 'table', 'for', 'create']:
                    entity_name = potential_name
                    break

        # Try English patterns if no Korean match
        if not entity_name:
            for pattern in english_entity_patterns:
                match = re.search(pattern, text_without_parens, re.IGNORECASE)
                if match:
                    entity_name = match.group(1).strip()
                    break

        # Fallback to common entities
        if not entity_name:
            entity_name = self._infer_entity_name_from_fields(fields_from_parens)

        # Create attributes from parentheses fields (highest priority)
        attributes = []
        if fields_from_parens:
            for field_name in fields_from_parens:
                data_type, length = self.infer_data_types({"name": field_name})
                attributes.append({
                    "name": field_name,
                    "description": f"{field_name} 필드",
                    "data_type": data_type,
                    "length": length,
                    "is_key": self._is_key_field(field_name),
                    "is_mandatory": self._is_mandatory_field(field_name)
                })
        else:
            # Fallback to text-based extraction
            attributes = self.extract_attributes(text)

            # If extracted attributes contain only the entity name itself, it's not useful
            # Use default attributes for the entity type instead
            if len(attributes) == 1 and attributes[0]['name'] == entity_name:
                logger.debug(f"Only entity name extracted as attribute, using defaults for: {entity_name}")
                attributes = []

        # Add default attributes if none found OR if entity is a known type with standard fields
        if not attributes or self._should_use_default_attributes(entity_name, attributes):
            default_attrs = self._get_default_attributes_for_entity(entity_name or "Data")
            if default_attrs:
                logger.info(f"Using default attributes for entity type: {entity_name}")
                attributes = default_attrs

        # Create entity
        entity = Entity(
            name=entity_name or "Data",
            description=entity_description,
            attributes=attributes,
            relationships=[]
        )
        entities.append(entity)

        # Extract relationships
        for entity in entities:
            entity.relationships = self._extract_relationships(text, entity.name)

        return entities

    def extract_attributes(self, entity_text: str) -> List[Dict]:
        """
        Extract attributes from entity description text.

        Args:
            entity_text: Text describing the entity

        Returns:
            List of attribute dictionaries
        """
        attributes = []

        # Korean patterns to find attribute definitions
        attribute_patterns = [
            r'(\w+(?:코드|명|설명|번호|일자|시간|금액|수량|순서|플래그))\s*(?:,|과|와|및|\s)',
            r'(\w+)\s*(?:을|를|은|는)\s*(?:가집니다|포함합니다|저장합니다)',
            r'(\w+)\s*필드',
            r'(\w+)\s*속성'
        ]

        # English patterns to find attribute definitions
        english_attribute_patterns = [
            r'\b(\w+\s+(?:id|code|number|name|description|date|time|amount|price|quantity|status|flag))\b',
            r'(?:with|having|containing|includes?)\s+(?:fields?|attributes?|columns?)\s*:?\s*([^.;]+)',
            r'\b(product\s+\w+|customer\s+\w+|order\s+\w+|sales\s+\w+)\b',
            r'(?:fields?|attributes?|columns?)\s*:?\s*(\w+(?:\s*,\s*\w+)*)'
        ]

        found_attributes = set()

        # Try Korean patterns
        for pattern in attribute_patterns:
            matches = re.finditer(pattern, entity_text, re.IGNORECASE)
            for match in matches:
                attr_name = match.group(1).strip()
                if attr_name and len(attr_name) > 1:
                    found_attributes.add(attr_name)

        # Try English patterns
        for pattern in english_attribute_patterns:
            matches = re.finditer(pattern, entity_text, re.IGNORECASE)
            for match in matches:
                attr_text = match.group(1).strip()
                # Split by comma to handle lists like "id, name, price"
                if ',' in attr_text:
                    for attr in attr_text.split(','):
                        attr_name = attr.strip()
                        if attr_name and len(attr_name) > 1:
                            found_attributes.add(attr_name)
                else:
                    if attr_text and len(attr_text) > 1:
                        found_attributes.add(attr_text)

        # Convert to attribute dictionaries with inferred data types
        for attr_name in found_attributes:
            data_type, length = self.infer_data_types({"name": attr_name})

            attribute = {
                "name": attr_name,
                "description": f"{attr_name} field",
                "data_type": data_type,
                "length": length,
                "is_key": self._is_key_field(attr_name),
                "is_mandatory": self._is_mandatory_field(attr_name)
            }
            attributes.append(attribute)

        # Add standard fields if none found
        if not attributes:
            attributes = self._get_default_attributes()

        return attributes

    def infer_data_types(self, attribute: Dict) -> Tuple[str, Optional[int]]:
        """
        Infer appropriate ABAP data type for an attribute.
        
        Args:
            attribute: Attribute dictionary with name and description
            
        Returns:
            Tuple of (data_type, length)
        """
        attr_name = attribute.get("name", "").lower()
        
        # Check against predefined patterns
        for pattern, (data_type, length) in self.data_type_patterns.items():
            if re.search(pattern, attr_name, re.IGNORECASE):
                return data_type, length
        
        # Default fallback
        if len(attr_name) <= 10:
            return "CHAR", 20
        else:
            return "CHAR", 40

    def _normalize_text(self, text: str) -> str:
        """Normalize input text for better parsing."""
        # Remove extra whitespace and normalize line endings
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Normalize Korean particles and endings
        text = re.sub(r'(?:을|를)\s+', '을 ', text)
        text = re.sub(r'(?:은|는)\s+', '는 ', text)
        text = re.sub(r'(?:이|가)\s+', '가 ', text)
        
        return text

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences for analysis."""
        # Split on Korean sentence endings
        sentences = re.split(r'[.!?。]\s*', text)
        return [s.strip() for s in sentences if s.strip()]

    def _infer_entity_name_from_fields(self, fields: List[str]) -> str:
        """
        Infer entity name from field names.

        Args:
            fields: List of field names

        Returns:
            Inferred entity name
        """
        if not fields:
            return "Data"

        # Check for common patterns in field names
        for field in fields:
            field_lower = field.lower()
            # If we see "코드그룹" or similar, likely a code group table
            if '코드그룹' in field or 'code_group' in field_lower or 'group_code' in field_lower:
                return "공통코드" if any('코드' in f for f in fields) else "코드그룹"
            # If we see "product_id" or similar
            if 'product' in field_lower:
                return "Product"
            if 'customer' in field_lower:
                return "Customer"
            if 'order' in field_lower:
                return "Order"

        # Default to generic name
        return "MasterData"

    def _should_use_default_attributes(self, entity_name: str, current_attributes: List[Dict]) -> bool:
        """
        Determine if default attributes should be used for this entity type.

        Args:
            entity_name: Name of the entity
            current_attributes: Currently extracted attributes

        Returns:
            True if default attributes should be used
        """
        if not entity_name:
            return False

        entity_lower = entity_name.lower()

        # Known entity types that should always use default attributes
        known_entity_types = [
            '공통코드', 'common_code', 'commoncode',
            '코드그룹', 'code_group', 'codegroup',
            'product', 'customer', 'order', 'sales',
            'employee', 'vendor', 'supplier'
        ]

        # If entity is a known type and has very few attributes, use defaults
        if any(known_type in entity_lower for known_type in known_entity_types):
            if len(current_attributes) < 2:
                return True

        return False

    def _extract_business_rules(self, text: str) -> List[str]:
        """Extract business rules from requirements text."""
        rules = []
        
        rule_patterns = [
            r'(?:규칙|조건|제약|요구사항):\s*(.+?)(?:\.|$)',
            r'(?:반드시|필수적으로|꼭)\s+(.+?)(?:\.|$)',
            r'(?:할\s*수\s*있어야|가능해야)\s*(.+?)(?:\.|$)'
        ]
        
        for pattern in rule_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                rule = match.group(1).strip()
                if rule:
                    rules.append(rule)
        
        return rules

    def _extract_ui_requirements(self, text: str) -> List[str]:
        """Extract UI requirements from text."""
        ui_requirements = []
        
        ui_patterns = [
            r'(?:UI|화면|인터페이스|사용자)\s*(?:는|에서)?\s*(.+?)(?:\.|$)',
            r'(?:Fiori|Elements|List\s*Report|Object\s*Page)\s*(.+?)(?:\.|$)',
            r'(?:조회|생성|수정|삭제|검색)\s*(?:할\s*수\s*있어야|가능해야)\s*(.+?)(?:\.|$)'
        ]
        
        for pattern in ui_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                requirement = match.group(1).strip()
                if requirement:
                    ui_requirements.append(requirement)
        
        return ui_requirements

    def _infer_entities_from_context(self, text: str) -> List[Entity]:
        """Infer entities when no explicit patterns are found."""
        entities = []

        # Look for common business entity indicators (Korean)
        common_entities = {
            "공통코드": "공통코드 관리를 위한 엔티티",
            "코드그룹": "코드그룹 관리를 위한 엔티티",
            "사용자": "사용자 정보 관리를 위한 엔티티",
            "권한": "권한 관리를 위한 엔티티"
        }

        # English business entity indicators
        english_common_entities = {
            "product": "Product master data entity",
            "customer": "Customer information entity",
            "order": "Order management entity",
            "sales": "Sales data entity",
            "user": "User information entity",
            "employee": "Employee data entity",
            "invoice": "Invoice management entity",
            "item": "Item master data entity",
            "supplier": "Supplier information entity",
            "vendor": "Vendor management entity"
        }

        # Try Korean entities first
        for entity_name, description in common_entities.items():
            if entity_name in text:
                attributes = self._get_default_attributes_for_entity(entity_name)
                entity = Entity(
                    name=entity_name,
                    description=description,
                    attributes=attributes,
                    relationships=[]
                )
                entities.append(entity)

        # Try English entities if no Korean entities found
        if not entities:
            for entity_name, description in english_common_entities.items():
                if re.search(r'\b' + entity_name + r'\b', text, re.IGNORECASE):
                    attributes = self._get_default_attributes_for_entity(entity_name)
                    entity = Entity(
                        name=entity_name.capitalize(),
                        description=description,
                        attributes=attributes,
                        relationships=[]
                    )
                    entities.append(entity)
                    break  # Take the first match

        # If still no entities, create a generic entity from the text
        if not entities:
            # Try to extract a noun from the text
            words = re.findall(r'\b[A-Za-z]{3,}\b', text)
            if words:
                entity_name = words[0].capitalize()
                attributes = self._get_default_attributes()
                entity = Entity(
                    name=entity_name,
                    description=f"{entity_name} entity",
                    attributes=attributes,
                    relationships=[]
                )
                entities.append(entity)

        return entities

    def _extract_relationships(self, text: str, entity_name: str) -> List[Dict]:
        """Extract relationships for a specific entity."""
        relationships = []
        
        relationship_patterns = [
            rf'{entity_name}\s*(?:은|는)?\s*(\w+)\s*(?:에\s*)?속한다',
            rf'(\w+)\s*(?:은|는)?\s*{entity_name}\s*(?:을|를)?\s*(?:포함|참조)',
            rf'{entity_name}\s*(?:과|와)\s*(\w+)\s*(?:관계|연관)'
        ]
        
        for pattern in relationship_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                related_entity = match.group(1).strip()
                if related_entity != entity_name:
                    relationship = {
                        "type": "association",
                        "target_entity": related_entity,
                        "cardinality": "0..1"
                    }
                    relationships.append(relationship)
        
        return relationships

    def _is_key_field(self, field_name: str) -> bool:
        """Determine if a field should be a key field."""
        field_lower = field_name.lower()

        # Explicit key patterns (highest priority)
        key_patterns = [
            r'^uuid$', r'^guid$',  # UUID is always key
            r'코드그룹', r'code_group', r'group_code',  # Code group
            r'코드값', r'code_value', r'value_code',  # Code value
            r'코드$', r'^code$',  # Just "code" or "코드"
            r'번호$', r'number$',  # Ends with number
            r'_id$', r'^id$',  # ID fields
            r'_key$', r'^key$',  # Key fields
        ]

        for pattern in key_patterns:
            if re.search(pattern, field_lower):
                return True

        return False

    def _is_mandatory_field(self, field_name: str) -> bool:
        """Determine if a field should be mandatory."""
        mandatory_indicators = [
            '코드', '명', '이름',
            'id', '_id', 'name', '_name', 'code', '_code', 'number', '_number'
        ]
        field_lower = field_name.lower()
        return any(indicator in field_lower for indicator in mandatory_indicators)

    def _get_default_attributes(self) -> List[Dict]:
        """Get default attributes when none are found."""
        return [
            {
                "name": "코드",
                "description": "코드 필드",
                "data_type": "CHAR",
                "length": 10,
                "is_key": True,
                "is_mandatory": True
            },
            {
                "name": "코드명",
                "description": "코드명 필드",
                "data_type": "CHAR",
                "length": 40,
                "is_key": False,
                "is_mandatory": True
            },
            {
                "name": "설명",
                "description": "설명 필드",
                "data_type": "CHAR",
                "length": 255,
                "is_key": False,
                "is_mandatory": False
            }
        ]

    def _get_default_attributes_for_entity(self, entity_name: str) -> List[Dict]:
        """Get default attributes for specific entity types."""
        entity_lower = entity_name.lower()

        # Korean entities
        if "코드그룹" in entity_name:
            return [
                {
                    "name": "그룹코드",
                    "description": "그룹코드",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "그룹명",
                    "description": "그룹명",
                    "data_type": "CHAR",
                    "length": 40,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "설명",
                    "description": "설명",
                    "data_type": "CHAR",
                    "length": 255,
                    "is_key": False,
                    "is_mandatory": False
                }
            ]
        elif "공통코드" in entity_name:
            return [
                {
                    "name": "그룹코드",
                    "description": "그룹코드",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "코드",
                    "description": "코드",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "코드명",
                    "description": "코드명",
                    "data_type": "CHAR",
                    "length": 40,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "설명",
                    "description": "설명",
                    "data_type": "CHAR",
                    "length": 255,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "정렬순서",
                    "description": "정렬순서",
                    "data_type": "NUMC",
                    "length": 3,
                    "is_key": False,
                    "is_mandatory": False
                }
            ]
        # English entities
        elif "product" in entity_lower:
            return [
                {
                    "name": "product_id",
                    "description": "Product ID",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "product_name",
                    "description": "Product Name",
                    "data_type": "CHAR",
                    "length": 40,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "description",
                    "description": "Description",
                    "data_type": "CHAR",
                    "length": 255,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "price",
                    "description": "Price",
                    "data_type": "CURR",
                    "length": 15,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "currency",
                    "description": "Currency",
                    "data_type": "CHAR",
                    "length": 3,
                    "is_key": False,
                    "is_mandatory": False
                }
            ]
        elif any(word in entity_lower for word in ["customer", "supplier", "vendor"]):
            return [
                {
                    "name": f"{entity_lower}_id",
                    "description": f"{entity_name} ID",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "name",
                    "description": "Name",
                    "data_type": "CHAR",
                    "length": 40,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "address",
                    "description": "Address",
                    "data_type": "CHAR",
                    "length": 100,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "phone",
                    "description": "Phone Number",
                    "data_type": "CHAR",
                    "length": 20,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "email",
                    "description": "Email Address",
                    "data_type": "CHAR",
                    "length": 50,
                    "is_key": False,
                    "is_mandatory": False
                }
            ]
        elif "order" in entity_lower or "sales" in entity_lower:
            return [
                {
                    "name": f"{entity_lower}_number",
                    "description": f"{entity_name} Number",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": True,
                    "is_mandatory": True
                },
                {
                    "name": "order_date",
                    "description": "Order Date",
                    "data_type": "DATS",
                    "length": 8,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "customer_id",
                    "description": "Customer ID",
                    "data_type": "CHAR",
                    "length": 10,
                    "is_key": False,
                    "is_mandatory": True
                },
                {
                    "name": "total_amount",
                    "description": "Total Amount",
                    "data_type": "CURR",
                    "length": 15,
                    "is_key": False,
                    "is_mandatory": False
                },
                {
                    "name": "status",
                    "description": "Status",
                    "data_type": "CHAR",
                    "length": 1,
                    "is_key": False,
                    "is_mandatory": False
                }
            ]
        else:
            return self._get_default_attributes()