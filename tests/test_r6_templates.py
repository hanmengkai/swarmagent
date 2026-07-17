"""R6 验证测试 - 模板系统."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_template_directory():
    """测试模板目录结构."""
    print("\n[TEST] 模板目录结构...")
    
    templates_dir = Path(__file__).parent.parent / "templates"
    
    if not templates_dir.exists():
        print("  [SKIP] 模板目录不存在（可选功能）")
        return True
    
    # Check for template subdirectories
    template_dirs = [d for d in templates_dir.iterdir() if d.is_dir()]
    
    if len(template_dirs) == 0:
        print("  [SKIP] 模板目录为空（可选功能）")
        return True
    
    print(f"  [OK] 找到 {len(template_dirs)} 个模板:")
    for d in template_dirs:
        print(f"    - {d.name}")
    
    return True


def test_template_config():
    """测试模板配置."""
    print("\n[TEST] 模板配置...")
    
    templates_dir = Path(__file__).parent.parent / "templates"
    
    if not templates_dir.exists():
        print("  [SKIP] 模板目录不存在")
        return True
    
    # Check for config files in templates
    for template_dir in templates_dir.iterdir():
        if not template_dir.is_dir():
            continue
        
        config_file = template_dir / "config.json"
        if config_file.exists():
            import json
            config = json.loads(config_file.read_text(encoding="utf-8"))
            assert "workflow" in config or "agents" in config, f"{template_dir.name} 配置不完整"
            print(f"  [OK] {template_dir.name}: config.json 有效")
    
    return True


def test_agent_creation_guide():
    """测试 Agent 创建指南."""
    print("\n[TEST] Agent 创建指南...")
    
    guide_path = Path(__file__).parent.parent / "variants" / "agent-creation-guide.md"
    
    if not guide_path.exists():
        print("  [SKIP] agent-creation-guide.md 不存在")
        return True
    
    content = guide_path.read_text(encoding="utf-8")
    
    # Check for key sections
    required_sections = ["SOUL", "AGENTS", "workspace"]
    for section in required_sections:
        assert section.lower() in content.lower(), f"缺少 {section} 相关内容"
    
    print("  [OK] Agent 创建指南完整")
    
    return True


def run_all_tests():
    """运行所有 R6 测试."""
    print("\n" + "=" * 60)
    print("R6 验证测试 - 模板系统")
    print("=" * 60)
    
    results = []
    
    try:
        results.append(("模板目录结构", test_template_directory()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("模板目录结构", False))
    
    try:
        results.append(("模板配置", test_template_config()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("模板配置", False))
    
    try:
        results.append(("Agent 创建指南", test_agent_creation_guide()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("Agent 创建指南", False))
    
    print("\n" + "=" * 60)
    print("R6 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R6 验证通过！")
        return True
    else:
        print("\n❌ R6 验证失败！")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
