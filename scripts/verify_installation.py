"""
Verify MCP server installation and updated code.
"""

import sys
from pathlib import Path

print("=" * 80)
print("MCP Server Installation Verification")
print("=" * 80)
print()

# Check Python version
print(f"✓ Python version: {sys.version}")
print()

# Check if files exist
src_path = Path(__file__).parent.parent / "src"
files_to_check = [
    "src/generators/requirements_parser.py",
    "src/generators/table_designer.py",
    "src/tools/generate_table.py",
    "src/server.py"
]

print("Checking required files:")
for file_path in files_to_check:
    full_path = Path(__file__).parent.parent / file_path
    exists = "✓" if full_path.exists() else "✗"
    print(f"  {exists} {file_path}")
print()

# Check for English support in requirements_parser.py
parser_file = Path(__file__).parent.parent / "src/generators/requirements_parser.py"
if parser_file.exists():
    content = parser_file.read_text(encoding='utf-8')
    has_english_keywords = "'table', 'entity'" in content
    has_english_patterns = "english_entity_patterns" in content
    has_english_entities = "english_common_entities" in content

    print("Checking English language support:")
    print(f"  {'✓' if has_english_keywords else '✗'} English keywords in __init__")
    print(f"  {'✓' if has_english_patterns else '✗'} English entity patterns")
    print(f"  {'✓' if has_english_entities else '✗'} English common entities")
    print()

    if has_english_keywords and has_english_patterns and has_english_entities:
        print("✓ All English language support features are present!")
    else:
        print("✗ Some English language features are missing!")
        print("  Please ensure the code was saved correctly.")
else:
    print("✗ requirements_parser.py not found!")
print()

# Check table_designer.py for double underscore fix
designer_file = Path(__file__).parent.parent / "src/generators/table_designer.py"
if designer_file.exists():
    content = designer_file.read_text(encoding='utf-8')
    has_prefix_fix = 'table_name = f"{prefix}{english_name}"' in content

    print("Checking table name fix:")
    print(f"  {'✓' if has_prefix_fix else '✗'} Table name double underscore fixed")
    print()
else:
    print("✗ table_designer.py not found!")
print()

print("=" * 80)
print("Verification Complete!")
print()
print("If all checks passed, restart Claude Desktop and try again.")
print("=" * 80)
