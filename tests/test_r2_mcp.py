"""R2 验证测试 - MCP Skills 集成."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.mcp_loader import load_mcp_config, get_mcp_tools_for_agent, _MCP_SERVERS


def test_mcp_config_load():
    """测试 MCP 配置加载."""
    print("\n[TEST] MCP 配置加载...")
    
    # Reload config with absolute path
    _MCP_SERVERS.clear()
    config_path = Path(__file__).parent.parent / "config" / "skills.json"
    load_mcp_config(str(config_path))
    
    assert len(_MCP_SERVERS) > 0, "MCP 服务器配置为空"
    print(f"  [OK] 已加载 {len(_MCP_SERVERS)} 个 MCP 服务器")
    
    # Print server names
    for name in _MCP_SERVERS:
        print(f"    - {name}")
    
    return True


def test_agent_scope():
    """测试 Agent 权限范围."""
    print("\n[TEST] Agent 权限范围...")
    
    # Test supervisor (should have global tools)
    supervisor_tools = get_mcp_tools_for_agent("supervisor")
    print(f"  Supervisor 可用工具：{len(supervisor_tools)} 个")
    
    # Test researcher
    researcher_tools = get_mcp_tools_for_agent("researcher")
    print(f"  Researcher 可用工具：{len(researcher_tools)} 个")
    
    assert len(supervisor_tools) > 0, "Supervisor 应该有可用工具"
    
    return True


def test_mcp_server_structure():
    """测试 MCP 服务器配置结构."""
    print("\n[TEST] MCP 服务器配置结构...")
    
    required_fields = ["command", "description"]
    
    for name, config in _MCP_SERVERS.items():
        for field in required_fields:
            assert field in config, f"服务器 {name} 缺少字段 {field}"
        
        # Check optional fields
        assert "args" in config or "env" in config, f"服务器 {name} 应该有 args 或 env"
        
        print(f"  [OK] {name}: {config['description']}")
    
    return True


async def run_all_tests():
    """运行所有 R2 测试."""
    print("\n" + "=" * 60)
    print("R2 验证测试 - MCP Skills 集成")
    print("=" * 60)
    
    results = []
    
    # Test 1: Config Load
    try:
        results.append(("MCP 配置加载", test_mcp_config_load()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("MCP 配置加载", False))
    
    # Test 2: Agent Scope
    try:
        results.append(("Agent 权限范围", test_agent_scope()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("Agent 权限范围", False))
    
    # Test 3: Server Structure
    try:
        results.append(("服务器结构", test_mcp_server_structure()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("服务器结构", False))
    
    # Summary
    print("\n" + "=" * 60)
    print("R2 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R2 验证通过！")
        return True
    else:
        print("\n❌ R2 验证失败！")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
