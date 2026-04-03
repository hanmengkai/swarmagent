"""Tool Registry — maps tool names to JSON schemas and handler functions."""
from typing import Callable

# Registry: name → (schema, handler_factory)
# handler_factory receives (agent_instance) and returns async callable
_registry: dict[str, dict] = {}
_handler_factories: dict[str, Callable] = {}


def register_tool(schema: dict, handler_factory: Callable) -> None:
    name = schema["function"]["name"]
    _registry[name] = schema
    _handler_factories[name] = handler_factory


def get_tools_schema(allowed_tools: list[str]) -> list[dict]:
    """Return JSON schemas for tools the agent is allowed to use."""
    # Map conceptual tool names to registered LLM tool schemas
    result = []
    for name, schema in _registry.items():
        if name in allowed_tools or _any_match(name, allowed_tools):
            result.append(schema)
    return result


def _any_match(tool_name: str, allowed: list[str]) -> bool:
    return tool_name in allowed


def get_handler(name: str) -> Callable | None:
    factory = _handler_factories.get(name)
    return factory


# Import tools to trigger their registration
def load_all_tools() -> None:
    from app.tools import call_agent  # noqa: F401
    from app.tools import spawn_agent  # noqa: F401
    from app.tools import session_read  # noqa: F401
    from app.tools import mcp_tools  # noqa: F401
