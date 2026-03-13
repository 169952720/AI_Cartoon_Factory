#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的分析功能
"""

import sys
import os
sys.path.insert(0, 'src')

from remix_optimizer.copyright_checker import CopyrightChecker

def main():
    print("=" * 60)
    print("测试更新后的分析功能")
    print("=" * 60)
    
    checker = CopyrightChecker()
    print("\n[1] 版权检测器初始化成功")
    
    # 测试1: 情节原型检查
    print("\n[2] 测试情节原型检查...")
    test_plot = "平凡开始，召唤冒险，拒绝召唤，遇见导师，第一次考验，接近最深处，严峻考验"
    result1 = checker._analyze_plot(test_plot, "standard")
    print(f"   - 发现 {len(result1)} 个风险")
    for risk in result1:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试2: 世界观设定检查
    print("\n[3] 测试世界观设定检查...")
    test_world = "忍者，忍村，火影，影，忍术，幻术，体术"
    result2 = checker._analyze_world_setting(test_world, "standard")
    print(f"   - 发现 {len(result2)} 个风险")
    for risk in result2:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试3: 魔法系统检查
    print("\n[4] 测试魔法系统检查...")
    test_magic = "查克拉，忍术，血继限界，通灵术，封印术"
    result3 = checker._analyze_magic_system(test_magic, "standard")
    print(f"   - 发现 {len(result3)} 个风险")
    for risk in result3:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试4: 场景分析
    print("\n[5] 测试场景分析...")
    test_scene = {
        "description": "一个忍者村庄的场景，有忍者在训练",
        "visual_elements": ["写轮眼", "九尾"]
    }
    result4 = checker._analyze_scene(test_scene, "standard")
    print(f"   - 发现 {len(result4)} 个风险")
    for risk in result4:
        print(f"     * [{risk.risk_level}] {risk.risk_type}: {risk.risk_description}")
    
    # 测试5: 辅助方法
    print("\n[6] 测试辅助方法...")
    plot_variations = checker._generate_plot_variations("平凡开始，召唤冒险", ["平凡开始"])
    print(f"   - 情节变体: {plot_variations[:2]}")
    
    world_variations = checker._generate_world_variations("忍者世界", ["忍者"])
    print(f"   - 世界观变体: {world_variations[:2]}")
    
    magic_variations = checker._generate_magic_variations("查克拉系统", ["查克拉"])
    print(f"   - 魔法系统变体: {magic_variations[:2]}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
    
    checker.close()

if __name__ == "__main__":
    main()
