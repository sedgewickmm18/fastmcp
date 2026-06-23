"""Partial CodeMode Transform for FastMCP.

This package provides PartialCodeMode, a transform that extends FastMCP's CodeMode
to allow configuring which tools remain immediately visible while hiding others
behind discovery tools (search, get_schema, execute).

Example usage::

    from fastmcp import FastMCP
    from partial_code_mode import PartialCodeMode

    mcp = FastMCP("My Server")

    @mcp.tool
    def add(a: int, b: int) -> int:
        return a + b

    @mcp.tool(tags={"core"})
    def status() -> str:
        return "operational"

    # Apply PartialCodeMode transform
    mcp.add_transform(
        PartialCodeMode(
            always_visible_names=["add"],
            always_visible_tags={"core"},
        )
    )
"""

from partial_code_mode import PartialCodeMode

__all__ = ["PartialCodeMode"]

__version__ = "1.0.0"