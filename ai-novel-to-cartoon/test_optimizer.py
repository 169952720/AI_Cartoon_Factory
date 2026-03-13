#!/usr/bin/env python3
"""
测试优化器的基本功能
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai_comic_auto_optimizer import AIComicAutoOptimizer

if __name__ == "__main__":
    print("测试AI漫剧系统自动化优化器...")
    
    try:
        # 初始化优化器
        optimizer = AIComicAutoOptimizer()
        print("✅ 优化器初始化成功")
        
        # 测试项目结构分析
        structure = optimizer.analyze_project_structure()
        print(f"✅ 项目结构分析成功: {len(structure['python_files'])} 个Python文件")
        
        # 测试系统信息获取
        system_info = optimizer.get_system_info()
        print(f"✅ 系统信息获取成功: {system_info['platform']}")
        
        print("\n🎉 优化器基本功能测试通过！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
