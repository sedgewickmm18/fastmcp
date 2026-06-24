"""Demo MCP Server showcasing PartialCodeMode functionality.

This is a standalone demo server that demonstrates selective tool exposure
using the PartialCodeMode transform. Some tools are immediately visible
while others are hidden but discoverable through search, get_schema, and execute.

Run this server with:
    uv run python examples/partial_code_mode/demo_server.py

Or via FastMCP:
    fastmcp run examples/partial_code_mode/demo_server.py
"""

from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode


# Create the FastMCP server with clear instructions
mcp = FastMCP(
    "Demo PartialCodeMode Server",
    instructions=(
        "This server demonstrates partial tool exposure. "
        "Core tools (add, get_status, get_version) are immediately visible. "
        "Additional tools can be discovered using the `search`, `get_schema`, "
        "and `execute` tools provided by PartialCodeMode."
    ),
)


# =============================================================================
# Always-Visible Tools (Core functionality)
# =============================================================================

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers together.
    
    This tool is always visible because its name is in always_visible_names.
    It provides basic arithmetic operations that are commonly needed.
    
    Args:
        a: First number to add
        b: Second number to add
    
    Returns:
        The sum of the two numbers
    """
    return a + b


@mcp.tool(tags={"core", "public"})
def get_status() -> str:
    """Get the current system status.
    
    This tool is always visible because it has the 'core' tag.
    It provides essential system information that should always be accessible.
    
    Returns:
        A string describing the current system status
    """
    return "System operational - all services running normally"


@mcp.tool(tags={"core"})
def get_version() -> str:
    """Get the current version of the system.
    
    This tool is always visible because it has the 'core' tag.
    It provides version information for the system.
    
    Returns:
        The current version string
    """
    return "v2.0.0"


# =============================================================================
# Hidden-but-Discoverable Tools (Advanced functionality)
# =============================================================================

@mcp.tool
def subtract(a: int, b: int) -> int:
    """Subtract b from a.
    
    This tool is hidden but discoverable via search.
    It provides basic arithmetic subtraction operations.
    
    Args:
        a: The number to subtract from
        b: The number to subtract
    
    Returns:
        The result of the subtraction
    """
    return a - b


@mcp.tool(tags={"advanced"})
def complex_analysis(data: str, depth: int = 5) -> str:
    """Perform complex analysis on the provided data.
    
    This tool is hidden but discoverable via search (tagged 'advanced').
    It demonstrates more sophisticated functionality that requires discovery.
    
    Args:
        data: The input data to analyze
        depth: Analysis depth level (1-10, default 5)
    
    Returns:
        A string containing the analysis results
    """
    return f"Complex analysis of '{data}' at depth {depth}: Analysis complete"


@mcp.tool(tags={"internal"})
def debug_log(level: str, message: str) -> str:
    """Log a debug message.
    
    This tool is hidden but discoverable via search (tagged 'internal').
    It provides logging functionality for debugging purposes.
    
    Args:
        level: Log level (debug, info, warning, error)
        message: The message to log
    
    Returns:
        A formatted log entry
    """
    return f"[{level.upper()}] {message}"


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers.
    
    This tool is hidden but discoverable via search.
    It provides basic arithmetic multiplication operations.
    
    Args:
        a: First number to multiply
        b: Second number to multiply
    
    Returns:
        The product of the two numbers
    """
    return a * b


# =============================================================================
# Apply the PartialCodeMode Transform
# =============================================================================

mcp.add_transform(
    PartialCodeMode(
        # Tools with these names are always visible
        always_visible_names=["add"],
        
        # Tools with any of these tags are always visible
        always_visible_tags={"core", "public"},
        
        # Customize execute tool for better discoverability
        execute_tool_name="execute",
        execute_description=(
            "Execute Python code to call discovered tools. "
            "Use `await call_tool(tool_name, params)` to execute tools. "
            "This allows you to access hidden tools that you discovered via search."
        ),
        
        # Limit tool calls per execution for safety
        max_tool_calls=50,
    )
)


# =============================================================================
# Resulting Tool Exposure
# =============================================================================
# Immediately visible tools:
# - add (from always_visible_names)
# - get_status (from 'core' and 'public' tags)
# - get_version (from 'core' tag)
# - search (discovery tool for finding hidden tools)
# - get_schema (discovery tool for inspecting tool schemas)
# - execute (discovery tool for calling hidden tools)
#
# Hidden but discoverable tools:
# - subtract (can be found via search)
# - complex_analysis (can be found via search)
# - debug_log (can be found via search)
# - multiply (can be found via search)


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    mcp.run()