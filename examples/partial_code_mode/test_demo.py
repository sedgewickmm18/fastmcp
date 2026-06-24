"""Test script to verify the Demo PartialCodeMode Server functionality.

This script demonstrates and validates the key features of the demo server:
- Listing exposed tools
- Testing always-visible tools
- Discovering hidden tools via search
- Executing hidden tools via the execute tool

Run this script with:
    uv run python test_demo.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import the demo_server module
sys.path.insert(0, str(Path(__file__).parent))

from demo_server import mcp


async def test_tool_exposure():
    """Test that the expected tools are exposed."""
    print("=" * 60)
    print("TEST 1: Tool Exposure")
    print("=" * 60)
    
    tools = await mcp.list_tools()
    tool_names = [tool.name for tool in tools]
    
    print(f"\nTotal exposed tools: {len(tools)}")
    print("\nExposed tools:")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description[:50]}...")
    
    # Verify expected always-visible tools
    expected_visible = ["add", "get_status", "get_version", "search", "get_schema", "execute"]
    missing_tools = [name for name in expected_visible if name not in tool_names]
    
    if missing_tools:
        print(f"\n❌ FAIL: Missing expected tools: {missing_tools}")
        return False
    
    # Verify that hidden tools are NOT in the initial listing
    expected_hidden = ["subtract", "complex_analysis", "debug_log", "multiply"]
    unexpected_visible = [name for name in expected_hidden if name in tool_names]
    
    if unexpected_visible:
        print(f"\n❌ FAIL: Hidden tools should not be visible: {unexpected_visible}")
        return False
    
    print(f"\n✅ PASS: Tool exposure is correct")
    print(f"   - All {len(expected_visible)} expected tools are visible")
    print(f"   - Hidden tools are properly hidden")
    return True


async def test_always_visible_tools():
    """Test that always-visible tools work correctly."""
    print("\n" + "=" * 60)
    print("TEST 2: Always-Visible Tools")
    print("=" * 60)
    
    tests = [
        {
            "name": "add",
            "params": {"a": 5, "b": 3},
            "expected": 8,
            "description": "Add two numbers"
        },
        {
            "name": "get_status",
            "params": {},
            "expected": "System operational - all services running normally",
            "description": "Get system status"
        },
        {
            "name": "get_version",
            "params": {},
            "expected": "v2.0.0",
            "description": "Get system version"
        }
    ]
    
    all_passed = True
    for test in tests:
        print(f"\nTesting {test['name']}: {test['description']}")
        try:
            result = await mcp.call_tool(test['name'], test['params'])
            
            # Handle different result formats
            if isinstance(result, list) and len(result) > 0:
                result_value = result[0] if len(result) == 1 else result
            else:
                result_value = result
            
            if result_value == test['expected']:
                print(f"  ✅ PASS: Result = {result_value}")
            else:
                print(f"  ❌ FAIL: Expected {test['expected']}, got {result_value}")
                all_passed = False
        except Exception as e:
            print(f"  ❌ FAIL: Exception: {e}")
            all_passed = False
    
    return all_passed


async def test_discovery_search():
    """Test the search functionality for discovering hidden tools."""
    print("\n" + "=" * 60)
    print("TEST 3: Discovery - Search")
    print("=" * 60)
    
    search_queries = [
        ("analysis", "complex_analysis"),
        ("log", "debug_log"),
        ("multiply", "multiply"),
        ("subtract", "subtract")
    ]
    
    all_passed = True
    for query, expected_tool in search_queries:
        print(f"\nSearching for '{query}'...")
        try:
            result = await mcp.call_tool("search", {"query": query})
            result_str = str(result).lower()
            
            if expected_tool.lower() in result_str:
                print(f"  ✅ PASS: Found '{expected_tool}' in search results")
            else:
                print(f"  ❌ FAIL: Expected to find '{expected_tool}' in results")
                print(f"  Results: {result}")
                all_passed = False
        except Exception as e:
            print(f"  ❌ FAIL: Exception during search: {e}")
            all_passed = False
    
    return all_passed


async def test_discovery_get_schema():
    """Test the get_schema functionality."""
    print("\n" + "=" * 60)
    print("TEST 4: Discovery - Get Schema")
    print("=" * 60)
    
    print("\nGetting schema for 'complex_analysis'...")
    try:
        schema = await mcp.call_tool("get_schema", {"tools": ["complex_analysis"]})
        schema_str = str(schema).lower()
        
        # Check that the schema contains expected elements
        expected_elements = ["complex_analysis", "data", "depth"]
        missing_elements = [elem for elem in expected_elements if elem.lower() not in schema_str]
        
        if not missing_elements:
            print(f"  ✅ PASS: Schema contains expected elements")
            print(f"  Schema preview: {str(schema)[:150]}...")
        else:
            print(f"  ❌ FAIL: Missing expected elements: {missing_elements}")
            print(f"  Schema: {schema}")
            return False
    except Exception as e:
        print(f"  ❌ FAIL: Exception during schema retrieval: {e}")
        return False
    
    return True


async def test_discovery_execute():
    """Test the execute functionality to call hidden tools."""
    print("\n" + "=" * 60)
    print("TEST 5: Discovery - Execute")
    print("=" * 60)
    
    execute_tests = [
        {
            "name": "subtract",
            "code": 'result = await call_tool("subtract", {"a": 10, "b": 4})\nreturn result',
            "expected": 6,
            "description": "Subtract 4 from 10"
        },
        {
            "name": "complex_analysis",
            "code": 'result = await call_tool("complex_analysis", {"data": "test data", "depth": 3})\nreturn result',
            "expected": "Complex analysis of 'test data' at depth 3: Analysis complete",
            "description": "Perform complex analysis"
        },
        {
            "name": "multiply",
            "code": 'result = await call_tool("multiply", {"a": 2.5, "b": 4.0})\nreturn result',
            "expected": 10.0,
            "description": "Multiply 2.5 by 4.0"
        }
    ]
    
    all_passed = True
    for test in execute_tests:
        print(f"\nExecuting {test['name']}: {test['description']}")
        try:
            result = await mcp.call_tool("execute", {"code": test['code']})
            
            # Handle different result formats
            if isinstance(result, list) and len(result) > 0:
                result_value = result[0] if len(result) == 1 else result
            else:
                result_value = result
            
            if result_value == test['expected']:
                print(f"  ✅ PASS: Result = {result_value}")
            else:
                print(f"  ❌ FAIL: Expected {test['expected']}, got {result_value}")
                all_passed = False
        except Exception as e:
            print(f"  ❌ FAIL: Exception during execution: {e}")
            all_passed = False
    
    return all_passed


async def run_all_tests():
    """Run all test suites and report results."""
    print("\n" + "=" * 60)
    print("DEMO PARTIALCODEMODE SERVER TEST SUITE")
    print("=" * 60)
    print("\nThis test suite verifies the functionality of the demo server")
    print("including tool exposure, discovery, and execution capabilities.")
    print()
    
    results = {
        "Tool Exposure": await test_tool_exposure(),
        "Always-Visible Tools": await test_always_visible_tools(),
        "Discovery - Search": await test_discovery_search(),
        "Discovery - Get Schema": await test_discovery_get_schema(),
        "Discovery - Execute": await test_discovery_execute(),
    }
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    total_tests = len(results)
    passed_tests = sum(1 for passed in results.values() if passed)
    
    print(f"\nResults: {passed_tests}/{total_tests} test suites passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed! The demo server is working correctly.")
        return 0
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test suite(s) failed. Please review the output above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)