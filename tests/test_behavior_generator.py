"""
Test cases for BehaviorGenerator.

This test file demonstrates the usage of BehaviorGenerator to generate
behavior definitions and implementations for SAP RAP applications.
"""

import json
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generators import (
    BehaviorGenerator,
    CDSViewGenerator,
    TableDesigner,
    ValidationDefinition,
    DeterminationDefinition,
    ActionDefinition
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_generate_behavior_definition():
    """Test generating a behavior definition for a CDS view."""
    logger.info("=" * 80)
    logger.info("Test: Generate Behavior Definition")
    logger.info("=" * 80)

    # Sample CDS view (simplified)
    sample_cds_view = {
        "view_name": "ZI_PRODUCT",
        "view_type": "interface",
        "code": """@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Product'
define root view entity ZI_PRODUCT
  as select from z_product
{
  key product_id as ProductId,
  product_name as ProductName,
  product_type as ProductType,
  price as Price,
  currency as Currency,
  created_by as CreatedBy,
  created_at as CreatedAt,
  last_changed_by as LastChangedBy,
  last_changed_at as LastChangedAt,
  local_last_changed_at as LocalLastChangedAt
}""",
        "dependencies": ["z_product"],
        "annotations": []
    }

    # Business requirements
    requirements = {
        "enable_draft": True,
        "enable_create": True,
        "enable_update": True,
        "enable_delete": True,
        "enable_etag": True,
        "enable_lock": True,
        "enable_authorization": True,
        "required_fields": ["product_name", "product_type", "price"],
        "actions": [
            {
                "name": "approve",
                "description": "Approve product for sale",
                "internal": False
            }
        ]
    }

    # Initialize generator
    generator = BehaviorGenerator()

    # Generate behavior definition
    behavior_def = generator.generate_behavior_definition(
        cds_view=sample_cds_view,
        scenario="managed",
        include_validations=True,
        include_determinations=True,
        include_actions=True,
        requirements=requirements
    )

    # Print results
    logger.info("\n" + "=" * 80)
    logger.info("Generated Behavior Definition:")
    logger.info("=" * 80)
    print(behavior_def["code"])

    # Save to file
    output_file = "tests/test_behavior_definition_result.bdef"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(behavior_def["code"])

    logger.info(f"\nBehavior definition saved to: {output_file}")

    # Save metadata as JSON
    metadata_file = "tests/test_behavior_definition_result.json"
    metadata = {
        "entity_name": behavior_def["entity_name"],
        "alias": behavior_def["alias"],
        "scenario": behavior_def["scenario"],
        "implementation_class": behavior_def["implementation_class"],
        "validations": behavior_def["validations"],
        "determinations": behavior_def["determinations"],
        "actions": behavior_def["actions"],
        "features": behavior_def["features"]
    }
    with open(metadata_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    logger.info(f"Metadata saved to: {metadata_file}")

    return behavior_def


def test_generate_behavior_implementation():
    """Test generating a behavior implementation class."""
    logger.info("\n" + "=" * 80)
    logger.info("Test: Generate Behavior Implementation")
    logger.info("=" * 80)

    # First generate behavior definition
    behavior_def = test_generate_behavior_definition()

    # Initialize generator
    generator = BehaviorGenerator()

    # Generate behavior implementation
    behavior_impl = generator.generate_behavior_implementation(
        behavior_definition=behavior_def,
        include_method_implementations=True
    )

    # Print results
    logger.info("\n" + "=" * 80)
    logger.info("Generated Behavior Implementation:")
    logger.info("=" * 80)
    print(behavior_impl["code"])

    # Save to file
    output_file = "tests/test_behavior_implementation_result.abap"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(behavior_impl["code"])

    logger.info(f"\nBehavior implementation saved to: {output_file}")

    # Save metadata as JSON
    metadata_file = "tests/test_behavior_implementation_result.json"
    metadata = {
        "class_name": behavior_impl["class_name"],
        "entity_name": behavior_impl["entity_name"],
        "methods": behavior_impl["methods"],
        "validations": behavior_impl["validations"],
        "determinations": behavior_impl["determinations"],
        "actions": behavior_impl["actions"]
    }
    with open(metadata_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    logger.info(f"Metadata saved to: {metadata_file}")

    return behavior_impl


def test_generate_validation_method():
    """Test generating individual validation method."""
    logger.info("\n" + "=" * 80)
    logger.info("Test: Generate Validation Method")
    logger.info("=" * 80)

    generator = BehaviorGenerator()

    # Define validation
    validation = ValidationDefinition(
        name="validatePrice",
        field="Price",
        on_save=True,
        on_create=True,
        on_update=True,
        description="Validate that price is positive",
        error_message="Price must be greater than zero"
    )

    # Generate method
    method_code = generator.generate_validation_method(
        validation=validation,
        entity_name="ZI_PRODUCT",
        alias="Product"
    )

    # Print result
    logger.info("\nGenerated Validation Method:")
    print(method_code)

    # Save to file
    output_file = "tests/test_validation_method_result.abap"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(method_code)

    logger.info(f"\nValidation method saved to: {output_file}")

    return method_code


def test_generate_determination_method():
    """Test generating individual determination method."""
    logger.info("\n" + "=" * 80)
    logger.info("Test: Generate Determination Method")
    logger.info("=" * 80)

    generator = BehaviorGenerator()

    # Define determination
    determination = DeterminationDefinition(
        name="setDefaultCurrency",
        field="Currency",
        on_modify=True,
        on_create=True,
        description="Set default currency to USD",
        target_fields=["Currency"]
    )

    # Generate method
    method_code = generator.generate_determination_method(
        determination=determination,
        entity_name="ZI_PRODUCT",
        alias="Product"
    )

    # Print result
    logger.info("\nGenerated Determination Method:")
    print(method_code)

    # Save to file
    output_file = "tests/test_determination_method_result.abap"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(method_code)

    logger.info(f"\nDetermination method saved to: {output_file}")

    return method_code


def test_generate_action_method():
    """Test generating individual action method."""
    logger.info("\n" + "=" * 80)
    logger.info("Test: Generate Action Method")
    logger.info("=" * 80)

    generator = BehaviorGenerator()

    # Define action
    action = ActionDefinition(
        name="approve",
        internal=False,
        description="Approve product for sale",
        update_fields=["Status", "ApprovedBy", "ApprovedAt"]
    )

    # Generate method
    method_code = generator.generate_action_method(
        action=action,
        entity_name="ZI_PRODUCT",
        alias="Product"
    )

    # Print result
    logger.info("\nGenerated Action Method:")
    print(method_code)

    # Save to file
    output_file = "tests/test_action_method_result.abap"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(method_code)

    logger.info(f"\nAction method saved to: {output_file}")

    return method_code


def test_generate_early_numbering():
    """Test generating early numbering method."""
    logger.info("\n" + "=" * 80)
    logger.info("Test: Generate Early Numbering Method")
    logger.info("=" * 80)

    generator = BehaviorGenerator()

    # Generate method
    method_code = generator.generate_early_numbering(
        entity_name="ZI_PRODUCT",
        alias="Product",
        key_field="ProductId",
        number_range="01",
        object_name="ZPROD"
    )

    # Print result
    logger.info("\nGenerated Early Numbering Method:")
    print(method_code)

    # Save to file
    output_file = "tests/test_early_numbering_method_result.abap"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(method_code)

    logger.info(f"\nEarly numbering method saved to: {output_file}")

    return method_code


def run_all_tests():
    """Run all test cases."""
    logger.info("\n" + "=" * 80)
    logger.info("RUNNING ALL BEHAVIOR GENERATOR TESTS")
    logger.info("=" * 80 + "\n")

    try:
        # Test 1: Behavior Definition
        test_generate_behavior_definition()

        # Test 2: Behavior Implementation (includes test 1)
        # Already called in test 1

        # Test 3: Validation Method
        test_generate_validation_method()

        # Test 4: Determination Method
        test_generate_determination_method()

        # Test 5: Action Method
        test_generate_action_method()

        # Test 6: Early Numbering
        test_generate_early_numbering()

        logger.info("\n" + "=" * 80)
        logger.info("ALL TESTS COMPLETED SUCCESSFULLY!")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"\n{'=' * 80}")
        logger.error(f"TEST FAILED: {str(e)}")
        logger.error("=" * 80)
        raise


if __name__ == "__main__":
    run_all_tests()
