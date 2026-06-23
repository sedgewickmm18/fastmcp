# Partial CodeMode Transform

A FastMCP transform that extends CodeMode to allow selective tool exposure with discovery capabilities.

## Overview

`PartialCodeMode` enables you to configure which tools remain immediately visible while hiding others behind discovery tools (`search`, `get_schema`, `execute`). This provides a middle ground between full tool exposure and complete tool hiding.

## Features

- **Selective Exposure**: Configure which tools are always visible by name or tags
- **Discovery Tools**: Hidden tools remain accessible via search and schema queries
- **No Code Modifications**: Works as an importable transform without changing FastMCP
- **Flexible Configuration**: Support for both name-based and tag-based visibility rules

## Installation

Copy the `partial_code_mode.py` file to your project directory and import it:

```python
from partial_code_mode import PartialCodeMode
```

## Quick Start

```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("My Server")

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@mcp.tool(tags={"core"})
def get_status() -> str:
    """Get system status."""
    return "operational"

@mcp.tool
def complex_analysis(data: str) -> str:
    """Perform complex analysis."""
    return f"Analysis: {data}"

# Apply PartialCodeMode transform
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add"],
        always_visible_tags={"core"},
    )
)
```

## Result

- **Always Visible**: `add` (by name), `get_status` (by tag)
- **Hidden but Discoverable**: `complex_analysis` (via search)
- **Discovery Tools**: `search`, `get_schema`, `execute`

## Configuration

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `always_visible_names` | `list[str]` | `None` | Tool names to always expose |
| `always_visible_tags` | `set[str]` | `None` | Tools with these tags to always expose |
| `discovery_tools` | `list[DiscoveryToolFactory]` | `None` | Custom discovery tool factories |
| `sandbox_provider` | `SandboxProvider` | `MontySandboxProvider` | Custom sandbox provider |
| `execute_tool_name` | `str` | `"execute"` | Name for the execute tool |
| `execute_description` | `str | None` | `None` | Custom description for execute tool |
| `max_tool_calls` | `int | None` | `50` | Maximum tool calls per execute() |

### Visibility Rules

A tool is **always visible** if:
- Its name is in `always_visible_names` (exact match), **OR**
- It has any tag in `always_visible_tags` (tag intersection)

Otherwise, it is **hidden but discoverable**.

## Examples

### Example 1: Name-Based Visibility

```python
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add", "subtract", "multiply"],
    )
)
```

### Example 2: Tag-Based Visibility

```python
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"core", "public", "essential"},
    )
)
```

### Example 3: Combined Name and Tag Visibility

```python
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["critical_tool"],
        always_visible_tags={"core", "public"},
    )
)
```

### Example 4: Custom Discovery Tools

```python
from fastmcp.experimental.transforms.code_mode import (
    Search,
    GetSchemas,
    GetTags,
)

mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add"],
        discovery_tools=[Search(), GetSchemas(), GetTags()],
    )
)
```

### Example 5: Custom Sandbox Settings

```python
from fastmcp.experimental.transforms.code_mode import MontySandboxProvider

# Custom sandbox with different limits
sandbox = MontySandboxProvider(limits={"max_duration_secs": 60.0, "max_memory": 200_000_000})

mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add"],
        sandbox_provider=sandbox,
    )
)
```

## Discovery Tools

### Search Tool

Search for tools by query string:

```python
result = await mcp.call_tool("search", {
    "query": "analysis",
    "tags": ["advanced"],  # Optional: filter by tags
    "detail": "detailed",  # "brief", "detailed", or "full"
    "limit": 10,          # Optional: max results
})
```

### Get Schema Tool

Get parameter schemas for specific tools:

```python
result = await mcp.call_tool("get_schema", {
    "tools": ["complex_analysis", "debug_log"],
    "detail": "detailed",  # "brief", "detailed", or "full"
})
```

### Execute Tool

Execute tool calls using Python code:

```python
result = await mcp.call_tool("execute", {
    "code": """
# Call hidden tools
analysis_result = await call_tool("complex_analysis", {
    "data": "sample",
    "depth": 5
})

# Call multiple tools in sequence
status = await call_tool("get_status", {})
log_result = await call_tool("debug_log", {
    "level": "info",
    "message": "Analysis complete"
})

return {
    "analysis": analysis_result,
    "status": status,
    "log": log_result
}
"""
})
```

## Advanced Usage

### Combining with Other Transforms

```python
from fastmcp.server.transforms import Namespace

# Apply namespace first, then PartialCodeMode
mcp.add_transform(Namespace("api"))
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["api_add"],
        always_visible_tags={"core"},
    )
)
```

### Dynamic Visibility

For dynamic visibility based on runtime conditions, create a custom transform:

```python
from fastmcp.server.transforms.catalog import CatalogTransform

class DynamicVisibility(CatalogTransform):
    def __init__(self, visibility_check):
        super().__init__()
        self.visibility_check = visibility_check
    
    async def transform_tools(self, tools):
        return [t for t in tools if self.visibility_check(t)]

# Use with PartialCodeMode
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add"],
        always_visible_tags={"core"},
    )
)
```

## Best Practices

1. **Tag Your Tools**: Use tags to group related tools for easier visibility management
2. **Start Conservative**: Begin with few always-visible tools, add more as needed
3. **Document Discovery**: Include clear descriptions so search works effectively
4. **Test Discovery**: Verify hidden tools are discoverable via search before deploying
5. **Consider Context**: Choose always-visible tools based on common use cases

## Comparison with Alternatives

| Feature | Full Exposure | CodeMode | PartialCodeMode |
|---------|---------------|----------|-----------------|
| All tools visible | ✅ | ❌ | ⚠️ (configurable) |
| Discovery tools | ❌ | ✅ | ✅ |
| Search capability | ❌ | ✅ | ✅ |
| Tool filtering | ❌ | ❌ | ✅ |
| Configurable visibility | ❌ | ❌ | ✅ |

## Troubleshooting

### Tool Not Visible

If a tool should be always visible but isn't:

1. Check if the name matches exactly (case-sensitive)
2. Verify the tool has the correct tag
3. Ensure the transform is applied after tool registration

### Discovery Tools Not Working

If discovery tools aren't finding hidden tools:

1. Verify tools have good descriptions and parameter names
2. Check that the search query is relevant
3. Ensure hidden tools aren't being filtered by other transforms

### Execute Tool Errors

If the execute tool fails:

1. Check sandbox limits (memory, duration)
2. Verify `call_tool` syntax is correct
3. Ensure tool names and parameters are valid

## License

This transform is provided as-is for use with FastMCP. Refer to the FastMCP license for terms.

## Contributing

Contributions are welcome! Please ensure:
- Code follows FastMCP patterns
- Tests are included
- Documentation is updated

## See Also

- [FastMCP Documentation](https://gofastmcp.com)
- [CodeMode Transform](fastmcp_slim/fastmcp/experimental/transforms/code_mode.py)
- [Transform System](fastmcp_slim/fastmcp/server/transforms/)