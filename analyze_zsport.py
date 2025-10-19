"""
Analyze zsport project using analyze_custom_project tool.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.tools.analyze_custom import analyze_custom_project


async def main():
    """Analyze zsport project."""

    print("=" * 80)
    print("ZSPORT PROJECT ANALYSIS")
    print("=" * 80)
    print()

    # Repository details for zsport
    repo_url = "pangse/zsport"
    branch = "main"
    compare_with_official = True

    print(f"Repository: {repo_url}")
    print(f"Branch: {branch}")
    print(f"Compare with official SAP patterns: {compare_with_official}")
    print()
    print("Starting analysis...")
    print("-" * 80)
    print()

    try:
        # Execute analysis
        result = await analyze_custom_project(
            repository_url=repo_url,
            branch=branch,
            compare_with_official=compare_with_official
        )

        # Check status
        if result["status"] == "error":
            print("[ERROR] Analysis failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
            return

        print("[SUCCESS] Analysis completed successfully!")
        print()

        # ==================== SUMMARY ====================
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        summary = result.get("summary", {})
        print(f"Total files analyzed: {summary.get('total_files', 0)}")
        print(f"Patterns found: {summary.get('patterns_found', 0)}")
        print(f"  - CDS views: {summary.get('cds_view_count', 0)}")
        print(f"  - Behavior definitions: {summary.get('behavior_definition_count', 0)}")
        print(f"  - UI annotations: {summary.get('ui_annotation_count', 0)}")
        print()

        # View types breakdown
        view_types = summary.get('view_types', {})
        if view_types:
            print("View types found:")
            for view_type, count in view_types.items():
                print(f"  - {view_type}: {count}")
            print()

        # Behavior types breakdown
        behavior_types = summary.get('behavior_types', {})
        if behavior_types:
            print("Behavior types found:")
            for behavior_type, count in behavior_types.items():
                print(f"  - {behavior_type}: {count}")
            print()

        print(f"Naming consistency score: {summary.get('naming_consistency_score', 0.0):.2%}")
        print(f"Total deviations found: {summary.get('deviation_count', 0)}")
        print()

        # ==================== NAMING CONVENTIONS ====================
        print("=" * 80)
        print("NAMING CONVENTIONS")
        print("=" * 80)
        naming = result.get("naming_conventions", {})
        print(f"Overall consistency score: {naming.get('consistency_score', 0.0):.2%}")
        print()

        # Entity naming
        print("Entity Naming:")
        print(f"  Detected prefix pattern: {naming.get('entity_prefix', 'unknown')}")
        entity_patterns = naming.get("entity_patterns", {})
        if entity_patterns.get("patterns"):
            for pattern, details in entity_patterns["patterns"].items():
                percentage = details.get('percentage', 0)
                count = details.get('count', 0)
                print(f"  - {pattern}: {count} entities ({percentage:.1f}%)")
                examples = details.get('examples', [])[:3]
                if examples:
                    print(f"    Examples: {', '.join(examples)}")
        print()

        # Field naming
        print("Field Naming:")
        print(f"  Detected pattern: {naming.get('field_naming', 'unknown')}")
        field_patterns = naming.get("field_patterns", {})
        if field_patterns.get("patterns"):
            for pattern, details in field_patterns["patterns"].items():
                percentage = details.get('percentage', 0)
                count = details.get('count', 0)
                print(f"  - {pattern}: {count} fields ({percentage:.1f}%)")
                examples = details.get('examples', [])[:3]
                if examples:
                    print(f"    Examples: {', '.join(examples)}")
        print()

        # View naming details
        view_naming = naming.get("view_naming_details", {})
        if view_naming:
            print("View Naming:")
            print(f"  Convention: {view_naming.get('convention', 'unknown')}")
            print(f"  Total views: {view_naming.get('total_views', 0)}")
            patterns = view_naming.get("patterns", {})
            if patterns:
                for pattern, count in patterns.items():
                    print(f"  - {pattern}: {count}")
        print()

        # ==================== DEVIATIONS ====================
        deviations = result.get("deviations", [])
        print("=" * 80)
        print(f"DEVIATIONS FROM SAP STANDARDS ({len(deviations)} found)")
        print("=" * 80)

        if deviations:
            # Group by severity
            high = [d for d in deviations if d.get("severity") == "high"]
            medium = [d for d in deviations if d.get("severity") == "medium"]
            low = [d for d in deviations if d.get("severity") == "low"]

            for severity_name, severity_list in [("HIGH", high), ("MEDIUM", medium), ("LOW", low)]:
                if severity_list:
                    print(f"\n{severity_name} Severity ({len(severity_list)}):")
                    print("-" * 80)
                    for i, dev in enumerate(severity_list, 1):
                        category = dev.get("category", "unknown")
                        description = dev.get("description", "")
                        recommendation = dev.get("recommendation", "")
                        affected = dev.get("affected_count", 0)

                        print(f"{i}. Category: {category}")
                        print(f"   Description: {description}")
                        print(f"   Recommendation: {recommendation}")
                        print(f"   Affected items: {affected}")
                        print()
        else:
            print("[OK] No deviations found - project follows SAP standards!")
        print()

        # ==================== RECOMMENDATIONS ====================
        recommendations = result.get("recommendations", [])
        if recommendations:
            print("=" * 80)
            print(f"RECOMMENDATIONS ({len(recommendations)})")
            print("=" * 80)
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. {rec}")
            print()

        # ==================== SAMPLE PATTERNS ====================
        patterns = result.get("patterns", {})

        # CDS Views
        cds_views = patterns.get("cds_views", [])
        if cds_views:
            print("=" * 80)
            print(f"CDS VIEWS ({len(cds_views)} found)")
            print("=" * 80)
            for i, cds in enumerate(cds_views[:5], 1):  # Show first 5
                print(f"\n{i}. {cds.get('entity_name', 'N/A')}")
                print(f"   File: {cds.get('file_path', 'N/A')}")
                print(f"   View type: {cds.get('view_type', 'N/A')}")

                annotations = cds.get("annotations", [])
                if annotations:
                    print(f"   Annotations ({len(annotations)}): {', '.join([a.get('name', '') for a in annotations[:5]])}")

                fields = cds.get("fields", [])
                if fields:
                    print(f"   Fields ({len(fields)}): {', '.join([f.get('name', '') for f in fields[:5]])}")

                associations = cds.get("associations", [])
                if associations:
                    print(f"   Associations ({len(associations)}): {', '.join([a.get('name', '') for a in associations[:3]])}")

            if len(cds_views) > 5:
                print(f"\n... and {len(cds_views) - 5} more CDS views")
            print()

        # Behavior Definitions
        behaviors = patterns.get("behavior_definitions", [])
        if behaviors:
            print("=" * 80)
            print(f"BEHAVIOR DEFINITIONS ({len(behaviors)} found)")
            print("=" * 80)
            for i, behavior in enumerate(behaviors[:5], 1):  # Show first 5
                print(f"\n{i}. {behavior.get('entity_name', 'N/A')}")
                print(f"   File: {behavior.get('file_path', 'N/A')}")
                print(f"   Behavior type: {behavior.get('behavior_type', 'N/A')}")

                actions = behavior.get("actions", [])
                if actions:
                    print(f"   Actions ({len(actions)}): {', '.join([a.get('name', '') for a in actions[:5]])}")

                validations = behavior.get("validations", [])
                if validations:
                    print(f"   Validations ({len(validations)}): {', '.join([v.get('name', '') for v in validations[:5]])}")

                determinations = behavior.get("determinations", [])
                if determinations:
                    print(f"   Determinations ({len(determinations)}): {', '.join([d.get('name', '') for d in determinations[:5]])}")

            if len(behaviors) > 5:
                print(f"\n... and {len(behaviors) - 5} more behavior definitions")
            print()

        # UI Annotations
        ui_annotations = patterns.get("ui_annotations", [])
        if ui_annotations:
            print("=" * 80)
            print(f"UI ANNOTATIONS ({len(ui_annotations)} found)")
            print("=" * 80)
            for i, ui in enumerate(ui_annotations[:3], 1):  # Show first 3
                print(f"\n{i}. File: {ui.get('file_path', 'N/A')}")

                line_items = ui.get("ui_line_items", [])
                if line_items:
                    print(f"   Line items: {len(line_items)}")

                field_groups = ui.get("ui_field_groups", [])
                if field_groups:
                    print(f"   Field groups: {len(field_groups)}")

                facets = ui.get("ui_facets", [])
                if facets:
                    print(f"   Facets: {len(facets)}")

                header_info = ui.get("ui_header_info")
                if header_info:
                    print(f"   Header info: Yes")

            if len(ui_annotations) > 3:
                print(f"\n... and {len(ui_annotations) - 3} more files with UI annotations")
            print()

        # ==================== SAVE RESULTS ====================
        output_file = "zsport_analysis_result.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print("=" * 80)
        print(f"[SAVED] Full analysis result saved to: {output_file}")
        print("=" * 80)

    except Exception as e:
        print(f"[ERROR] Analysis failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
