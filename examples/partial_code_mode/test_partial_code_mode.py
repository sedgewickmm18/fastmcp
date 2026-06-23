"""Tests for PartialCodeMode transform.

Run tests with:
    python -m pytest test_partial_code_mode.py -v
"""

import asyncio
from collections.abc import Sequence

import pytest

# Mock FastMCP imports for testing
from fastmcp.tools.base import Tool


class MockTool:
    """Mock tool for testing."""
    
    def __init__(self, name: str, tags: set[str] | None = None):
        self.name = name
        self.tags = tags or set()
        self.description = f"Mock tool {name}"


def test_is_always_visible_by_name():
    """Test visibility matching by tool name."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode(
        always_visible_names=["add", "subtract"],
        always_visible_tags={"core"},
    )
    
    # Test name matching
    assert transform._is_always_visible(MockTool("add")) is True
    assert transform._is_always_visible(MockTool("subtract")) is True
    assert transform._is_always_visible(MockTool("multiply")) is False


def test_is_always_visible_by_tag():
    """Test visibility matching by tool tags."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode(
        always_visible_names=["add"],
        always_visible_tags={"core", "public"},
    )
    
    # Test tag matching
    assert transform._is_always_visible(MockTool("status", {"core"})) is True
    assert transform._is_always_visible(MockTool("version", {"public"})) is True
    assert transform._is_always_visible(MockTool("internal", {"secret"})) is False


def test_is_always_visible_combined():
    """Test visibility matching with both names and tags."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode(
        always_visible_names=["critical"],
        always_visible_tags={"core"},
    )
    
    # Name takes precedence
    assert transform._is_always_visible(MockTool("critical")) is True
    assert transform._is_always_visible(MockTool("critical", {"secret"})) is True
    
    # Tag matching
    assert transform._is_always_visible(MockTool("status", {"core"})) is True
    assert transform._is_always_visible(MockTool("version", {"core", "public"})) is True
    
    # No match
    assert transform._is_always_visible(MockTool("internal")) is False
    assert transform._is_always_visible(MockTool("secret", {"private"})) is False


def test_is_always_visible_empty_config():
    """Test visibility with empty configuration."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode()
    
    # Nothing should be always visible
    assert transform._is_always_visible(MockTool("any")) is False
    assert transform._is_always_visible(MockTool("tool", {"any"})) is False


def test_is_always_visible_tag_intersection():
    """Test that tool tags intersect with always_visible_tags."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode(
        always_visible_tags={"core", "public"},
    )
    
    # Multiple tags, one matches
    assert transform._is_always_visible(MockTool("multi", {"core", "advanced"})) is True
    
    # Multiple tags, none match
    assert transform._is_always_visible(MockTool("multi", {"internal", "secret"})) is False


def test_initialization_parameters():
    """Test that PartialCodeMode accepts all expected parameters."""
    from partial_code_mode import PartialCodeMode
    
    # Should not raise any errors
    transform = PartialCodeMode(
        always_visible_names=["tool1", "tool2"],
        always_visible_tags={"tag1", "tag2"},
        execute_tool_name="custom_execute",
        execute_description="Custom execute description",
        max_tool_calls=100,
    )
    
    assert transform._always_visible_names == {"tool1", "tool2"}
    assert transform._always_visible_tags == {"tag1", "tag2"}
    assert transform.execute_tool_name == "custom_execute"
    assert transform.max_tool_calls == 100


def test_empty_lists_and_sets():
    """Test that empty lists and sets are handled correctly."""
    from partial_code_mode import PartialCodeMode
    
    transform = PartialCodeMode(
        always_visible_names=[],
        always_visible_tags=set(),
    )
    
    assert transform._always_visible_names == set()
    assert transform._always_visible_tags == set()
    assert transform._is_always_visible(MockTool("any")) is False


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])