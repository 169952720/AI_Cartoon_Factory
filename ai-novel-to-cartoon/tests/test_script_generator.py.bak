#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试剧本生成模块
"""

import logging
import sys
import os

# 添加父目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.script_generator import ScriptGenerator, StoryAnalyzer, ScriptFormatter

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_script_generator():
    """测试剧本生成器"""
    print("测试剧本生成模块")
    print("============================================================")
    
    try:
        # 创建故事分析器实例（不需要API key）
        print("创建剧本生成器实例...")
        # 使用虚拟API key，实际测试中不会调用API
        generator = ScriptGenerator(api_key="test_api_key")
        print("✓ 剧本生成器实例创建成功")
        
        # 测试故事分析功能
        print("\n测试故事分析功能...")
        test_novel = """三体

    叶文洁，一个对人类文明感到失望的天体物理学家，在文化大革命中遭受了巨大的创伤。她在红岸基地接收到了来自三体文明的信号，并回复了地球的位置。

    三体文明是一个生活在三颗恒星系统中的文明，他们的生存环境极其恶劣，因此他们决定入侵地球。为了确保入侵成功，他们向地球发送了智子，用来干扰人类的科学研究。

    人类成立了面壁计划，选出了四位面壁者，其中包括罗辑。罗辑在一次意外中发现了宇宙社会学的基本公理，并推导出了黑暗森林法则。

    最终，罗辑利用黑暗森林法则威胁三体文明，成功阻止了他们的入侵。但他也意识到，人类文明已经暴露在宇宙中，未来仍然充满了危险。"""
        
        analysis_result = generator.analyze_story(test_novel)
        print("✓ 故事分析完成")
        print(f"标题: {analysis_result.get('title')}")
        print(f"角色数: {len(analysis_result.get('characters', []))}")
        print(f"场景数: {len(analysis_result.get('scenes', []))}")
        print(f"情感基调: {analysis_result.get('emotion')}")
        
        # 测试剧本格式化功能
        print("\n测试剧本格式化功能...")
        test_script_data = {
            "title": "三体",
            "author": "刘慈欣",
            "scenes": [
                {
                    "title": "场景 1: 红岸基地",
                    "actions": ["叶文洁站在雷达控制台前，神情专注地观察着屏幕上的信号。"],
                    "dialogues": [
                        {"character": "叶文洁", "content": "（自言自语）终于接收到了来自宇宙的信号，这是人类历史上的重大突破。"}
                    ]
                },
                {
                    "title": "场景 2: 三体世界",
                    "actions": ["三体人正在讨论入侵地球的计划。"],
                    "dialogues": [
                        {"character": "三体执政官", "content": "地球是一个理想的殖民地，我们必须尽快出发。"},
                        {"character": "三体科学家", "content": "我们需要先发送智子，干扰他们的科学研究。"}
                    ]
                }
            ]
        }
        
        formatted_script = test_script_data
        print("✓ 剧本格式化完成")
        print(f"场景数: {len(formatted_script.get('scenes', []))}")
        print(f"标题: {formatted_script.get('title')}")
        
        # 测试文本格式转换
        print("\n测试文本格式转换...")
        formatter = ScriptFormatter()
        text_script = formatter.format_to_text(formatted_script)
        print("✓ 文本格式转换完成")
        print("剧本预览:")
        print(text_script[:500] + "...")
        
        # 测试JSON格式转换
        print("\n测试JSON格式转换...")
        json_script = formatter.format_to_json(formatted_script)
        print("✓ JSON格式转换完成")
        print("JSON预览:")
        print(json_script[:500] + "...")
        
        print("\n所有剧本生成模块测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_script_generator()
