#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试视觉生成模块
"""

import os
import sys
import logging
from dotenv import load_dotenv

# 添加父目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 加载环境变量
load_dotenv()

from src.visual_generator import JimengClient, CharacterDesigner, SceneGenerator, VideoAnimator, VisualEnhancer

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_jimeng_client():
    """测试 Jimeng API 客户端"""
    print("测试 Jimeng API 客户端")
    print("============================================================")
    
    try:
        # 创建客户端
        client = JimengClient()
        print("✓ JimengClient 实例创建成功")
        
        # 测试文生图
        print("\n测试文生图...")
        test_prompt = "一个穿着蓝色衣服的女孩，站在樱花树下，动漫风格"
        result = client.text_to_image(test_prompt, width=512, height=512, style="anime")
        
        if result:
            print("✓ 文生图成功")
            print(f"  图片路径: {result}")
        else:
            print("✗ 文生图失败")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")

def test_character_designer():
    """测试角色设计师"""
    print("\n测试角色设计师")
    print("============================================================")
    
    try:
        # 创建客户端和设计师
        client = JimengClient()
        designer = CharacterDesigner(client)
        print("✓ CharacterDesigner 实例创建成功")
        
        # 测试设计角色
        print("\n测试设计角色...")
        character_data = {
            "name": "叶文洁",
            "age": "30岁",
            "gender": "女",
            "appearance": "消瘦，戴着眼镜，眼神坚定",
            "personality": "冷静，理性，对人类文明感到失望",
            "background": "天体物理学家，在文化大革命中遭受迫害",
            "role": "主角",
            "genre": "科幻"
        }
        
        result = designer.design_character(character_data)
        
        if result:
            print("✓ 设计角色成功")
            print(f"  图片路径: {result}")
        else:
            print("✗ 设计角色失败")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")

def test_scene_generator():
    """测试场景生成器"""
    print("\n测试场景生成器")
    print("============================================================")
    
    try:
        # 创建客户端和生成器
        client = JimengClient()
        generator = SceneGenerator(client)
        print("✓ SceneGenerator 实例创建成功")
        
        # 测试生成场景
        print("\n测试生成场景...")
        scene_data = {
            "name": "红岸基地",
            "location": "红岸基地雷达站",
            "time": "夜晚",
            "emotional_tone": "神秘、紧张",
            "key_events": ["叶文洁接收到宇宙信号", "叶文洁决定回复信号"],
            "characters": ["叶文洁"],
            "genre": "科幻",
            "visual_style": "硬科幻"
        }
        
        result = generator.generate_scene(scene_data)
        
        if result:
            print("✓ 生成场景成功")
            print(f"  图片路径: {result}")
        else:
            print("✗ 生成场景失败")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")

def test_video_animator():
    """测试视频动画师"""
    print("\n测试视频动画师")
    print("============================================================")
    
    try:
        # 创建客户端和动画师
        client = JimengClient()
        animator = VideoAnimator(client)
        print("✓ VideoAnimator 实例创建成功")
        
        # 测试生成视频
        print("\n测试生成视频...")
        shot_data = {
            "shot_id": "1-1",
            "shot_type": "近景",
            "camera_angle": "平视",
            "camera_movement": "固定",
            "action_description": "叶文洁站在雷达控制台前，神情专注地观察着屏幕上的信号",
            "visual_details": "雷达屏幕上闪烁着绿色的信号，控制室里灯光昏暗",
            "emotional_impact": "紧张、期待",
            "special_effects": ["信号闪烁效果"],
            "scene_style": "硬科幻",
            "duration_seconds": 5
        }
        
        result = animator.generate_video(shot_data)
        
        if result:
            print("✓ 生成视频成功")
            print(f"  视频路径: {result}")
        else:
            print("✗ 生成视频失败")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")

def test_visual_enhancer():
    """测试视觉增强器"""
    print("\n测试视觉增强器")
    print("============================================================")
    
    try:
        # 创建客户端和增强器
        client = JimengClient()
        enhancer = VisualEnhancer(client)
        print("✓ VisualEnhancer 实例创建成功")
        
        # 测试增强图片
        print("\n测试增强图片...")
        # 这里需要一个有效的图片路径
        # 先生成一张测试图片
        test_prompt = "测试图片，动漫风格"
        test_image_path = client.text_to_image(test_prompt, width=512, height=512, style="anime")
        
        if test_image_path:
            result = enhancer.enhance_image(test_image_path)
            
            if result:
                print("✓ 增强图片成功")
                print(f"  增强图片路径: {result}")
            else:
                print("✗ 增强图片失败")
        else:
            print("✗ 生成测试图片失败")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")

def main():
    """主测试函数"""
    print("测试视觉生成模块")
    print("=" * 60)
    
    test_jimeng_client()
    test_character_designer()
    test_scene_generator()
    test_video_animator()
    test_visual_enhancer()
    
    print("\n" + "=" * 60)
    print("视觉生成模块测试完成！")

if __name__ == "__main__":
    main()
