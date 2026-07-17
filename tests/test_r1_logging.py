"""R1 验证测试 - 日志系统与错误重试."""
import asyncio
import sys
from pathlib import Path

import pytest

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.logging_config import setup_logging, get_logger
from app.core.retry import retry, RetryError, CheckpointManager


def test_logging():
    """测试日志系统."""
    print("\n[TEST] 日志系统...")
    
    # Setup logging
    setup_logging(log_level="DEBUG", log_format="console")
    logger = get_logger("test")
    
    # Test log levels
    logger.debug("debug_message", extra_data="test")
    logger.info("info_message", status="success")
    logger.warning("warning_message", retry_count=1)
    logger.error("error_message", error_code=500)
    
    # Test structured logging
    logger.info(
        "user_action",
        user_id="12345",
        action="login",
        ip="192.168.1.1",
        success=True,
    )
    
    print("  [OK] 日志系统正常")
    return True


@pytest.mark.asyncio
async def test_retry_success():
    """测试重试机制 - 成功场景."""
    print("\n[TEST] 重试机制（成功）...")
    
    attempt_count = 0
    
    @retry(max_attempts=3, base_delay=0.1)
    async def flaky_function():
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 2:
            raise ValueError("Temporary error")
        return "success"
    
    result = await flaky_function()
    assert result == "success"
    assert attempt_count == 2
    
    print(f"  [OK] 重试成功，尝试次数：{attempt_count}")
    return True


@pytest.mark.asyncio
async def test_retry_exhausted():
    """测试重试机制 - 耗尽场景."""
    print("\n[TEST] 重试机制（耗尽）...")
    
    @retry(max_attempts=2, base_delay=0.1)
    async def failing_function():
        raise ValueError("Always fails")
    
    try:
        await failing_function()
        print("  [FAIL] 应该抛出 RetryError")
        return False
    except RetryError as e:
        assert e.attempts == 2
        print(f"  [OK] 正确抛出 RetryError，尝试次数：{e.attempts}")
        return True


def test_checkpoint_manager(tmp_path):
    """测试检查点管理."""
    print("\n[TEST] 检查点管理...")
    
    manager = CheckpointManager(str(tmp_path))
    
    # Save checkpoint
    manager.save("session-001", "step1", {"data": "test1"})
    manager.save("session-001", "step2", {"data": "test2"})
    manager.save("session-001", "step3", {"data": "test3"})
    
    # Load checkpoint
    data = manager.load("session-001", "step2")
    assert data == {"data": "test2"}
    
    # List checkpoints
    checkpoints = manager.list_checkpoints("session-001")
    assert len(checkpoints) == 3
    assert "step1" in checkpoints
    assert "step2" in checkpoints
    assert "step3" in checkpoints
    
    # Cleanup
    manager.cleanup("session-001", keep_last=1)
    checkpoints = manager.list_checkpoints("session-001")
    assert len(checkpoints) == 1
    
    print("  [OK] 检查点管理正常")
    return True


async def run_all_tests():
    """运行所有 R1 测试."""
    print("\n" + "=" * 60)
    print("R1 验证测试 - 日志系统与错误重试")
    print("=" * 60)
    
    import tempfile
    from pathlib import Path
    
    results = []
    
    # Test 1: Logging
    try:
        results.append(("日志系统", test_logging()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("日志系统", False))
    
    # Test 2: Retry Success
    try:
        results.append(("重试成功", await test_retry_success()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("重试成功", False))
    
    # Test 3: Retry Exhausted
    try:
        results.append(("重试耗尽", await test_retry_exhausted()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("重试耗尽", False))
    
    # Test 4: Checkpoint Manager
    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            results.append(("检查点管理", test_checkpoint_manager(Path(tmp_dir))))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("检查点管理", False))
    
    # Summary
    print("\n" + "=" * 60)
    print("R1 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R1 验证通过！")
        return True
    else:
        print("\n❌ R1 验证失败！")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
