"""
ADT Code Generator Script

This script generates SAP RAP code by calling the HTTP API server.
Can be used as ADT External Tool or standalone.

Usage:
    python adt_generate.py "Business requirements" [output_dir]

Example:
    python adt_generate.py "고객 주문 관리 시스템" ./generated
"""

import sys
import json
import argparse
from pathlib import Path
import requests
from typing import Optional

# API Configuration
API_BASE = "http://localhost:8000"
API_TIMEOUT = 300  # 5 minutes

def check_server_health() -> bool:
    """Check if API server is running"""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def generate_full_program(
    requirements: str,
    output_dir: str = ".",
    naming_prefix: str = "Z_",
    scenario: str = "managed"
) -> bool:
    """
    Generate full RAP program
    
    Args:
        requirements: Business requirements
        output_dir: Output directory path
        naming_prefix: Naming prefix for all artifacts
        scenario: Behavior scenario (managed/unmanaged)
    
    Returns:
        True if successful, False otherwise
    """
    
    url = f"{API_BASE}/api/generate/full-program"
    payload = {
        "requirements": requirements,
        "naming_prefix": naming_prefix,
        "scenario": scenario,
        "include_validations": True,
        "include_actions": [],
        "app_type": "list_report",
        "binding_type": "odata_v4_ui",
        "include_audit_fields": True,
        "include_uuid_key": False
    }
    
    print("=" * 80)
    print("SAP RAP Code Generator")
    print("=" * 80)
    print(f"Requirements: {requirements}")
    print(f"Naming Prefix: {naming_prefix}")
    print(f"Scenario: {scenario}")
    print(f"Output Directory: {output_dir}")
    print(f"API Endpoint: {url}")
    print("-" * 80)
    
    try:
        print("Sending request to API server...")
        response = requests.post(url, json=payload, timeout=API_TIMEOUT)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("status") == "success":
            print("✅ Generation successful!\n")
            
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Save artifacts
            artifacts = result.get("artifacts", {})
            if not artifacts:
                print("⚠️  No artifacts generated")
                return False
            
            print(f"📁 Saving {len(artifacts)} files to {output_path.absolute()}...\n")
            
            for name, content in artifacts.items():
                file_path = output_path / name
                file_path.write_text(content, encoding="utf-8")
                print(f"  ✓ {name} ({len(content)} bytes)")
            
            # Save full result as JSON
            result_file = output_path / "generation_result.json"
            result_file.write_text(
                json.dumps(result, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )
            print(f"\n  ✓ generation_result.json (complete result)")
            
            # Print summary
            print("\n" + "=" * 80)
            print("Generation Summary")
            print("=" * 80)
            
            summary = result.get("summary", {})
            for key, value in summary.items():
                print(f"  {key}: {value}")
            
            print("\n✅ All files saved successfully!")
            print(f"📂 Location: {output_path.absolute()}")
            
            return True
            
        else:
            print(f"❌ Generation failed: {result.get('error')}")
            if result.get("details"):
                print(f"   Details: {result.get('details')}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timeout (>5 minutes)")
        print("   Try with simpler requirements or check server logs")
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server")
        print(f"   Make sure server is running: python -m src --http")
        print(f"   Expected URL: {API_BASE}")
        return False
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error {e.response.status_code}")
        try:
            error_data = e.response.json()
            print(f"   Error: {error_data.get('error', 'Unknown error')}")
        except:
            print(f"   Response: {e.response.text[:200]}")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(
        description="Generate SAP RAP code from business requirements",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate with default settings
  python adt_generate.py "고객 주문 관리 시스템"
  
  # Specify output directory
  python adt_generate.py "직원 관리" ./generated
  
  # Custom naming prefix and scenario
  python adt_generate.py "재고 관리" -o ./out -p "ZMM_" -s unmanaged
  
  # Check server status
  python adt_generate.py --check-server
        """
    )
    
    parser.add_argument(
        "requirements",
        nargs="?",
        help="Business requirements describing the system to build"
    )
    
    parser.add_argument(
        "output_dir",
        nargs="?",
        default="./generated",
        help="Output directory path (default: ./generated)"
    )
    
    parser.add_argument(
        "-p", "--prefix",
        default="Z_",
        help="Naming prefix for all artifacts (default: Z_)"
    )
    
    parser.add_argument(
        "-s", "--scenario",
        choices=["managed", "unmanaged"],
        default="managed",
        help="Behavior scenario (default: managed)"
    )
    
    parser.add_argument(
        "--check-server",
        action="store_true",
        help="Check if API server is running"
    )
    
    args = parser.parse_args()
    
    # Check server status
    if args.check_server or not args.requirements:
        print("Checking API server status...")
        if check_server_health():
            print(f"✅ Server is running at {API_BASE}")
            print(f"   API Docs: {API_BASE}/docs")
            sys.exit(0)
        else:
            print(f"❌ Server is not responding at {API_BASE}")
            print(f"   Start server: python -m src --http")
            sys.exit(1)
    
    # Validate requirements
    if not args.requirements or not args.requirements.strip():
        parser.print_help()
        print("\n❌ Error: requirements are required")
        sys.exit(1)
    
    # Check server before generation
    if not check_server_health():
        print(f"❌ API server is not running at {API_BASE}")
        print(f"   Start server: python -m src --http")
        sys.exit(1)
    
    # Generate code
    success = generate_full_program(
        requirements=args.requirements,
        output_dir=args.output_dir,
        naming_prefix=args.prefix,
        scenario=args.scenario
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
