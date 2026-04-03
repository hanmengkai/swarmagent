"""MCP tool wrappers — expose MCP skills as agent tools."""
from app.core.tool_registry import register_tool
from app.core.mcp_loader import call_mcp_tool

# Filesystem tool
FILESYSTEM_SCHEMA = {
    "type": "function",
    "function": {
        "name": "mcp_read_file",
        "description": "通过 MCP filesystem 读取文件内容",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件路径"},
            },
            "required": ["path"],
        },
    },
}


def filesystem_handler_factory(agent_instance):
    async def handle(path: str) -> str:
        return await call_mcp_tool("filesystem", "read_file", {"path": path})
    return handle


register_tool(FILESYSTEM_SCHEMA, filesystem_handler_factory)


# Web fetch tool
FETCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "mcp_fetch",
        "description": "通过 MCP fetch 抓取 URL 内容",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "目标 URL"},
            },
            "required": ["url"],
        },
    },
}


def fetch_handler_factory(agent_instance):
    async def handle(url: str) -> str:
        return await call_mcp_tool("fetch", "fetch", {"url": url})
    return handle


register_tool(FETCH_SCHEMA, fetch_handler_factory)


# Web search tool
SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "mcp_search",
        "description": "通过 MCP brave-search 搜索网络内容",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词"},
                "count": {"type": "integer", "description": "结果数量", "default": 5},
            },
            "required": ["query"],
        },
    },
}


def search_handler_factory(agent_instance):
    async def handle(query: str, count: int = 5) -> str:
        return await call_mcp_tool("brave-search", "search", {"query": query, "count": count})
    return handle


register_tool(SEARCH_SCHEMA, search_handler_factory)
