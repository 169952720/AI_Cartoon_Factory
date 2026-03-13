#!/usr/bin/env python3
"""
版权检测器测试脚本
"""

import json
import logging
from src.remix_optimizer.copyright_checker import CopyrightChecker

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_memory_database():
    """测试内存数据库后备功能"""
    print("\n=== 测试内存数据库后备 ===")
    # 使用不存在的数据库路径，应该触发内存数据库
    checker = CopyrightChecker(db_path="nonexistent_database.sqlite")
    print("内存数据库初始化成功")
    checker.close()

def test_sensitive_patterns():
    """测试敏感模式检测"""
    print("\n=== 测试敏感模式检测 ===")
    checker = CopyrightChecker()
    
    # 测试角色名称检测
    test_content = "漩涡鸣人使用螺旋丸攻击敌人"
    reference = "测试参考内容"
    
    result = checker.check_copyright(test_content, reference)
    print("角色名称检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试世界观设定检测
    test_content = "忍者使用忍术进行战斗"
    result = checker.check_copyright(test_content, reference)
    print("\n世界观设定检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试魔法系统检测
    test_content = "查克拉是忍者的能量来源"
    result = checker.check_copyright(test_content, reference)
    print("\n魔法系统检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    checker.close()

def test_similarity_detection():
    """测试相似度检测"""
    print("\n=== 测试相似度检测 ===")
    checker = CopyrightChecker()
    
    reference = "这是一段有版权的内容，包含了详细的描述和创意表达。"
    
    # 高相似度测试
    high_similarity_content = "这是一段有版权的内容，包含了详细的描述和创意表达。"
    result = checker.check_copyright(high_similarity_content, reference)
    print("高相似度检测结果:")
    print(f"相似度: {result['similarity']:.2f}")
    print(f"版权状态: {result['copyright_status']}")
    
    # 中等相似度测试
    medium_similarity_content = "这是一段内容，包含了详细的描述和表达。"
    result = checker.check_copyright(medium_similarity_content, reference)
    print("\n中等相似度检测结果:")
    print(f"相似度: {result['similarity']:.2f}")
    print(f"版权状态: {result['copyright_status']}")
    
    # 低相似度测试
    low_similarity_content = "这是一段完全不同的内容，与参考内容无关。"
    result = checker.check_copyright(low_similarity_content, reference)
    print("\n低相似度检测结果:")
    print(f"相似度: {result['similarity']:.2f}")
    print(f"版权状态: {result['copyright_status']}")
    
    checker.close()

def test_copyright_report():
    """测试版权报告生成"""
    print("\n=== 测试版权报告生成 ===")
    checker = CopyrightChecker()
    
    reference = "这是一段有版权的内容，包含了详细的描述和创意表达。"
    test_content = "漩涡鸣人使用螺旋丸攻击敌人，这是一段有版权的内容。"
    
    report = checker.generate_copyright_report(test_content, reference)
    print("版权报告:")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    
    checker.close()

if __name__ == "__main__":
    print("开始测试版权检测器...")
    
    test_memory_database()
    test_sensitive_patterns()
    test_similarity_detection()
    test_copyright_report()
    
    print("\n所有测试完成！")
