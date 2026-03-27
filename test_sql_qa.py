"""
测试 SQL 问答系统
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sql_qa_system import SQLQASystem

def test_basic_query():
    """测试基本查询"""
    print("\n" + "=" * 60)
    print("测试 1: 基本查询 - 列出所有艺术家")
    print("=" * 60)
    
    system = SQLQASystem()
    result = system.query("列出所有艺术家", thread_id="test_1")
    
    if result.get("success", False) and result.get("answer"):
        print(f"\n✓ 查询成功！")
        print(f"回答: {result['answer'][:200]}...")
        return True
    else:
        print("\n✗ 查询失败")
        return False

def test_count_query():
    """测试统计查询"""
    print("\n" + "=" * 60)
    print("测试 2: 统计查询 - 统计有多少个艺术家")
    print("=" * 60)
    
    system = SQLQASystem()
    result = system.query("统计有多少个艺术家", thread_id="test_2")
    
    if result.get("success", False) and result.get("answer"):
        print(f"\n✓ 查询成功！")
        print(f"回答: {result['answer'][:200]}...")
        return True
    else:
        print("\n✗ 查询失败")
        return False

def test_join_query():
    """测试连接查询"""
    print("\n" + "=" * 60)
    print("测试 3: 连接查询 - 统计每个流派的歌曲数量")
    print("=" * 60)
    
    system = SQLQASystem()
    result = system.query("统计每个流派的歌曲数量", thread_id="test_3")
    
    if result.get("success", False) and result.get("answer"):
        print(f"\n✓ 查询成功！")
        print(f"回答: {result['answer'][:200]}...")
        return True
    else:
        print("\n✗ 查询失败")
        return False

def test_multiturn():
    """测试多轮对话"""
    print("\n" + "=" * 60)
    print("测试 4: 多轮对话")
    print("=" * 60)
    
    system = SQLQASystem()
    
    # 第一轮
    print("\n第一轮: 列出所有艺术家")
    result1 = system.query("列出所有艺术家", thread_id="test_4")
    
    # 第二轮
    print("\n第二轮: 他们中有多少个？")
    result2 = system.query("他们中有多少个？", thread_id="test_4")
    
    if result1.get("success", False) and result2.get("success", False):
        print(f"\n✓ 多轮对话成功！")
        return True
    else:
        print("\n✗ 多轮对话失败")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("开始测试 SQL 问答系统")
    print("=" * 60)
    
    tests = [
        ("基本查询", test_basic_query),
        ("统计查询", test_count_query),
        ("连接查询", test_join_query),
        ("多轮对话", test_multiturn)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n✗ {test_name} 测试出错: {e}")
            results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for test_name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{test_name}: {status}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统运行正常。")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查系统配置。")