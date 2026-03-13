#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
场景生成器
负责根据场景描述生成场景图片
"""

import logging
from typing import Dict, Any, Optional, List
from .jimeng_client import JimengClient
from src.script_generator.prompt_engineer import PromptEngineer, TaskType

logger = logging.getLogger(__name__)

class SceneGenerator:
    """场景生成器"""
    
    def __init__(self, jimeng_client: JimengClient):
        """
        初始化场景生成器
        
        Args:
            jimeng_client: Jimeng API 客户端
        """
        self.jimeng_client = jimeng_client
        self.prompt_engineer = PromptEngineer()
    
    def generate_scene(self, scene_data: Dict[str, Any]) -> str:
        """
        生成场景
        
        Args:
            scene_data: 场景数据
            
        Returns:
            生成的图片路径
        """
        try:
            # 生成场景提示词
            prompt = self._generate_scene_prompt(scene_data)
            
            # 调用 Jimeng API 生成场景图片
            image_path = self.jimeng_client.text_to_image(
                prompt=prompt,
                width=1920,
                height=1080,
                style="anime"
            )
            
            # 处理结果
            if not image_path:
                logger.error("场景生成失败")
                return None
            
            return image_path
            
        except Exception as e:
            logger.error(f"场景生成异常: {e}")
            return None
    
    def _generate_scene_prompt(self, scene_data: Dict[str, Any]) -> str:
        """
        生成场景提示词
        
        Args:
            scene_data: 场景数据
            
        Returns:
            提示词
        """
        # 使用提示工程师生成场景生成提示
        prompt_data = self.prompt_engineer.generate_scene_generation_prompt(
            scene_name=scene_data.get("name", "未知场景"),
            location=scene_data.get("location", "未知地点"),
            time=scene_data.get("time", "未知时间"),
            emotional_tone=scene_data.get("emotional_tone", "中性"),
            key_events=scene_data.get("key_events", []),
            characters=scene_data.get("characters", []),
            genre=scene_data.get("genre", "未知"),
            visual_style=scene_data.get("visual_style", "默认")
        )
        
        # 提取用户提示部分
        user_prompt = prompt_data.get("user_prompt", "")
        
        # 添加视觉风格要求
        visual_prompt = f"{user_prompt}\n\n"
        visual_prompt += "请生成一张高质量的场景图片，要求：\n"
        visual_prompt += "1. 完整的场景环境\n"
        visual_prompt += "2. 合适的光照和氛围\n"
        visual_prompt += "3. 符合场景描述的细节\n"
        visual_prompt += "4. 动漫风格，色彩协调\n"
        visual_prompt += "5. 高分辨率，细节丰富\n"
        visual_prompt += "6. 宽屏比例，适合视频场景"
        
        return visual_prompt
    
    def batch_generate_scenes(self, scenes: List[Dict[str, Any]]) -> List[str]:
        """
        批量生成场景
        
        Args:
            scenes: 场景列表
            
        Returns:
            生成的图片路径列表
        """
        results = []
        
        for i, scene in enumerate(scenes):
            logger.info(f"生成场景 {i+1}/{len(scenes)}: {scene.get('name', '未知')}")
            result = self.generate_scene(scene)
            results.append(result)
        
        return results
    
    def generate_scene_variations(self, scene_data: Dict[str, Any], variations: int = 3) -> List[str]:
        """
        生成场景变体
        
        Args:
            scene_data: 场景数据
            variations: 变体数量
            
        Returns:
            变体图片路径列表
        """
        results = []
        
        for i in range(variations):
            # 生成变体提示词
            base_prompt = self._generate_scene_prompt(scene_data)
            variation_prompt = f"{base_prompt}\n\n变体 {i+1}: 尝试不同的视角和构图"
            
            # 生成变体图片
            image_path = self.jimeng_client.text_to_image(
                prompt=variation_prompt,
                width=1920,
                height=1080,
                style="anime",
                seed=i  # 使用不同的种子
            )
            
            results.append(image_path)
        
        return results
