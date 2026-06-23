"""Example demonstrating PartialCodeMode usage.

This example shows how to use the PartialCodeMode transform to selectively
expose tools while providing discovery capabilities for hidden tools.

Run this example with:
    python -m partial_code_mode.example
"""

from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode


# Create the FastMCP server
mcp = FastMCP("Partial CodeMode Example")


# Example tools with different visibility characteristics

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers together.
    
    This tool is always visible because it's in always_visible_names.
    """
    return a + b


@mcp.tool
def subtract(a: int, b: int) -> int:
    """Subtract b from a.
    
    This tool is hidden but discoverable via search.
    """
    return a - b


@mcp.tool(tags={"core", "public"})
def get_status() -> str:
    """Get the current system status.
    
    This tool is always visible because it has the 'core' tag.
    """
    return "System operational - all services running"


@mcp.tool(tags={"core"})
def get_version() -> str:
    """Get the current version of the system.
    
    This tool is always visible because it has the 'core' tag.
    """
    return "v1.2.3"


@mcp.tool(tags={"advanced"})
def complex_analysis(data: str, depth: int = 5) -> str:
    """Perform complex analysis on the provided data.
    
    This tool is hidden but discoverable via search.
    
    Args:
        data: The input data to analyze
        depth: Analysis depth level (1-10)
    """
    return f"Complex analysis of '{data}' at depth {depth}: Analysis complete"


@mcp.tool(tags={"internal"})
def debug_log(level: str, message: str) -> str:
    """Log a debug message.
    
    This tool is hidden but discoverable via search.
    
    Args:
        level: Log level (debug, info, warning, error)
        message: The message to log
    """
    return f"[{level.upper()}] {message}"


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers.
    
    This tool is hidden but discoverable via search.
    """
    return a * b


# Apply the PartialCodeMode transform
mcp.add_transform(
    PartialCodeMode(
        # Tools with these names are always visible
        always_visible_names=["add"],
        
        # Tools with any of these tags are always visible
        always_visible_tags={"core", "public"},
        
        # Optional: Customize discovery tools
        # discovery_tools=[CustomSearch(), CustomGetSchema()],
        
        # Optional: Customize sandbox settings
        # sandbox_provider=CustomSandboxProvider(),
        
        # Optional: Customize execute tool name and description
        execute_tool_name="execute",
        execute_description=(
            "Execute Python code to call discovered tools. "
            "Use `await call_tool(tool_name, params)` to execute tools."
        ),
        
        # Optional: Limit tool calls per execution
        max_tool_calls=50,
    )
)


# Resulting tool exposure:
# Immediately visible:
# - add (from always_visible_names)
# - get_status (from 'core' tag)
# - get_version (from 'core' tag)
# - search (discovery tool)
# - get_schema (discovery tool)
# - execute (discovery tool)
#
# Hidden but discoverable:
# - subtract (can be found via search)
# - complex_analysis (can be found via search)
# - debug_log (can be found via search)
# - multiply (can be found via search)


if __name__ == "__main__":
    import asyncio
    
    async def demo():
        """Demonstrate the tool exposure."""
        print("=== Tool Exposure Demo ===\n")
        
        # List all exposed tools
        tools = await mcp.list_tools()
        print(f"Exposed tools ({len(tools)}):")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        print("\n=== Discovery Demo ===\n")
        
        # Demonstrate search functionality
        print("Searching for 'analysis'...")
        search_result = await mcp.call_tool("search", {"query": "analysis"})
        print(search_result)
        
        print("\nSearching for 'log'...")
        search_result = await mcp.call_tool("search", {"query": "log"})
        print(search_result)
        
        print("\n=== Direct Tool Call Demo ===\n")
        
        # Call an always-visible tool directly
        print("Calling 'add' (always visible)...")
        result = await mcp.call_tool("add", {"a": 5, "b": 3})
        print(f"Result: {result}")
        
        print("\nCalling 'get_status' (always visible)...")
        result = await mcp.call_tool("get_status", {})
        print(f"Result: {result}")
        
        print("\n=== Execute Tool Demo ===\n")
        
        # Use execute tool to call hidden tools
        print("Using execute to call hidden 'subtract' tool...")
        execute_code = """
result = await call_tool("subtract", {"a": 10, "b": 4})
return result
"""
        result = await mcp.call_tool("execute", {"code": execute_code})
        print(f"Result: {result}")
        
        print("\nUsing execute to call hidden 'complex_analysis' tool...")
        execute_code = """
result = await call_tool("complex_analysis", {"data": "sample data", "depth": 3})
return result
"""
        result = await mcp.call_tool("execute", {"code": execute_code})
        print(f"Result: {result}")
    
    # Run the demo
    asyncio.run(demo())