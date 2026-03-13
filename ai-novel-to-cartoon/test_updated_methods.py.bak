#!/usr/bin/env python3
"""
测试更新后的思考引擎方法
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.remix_optimizer.thinking_engine import ThinkingEngine


def test_updated_methods():
    """测试更新后的方法"""
    print("=" * 80)
    print("测试更新后的思考引擎方法")
    print("=" * 80)
    
    # 初始化思考引擎
    engine = ThinkingEngine()
    
    # 测试内容生成查询
    content_query = {
        "type": "story",
        "title": "测试故事",
        "requirements": "创建一个有独特背景的主角",
        "complexity": "high",
        "tone": "creative"
    }
    
    # 测试版权检查查询
    copyright_query = {
        "content": {
            "title": "测试内容",
            "text": "这是测试内容"
        },
        "check_level": "thorough"
    }
    
    print("\n1. 测试 _ensure_completeness 方法:")
    thought_process = {
        "final_decisions": ["测试决策"],
        "key_principles": ["测试原则"]
    }
    
    result1 = engine._ensure_completeness(content_query, "content_generation", None, thought_process)
    print(f"   内容生成: {result1}")
    
    result2 = engine._ensure_completeness(copyright_query, "copyright_check", None, thought_process)
    print(f"   版权检查: {result2}")
    
    print("\n2. 测试 _determine_detail_level 方法:")
    level1 = engine._determine_detail_level(content_query, "content_generation", None)
    print(f"   内容生成: {level1}")
    
    level2 = engine._determine_detail_level(copyright_query, "copyright_check", None)
    print(f"   版权检查: {level2}")
    
    print("\n3. 测试 _plan_language_style 方法:")
    style1 = engine._plan_language_style(content_query, "content_generation", None)
    print(f"   内容生成: {style1}")
    
    style2 = engine._plan_language_style(copyright_query, "copyright_check", None)
    print(f"   版权检查: {style2}")
    
    print("\n4. 测试 _anticipate_follow_ups 方法:")
    follow_ups1 = engine._anticipate_follow_ups(content_query, "content_generation", None, thought_process)
    print(f"   内容生成: {follow_ups1}")
    
    follow_ups2 = engine._anticipate_follow_ups(copyright_query, "copyright_check", None, thought_process)
    print(f"   版权检查: {follow_ups2}")
    
    print("\n5. 测试 _make_final_decisions 方法:")
    decisions1 = engine._make_final_decisions(content_query, "content_generation", None, thought_process)
    print(f"   内容生成: {decisions1}")
    
    decisions2 = engine._make_final_decisions(copyright_query, "copyright_check", None, thought_process)
    print(f"   版权检查: {decisions2}")
    
    print("\n6. 测试 _calculate_final_confidence 方法:")
    thought_process["confidence"] = 0.8
    thought_process["stages_completed"] = ["stage1", "stage2", "stage3"]
    thought_process["thoughts"] = ["thought1", "thought2"]
    
    confidence = engine._calculate_final_confidence(thought_process)
    print(f"   最终置信度: {confidence:.2f}")
    
    print("\n" + "=" * 80)
    print("所有方法测试完成!")
    print("=" * 80)


if __name__ == "__main__":
    test_updated_methods()
