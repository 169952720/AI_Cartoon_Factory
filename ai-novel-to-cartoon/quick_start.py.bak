#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧快速启动脚本
"""

import argparse
import sys
import os
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    parser = argparse.ArgumentParser(description='AI漫剧生成器')
    parser.add_argument('--title', type=str, required=True, help='漫剧标题')
    parser.add_argument('--episodes', type=int, default=1, help='集数')
    parser.add_argument('--style', type=str, default='anime', help='艺术风格')
    parser.add_argument('--genre', type=str, default='fantasy', help='类型')
    parser.add_argument('--duration', type=float, default=60.0, help='每集时长(秒)')
    parser.add_argument('--output', type=str, default='./output', help='输出目录')
    parser.add_argument('--optimize', action='store_true', help='启用优化')
    
    args = parser.parse_args()
    
    # 创建输出目录
    Path(args.output).mkdir(parents=True, exist_ok=True)
    
    print("""
     ================================================
               AI漫剧生成器启动
     ================================================
     标题: %s
     集数: %d
     风格: %s
     类型: %s
     时长: %.1f秒/集
     输出: %s
     优化: %s
     ================================================
     """ % (
        args.title,
        args.episodes,
        args.style,
        args.genre,
        args.duration,
        args.output,
        'Enabled' if args.optimize else 'Disabled'
    ))
    
    # 导入并运行
    if args.episodes > 1:
        from src.advanced_comic_generator import AdvancedComicGenerator
        generator = AdvancedComicGenerator()
        
        result = generator.generate_series(
            series_title=args.title,
            episode_count=args.episodes,
            enable_optimization=args.optimize
        )
        
        print("\n" + "=" * 50)
        print("Series generation completed!")
        print("=" * 50)
        
        print("\nSeries title: %s" % result["series_title"])
        print("Episode count: %d" % result["episode_count"])
        
    else:
        from src.ai_comic_director import AIComicDirector
        
        director = AIComicDirector()
        
        # 创建项目
        project = director.create_comic_project(
            title=args.title,
            genre=args.genre,
            style=args.style,
            episode_count=args.episodes,
            episode_duration=args.duration
        )
        
        # 生成每一集
        for episode in range(1, args.episodes + 1):
            print("\nGenerating episode %d..." % episode)
            
            # 生成剧本
            script = director.generate_episode_script(episode)
            
            # 生成内容
            result = director.generate_episode_content(episode)
            
            print("Episode %d generation completed!" % episode)
        
        print("\nAll episodes generation completed!")
        print("Files saved in project directory")


if __name__ == "__main__":
    main()
