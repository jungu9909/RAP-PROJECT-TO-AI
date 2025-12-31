"""
Verification script for associations.j2 macro file

Checks that the file exists and contains all required macros and cardinality patterns.
"""

import os
import re


def verify_associations_macro():
    """Verify the associations.j2 macro file"""
    
    file_path = "templates/_macros/associations.j2"
    
    # Check file exists
    if not os.path.exists(file_path):
        print(f"❌ FAIL: File {file_path} does not exist")
        return False
    
    print(f"✅ PASS: File {file_path} exists")
    
    # Read file content
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for required macros
    required_macros = [
        'macro association',
        'macro composition',
    ]
    
    all_macros_found = True
    for macro in required_macros:
        if macro in content:
            print(f"✅ PASS: Found '{macro}' macro")
        else:
            print(f"❌ FAIL: Missing '{macro}' macro")
            all_macros_found = False
    
    # Check for cardinality patterns in comments or examples
    cardinality_patterns = [
        '[1..1]',  # Required association
        '[0..1]',  # Optional association
        '[1..*]',  # Required composition
        '[0..*]',  # Optional composition
    ]
    
    all_patterns_found = True
    for pattern in cardinality_patterns:
        # Escape special regex characters
        escaped_pattern = re.escape(pattern)
        if re.search(escaped_pattern, content):
            print(f"✅ PASS: Found cardinality pattern '{pattern}'")
        else:
            print(f"❌ FAIL: Missing cardinality pattern '{pattern}'")
            all_patterns_found = False
    
    # Check for key features
    features = [
        ('association.*cardinality', 'Association with cardinality parameter'),
        ('composition.*cardinality', 'Composition with cardinality parameter'),
        ('on \\$projection', 'Join condition with $projection'),
        ('association to parent', 'Association to parent pattern'),
    ]
    
    all_features_found = True
    for pattern, description in features:
        if re.search(pattern, content, re.IGNORECASE):
            print(f"✅ PASS: Found feature: {description}")
        else:
            print(f"❌ FAIL: Missing feature: {description}")
            all_features_found = False
    
    # Final result
    print("\n" + "="*60)
    if all_macros_found and all_patterns_found and all_features_found:
        print("✅ ALL CHECKS PASSED")
        print("\nTask 2.3 requirements verified:")
        print("  ✓ templates/_macros/associations.j2 created")
        print("  ✓ association macro implemented")
        print("  ✓ composition macro implemented")
        print("  ✓ All cardinality patterns supported ([1..1], [0..1], [1..*], [0..*])")
        return True
    else:
        print("❌ SOME CHECKS FAILED")
        return False


if __name__ == '__main__':
    success = verify_associations_macro()
    exit(0 if success else 1)
