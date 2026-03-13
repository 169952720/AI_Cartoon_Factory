#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的角色分析功能
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from remix_optimizer.copyright_checker import CopyrightChecker
import json

def main():
    print("=" * 60)
    print("测试更新后的角色分析功能")
    print("=" * 60)
    
    # 初始化检测器
    checker = CopyrightChecker()
    print("\n[1] 版权检测器初始化成功")
    
    # 测试1: 角色姓名相似度检查
    print("\n[2] 测试角色姓名相似度检查...")
    test_char1 = {
        'name': '漩涡明人',
        'appearance': '金色头发，蓝色眼睛',
        'background': '孤儿',
        'abilities': '影分身'
    }
    
    result1 = checker.check_copyright_risk(test_char1, content_type='character', check_level='standard')
    print(f"   - 发现 {result1['total_risks']} 个风险")
    for risk in result1['detailed_risks']:
        print(f"     * [{risk['risk_level']}] {risk['risk_type']}: {risk['risk_description']}")
    
    # 测试2: 角色外貌特征检查
    print("\n[3] 测试角色外貌特征检查...")
    test_char2 = {
        'name': '原创角色',
        'appearance': '红色眼睛，写轮眼，脸上有胡须状印记',
        'background': '普通家庭',
        'abilities': '普通能力'
    }
    
    result2 = checker.check_copyright_risk(test_char2, content_type='character', check_level='standard')
    print(f"   - 发现 {result2['total_risks']} 个风险")
    for risk in result2['detailed_risks']:
        print(f"     * [{risk['risk_level']}] {risk['risk_type']}: {risk['risk_description']}")
    
    # 测试3: 角色背景检查
    print("\n[4] 测试角色背景检查...")
    test_char3 = {
        'name': '另一个角色',
        'appearance': '普通外貌',
        'background': '孤儿，被家族抛弃，隐藏身份',
        'abilities': '普通能力'
    }
    
    result3 = checker.check_copyright_risk(test_char3, content_type='character', check_level='standard')
    print(f"   - 发现 {result3['total_risks']} 个风险")
    for risk in result3['detailed_risks']:
        print(f"     * [{risk['risk_level']}] {risk['risk_type']}: {risk['risk_description']}")
    
    # 测试4: 角色能力检查
    print("\n[5] 测试角色能力检查...")
    test_char4 = {
        'name': '能力角色',
        'appearance': '普通外貌',
        'background': '普通背景',
        'abilities': '查克拉，忍术，恶魔果实，霸气'
    }
    
    result4 = checker.check_copyright_risk(test_char4, content_type='character', check_level='standard')
    print(f"   - 发现 {result4['total_risks']} 个风险")
    for risk in result4['detailed_risks']:
        print(f"     * [{risk['risk_level']}] {risk['risk_type']}: {risk['risk_description']}")
    
    # 测试5: 完整小说内容检查
    print("\n[6] 测试完整小说内容检查...")
    test_novel = {
        'title': '火影风格的故事',
        'summary': '这是一个关于忍者的故事，主角有写轮眼，使用查克拉和忍术',
        'characters': [
            {
                'name': '宇智波明人',
                'appearance': '黑色头发，红色眼睛，写轮眼',
                'background': '孤儿，被家族抛弃',
                'abilities': '查克拉，忍术，瞳术'
            }
        ]
    }
    
    result5 = checker.check_copyright_risk(test_novel, content_type='novel', check_level='standard')
    print(f"   - 发现 {result5['total_risks']} 个风险")
    print(f"   - 最高风险等级: {result5['risk_summary']['highest_risk']}")
    print(f"   - 合规分数: {result5['compliance_score']:.2f}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    
    checker.close()

if __name__ == "__main__":
    main()
