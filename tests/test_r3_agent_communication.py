"""R3 验证测试 - Agent 间通信."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.tool_registry import get_tools_schema, load_all_tools, get_handler


def test_tool_registration():
    """测试工具注册."""
    print("\n[TEST] 工具注册...")
    
    # Load all tools
    load_all_tools()
    
    # Get schemas
    schemas = get_tools_schema(["call_agent", "spawn_agent"])
    
    assert len(schemas) == 2, f"应该注册 2 个工具，实际 {len(schemas)} 个"
    
    tool_names = [s["function"]["name"] for s in schemas]
    assert "call_agent" in tool_names
    assert "spawn_agent" in tool_names
    
    print(f"  [OK] 已注册工具：{tool_names}")
    
    return True


def test_call_agent_schema():
    """测试 call_agent 工具 schema."""
    print("\n[TEST] call_agent schema...")
    
    load_all_tools()
    schemas = get_tools_schema(["call_agent"])
    
    assert len(schemas) == 1
    schema = schemas[0]
    
    # Check required fields
    assert "function" in schema
    assert schema["function"]["name"] == "call_agent"
    assert "description" in schema["function"]
    assert "parameters" in schema["function"]
    
    # Check parameters
    params = schema["function"]["parameters"]
    assert "type" in params
    assert "properties" in params
    assert "agent_id" in params["properties"]
    assert "task" in params["properties"]
    
    print(f"  [OK] call_agent schema 正确")
    print(f"    描述：{schema['function']['description'][:50]}...")
    
    return True


def test_spawn_agent_schema():
    """测试 spawn_agent 工具 schema."""
    print("\n[TEST] spawn_agent schema...")
    
    load_all_tools()
    schemas = get_tools_schema(["spawn_agent"])
    
    assert len(schemas) == 1
    schema = schemas[0]
    
    # Check required fields
    assert "function" in schema
    assert schema["function"]["name"] == "spawn_agent"
    assert "description" in schema["function"]
    assert "parameters" in schema["function"]
    
    # Check parameters
    params = schema["function"]["parameters"]
    assert "type" in params
    assert "properties" in params
    assert "agent_id" in params["properties"]
    assert "task" in params["properties"]
    
    print(f"  [OK] spawn_agent schema 正确")
    print(f"    描述：{schema['function']['description'][:50]}...")
    
    return True


def test_tool_handler_factory():
    """测试工具处理器工厂."""
    print("\n[TEST] 工具处理器工厂...")
    
    load_all_tools()
    
    # Get handler factories
    call_handler = get_handler("call_agent")
    spawn_handler = get_handler("spawn_agent")
    
    assert call_handler is not None, "call_agent handler 应该存在"
    assert spawn_handler is not None, "spawn_agent handler 应该存在"
    
    print(f"  [OK] call_agent handler: {call_handler}")
    print(f"  [OK] spawn_agent handler: {spawn_handler}")
    
    return True


async def run_all_tests():
    """运行所有 R3 测试."""
    print("\n" + "=" * 60)
    print("R3 验证测试 - Agent 间通信")
    print("=" * 60)
    
    results = []
    
    # Test 1: Tool Registration
    try:
        results.append(("工具注册", test_tool_registration()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("工具注册", False))
    
    # Test 2: call_agent Schema
    try:
        results.append(("call_agent schema", test_call_agent_schema()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("call_agent schema", False))
    
    # Test 3: spawn_agent Schema
    try:
        results.append(("spawn_agent schema", test_spawn_agent_schema()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("spawn_agent schema", False))
    
    # Test 4: Handler Factory
    try:
        results.append(("处理器工厂", test_tool_handler_factory()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("处理器工厂", False))
    
    # Summary
    print("\n" + "=" * 60)
    print("R3 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R3 验证通过！")
        return True
    else:
        print("\n❌ R3 验证失败！")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
