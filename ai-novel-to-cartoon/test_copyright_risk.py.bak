#!/usr/bin/env python3
"""
版权风险检查测试脚本
测试新的check_copyright_risk方法
"""

import json
import logging
from src.remix_optimizer.copyright_checker import CopyrightChecker

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_character_copyright_risk():
    """测试角色版权风险检查"""
    print("\n=== 测试角色版权风险检查 ===")
    checker = CopyrightChecker()
    
    # 测试高风险角色
    character = {
        "name": "漩涡鸣人",
        "description": "木叶村的忍者，体内封印着九尾妖狐",
        "traits": ["查克拉", "螺旋丸", "影分身之术"]
    }
    
    result = checker.check_copyright_risk(character, content_type="character", check_level="thorough")
    print("高风险角色检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试低风险角色
    character = {
        "name": "李小明",
        "description": "普通的高中生，喜欢打篮球",
        "traits": ["开朗", "乐观", "勤奋"]
    }
    
    result = checker.check_copyright_risk(character, content_type="character", check_level="standard")
    print("\n低风险角色检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    checker.close()

def test_dialogue_copyright_risk():
    """测试对话版权风险检查"""
    print("\n=== 测试对话版权风险检查 ===")
    checker = CopyrightChecker()
    
    # 测试高风险对话
    dialogue = {
        "content": "我是要成为海贼王的男人！"
    }
    
    result = checker.check_copyright_risk(dialogue, content_type="dialogue", check_level="thorough")
    print("高风险对话检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试低风险对话
    dialogue = {
        "content": "今天天气真好啊"
    }
    
    result = checker.check_copyright_risk(dialogue, content_type="dialogue", check_level="standard")
    print("\n低风险对话检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    checker.close()

def test_visual_copyright_risk():
    """测试视觉版权风险检查"""
    print("\n=== 测试视觉版权风险检查 ===")
    checker = CopyrightChecker()
    
    # 测试高风险视觉描述
    visual = {
        "description": "吉卜力风格的动画场景，有龙猫和天空之城"
    }
    
    result = checker.check_copyright_risk(visual, content_type="visual", check_level="thorough")
    print("高风险视觉描述检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试低风险视觉描述
    visual = {
        "description": "现代城市的街景，高楼大厦和车水马龙"
    }
    
    result = checker.check_copyright_risk(visual, content_type="visual", check_level="standard")
    print("\n低风险视觉描述检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    checker.close()

def test_novel_copyright_risk():
    """测试小说版权风险检查"""
    print("\n=== 测试小说版权风险检查 ===")
    checker = CopyrightChecker()
    
    # 测试高风险小说内容
    novel = {
        "content": "漩涡鸣人使用螺旋丸攻击敌人，他是木叶村的忍者，体内封印着九尾妖狐"
    }
    
    result = checker.check_copyright_risk(novel, content_type="novel", check_level="thorough")
    print("高风险小说内容检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 测试低风险小说内容
    novel = {
        "content": "李小明是一个普通的高中生，他喜欢打篮球，每天都和朋友们一起练习"
    }
    
    result = checker.check_copyright_risk(novel, content_type="novel", check_level="standard")
    print("\n低风险小说内容检测结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
    checker.close()

def test_check_levels():
    """测试不同检查级别"""
    print("\n=== 测试不同检查级别 ===")
    checker = CopyrightChecker()
    
    content = {
        "content": "漩涡鸣人使用螺旋丸攻击敌人，我是要成为火影的男人！"
    }
    
    # 快速检查
    result = checker.check_copyright_risk(content, content_type="novel", check_level="quick")
    print("快速检查结果:")
    print(f"最高风险等级: {result['risk_summary']['highest_risk']}")
    print(f"风险数量: {result['total_risks']}")
    
    # 标准检查
    result = checker.check_copyright_risk(content, content_type="novel", check_level="standard")
    print("\n标准检查结果:")
    print(f"最高风险等级: {result['risk_summary']['highest_risk']}")
    print(f"风险数量: {result['total_risks']}")
    
    #  thorough检查
    result = checker.check_copyright_risk(content, content_type="novel", check_level="thorough")
    print("\n彻底检查结果:")
    print(f"最高风险等级: {result['risk_summary']['highest_risk']}")
    print(f"风险数量: {result['total_risks']}")
    print(f"合规分数: {result['compliance_score']}")
    
    checker.close()

if __name__ == "__main__":
    print("开始测试版权风险检查...")
    
    test_character_copyright_risk()
    test_dialogue_copyright_risk()
    test_visual_copyright_risk()
    test_novel_copyright_risk()
    test_check_levels()
    
    print("\n所有测试完成！")
