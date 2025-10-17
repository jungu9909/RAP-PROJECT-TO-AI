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
            '코드', '그룹', '마스터', '트랜잭션'
        ]
        
        self.attribute_keywords = [
            '필드', '속성', '컬럼', '항목', '값', '데이터',
            '코드', '명', '설명', '번호', '일자', '시간'
        ]
        
        self.relationship_keywords = [
            '관계', '연관', '참조', '속한다', '포함', '연결',
            '외래키', 'FK', '부모', '자식'
        ]

        # ABAP data type mapping
        self.data_type_patterns = {
            r'코드|ID|번호': ('CHAR', 10),
            r'명|이름|제목': ('CHAR', 40),
            r'설명|내용|비고': ('CHAR', 255),
            r'일자|날짜': ('DATS', 8),
            r'시간': ('TIMS', 6),
            r'금액|가격|비용': ('CURR', 15),
            r'수량|개수': ('QUAN', 13),
            r'순서|순번': ('NUMC', 3),
            r'플래그|여부': ('CHAR', 1),
            r'이메일': ('CHAR', 50),
            r'전화번호': ('CHAR', 20),
            r'주소': ('CHAR', 100)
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
            
            # Extract entities from the text
            entities = self.extract_entities(normalized_text)
            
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

    def extract_entities(self, text: str) -> List[Entity]:
        """
        Extract business entities from the requirements text.
        
        Args:
            text: Normalized requirements text
            
        Returns:
            List of Entity objects
        """
        entities = []
        
        # Split text into sentences for analysis
        sentences = self._split_into_sentences(text)
        
        # Find entity definitions
        entity_patterns = [
            r'(\w+(?:코드|그룹|마스터|정보|데이터|테이블))\s*(?:은|는|을|를)?\s*(.{0,50}?)(?:가집니다|포함합니다|관리합니다)',
            r'(\w+)\s*(?:테이블|엔티티|객체)\s*(?:은|는)?\s*(.{0,50}?)(?:필요|생성|관리)',
            r'(\w+)\s*(?:을|를)\s*관리.*?(\w+(?:코드|명|설명|번호).*?)(?:가집니다|포함합니다)'
        ]
        
        for sentence in sentences:
            for pattern in entity_patterns:
                matches = re.finditer(pattern, sentence, re.IGNORECASE)
                for match in matches:
                    entity_name = match.group(1).strip()
                    description = match.group(2).strip() if len(match.groups()) > 1 else ""
                    
                    # Extract attributes for this entity
                    attributes = self.extract_attributes(sentence)
                    
                    # Check if entity already exists
                    existing_entity = next((e for e in entities if e.name == entity_name), None)
                    if existing_entity:
                        # Merge attributes
                        existing_entity.attributes.extend(attributes)
                    else:
                        entity = Entity(
                            name=entity_name,
                            description=description or f"{entity_name} 엔티티",
                            attributes=attributes,
                            relationships=[]
                        )
                        entities.append(entity)
        
        # If no entities found using patterns, try to infer from context
        if not entities:
            entities = self._infer_entities_from_context(text)
        
        # Extract relationships between entities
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
        
        # Patterns to find attribute definitions
        attribute_patterns = [
            r'(\w+(?:코드|명|설명|번호|일자|시간|금액|수량|순서|플래그))\s*(?:,|과|와|및|\s)',
            r'(\w+)\s*(?:을|를|은|는)\s*(?:가집니다|포함합니다|저장합니다)',
            r'(\w+)\s*필드',
            r'(\w+)\s*속성'
        ]
        
        found_attributes = set()
        
        for pattern in attribute_patterns:
            matches = re.finditer(pattern, entity_text, re.IGNORECASE)
            for match in matches:
                attr_name = match.group(1).strip()
                if attr_name and len(attr_name) > 1:
                    found_attributes.add(attr_name)
        
        # Convert to attribute dictionaries with inferred data types
        for attr_name in found_attributes:
            data_type, length = self.infer_data_types({"name": attr_name})
            
            attribute = {
                "name": attr_name,
                "description": f"{attr_name} 필드",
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
        
        # Look for common business entity indicators
        common_entities = {
            "공통코드": "공통코드 관리를 위한 엔티티",
            "코드그룹": "코드그룹 관리를 위한 엔티티",
            "사용자": "사용자 정보 관리를 위한 엔티티",
            "권한": "권한 관리를 위한 엔티티"
        }
        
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
        key_indicators = ['코드', 'id', '번호', 'key']
        return any(indicator in field_name.lower() for indicator in key_indicators)

    def _is_mandatory_field(self, field_name: str) -> bool:
        """Determine if a field should be mandatory."""
        mandatory_indicators = ['코드', 'id', '명', '이름']
        return any(indicator in field_name.lower() for indicator in mandatory_indicators)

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
        else:
            return self._get_default_attributes()