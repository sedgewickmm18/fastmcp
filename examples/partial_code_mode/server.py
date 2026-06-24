"""MCP server using PartialCodeMode with a discovery-driven prompt.

This server demonstrates selective tool exposure: a handful of tools are
always visible while the rest (including `complex_analysis`) must be
discovered via the `search` / `get_schema` / `execute` tools before they
can be used.

Run with:
    uv run python examples/partial_code_mode/server.py
Or over MCP (stdio transport, the default):
    fastmcp run examples/partial_code_mode/server.py
"""

from fastmcp import FastMCP
from fastmcp.prompts import Message, PromptResult

from partial_code_mode import PartialCodeMode


# ---------------------------------------------------------------------------
# Server definition
# ---------------------------------------------------------------------------

mcp = FastMCP(
    "Partial Discovery Server",
    instructions=(
        "This server uses partial tool exposure. "
        "Core tools (add, get_status, get_version) are immediately visible. "
        "Additional tools can be found with `search`, their schemas inspected "
        "with `get_schema`, and invoked via the `execute` tool."
    ),
)


# --- Always-visible tools (core / public) ----------------------------------


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers together.

    Always visible because its name is in always_visible_names.
    """
    return a + b


@mcp.tool(tags={"core", "public"})
def get_status() -> str:
    """Get the current system status.

    Always visible because it has the 'core' tag.
    """
    return "System operational - all services running"


@mcp.tool(tags={"core"})
def get_version() -> str:
    """Get the current version of the system.

    Always visible because it has the 'core' tag.
    """
    return "v1.2.3"


# --- Hidden-but-discoverable tools -----------------------------------------


@mcp.tool
def subtract(a: int, b: int) -> int:
    """Subtract b from a.

    Hidden but discoverable via search.
    """
    return a - b


@mcp.tool(tags={"advanced"})
def complex_analysis(data: str, depth: int = 5) -> str:
    """Perform complex analysis on the provided data.

    Hidden but discoverable via search (tagged 'advanced').

    Args:
        data: The input data to analyse.
        depth: Analysis depth level (1-10, default 5).
    """
    return f"Complex analysis of '{data}' at depth {depth}: Analysis complete"


@mcp.tool(tags={"internal"})
def debug_log(level: str, message: str) -> str:
    """Log a debug message.

    Hidden but discoverable via search (tagged 'internal').

    Args:
        level: Log level (debug, info, warning, error).
        message: The message to log.
    """
    return f"[{level.upper()}] {message}"


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers.

    Hidden but discoverable via search.
    """
    return a * b


# ---------------------------------------------------------------------------
# Apply the PartialCodeMode transform
# ---------------------------------------------------------------------------

mcp.add_transform(
    PartialCodeMode(
        # Tools visible immediately
        always_visible_names=["add"],
        always_visible_tags={"core", "public"},
        # Execute tool settings
        execute_tool_name="execute",
        execute_description=(
            "Execute Python code to call discovered tools. "
            "Use `await call_tool(tool_name, params)` to invoke any tool."
        ),
        max_tool_calls=50,
    )
)

# After the transform the exposed surface is:
#   Immediately visible : add, get_status, get_version, search, get_schema, execute
#   Hidden-but-discoverable : subtract, complex_analysis, debug_log, multiply


# ---------------------------------------------------------------------------
# Prompt: discover-and-run complex_analysis
# ---------------------------------------------------------------------------


@mcp.prompt
def run_complex_analysis(data: str, depth: int = 5) -> PromptResult:
    """Guide an agent to discover and invoke the complex_analysis tool.

    The prompt walks through the three-step discovery workflow:
    1. Search for the tool by keyword.
    2. Retrieve its full parameter schema.
    3. Execute it via the `execute` tool.

    Args:
        data: The input data to pass to complex_analysis.
        depth: Analysis depth level (1-10).
    """
    user_message = (
        "I need you to perform a complex analysis using the tools available "
        "on this server. The tool is not immediately visible, so you will "
        "need to discover it first. Please follow these steps:\n\n"
        "**Step 1 – Search for the tool**\n"
        'Call the `search` tool with query `"analysis"` to find tools '
        "related to data analysis. Review the results and identify the tool "
        "named `complex_analysis`.\n\n"
        "**Step 2 – Inspect its schema**\n"
        'Call `get_schema` with `tools=["complex_analysis"]` to learn the '
        "exact parameters it expects.\n\n"
        "**Step 3 – Execute the analysis**\n"
        "Use the `execute` tool with the following Python snippet:\n\n"
        "```python\n"
        f'result = await call_tool("complex_analysis", {{"data": {data!r}, "depth": {depth}}})\n'
        "return result\n"
        "```\n\n"
        "Return the final analysis result to me."
    )
    return PromptResult(
        messages=[Message(user_message, role="user")],
        description="Discovery-driven complex_analysis workflow",
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
