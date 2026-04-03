#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 SwarmAgent 核心功能"""
import asyncio
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    os.system("chcp 65001 >nul 2>&1")

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


async def test_mcp_loader():
    """测试 MCP 加载器"""
    print("[TEST] MCP Skills 加载器...")
    from app.core.mcp_loader import _MCP_SERVERS, get_mcp_tools_for_agent

    print(f"  [OK] 已加载 {len(_MCP_SERVERS)} 个 MCP 服务器")

    supervisor_tools = get_mcp_tools_for_agent("supervisor")
    print(f"  [OK] Supervisor 可用工具: {len(supervisor_tools)} 个")

    researcher_tools = get_mcp_tools_for_agent("researcher")
    print(f"  [OK] Researcher 可用工具: {len(researcher_tools)} 个")


async def test_session_system():
    """测试会话系统"""
    print("\n[TEST] 会话系统...")
    from app.session.manager import create_session, session_exists, write_context, read_context
    from app.session.signal_handler import create_pause_signal, remove_pause_signal, inject_message

    session_id = create_session()
    print(f"  [OK] 创建会话: {session_id}")

    assert session_exists(session_id), "会话应该存在"
    print(f"  [OK] 会话验证通过")

    write_context(session_id, "测试上下文内容")
    ctx = read_context(session_id)
    assert ctx == "测试上下文内容", "上下文读写失败"
    print(f"  [OK] 上下文读写正常")

    create_pause_signal(session_id)
    print(f"  [OK] 创建暂停信号")

    remove_pause_signal(session_id)
    print(f"  [OK] 移除暂停信号")

    inject_message(session_id, "注入测试消息")
    print(f"  [OK] 消息注入成功")


async def test_tool_registry():
    """测试工具注册"""
    print("\n[TEST] 工具注册...")
    from app.core.tool_registry import _registry, get_tools_schema, load_all_tools

    # Trigger tool loading
    load_all_tools()

    print(f"  [OK] 已注册 {len(_registry)} 个工具")

    expected_tools = ["call_agent", "spawn_agent", "session_read", "mcp_read_file", "mcp_fetch", "mcp_search"]
    for tool in expected_tools:
        assert tool in _registry, f"工具 {tool} 未注册"
    print(f"  [OK] 核心工具验证通过: {', '.join(expected_tools)}")

    supervisor_schema = get_tools_schema(["call_agent", "spawn_agent", "mcp_search"])
    print(f"  [OK] Supervisor 工具 schema: {len(supervisor_schema)} 个")


async def test_sse_emitter():
    """测试 SSE 发射器"""
    print("\n[TEST] SSE 发射器...")
    from app.sse.emitter import SSEEmitter

    emitter = SSEEmitter()

    # 启动消费者
    events = []
    async def consume():
        async for chunk in emitter.stream():
            events.append(chunk)

    consumer_task = asyncio.create_task(consume())

    # 发送事件
    await emitter.emit_token("测试", "supervisor")
    await emitter.emit_agent_switch("supervisor", "researcher", "测试切换")
    await emitter.emit_tool_call("researcher", "mcp_search", {"query": "test"})
    await emitter.emit_done("test-session", duration_ms=100)

    await consumer_task

    assert len(events) == 4, f"应该收到 4 个事件，实际收到 {len(events)}"
    print(f"  [OK] SSE 事件流正常: {len(events)} 个事件")


async def main():
    print("=" * 60)
    print("SwarmAgent 功能测试")
    print("=" * 60)

    try:
        await test_mcp_loader()
        await test_session_system()
        await test_tool_registry()
        await test_sse_emitter()

        print("\n" + "=" * 60)
        print("[SUCCESS] 所有测试通过！")
        print("=" * 60)
        print("\n启动服务: python main.py")
        print("访问 UI: http://localhost:8000")

    except Exception as e:
        print(f"\n[FAILED] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
