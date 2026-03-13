#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试版权检测器功能
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from remix_optimizer.copyright_checker import CopyrightChecker
import json

def main():
    print("=" * 60)
    print("版权检测器完整功能测试")
    print("=" * 60)
    
    # 初始化检测器
    checker = CopyrightChecker()
    print("\n[1] 版权检测器初始化成功")
    
    # 测试1: 小说内容检查
    print("\n[2] 测试小说内容检查...")
    test_novel = {
        'title': '漩涡鸣人的冒险',
        'summary': '这是一个关于忍者的故事，主角拥有九尾的力量，梦想成为火影',
        'characters': [
            {
                'name': '鸣人',
                'appearance': '金色头发，蓝色眼睛，脸上有胡须状印记',
                'background': '孤儿，从小被村里人排斥',
                'abilities': '影分身之术，螺旋丸'
            }
        ]
    }
    
    result = checker.check_copyright_risk(test_novel, content_type='novel', check_level='standard')
    print(f"   - 发现 {result['total_risks']} 个风险")
    print(f"   - 最高风险等级: {result['risk_summary']['highest_risk']}")
    print(f"   - 合规分数: {result['compliance_score']:.2f}")
    
    # 测试2: 视觉内容检查
    print("\n[3] 测试视觉内容检查...")
    test_visual = {
        'description': '一个穿着橙色衣服的忍者，使用吉卜力风格绘制',
        'style': '吉卜力风格，宫崎骏画风',
        'elements': ['写轮眼', '九尾']
    }
    
    visual_result = checker.check_copyright_risk(test_visual, content_type='visual', check_level='standard')
    print(f"   - 发现 {visual_result['total_risks']} 个风险")
    print(f"   - 最高风险等级: {visual_result['risk_summary']['highest_risk']}")
    
    # 测试3: 角色内容检查
    print("\n[4] 测试角色内容检查...")
    test_char = {
        'name': '唐三',
        'appearance': '黑色头发，蓝色眼睛，身材修长',
        'background': '来自斗罗大陆，拥有双生武魂',
        'abilities': '蓝银草，昊天锤'
    }
    
    char_result = checker.check_copyright_risk(test_char, content_type='character', check_level='standard')
    print(f"   - 发现 {char_result['total_risks']} 个风险")
    print(f"   - 最高风险等级: {char_result['risk_summary']['highest_risk']}")
    
    # 测试4: 对话内容检查
    print("\n[5] 测试对话内容检查...")
    test_dialogue = {
        'speaker': '主角',
        'content': '我是要成为海贼王的男人！'
    }
    
    dialogue_result = checker.check_copyright_risk(test_dialogue, content_type='dialogue', check_level='standard')
    print(f"   - 发现 {dialogue_result['total_risks']} 个风险")
    
    # 显示详细风险（如果有）
    print("\n[6] 详细风险列表（前5个）:")
    all_risks = result['detailed_risks'] + visual_result['detailed_risks'] + char_result['detailed_risks'] + dialogue_result['detailed_risks']
    for i, risk in enumerate(all_risks[:5]):
        print(f"   {i+1}. [{risk['risk_level']}] {risk['risk_type']}: {risk['risk_description']}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    
    checker.close()

if __name__ == "__main__":
    main()
