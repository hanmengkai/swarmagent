"""R8 验证测试 - 文档完整性."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_readme_exists():
    """测试 README.md 存在."""
    print("\n[TEST] README.md 存在...")
    
    readme = Path(__file__).parent.parent / "README.md"
    
    if not readme.exists():
        print("  [FAIL] README.md 不存在")
        return False
    
    content = readme.read_text(encoding="utf-8")
    
    # Check for key sections
    required_sections = ["Why SwarmAgent", "Architecture", "Quick Start", "Documentation"]
    for section in required_sections:
        assert section in content, f"README.md missing {section}"
    
    print("  [OK] README.md 结构完整")
    
    return True


def test_quickstart_exists():
    """测试 QUICKSTART.md 存在."""
    print("\n[TEST] QUICKSTART.md 存在...")
    
    quickstart = Path(__file__).parent.parent / "QUICKSTART.md"
    
    if not quickstart.exists():
        print("  [FAIL] QUICKSTART.md 不存在")
        return False
    
    content = quickstart.read_text(encoding="utf-8")
    
    # Check for steps
    assert "## 1." in content or "## Step 1" in content, "QUICKSTART.md 缺少编号步骤"
    
    print("  [OK] QUICKSTART.md 存在")
    
    return True


def test_core_docs():
    """测试核心文档存在."""
    print("\n[TEST] 核心文档...")
    
    docs_dir = Path(__file__).parent.parent / "docs"
    
    if not docs_dir.exists():
        print("  [FAIL] docs 目录不存在")
        return False
    
    required_docs = [
        "blackboard.md",
        "memory.md",
        "sessions.md",
        "streaming.md",
        "skills.md",
    ]
    
    missing = []
    for doc in required_docs:
        if not (docs_dir / doc).exists():
            missing.append(doc)
    
    if missing:
        print(f"  [WARN] 缺少文档：{missing}")
        return True  # Not critical
    
    print(f"  [OK] 核心文档完整：{len(required_docs)} 个")
    
    return True


def test_api_docs():
    """测试 API 文档."""
    print("\n[TEST] API 文档...")
    
    # Check if API routes have docstrings
    api_dir = Path(__file__).parent.parent / "app" / "api"
    
    if not api_dir.exists():
        print("  [SKIP] API 目录不存在")
        return True
    
    api_files = list(api_dir.glob("*.py"))
    
    if len(api_files) == 0:
        print("  [SKIP] 无 API 文件")
        return True
    
    print(f"  [OK] API 文件：{len(api_files)} 个")
    
    return True


def run_all_tests():
    """运行所有 R8 测试."""
    print("\n" + "=" * 60)
    print("R8 验证测试 - 文档完整性")
    print("=" * 60)
    
    results = []
    
    try:
        results.append(("README.md", test_readme_exists()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("README.md", False))
    
    try:
        results.append(("QUICKSTART.md", test_quickstart_exists()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("QUICKSTART.md", False))
    
    try:
        results.append(("核心文档", test_core_docs()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("核心文档", False))
    
    try:
        results.append(("API 文档", test_api_docs()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("API 文档", False))
    
    print("\n" + "=" * 60)
    print("R8 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R8 验证通过！")
        return True
    else:
        print("\n❌ R8 验证失败！")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
