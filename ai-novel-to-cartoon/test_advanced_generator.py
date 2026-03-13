#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试高级生成器
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.advanced_comic_generator import AdvancedComicGenerator


def main():
    print("=" * 80)
    print("测试高级生成器")
    print("=" * 80)
    
    generator = AdvancedComicGenerator()
    
    result = generator.generate_series('魔法学院物语', 3)
    
    print("=" * 80)
    print("生成完成！共 %d 集" % len(result["results"]))
    print("=" * 80)
    
    print("\n系列标题: %s" % result["series_title"])
    print("集数: %d" % result["episode_count"])


if __name__ == "__main__":
    main()
