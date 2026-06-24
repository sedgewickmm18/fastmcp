# Demo PartialCodeMode Server

A demonstration MCP server that showcases the PartialCodeMode transform functionality with selective tool exposure.

## Overview

This demo server illustrates how PartialCodeMode allows you to configure which tools remain immediately visible while hiding others behind discovery tools (`search`, `get_schema`, `execute`). This provides a middle ground between full tool exposure and complete tool hiding.

### Key Features

- **Selective Tool Exposure**: Core tools are immediately visible
- **Discovery Workflow**: Hidden tools can be found via search and executed
- **Practical Example**: Real-world tool organization with tags and names
- **Ready to Run**: Fully functional MCP server with clear instructions

## Tool Exposure

### Always Visible Tools

These tools appear immediately when the server starts:

- **`add`**: Add two numbers together (always visible by name)
- **`get_status`**: Get the current system status (always visible by `core` and `public` tags)
- **`get_version`**: Get the current system version (always visible by `core` tag)
- **`search`**: Discovery tool to find hidden tools by keyword
- **`get_schema`**: Discovery tool to inspect tool schemas
- **`execute`**: Discovery tool to call hidden tools via Python code

### Hidden but Discoverable Tools

These tools are not immediately visible but can be accessed through the discovery workflow:

- **`subtract`**: Subtract two numbers (can be found via search)
- **`complex_analysis`**: Perform complex data analysis (tagged `advanced`)
- **`debug_log`**: Log debug messages (tagged `internal`)
- **`multiply`**: Multiply two numbers (can be found via search)

## Installation & Setup

### Prerequisites

- Python 3.10 or higher
- uv (for dependency management)
- FastMCP framework

### Quick Start

1. **Navigate to the partial_code_mode directory:**
   ```bash
   cd examples/partial_code_mode
   ```

2. **Run the server directly:**
   ```bash
   uv run python demo_server.py
   ```

3. **Or use FastMCP CLI:**
   ```bash
   fastmcp run demo_server.py
   ```

### Integration with MCP Clients

The included `fastmcp.json` configuration file allows easy integration with MCP clients:

```json
{
  "mcpServers": {
    "demo-partial-code-mode": {
      "command": "uv",
      "args": [
        "run",
        "python",
        "examples/partial_code_mode/demo_server.py"
      ],
      "env": {},
      "description": "Demo MCP Server showcasing PartialCodeMode functionality"
    }
  }
}
```

## Usage Examples

### Direct Tool Calls (Always Visible)

```python
# Call always-visible tools directly
result = await mcp.call_tool("add", {"a": 5, "b": 3})
# Returns: 8

result = await mcp.call_tool("get_status", {})
# Returns: "System operational - all services running normally"

result = await mcp.call_tool("get_version", {})
# Returns: "v2.0.0"
```

### Discovery Workflow

#### Step 1: Search for Hidden Tools

```python
# Search for analysis tools
search_result = await mcp.call_tool("search", {"query": "analysis"})
# Returns information about complex_analysis tool

# Search for logging tools
search_result = await mcp.call_tool("search", {"query": "log"})
# Returns information about debug_log tool

# Search for arithmetic tools
search_result = await mcp.call_tool("search", {"query": "multiply"})
# Returns information about multiply tool
```

#### Step 2: Get Tool Schema

```python
# Get the schema for a specific tool
schema = await mcp.call_tool("get_schema", {"tools": ["complex_analysis"]})
# Returns the tool's parameter schema and documentation
```

#### Step 3: Execute Hidden Tools

```python
# Use the execute tool to call hidden tools
execute_code = """
result = await call_tool("subtract", {"a": 10, "b": 4})
return result
"""
result = await mcp.call_tool("execute", {"code": execute_code})
# Returns: 6

# Call complex_analysis with parameters
execute_code = """
result = await call_tool("complex_analysis", {"data": "sample data", "depth": 3})
return result
"""
result = await mcp.call_tool("execute", {"code": execute_code})
# Returns: "Complex analysis of 'sample data' at depth 3: Analysis complete"
```

## Configuration Details

### PartialCodeMode Settings

The server uses the following PartialCodeMode configuration:

```python
PartialCodeMode(
    # Tools with these names are always visible
    always_visible_names=["add"],
    
    # Tools with any of these tags are always visible
    always_visible_tags={"core", "public"},
    
    # Execute tool customization
    execute_tool_name="execute",
    execute_description=(
        "Execute Python code to call discovered tools. "
        "Use `await call_tool(tool_name, params)` to execute tools. "
        "This allows you to access hidden tools that you discovered via search."
    ),
    
    # Safety limit for tool calls
    max_tool_calls=50,
)
```

### Visibility Rules

A tool is **always visible** if:
- Its name is in `always_visible_names` (exact match), **OR**
- It has any tag in `always_visible_tags` (tag intersection)

Otherwise, it is **hidden but discoverable** via the discovery tools.

## Tool Tags Used

- **`core`**: Essential system tools (get_status, get_version)
- **`public`**: Public-facing tools (get_status)
- **`advanced`**: Advanced functionality (complex_analysis)
- **`internal`**: Internal debugging tools (debug_log)

## Testing

Run the demo script to test the server functionality:

```bash
uv run python test_demo.py
```

This will demonstrate:
- Listing all exposed tools
- Searching for hidden tools
- Calling always-visible tools directly
- Using execute to call hidden tools

## Files Included

- **`demo_server.py`**: The main MCP server implementation
- **`fastmcp.json`**: Configuration file for MCP client integration
- **`test_demo.py`**: Test script to verify server functionality
- **`README_DEMO.md`**: This documentation file

## How It Works

1. **Server Initialization**: The FastMCP server is created with clear instructions
2. **Tool Registration**: Various tools are registered with different tags
3. **Transform Application**: PartialCodeMode transform is applied to filter tool exposure
4. **Discovery Tools**: Search, get_schema, and execute tools are automatically added
5. **Client Interaction**: Clients can see always-visible tools and discover hidden ones

## Benefits of PartialCodeMode

- **Reduced Complexity**: Clients see fewer tools initially, reducing cognitive load
- **Progressive Discovery**: Users can find tools as needed without overwhelming lists
- **Flexible Configuration**: Mix name-based and tag-based visibility rules
- **Full Accessibility**: All tools remain accessible through discovery mechanisms
- **Clear Organization**: Tags and names help categorize tools logically

## Troubleshooting

### Server Won't Start

Ensure you have the required dependencies:
```bash
uv sync
```

### Tools Not Visible

Check that:
- The PartialCodeMode transform is properly applied
- Tool names/tags match the visibility configuration
- The server is running without errors

### Discovery Tools Not Working

Verify that:
- The discovery tools (search, get_schema, execute) are present
- You're using the correct tool names in your calls
- The execute code is properly formatted with `await call_tool()`

## Advanced Usage

For more advanced usage patterns, see:

- [`example.py`](example.py): More comprehensive usage examples
- [`USAGE_GUIDE.md`](USAGE_GUIDE.md): Detailed usage guide
- [`README.md`](README.md): Full PartialCodeMode documentation

## Support

For issues or questions about PartialCodeMode, please refer to the main documentation or create an issue in the FastMCP repository.