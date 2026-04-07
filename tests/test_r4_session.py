"""R4 验证测试 - 会话系统."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.session.manager import create_session, delete_session, read_context, write_context, check_signal


def test_session_create():
    """测试会话创建."""
    print("\n[TEST] 会话创建...")
    
    session_id = create_session()
    assert session_id is not None
    
    from app.session.manager import session_exists
    assert session_exists(session_id), "会话应该存在"
    
    print(f"  [OK] 创建会话：{session_id}")
    
    # Cleanup
    delete_session(session_id)
    
    return True


def test_session_context():
    """测试会话上下文读写."""
    print("\n[TEST] 会话上下文...")
    
    session_id = create_session()
    
    # Write context
    write_context(session_id, "测试上下文内容")
    
    # Read context
    context = read_context(session_id)
    assert context == "测试上下文内容"
    
    print(f"  [OK] 上下文读写正常")
    
    # Cleanup
    delete_session(session_id)
    
    return True


def test_signal_check():
    """测试信号检查."""
    print("\n[TEST] 信号检查...")
    
    import json
    session_id = create_session()
    
    # Create a pause signal file manually
    signals_dir = Path("sessions") / session_id / "signals"
    signals_dir.mkdir(parents=True, exist_ok=True)
    signal_file = signals_dir / "pause"
    signal_file.write_text(json.dumps({"reason": "测试暂停"}), encoding="utf-8")
    
    # Check signal
    signal = check_signal(session_id, "pause")
    assert signal is not None
    
    print(f"  [OK] 信号检查正常")
    
    # Cleanup
    delete_session(session_id)
    
    return True


def run_all_tests():
    """运行所有 R4 测试."""
    print("\n" + "=" * 60)
    print("R4 验证测试 - 会话系统")
    print("=" * 60)
    
    results = []
    
    try:
        results.append(("会话创建", test_session_create()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("会话创建", False))
    
    try:
        results.append(("会话上下文", test_session_context()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("会话上下文", False))
    
    try:
        results.append(("信号检查", test_signal_check()))
    except Exception as e:
        print(f"  [FAIL] {e}")
        results.append(("信号检查", False))
    
    print("\n" + "=" * 60)
    print("R4 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n✅ R4 验证通过！")
        return True
    else:
        print("\n❌ R4 验证失败！")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
