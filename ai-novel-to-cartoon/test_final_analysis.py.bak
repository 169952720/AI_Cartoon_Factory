#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试最终更新后的分析功能
"""

import sys
import os
sys.path.insert(0, 'src')

from remix_optimizer.copyright_checker import CopyrightChecker

def main():
    print("=" * 60)
    print("测试最终更新后的分析功能")
    print("=" * 60)
    
    checker = CopyrightChecker()
    print("\n[1] 版权检测器初始化成功")
    
    # 测试1: 对话分析（著名台词检查）
    print("\n[2] 测试对话分析...")
    test_dialogue = {
        "text": "我是要成为海贼王的男人！"
    }
    result1 = checker._analyze_dialogue(test_dialogue, "standard")
    print(f"   - 发现 {len(result1)} 个风险")
    for risk in result1:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试2: 视觉风格分析
    print("\n[3] 测试视觉风格分析...")
    test_style = "吉卜力风格，宫崎骏画风"
    result2 = checker._analyze_visual_style(test_style, "standard")
    print(f"   - 发现 {len(result2)} 个风险")
    for risk in result2:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试3: 视觉元素分析
    print("\n[4] 测试视觉元素分析...")
    test_element = "写轮眼"
    result3 = checker._analyze_visual_element(test_element, "standard")
    print(f"   - 发现 {len(result3)} 个风险")
    
    # 测试4: 深度检查
    print("\n[5] 测试深度检查...")
    test_novel = {
        "title": "火影风格的故事",
        "summary": "这是一个关于忍者的故事，主角有写轮眼，使用查克拉和忍术",
        "content": "故事讲述了一个年轻忍者的成长历程，他拥有特殊的眼睛能力，通过不断努力成为强大的忍者。"
    }
    result4 = checker._perform_deep_check(test_novel, "novel")
    print(f"   - 发现 {len(result4)} 个风险")
    
    # 测试5: 在线检查
    print("\n[6] 测试在线检查...")
    result5 = checker._perform_online_check(test_novel, "novel")
    print(f"   - 发现 {len(result5)} 个风险")
    
    # 测试6: 辅助方法
    print("\n[7] 测试辅助方法...")
    dialogue_variations = checker._generate_dialogue_variations("我是要成为海贼王的男人")
    print(f"   - 对话变体: {dialogue_variations[:2]}")
    
    style_variations = checker._generate_style_variations("吉卜力风格", "吉卜力")
    print(f"   - 风格变体: {style_variations[:2]}")
    
    content_text = checker._content_to_text(test_novel, "novel")
    print(f"   - 内容转文本: {content_text[:50]}...")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    
    checker.close()

if __name__ == "__main__":
    main()
