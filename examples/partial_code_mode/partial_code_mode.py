"""Partial CodeMode transform for selective tool exposure with discovery.

This module provides PartialCodeMode, a transform that extends FastMCP's CodeMode
to allow configuring which tools remain immediately visible while hiding others
behind discovery tools (search, get_schema, execute).

Example::

    from fastmcp import FastMCP
    from partial_code_mode import PartialCodeMode

    mcp = FastMCP("My Server")

    @mcp.tool
    def add(a: int, b: int) -> int:
        return a + b

    @mcp.tool(tags={"core"})
    def status() -> str:
        return "operational"

    # Add PartialCodeMode transform
    mcp.add_transform(
        PartialCodeMode(
            always_visible_names=["add"],
            always_visible_tags={"core"},
        )
    )
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from fastmcp.experimental.transforms.code_mode import (
    CodeMode,
    DiscoveryToolFactory,
    MontySandboxProvider,
    SandboxProvider,
)

if TYPE_CHECKING:
    from fastmcp.server.context import Context
    from fastmcp.tools.base import Tool
    from fastmcp.utilities.components import FastMCPComponent


class PartialCodeMode(CodeMode):
    """Transform that selectively exposes tools and provides discovery for hidden tools.
    
    This transform extends CodeMode but allows configuring which tools remain
    immediately visible while hiding others behind discovery tools (search, get_schema, execute).
    
    The always-visible tools are determined by:
    - Tool names in `always_visible_names` (exact match)
    - Tools with tags in `always_visible_tags` (tag intersection)
    
    All other tools are hidden but remain accessible through the discovery tools.

    Example::

        from fastmcp import FastMCP
        from partial_code_mode import PartialCodeMode

        mcp = FastMCP("My Server")

        @mcp.tool
        def add(a: int, b: int) -> int:
            return a + b

        @mcp.tool(tags={"core"})
        def status() -> str:
            return "operational"

        @mcp.tool
        def complex_analysis(data: str) -> str:
            return f"Analysis: {data}"

        # Add PartialCodeMode transform
        mcp.add_transform(
            PartialCodeMode(
                always_visible_names=["add"],
                always_visible_tags={"core"},
            )
        )

        # Result:
        # - 'add' and 'status' are immediately visible
        # - 'complex_analysis' is hidden but discoverable via search
        # - 'search', 'get_schema', and 'execute' tools are available

    Args:
        always_visible_names: Tool names that stay visible (e.g., ['tool1', 'tool2']).
            These tools appear in the initial tool listing alongside discovery tools.
        always_visible_tags: Tools with these tags stay visible (e.g., {'core', 'public'}).
            A tool with any of these tags will be always visible.
        discovery_tools: Custom discovery tool factories (defaults to Search + GetSchemas).
            Each factory receives a GetToolCatalog callable and returns a Tool.
        sandbox_provider: Custom sandbox provider for code execution.
            Defaults to MontySandboxProvider with safe resource limits.
        execute_tool_name: Name for the execute tool (default: "execute").
            Must not collide with discovery tool names or always-visible tool names.
        execute_description: Custom description for the execute tool.
            If None, a default description is provided.
        max_tool_calls: Maximum tool calls per execute() invocation (default: 50).
            Set to None for unlimited tool calls.
    """

    def __init__(
        self,
        *,
        always_visible_names: list[str] | None = None,
        always_visible_tags: set[str] | None = None,
        discovery_tools: list[DiscoveryToolFactory] | None = None,
        sandbox_provider: SandboxProvider | None = None,
        execute_tool_name: str = "execute",
        execute_description: str | None = None,
        max_tool_calls: int | None = 50,
    ) -> None:
        super().__init__(
            sandbox_provider=sandbox_provider,
            discovery_tools=discovery_tools,
            execute_tool_name=execute_tool_name,
            execute_description=execute_description,
            max_tool_calls=max_tool_calls,
        )
        self._always_visible_names = set(always_visible_names or [])
        self._always_visible_tags = always_visible_tags or set()

    def _is_always_visible(self, component: "FastMCPComponent") -> bool:
        """Check if a component should be always visible.

        A component is always visible if:
        - Its name is in `always_visible_names`, OR
        - It has any of the tags in `always_visible_tags`

        Args:
            component: The component to check.

        Returns:
            True if the component should be always visible, False otherwise.
        """
        # Check by name
        if component.name in self._always_visible_names:
            return True

        # Check by tags (intersection)
        if self._always_visible_tags and component.tags & self._always_visible_tags:
            return True

        return False

    async def transform_tools(self, tools: Sequence["Tool"]) -> Sequence["Tool"]:
        """Transform the tool catalog: keep always-visible tools, add discovery tools.

        This method overrides CodeMode.transform_tools to:
        1. Filter tools to keep only always-visible ones
        2. Add discovery tools (search, get_schema, etc.)
        3. Add the execute tool

        Args:
            tools: The complete tool catalog from all providers.

        Returns:
            A sequence containing always-visible tools followed by discovery tools.
        """
        # Keep only always-visible tools
        always_visible = [t for t in tools if self._is_always_visible(t)]
        
        # Add discovery tools and execute tool
        discovery_tools = self._build_discovery_tools()
        execute_tool = self._get_execute_tool()
        
        # Return: always-visible tools + discovery tools + execute tool
        return [*always_visible, *discovery_tools, execute_tool]

    async def get_tool(
        self,
        name: str,
        call_next,
        *,
        version,
    ) -> "Tool | None":
        """Get tool by name, handling both always-visible and synthetic tools.

        This method overrides CodeMode.get_tool to:
        1. Return discovery tools if requested
        2. Return execute tool if requested
        3. Delegate to call_next for always-visible tools
        4. Delegate to call_next for hidden tools (for execute tool to use)

        Args:
            name: The tool name to look up.
            call_next: Callable to get tool from downstream providers.
            version: Optional version filter.

        Returns:
            The requested tool, or None if not found.
        """
        # Check discovery tools
        for tool in self._build_discovery_tools():
            if tool.name == name:
                return tool

        # Check execute tool
        if name == self.execute_tool_name:
            return self._get_execute_tool()

        # Check always-visible tools first
        # We need to get all tools and filter for always-visible ones
        all_tools = await call_next(name, version=version)
        if all_tools and self._is_always_visible(all_tools):
            return all_tools

        # For hidden tools, also return them (execute tool needs access)
        # The execute tool will call this to get hidden tools
        return all_tools


__all__ = ["PartialCodeMode"]