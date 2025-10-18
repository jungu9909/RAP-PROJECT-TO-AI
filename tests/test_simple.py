"""Simple MCP Tools Test"""

import sys
import json
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.tools.generate_table import generate_table_design
from src.tools.generate_full_program import generate_full_rap_program


async def test_table():
    print("\n" + "="*70)
    print("TEST: Generate Table Design")
    print("="*70)
    
    requirements = "공통코드 관리 시스템. 코드그룹, 코드값, 설명, 정렬순서를 관리합니다."
    
    result = await generate_table_design(
        requirements=requirements,
        naming_prefix="Z_",
        include_audit_fields=True,
        include_uuid_key=True
    )
    
    print(f"Status: {result.get('status')}")
    if result.get('status') == 'error':
        print(f"Error: {result.get('error')}")
    else:
        table = result.get('table_design', {})
        print(f"Table: {table.get('table_name')}")
        print(f"Fields: {len(table.get('fields', []))}")
    
    return result


async def test_full_program():
    print("\n" + "="*70)
    print("TEST: Generate Full RAP Program")
    print("="*70)
    
    requirements = "공통코드 관리 시스템. 코드그룹, 코드값, 설명, 정렬순서를 관리합니다."
    
    result = await generate_full_rap_program(
        requirements=requirements,
        naming_prefix="Z_",
        scenario="managed"
    )
    
    print(f"Status: {result.get('status')}")
    if result.get('status') == 'error':
        print(f"Error: {result.get('error')}")
    else:
        program = result.get('rap_program', {})
        print(f"Tables: {len(program.get('tables', []))}")
        print(f"CDS Views: {len(program.get('cds_views', []))}")
        print(f"Has Behavior: {program.get('behavior_definition') is not None}")
    
    return result


async def main():
    print("\nSAP RAP Pattern Analyzer - Simple Tool Test\n")
    
    # Test table generation
    table_result = await test_table()
    
    # Test full program generation
    full_result = await test_full_program()
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Table Generation: {table_result.get('status')}")
    print(f"Full Program: {full_result.get('status')}")
    
    if table_result.get('status') == 'success' and full_result.get('status') == 'success':
        print("\nAll tests PASSED!")
        return 0
    else:
        print("\nSome tests FAILED!")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
