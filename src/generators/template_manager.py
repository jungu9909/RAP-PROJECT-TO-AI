"""
Template Manager for SAP RAP Code Generation

This module provides template management functionality for generating
SAP RAP artifacts using Jinja2-style templates.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class TemplateManager:
    """
    Manages code generation templates for SAP RAP artifacts.
    
    Provides template loading, caching, and rendering functionality
    using a Jinja2-style template syntax.
    """
    
    def __init__(self, template_dir: str = "templates"):
        """
        Initialize the TemplateManager.
        
        Args:
            template_dir: Directory containing template files (relative to project root)
        """
        self.template_dir = template_dir
        self.templates: Dict[str, str] = {}
        self._load_templates()
    
    def get_template(self, template_name: str) -> str:
        """
        Get a template by name.
        
        Args:
            template_name: Name of the template (without extension)
            
        Returns:
            Template content as string
            
        Raises:
            KeyError: If template not found
        """
        if template_name not in self.templates:
            raise KeyError(f"Template '{template_name}' not found. Available templates: {list(self.templates.keys())}")
        
        return self.templates[template_name]
    
    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        Render a template with the given context using Jinja2-style syntax.
        
        Supports the following template syntax:
        - {{ variable }} - Variable substitution
        - {% if condition %} ... {% endif %} - Conditional blocks
        - {% for item in items %} ... {% endfor %} - Loop blocks
        - {{ variable|upper }} - Filters (upper, lower, title)
        
        Args:
            template_name: Name of the template to render
            context: Dictionary of variables to substitute in the template
            
        Returns:
            Rendered template as string
            
        Raises:
            KeyError: If template not found
            ValueError: If template syntax is invalid
        """
        template = self.get_template(template_name)
        
        try:
            rendered = self._render(template, context)
            return rendered
        except Exception as e:
            logger.error(f"Error rendering template '{template_name}': {e}")
            raise ValueError(f"Failed to render template '{template_name}': {e}")
    
    def _load_templates(self) -> None:
        """
        Load all templates from the template directory.
        
        Scans the template directory for .j2 files and loads them into memory.
        Template names are derived from filenames without the .j2 extension.
        """
        template_path = Path(self.template_dir)
        
        if not template_path.exists():
            logger.warning(f"Template directory '{self.template_dir}' does not exist. Creating it.")
            template_path.mkdir(parents=True, exist_ok=True)
            return
        
        # Load all .j2 template files
        for template_file in template_path.glob("*.j2"):
            template_name = template_file.stem  # Filename without extension
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    self.templates[template_name] = f.read()
                logger.debug(f"Loaded template: {template_name}")
            except Exception as e:
                logger.error(f"Failed to load template '{template_file}': {e}")
        
        logger.info(f"Loaded {len(self.templates)} templates from '{self.template_dir}'")
    
    def _render(self, template: str, context: Dict[str, Any]) -> str:
        """
        Internal method to render a template with context.
        
        Implements a simple Jinja2-style template engine supporting:
        - Variable substitution: {{ variable }}
        - Conditionals: {% if condition %} ... {% endif %}
        - Loops: {% for item in items %} ... {% endfor %}
        - Filters: {{ variable|filter }}
        
        Args:
            template: Template string
            context: Context dictionary
            
        Returns:
            Rendered string
        """
        result = template
        
        # Process for loops first
        result = self._process_for_loops(result, context)
        
        # Process if statements
        result = self._process_conditionals(result, context)
        
        # Process variable substitutions with filters
        result = self._process_variables(result, context)
        
        return result
    
    def _process_variables(self, template: str, context: Dict[str, Any]) -> str:
        """
        Process variable substitutions with optional filters.
        
        Supports: {{ variable }}, {{ variable|upper }}, {{ variable|lower }}, {{ variable|title }}
        """
        # Pattern to match {{ variable }} or {{ variable|filter }}
        pattern = r'\{\{\s*([a-zA-Z_][a-zA-Z0-9_\.]*)\s*(?:\|\s*([a-zA-Z_]+))?\s*\}\}'
        
        def replace_var(match):
            var_path = match.group(1)
            filter_name = match.group(2)
            
            # Get value from context using dot notation
            value = self._get_nested_value(context, var_path)
            
            if value is None:
                logger.warning(f"Variable '{var_path}' not found in context")
                return ""
            
            # Convert to string
            value_str = str(value)
            
            # Apply filter if specified
            if filter_name:
                value_str = self._apply_filter(value_str, filter_name)
            
            return value_str
        
        return re.sub(pattern, replace_var, template)
    
    def _process_conditionals(self, template: str, context: Dict[str, Any]) -> str:
        """
        Process if/endif conditional blocks.
        
        Supports: {% if variable %} ... {% endif %}
        """
        # Pattern to match {% if condition %} ... {% endif %}
        pattern = r'\{%\s*if\s+([a-zA-Z_][a-zA-Z0-9_\.]*)\s*%\}(.*?)\{%\s*endif\s*%\}'
        
        def replace_conditional(match):
            condition_var = match.group(1)
            content = match.group(2)
            
            # Get value from context
            value = self._get_nested_value(context, condition_var)
            
            # Evaluate truthiness
            if self._is_truthy(value):
                return content
            else:
                return ""
        
        return re.sub(pattern, replace_conditional, template, flags=re.DOTALL)
    
    def _process_for_loops(self, template: str, context: Dict[str, Any]) -> str:
        """
        Process for/endfor loop blocks.
        
        Supports: {% for item in items %} ... {% endfor %}
        """
        # Pattern to match {% for item in items %} ... {% endfor %}
        pattern = r'\{%\s*for\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+in\s+([a-zA-Z_][a-zA-Z0-9_\.]*)\s*%\}(.*?)\{%\s*endfor\s*%\}'
        
        def replace_loop(match):
            item_var = match.group(1)
            items_var = match.group(2)
            loop_content = match.group(3)
            
            # Get items from context
            items = self._get_nested_value(context, items_var)
            
            if not items:
                logger.warning(f"Loop variable '{items_var}' not found or empty in context")
                return ""
            
            if not isinstance(items, (list, tuple)):
                logger.warning(f"Loop variable '{items_var}' is not iterable")
                return ""
            
            # Render loop content for each item
            result_parts = []
            for item in items:
                # Create new context with loop item
                loop_context = context.copy()
                loop_context[item_var] = item
                
                # Render loop content with item context
                rendered_content = self._render(loop_content, loop_context)
                result_parts.append(rendered_content)
            
            return "".join(result_parts)
        
        return re.sub(pattern, replace_loop, template, flags=re.DOTALL)
    
    def _get_nested_value(self, context: Dict[str, Any], path: str) -> Any:
        """
        Get a value from context using dot notation.
        
        Example: "entity.name" -> context["entity"]["name"]
        
        Args:
            context: Context dictionary
            path: Dot-separated path to value
            
        Returns:
            Value at path, or None if not found
        """
        parts = path.split('.')
        value = context
        
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return None
        
        return value
    
    def _is_truthy(self, value: Any) -> bool:
        """
        Evaluate truthiness of a value.
        
        Args:
            value: Value to evaluate
            
        Returns:
            True if value is truthy, False otherwise
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (list, tuple, dict, str)):
            return len(value) > 0
        if isinstance(value, (int, float)):
            return value != 0
        return True
    
    def _apply_filter(self, value: str, filter_name: str) -> str:
        """
        Apply a filter to a value.
        
        Supported filters:
        - upper: Convert to uppercase
        - lower: Convert to lowercase
        - title: Convert to title case
        
        Args:
            value: Value to filter
            filter_name: Name of filter to apply
            
        Returns:
            Filtered value
        """
        filters = {
            'upper': lambda v: v.upper(),
            'lower': lambda v: v.lower(),
            'title': lambda v: v.title(),
        }
        
        if filter_name in filters:
            return filters[filter_name](value)
        else:
            logger.warning(f"Unknown filter '{filter_name}', returning value unchanged")
            return value
    
    def reload_templates(self) -> None:
        """
        Reload all templates from disk.
        
        Useful for development when templates are modified.
        """
        self.templates.clear()
        self._load_templates()
        logger.info("Templates reloaded")
    
    def list_templates(self) -> list:
        """
        Get a list of all available template names.
        
        Returns:
            List of template names
        """
        return list(self.templates.keys())
