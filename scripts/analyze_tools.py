"""
Analyze all MCP tools to check which ones use requirements parsing.
"""

import os
import re
from pathlib import Path

tools_dir = Path(__file__).parent.parent / "src" / "tools"

print("=" * 80)
print("MCP Tools Analysis - Requirements Parsing")
print("=" * 80)
print()

tools_with_requirements = []
tools_without_requirements = []

for py_file in tools_dir.glob("*.py"):
    if py_file.name.startswith("__"):
        continue

    content = py_file.read_text(encoding='utf-8')

    # Check for requirements parameter
    has_text_requirements = bool(re.search(r'requirements:\s*str', content))
    has_dict_requirements = bool(re.search(r'requirements:\s*(?:Optional\[)?Dict', content))
    has_requirements_parser = bool(re.search(r'RequirementsParser|requirements_parser', content))

    tool_info = {
        "name": py_file.stem,
        "has_text_requirements": has_text_requirements,
        "has_dict_requirements": has_dict_requirements,
        "uses_parser": has_requirements_parser
    }

    if has_text_requirements or has_requirements_parser:
        tools_with_requirements.append(tool_info)
    else:
        tools_without_requirements.append(tool_info)

print("TOOLS WITH TEXT REQUIREMENTS PARSING:")
print("-" * 80)
for tool in tools_with_requirements:
    status = "[OK] Uses RequirementsParser" if tool['uses_parser'] else "[WARN] Has requirements but may not use parser"
    print(f"  - {tool['name']:30} {status}")
print()

print("TOOLS WITHOUT TEXT REQUIREMENTS:")
print("-" * 80)
for tool in tools_without_requirements:
    if tool['has_dict_requirements']:
        print(f"  - {tool['name']:30} (uses dict requirements - structured config)")
    else:
        print(f"  - {tool['name']:30} (no requirements parameter)")
print()

print("=" * 80)
print("SUMMARY:")
print(f"  Tools with text requirements: {len(tools_with_requirements)}")
print(f"  Tools without text requirements: {len(tools_without_requirements)}")
print("=" * 80)
