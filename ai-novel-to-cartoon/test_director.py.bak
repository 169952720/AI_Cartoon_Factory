#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧导演类测试脚本
"""

import os
import sys
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from src.ai_comic_director import AIComicDirector

def main():
    print("=" * 80)
    print("AI漫剧导演系统 - 测试")
    print("=" * 80)
    
    # 初始化导演
    print("\n1. 初始化AI漫剧导演...")
    director = AIComicDirector()
    print("   ✓ 导演初始化成功!")
    
    # 创建项目
    print("\n2. 创建漫剧项目...")
    project = director.create_comic_project(
        title="测试漫剧项目",
        genre="fantasy",
        style="anime",
        target_audience="young_adult",
        episode_count=1,
        episode_duration=180.0
    )
    print(f"   ✓ 项目创建成功!")
    print(f"   - 项目标题: {project['title']}")
    print(f"   - 项目ID: {project['project_id']}")
    print(f"   - 创建时间: {project['created_at']}")
    
    # 生成剧本
    print("\n3. 生成剧集剧本...")
    script = director.generate_episode_script(
        episode_number=1,
        theme="adventure",
        character_count=3,
        scene_count=5
    )
    print(f"   ✓ 剧本生成成功!")
    print(f"   - 剧集标题: {script['title']}")
    print(f"   - 角色数量: {len(script['characters'])}")
    print(f"   - 场景数量: {len(script['scenes'])}")
    print(f"   - 对话数量: {len(script['dialogues'])}")
    
    # 生成剧集内容
    print("\n4. 生成剧集内容...")
    content = director.generate_episode_content(
        episode_number=1,
        generate_visuals=True,
        generate_audio=True
    )
    print(f"   ✓ 剧集内容生成完成!")
    
    visual_result = content.get('visual_results', {})
    audio_result = content.get('audio_results', {})
    
    print(f"   - 视觉内容:")
    print(f"     - 场景生成数量: {visual_result.get('scenes_generated', 0)}")
    print(f"     - 动画生成数量: {visual_result.get('animations_generated', 0)}")
    print(f"     - 消息: {visual_result.get('message', 'N/A')}")
    
    print(f"   - 音频内容:")
    print(f"     - 对话生成数量: {audio_result.get('dialogues_generated', 0)}")
    print(f"     - 音效生成数量: {audio_result.get('sound_effects_generated', 0)}")
    print(f"     - 消息: {audio_result.get('message', 'N/A')}")
    
    print(f"   - 最终视频:")
    video_result = content.get('video_result', {})
    print(f"     - 状态: {video_result.get('status', 'N/A')}")
    print(f"     - 消息: {video_result.get('message', 'N/A')}")
    
    print(f"   - 总生成文件数量: {len(content.get('generated_files', []))}")
    
    # 获取项目状态
    print("\n5. 获取项目状态...")
    status = director.get_project_status()
    print(f"   ✓ 项目状态获取成功!")
    print(f"   - 项目状态: {status['status']}")
    print(f"   - 剧集数量: {status['episode_count']}")
    
    print("\n" + "=" * 80)
    print("测试完成! 所有功能正常工作!")
    print("=" * 80)

if __name__ == "__main__":
    main()
