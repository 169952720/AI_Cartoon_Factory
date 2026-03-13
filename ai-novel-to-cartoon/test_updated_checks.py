#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的检查功能
"""

import sys
import os
sys.path.insert(0, 'src')

from remix_optimizer.copyright_checker import CopyrightChecker

def main():
    print("=" * 60)
    print("测试更新后的检查功能")
    print("=" * 60)
    
    checker = CopyrightChecker()
    print("\n[1] 版权检测器初始化成功")
    
    # 测试1: 在线检查（小说摘要）
    print("\n[2] 测试在线检查...")
    test_novel = {
        "title": "火影忍者同人",
        "summary": "这是一个关于忍者的故事，主角拥有写轮眼，使用查克拉和忍术，梦想成为火影"
    }
    result1 = checker._perform_online_check(test_novel, "novel")
    print(f"   - 发现 {len(result1)} 个风险")
    
    # 测试2: 关键词风险检查
    print("\n[3] 测试关键词风险检查...")
    result2 = checker._check_keyword_risk("查克拉", "content", 0.8)
    print(f"   - 发现 {len(result2)} 个风险")
    for risk in result2:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试3: 文本相似度检查
    print("\n[4] 测试文本相似度检查...")
    test_text = "这是一个关于忍者的故事，主角拥有特殊的眼睛能力"
    result3 = checker._check_text_similarity(test_text, "content")
    print(f"   - 发现 {len(result3)} 个风险")
    
    # 测试4: 语义相似度检查
    print("\n[5] 测试语义相似度检查...")
    result4 = checker._check_semantic_similarity(test_text, "content")
    print(f"   - 发现 {len(result4)} 个风险")
    
    # 测试5: 辅助方法
    print("\n[6] 测试辅助方法...")
    keyword_vars = checker._generate_keyword_variations("查克拉")
    print(f"   - 关键词变体: {keyword_vars[:2]}")
    
    text_vars = checker._generate_text_variations("这是一个测试文本")
    print(f"   - 文本变体: {text_vars[:2]}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    
    checker.close()

if __name__ == "__main__":
    main()
