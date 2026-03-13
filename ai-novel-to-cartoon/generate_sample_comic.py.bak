#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成示例
"""

import logging
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('comic_generation.log')
    ]
)

from src.ai_comic_director import AIComicDirector


def generate_sample_comic():
    """生成示例漫剧"""
    
    print("🎬 开始生成AI漫剧...")
    
    # 1. 创建AI漫剧导演
    director = AIComicDirector()
    
    # 2. 创建项目
    project = director.create_comic_project(
        title="神秘森林的冒险",
        genre="fantasy",
        style="anime",
        target_audience="young_adult",
        episode_count=1,
        episode_duration=60.0  # 1分钟短剧
    )
    
    print(f"✅ 项目创建成功: {project['title']}")
    
    # 3. 生成剧本
    script = director.generate_episode_script(
        episode_number=1,
        theme="adventure",
        character_count=3,
        scene_count=3
    )
    
    print(f"📜 剧本生成成功: {len(script['scenes'])}个场景, {len(script['dialogues'])}个对话")
    
    # 4. 生成内容
    print("🎨 开始生成视觉和音频内容...")
    result = director.generate_episode_content(
        episode_number=1,
        generate_visuals=True,
        generate_audio=True
    )
    
    # 5. 输出结果
    print("\n" + "="*50)
    print("🎉 AI漫剧生成完成！")
    print("="*50)
    
    if "video_result" in result and result["video_result"].get("success"):
        video_info = result["video_result"]
        print(f"📹 视频文件: {video_info.get('video_path')}")
        print(f"⏱️  时长: {video_info.get('duration', 0):.1f}秒")
        print(f"📦 大小: {video_info.get('file_size', 0) / 1024 / 1024:.2f}MB")
    else:
        print("⚠️  视频生成失败，但中间文件已保存")
    
    # 统计生成的文件
    generated_files = result.get("generated_files", [])
    if generated_files:
        print(f"\n📁 生成的文件({len(generated_files)}个):")
        for i, file in enumerate(generated_files[:5], 1):  # 显示前5个
            print(f"  {i}. {file}")
        
        if len(generated_files) > 5:
            print(f"  ... 还有{len(generated_files)-5}个文件")
    
    return result


if __name__ == "__main__":
    # 运行示例
    result = generate_sample_comic()
    
    # 保存生成报告
    import json
    with open('generation_report.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print("\n📄 生成报告已保存: generation_report.json")
