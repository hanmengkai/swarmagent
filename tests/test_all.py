#!/usr/bin/env python3
"""SwarmAgent 完整验证测试套件 - 运行所有 R1-R8 测试."""
import os
import subprocess
import sys
from pathlib import Path

os.environ["PYTHONUTF8"] = "1"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TEST_DIR = Path(__file__).parent

TESTS = [
    ("R1", "test_r1_logging.py", "日志系统 + 错误重试"),
    ("R2", "test_r2_mcp.py", "MCP Skills 集成"),
    ("R3", "test_r3_agent_communication.py", "Agent 间通信"),
    ("R4", "test_r4_session.py", "会话系统"),
    ("R5", "test_r5_streaming.py", "流式事件"),
    ("R6", "test_r6_templates.py", "模板系统"),
    ("R7", "test_r7_docker.py", "Docker 部署"),
    ("R8", "test_r8_docs.py", "文档完整性"),
]


def run_test(round_name: str, filename: str, description: str) -> bool:
    """运行单个测试文件."""
    print(f"\n{'='*70}")
    print(f"开始 {round_name}: {description}")
    print(f"{'='*70}\n")
    
    test_file = TEST_DIR / filename
    if not test_file.exists():
        print(f"⚠️  测试文件不存在：{test_file}")
        return False
    
    result = subprocess.run(
        [sys.executable, str(test_file)],
        cwd=TEST_DIR.parent,
        capture_output=False,
    )
    
    return result.returncode == 0


def main():
    """运行所有测试."""
    print("\n" + "="*70)
    print(" SwarmAgent 完整验证测试套件")
    print(" 目标：验证可运行 MVP 的基础契约")
    print("="*70)
    
    results = []
    
    for round_name, filename, description in TESTS:
        success = run_test(round_name, filename, description)
        results.append((round_name, description, success))
    
    # Summary
    print("\n" + "="*70)
    print(" 📊 验证结果汇总")
    print("="*70)
    
    passed = sum(1 for _, _, success in results if success)
    total = len(results)
    
    for round_name, description, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {round_name}: {description}")
    
    print(f"\n{'='*70}")
    print(f" 总计：{passed}/{total} 轮通过")
    print(f"{'='*70}")
    
    if passed == total:
        print("\n🎉 所有基础验证通过。")
        return 0
    else:
        print(f"\n⚠️  有 {total - passed} 轮验证失败，请检查修复。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
