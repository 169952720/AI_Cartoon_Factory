#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试剧本格式化器
"""

import logging
import sys
import os

# 添加父目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.script_generator import ScriptFormatter

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_script_formatter():
    """测试剧本格式化器"""
    print("测试剧本格式化器")
    print("============================================================")
    
    try:
        # 创建 ScriptFormatter 实例
        print("创建 ScriptFormatter 实例...")
        formatter = ScriptFormatter()
        print("✓ ScriptFormatter 实例创建成功")
        
        # 测试格式化章节大纲
        print("\n测试格式化章节大纲...")
        test_outline = {
            "chapter_number": 1,
            "chapter_title": "红岸基地",
            "overview": "叶文洁在红岸基地接收到外星信号",
            "duration_minutes": 3,
            "scenes": [
                {
                    "title": "场景 1: 红岸基地",
                    "description": "叶文洁站在雷达控制台前",
                    "duration_seconds": 15,
                    "emotional_intensity": 7
                },
                {
                    "title": "场景 2: 信号接收",
                    "description": "叶文洁接收到来自三体的信号",
                    "duration_seconds": 20,
                    "emotional_intensity": 9
                }
            ],
            "key_dialogues": [
                {
                    "character": "叶文洁",
                    "content": "终于接收到了来自宇宙的信号",
                    "emotion": "激动"
                }
            ],
            "conflicts": ["人类与三体的冲突"],
            "cliffhanger": "叶文洁决定回复信号"
        }
        
        formatted_outline = formatter.format_chapter_outline(test_outline)
        print("✓ 章节大纲格式化完成")
        print(f"章节标题: {formatted_outline.get('chapter_info', {}).get('chapter_title')}")
        print(f"场景数: {len(formatted_outline.get('scenes', []))}")
        
        # 测试格式化分镜列表
        print("\n测试格式化分镜列表...")
        test_shot_list = [
            {
                "description": "叶文洁站在雷达控制台前",
                "shot_type": "特写",
                "angle": "平视",
                "movement": "固定",
                "duration_seconds": 5
            },
            {
                "description": "雷达屏幕上的信号",
                "shot_type": "近景",
                "angle": "俯视",
                "movement": "推",
                "duration_seconds": 3
            }
        ]
        
        formatted_shots = formatter.format_shot_list(test_shot_list)
        print("✓ 分镜列表格式化完成")
        print(f"分镜数: {formatted_shots.get('metadata', {}).get('total_shots')}")
        print(f"总时长: {formatted_shots.get('metadata', {}).get('total_duration')}秒")
        
        # 测试格式化对话脚本
        print("\n测试格式化对话脚本...")
        test_dialogues = [
            {
                "character": "叶文洁",
                "content": "终于接收到了来自宇宙的信号",
                "emotion": "激动",
                "duration_seconds": 3
            },
            {
                "character": "三体执政官",
                "content": "地球是一个理想的殖民地",
                "emotion": "冷漠",
                "duration_seconds": 2
            }
        ]
        
        formatted_dialogues = formatter.format_dialogue_script(test_dialogues)
        print("✓ 对话脚本格式化完成")
        print(f"对话数: {formatted_dialogues.get('metadata', {}).get('total_dialogues')}")
        print(f"涉及角色: {formatted_dialogues.get('metadata', {}).get('characters_involved')}")
        
        # 测试格式化拍摄计划
        print("\n测试格式化拍摄计划...")
        test_shooting_plan = {
            "project_overview": {
                "total_shots": 10,
                "estimated_duration": "3分钟",
                "complexity_level": 3,
                "resource_requirements": "专业摄像机、灯光设备"
            },
            "shooting_schedule": [
                {
                    "batch_id": 1,
                    "name": "第一天拍摄",
                    "shots": ["shot_1", "shot_2"],
                    "estimated_time": "8小时",
                    "priority": "高",
                    "resources_needed": ["摄像机", "灯光"],
                    "dependencies": [],
                    "notes": "重点拍摄红岸基地场景"
                }
            ],
            "resource_allocation": {
                "locations": [
                    {
                        "name": "红岸基地",
                        "type": "室内",
                        "address": "中国某基地"
                    }
                ],
                "equipment": [
                    {
                        "name": "摄像机",
                        "type": "专业",
                        "quantity": 2
                    }
                ],
                "personnel": [
                    {
                        "name": "导演",
                        "role": "导演",
                        "responsibilities": ["指导拍摄"]
                    }
                ],
                "budget": {
                    "total": 50000,
                    "equipment": 10000,
                    "personnel": 20000,
                    "locations": 5000,
                    "post_production": 10000,
                    "other": 5000
                }
            }
        }
        
        formatted_plan = formatter.format_shooting_plan(test_shooting_plan)
        print("✓ 拍摄计划格式化完成")
        print(f"批次数量: {len(formatted_plan.get('schedule', []))}")
        print(f"第一个批次: {formatted_plan.get('schedule', [])[0].get('name') if formatted_plan.get('schedule', []) else '无'}")
        
        print("\n所有剧本格式化器测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_script_formatter()
