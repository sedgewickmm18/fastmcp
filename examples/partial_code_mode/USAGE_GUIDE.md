# Partial CodeMode Usage Guide

This guide provides detailed examples and patterns for using the PartialCodeMode transform in real-world scenarios.

## Table of Contents

1. [Basic Setup](#basic-setup)
2. [Common Patterns](#common-patterns)
3. [Real-World Examples](#real-world-examples)
4. [Advanced Techniques](#advanced-techniques)
5. [Migration Guide](#migration-guide)
6. [Performance Considerations](#performance-considerations)

## Basic Setup

### Minimal Configuration

```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("My Server")

# Define tools
@mcp.tool
def tool1():
    return "tool1"

@mcp.tool
def tool2():
    return "tool2"

# Apply transform with minimal config
mcp.add_transform(PartialCodeMode())

# Result: All tools hidden, only discovery tools visible
```

### Recommended Configuration

```python
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["essential_tool"],
        always_visible_tags={"core", "frequently_used"},
    )
)
```

## Common Patterns

### Pattern 1: Progressive Disclosure

Gradually expose complexity by starting with core tools only:

```python
@mcp.tool
def add(a: int, b: int) -> int:
    """Basic addition - always visible."""
    return a + b

@mcp.tool(tags={"math", "intermediate"})
def power(base: float, exp: float) -> float:
    """Exponentiation - hidden but discoverable."""
    return base ** exp

@mcp.tool(tags={"math", "advanced"})
def factorial(n: int) -> int:
    """Factorial calculation - hidden but discoverable."""
    if n < 0:
        raise ValueError("Negative numbers not supported")
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result

mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["add"],
        always_visible_tags={"core"},
    )
)
```

**Result**: LLMs start with simple `add`, discover `power` and `factorial` when needed.

### Pattern 2: Role-Based Access

Organize tools by user roles:

```python
@mcp.tool(tags={"public"})
def get_public_info():
    """Public information - visible to everyone."""
    return "Public data"

@mcp.tool(tags={"user"})
def get_user_profile(user_id: str):
    """User profile - requires user role."""
    return f"Profile for {user_id}"

@mcp.tool(tags={"admin"})
def delete_user(user_id: str):
    """Delete user - admin only."""
    return f"Deleted {user_id}"

# For general users
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"public"},
    )
)

# For logged-in users
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"public", "user"},
    )
)

# For administrators
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"public", "user", "admin"},
    )
)
```

### Pattern 3: API Versioning

Expose stable APIs while hiding experimental features:

```python
@mcp.tool(tags={"stable", "v1"})
def create_user_v1(name: str, email: str):
    """Stable user creation API."""
    return f"Created user: {name}"

@mcp.tool(tags={"stable", "v2"})
def create_user_v2(name: str, email: str, phone: str = None):
    """Enhanced user creation API."""
    return f"Created user: {name} (v2)"

@mcp.tool(tags={"experimental"})
def create_user_v3(name: str, email: str, phone: str, metadata: dict = None):
    """Experimental user creation with metadata."""
    return f"Created user: {name} (experimental)"

# Production: only stable APIs visible
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"stable"},
    )
)

# Development: include experimental tools
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"stable", "experimental"},
    )
)
```

## Real-World Examples

### Example 1: Data Processing Server

```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("Data Processing Server")

# Core tools - always visible
@mcp.tool(tags={"core"})
def load_data(source: str) -> dict:
    """Load data from a source."""
    return {"data": "loaded", "source": source}

@mcp.tool(tags={"core"})
def save_data(data: dict, destination: str) -> bool:
    """Save data to a destination."""
    return True

# Transformation tools - discoverable
@mcp.tool(tags={"transform", "filter"})
def filter_data(data: dict, condition: str) -> dict:
    """Filter data based on condition."""
    return {"filtered": data}

@mcp.tool(tags={"transform", "aggregate"})
def aggregate_data(data: dict, operation: str) -> dict:
    """Aggregate data with specified operation."""
    return {"aggregated": data}

@mcp.tool(tags={"transform", "join"})
def join_data(data1: dict, data2: dict, key: str) -> dict:
    """Join two datasets on a key."""
    return {"joined": [data1, data2]}

# Analysis tools - discoverable
@mcp.tool(tags={"analysis", "statistical"})
def calculate_statistics(data: dict) -> dict:
    """Calculate statistical measures."""
    return {"mean": 0, "median": 0, "std": 0}

@mcp.tool(tags={"analysis", "ml"})
def predict(data: dict, model: str) -> dict:
    """Make predictions using ML model."""
    return {"prediction": "result"}

# Apply PartialCodeMode
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"core"},
    )
)
```

**Result**: Users see `load_data` and `save_data`, discover transformations and analysis as needed.

### Example 2: E-commerce Server

```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("E-commerce API")

# Customer-facing tools
@mcp.tool(tags={"customer", "browse"})
def search_products(query: str, category: str = None) -> list:
    """Search for products."""
    return [f"Product: {query}"]

@mcp.tool(tags={"customer", "cart"})
def add_to_cart(product_id: str, quantity: int = 1) -> dict:
    """Add product to cart."""
    return {"cart": [{"product": product_id, "qty": quantity}]}

@mcp.tool(tags={"customer", "checkout"})
def checkout(cart_id: str) -> dict:
    """Process checkout."""
    return {"order_id": "12345"}

# Admin tools - discoverable via search
@mcp.tool(tags={"admin", "inventory"})
def update_inventory(product_id: str, quantity: int) -> bool:
    """Update product inventory."""
    return True

@mcp.tool(tags={"admin", "pricing"})
def update_price(product_id: str, price: float) -> bool:
    """Update product price."""
    return True

@mcp.tool(tags={"admin", "analytics"})
def get_sales_report(start_date: str, end_date: str) -> dict:
    """Generate sales report."""
    return {"sales": 1000, "orders": 50}

# Apply for customer view
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"customer"},
    )
)

# Apply for admin view
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"customer", "admin"},
    )
)
```

### Example 3: Development Tools Server

```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("Dev Tools Server")

# Essential tools
@mcp.tool(tags={"essential"})
def read_file(path: str) -> str:
    """Read file contents."""
    return f"Contents of {path}"

@mcp.tool(tags={"essential"})
def write_file(path: str, content: str) -> bool:
    """Write content to file."""
    return True

# Common development tools
@mcp.tool(tags={"dev", "git"})
def git_status() -> dict:
    """Get git status."""
    return {"status": "clean"}

@mcp.tool(tags={"dev", "git"})
def git_commit(message: str) -> dict:
    """Create git commit."""
    return {"commit": "abc123"}

# Testing tools
@mcp.tool(tags={"dev", "testing"})
def run_tests(pattern: str = None) -> dict:
    """Run test suite."""
    return {"passed": 10, "failed": 0}

@mcp.tool(tags={"dev", "testing"})
def run_coverage() -> dict:
    """Generate code coverage report."""
    return {"coverage": "95%"}

# Deployment tools
@mcp.tool(tags={"dev", "deploy"})
def deploy(environment: str) -> dict:
    """Deploy to environment."""
    return {"status": "deployed", "env": environment}

@mcp.tool(tags={"dev", "deploy"})
def rollback(deployment_id: str) -> dict:
    """Rollback deployment."""
    return {"status": "rolled_back"}

# Apply transform
mcp.add_transform(
    PartialCodeMode(
        always_visible_tags={"essential"},
    )
)
```

## Advanced Techniques

### Technique 1: Combining with Other Transforms

```python
from fastmcp.server.transforms import Namespace, ToolTransform
from fastmcp.tools.tool_transform import ToolTransformConfig

# Apply namespace first
mcp.add_transform(Namespace("myapp"))

# Apply partial code mode
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["myapp_add"],
    )
)

# Apply tool transformations
mcp.add_transform(
    ToolTransform({
        "myapp_subtract": ToolTransformConfig(
            name="myapp_difference",
        )
    })
)
```

### Technique 2: Dynamic Configuration

```python
class DynamicPartialCodeMode(PartialCodeMode):
    """PartialCodeMode with dynamic configuration."""
    
    def __init__(self, config_loader, **kwargs):
        super().__init__(**kwargs)
        self.config_loader = config_loader
        self._reload_config()
    
    def _reload_config(self):
        """Reload configuration from external source."""
        config = self.config_loader()
        self._always_visible_names = set(config.get("names", []))
        self._always_visible_tags = set(config.get("tags", set()))
    
    async def transform_tools(self, tools):
        """Reload config before transforming."""
        self._reload_config()
        return await super().transform_tools(tools)
```

### Technique 3: Conditional Exposure

```python
def get_visibility_config(user_role: str) -> dict:
    """Get visibility configuration based on user role."""
    configs = {
        "guest": {
            "names": ["public_info"],
            "tags": {"basic"},
        },
        "user": {
            "names": ["public_info", "user_profile"],
            "tags": {"basic", "personal"},
        },
        "admin": {
            "names": [],  # All tools accessible
            "tags": set(),  # No filtering
        }
    }
    return configs.get(user_role, configs["guest"])

# Apply based on user role
config = get_visibility_config(user_role="user")
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=config["names"],
        always_visible_tags=config["tags"],
    )
)
```

## Migration Guide

### From Full Exposure

**Before:**
```python
from fastmcp import FastMCP

mcp = FastMCP("Server")

@mcp.tool
def tool1(): pass
@mcp.tool
def tool2(): pass
# All tools visible
```

**After:**
```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("Server")

@mcp.tool
def tool1(): pass
@mcp.tool
def tool2(): pass

# Add transform with no always-visible tools
mcp.add_transform(PartialCodeMode())
```

### From CodeMode

**Before:**
```python
from fastmcp import FastMCP
from fastmcp.experimental.transforms.code_mode import CodeMode

mcp = FastMCP("Server")

@mcp.tool
def tool1(): pass
@mcp.tool
def tool2(): pass

# All tools hidden
mcp.add_transform(CodeMode())
```

**After:**
```python
from fastmcp import FastMCP
from partial_code_mode import PartialCodeMode

mcp = FastMCP("Server")

@mcp.tool
def tool1(): pass
@mcp.tool
def tool2(): pass

# Some tools visible, others discoverable
mcp.add_transform(
    PartialCodeMode(
        always_visible_names=["tool1"],
    )
)
```

## Performance Considerations

### Tool Count Impact

- **Small catalogs (< 10 tools)**: Minimal impact
- **Medium catalogs (10-50 tools)**: Slight overhead in filtering
- **Large catalogs (> 50 tools)**: Consider pagination or caching

### Optimization Tips

1. **Use Tags Efficiently**: Group related tools with tags
2. **Minimize Always-Visible Tools**: Keep essential tools minimal
3. **Cache Discovery Results**: Cache search results for repeated queries
4. **Profile Discovery Tools**: Monitor search performance

### Benchmarking

```python
import time

async def benchmark_visibility():
    """Benchmark tool visibility performance."""
    
    # Measure tool listing
    start = time.time()
    tools = await mcp.list_tools()
    list_time = time.time() - start
    
    # Measure search performance
    start = time.time()
    result = await mcp.call_tool("search", {"query": "test"})
    search_time = time.time() - start
    
    print(f"List tools: {list_time:.4f}s ({len(tools)} tools)")
    print(f"Search: {search_time:.4f}s")
```

## Troubleshooting

### Issue: Expected Tool Not Visible

**Symptom**: A tool that should be always visible isn't showing up.

**Solutions**:
1. Check name matching is exact (case-sensitive)
2. Verify tool has correct tag
3. Ensure transform is applied after tool registration
4. Check for conflicting transforms

### Issue: Discovery Tools Not Finding Tools

**Symptom**: Search doesn't return expected hidden tools.

**Solutions**:
1. Verify tools have good descriptions
2. Check search query relevance
3. Ensure hidden tools aren't filtered by other transforms
4. Test discovery tools directly

### Issue: Execute Tool Failures

**Symptom**: `execute` tool fails or times out.

**Solutions**:
1. Check sandbox limits (memory, duration)
2. Verify `call_tool` syntax is correct
3. Ensure tool names and parameters are valid
4. Check for network timeouts if tools make external calls

## Best Practices Summary

1. **Tag Systematically**: Use consistent tag naming conventions
2. **Start Conservative**: Begin with minimal always-visible tools
3. **Document Discovery**: Include clear tool descriptions
4. **Test Thoroughly**: Verify both visible and hidden tools work
5. **Monitor Performance**: Track discovery tool performance
6. **Plan for Growth**: Design for future tool additions
7. **Consider Context**: Choose always-visible tools based on use cases