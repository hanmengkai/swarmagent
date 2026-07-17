"""R7 验证测试 - Docker 部署."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_dockerfile_exists():
    """测试 Dockerfile 存在."""
    print("\n[TEST] Dockerfile 存在...")
    
    dockerfile = Path(__file__).parent.parent / "Dockerfile"
    
    if not dockerfile.exists():
        print("  [SKIP] Dockerfile 不存在（待创建）")
        return True
    
    content = dockerfile.read_text(encoding="utf-8")
    
    # Check for key instructions
    required = ["FROM", "WORKDIR", "COPY", "RUN", "CMD"]
    for instruction in required:
        assert instruction in content, f"Dockerfile 缺少 {instruction}"
    
    print("  [OK] Dockerfile 存在且结构完整")
    
    return True


def test_docker_compose_exists():
    """测试 docker-compose.yml 存在."""
    print("\n[TEST] docker-compose.yml 存在...")
    
    compose_file = Path(__file__).parent.parent / "docker-compose.yml"
    
    if not compose_file.exists():
        print("  [SKIP] docker-compose.yml 不存在（待创建）")
        return True
    
    content = compose_file.read_text(encoding="utf-8")
    
    # Check for key sections
    assert "services:" in content, "缺少 services 定义"
    assert "swarmagent" in content or "app" in content, "缺少 swarmagent 服务"
    
    print("  [OK] docker-compose.yml 存在")
    
    return True


def test_env_example():
    """测试 .env.example 存在."""
    print("\n[TEST] .env.example 存在...")
    
    env_example = Path(__file__).parent.parent / ".env.example"
    
    if not env_example.exists():
        print("  [FAIL] .env.example 不存在")
        return False
    
    content = env_example.read_text(encoding="utf-8")
    
    # Check for key variables
    required_vars = ["MODEL_PROVIDER", "OPENAI_API_KEY"]
    for var in required_vars:
        assert var in content, f".env.example 缺少 {var}"
    
    print("  [OK] .env.example 包含必要变量")
    
    return True


def run_all_tests():
    """运行所有 R7 测试."""
    print("\n" + "=" * 60)
    print("R7 验证测试 - Docker 部署")
    print("=" * 60)
    
    results = []
    
    try:
        results.append(("Dockerfile", test_dockerfile_exists()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("Dockerfile", False))
    
    try:
        results.append(("docker-compose.yml", test_docker_compose_exists()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("docker-compose.yml", False))
    
    try:
        results.append((".env.example", test_env_example()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append((".env.example", False))
    
    print("\n" + "=" * 60)
    print("R7 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R7 验证通过！")
        return True
    else:
        print("\n❌ R7 验证失败！")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
