#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆包API客户端
用于调用豆包AI模型生成内容
"""

import logging
import requests
import json
from typing import Dict, Any

logger = logging.getLogger(__name__)

class DoubaoClient:
    """豆包API客户端"""
    
    def __init__(self, api_key: str, model: str = "doubao-1.0-pro-256k"):
        """
        初始化豆包API客户端
        
        Args:
            api_key: 豆包API密钥
            model: 使用的模型
        """
        self.api_key = api_key
        self.model = model
        self.base_url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    
    def generate_content(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> str:
        """
        生成内容
        
        Args:
            prompt: 提示文本
            max_tokens: 最大生成 tokens 数
            temperature: 生成温度
            
        Returns:
            生成的内容
        """
        logger.info("调用豆包API生成内容")
        
        try:
            # 构建请求数据
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            # 构建请求头
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # 发送请求
            response = requests.post(
                self.base_url,
                headers=headers,
                data=json.dumps(payload, ensure_ascii=False)
            )
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            
            # 提取生成的内容
            if "choices" in result and len(result["choices"]) > 0:
                content = result["choices"][0]["message"]["content"]
                return content
            else:
                logger.warning("豆包API返回无内容")
                return ""
                
        except requests.RequestException as e:
            logger.error(f"调用豆包API异常: {e}")
            return ""
        except json.JSONDecodeError as e:
            logger.error(f"解析豆包API响应异常: {e}")
            return ""
        except Exception as e:
            logger.error(f"生成内容异常: {e}")
            return ""
    
    def generate_script(self, story_analysis: Dict, script_type: str = "dialogue") -> str:
        """
        生成剧本
        
        Args:
            story_analysis: 故事分析结果
            script_type: 剧本类型
            
        Returns:
            生成的剧本
        """
        logger.info(f"生成{script_type}类型剧本")
        
        try:
            # 构建提示
            prompt = f"""你是一位专业的剧本作家，请根据以下故事分析结果，创作一个完整的{script_type}剧本。

# 故事信息
标题: {story_analysis.get('title', '未知标题')}
情感基调: {story_analysis.get('emotion', '中性')}

# 角色
{self._format_characters(story_analysis.get('characters', []))}

# 关键场景
{self._format_scenes(story_analysis.get('scenes', []))}

# 情节概要
{self._format_plot(story_analysis.get('plot', []))}

# 创作要求
1. 保持故事的情感基调
2. 确保角色性格一致
3. 情节连贯，逻辑合理
4. 对话自然，符合角色身份
5. 场景描述清晰，有画面感
6. 适当添加动作和表情描述

请生成完整的剧本内容，包括场景标题、动作描述和对话。"""
            
            # 调用API生成内容
            return self.generate_content(prompt, max_tokens=3000)
            
        except Exception as e:
            logger.error(f"生成剧本异常: {e}")
            return ""
    
    def generate_dialogue(self, character_name: str, character_analysis: Dict, context: str) -> str:
        """
        生成角色对话
        
        Args:
            character_name: 角色名
            character_analysis: 角色分析结果
            context: 对话上下文
            
        Returns:
            生成的对话
        """
        logger.info(f"为角色{character_name}生成对话")
        
        try:
            # 构建提示
            prompt = f"""你是一位专业的剧本作家，请根据以下角色信息，为{character_name}生成符合其性格的对话。

# 角色信息
姓名: {character_name}
性别: {character_analysis.get('gender', '未知')}

# 人际关系
{self._format_relationships(character_analysis.get('relationships', []))}

# 角色对话风格参考
{self._format_sample_dialogues(character_analysis.get('dialogues', []))}

# 对话上下文
{context}

# 创作要求
1. 对话要符合角色的性格特点
2. 语言风格要与角色身份一致
3. 对话要自然流畅
4. 要符合对话上下文的情境
5. 可以适当添加动作和表情描述

请生成{character_name}的对话内容。"""
            
            # 调用API生成内容
            return self.generate_content(prompt, max_tokens=1000)
            
        except Exception as e:
            logger.error(f"生成对话异常: {e}")
            return ""
    
    def _format_characters(self, characters: list) -> str:
        """
        格式化角色信息
        
        Args:
            characters: 角色列表
            
        Returns:
            格式化后的角色信息
        """
        if not characters:
            return "无"
        
        formatted = []
        for char in characters[:5]:  # 只取前5个角色
            name = char.get('name', '未知角色')
            gender = char.get('gender', '未知')
            mention_count = char.get('mention_count', 0)
            
            formatted.append(f"- {name} (性别: {gender}, 提及次数: {mention_count})")
        
        return '\n'.join(formatted)
    
    def _format_scenes(self, scenes: list) -> str:
        """
        格式化场景信息
        
        Args:
            scenes: 场景列表
            
        Returns:
            格式化后的场景信息
        """
        if not scenes:
            return "无"
        
        formatted = []
        for i, scene in enumerate(scenes[:3]):  # 只取前3个场景
            if isinstance(scene, dict):
                content = scene.get('content', '')
            else:
                content = scene
            formatted.append(f"{i+1}. {content[:100]}...")
        
        return '\n'.join(formatted)
    
    def _format_plot(self, plot: list) -> str:
        """
        格式化情节信息
        
        Args:
            plot: 情节列表
            
        Returns:
            格式化后的情节信息
        """
        if not plot:
            return "无"
        
        return '\n'.join(plot[:5])  # 只取前5个情节
    
    def _format_relationships(self, relationships: list) -> str:
        """
        格式化人际关系信息
        
        Args:
            relationships: 关系列表
            
        Returns:
            格式化后的关系信息
        """
        if not relationships:
            return "无"
        
        formatted = []
        for rel in relationships[:3]:  # 只取前3个关系
            character = rel.get('character', '未知角色')
            relationship = rel.get('relationship', '未知关系')
            formatted.append(f"- {character}: {relationship}")
        
        return '\n'.join(formatted)
    
    def _format_sample_dialogues(self, dialogues: list) -> str:
        """
        格式化样本对话
        
        Args:
            dialogues: 对话列表
            
        Returns:
            格式化后的对话信息
        """
        if not dialogues:
            return "无"
        
        formatted = []
        for i, dialogue in enumerate(dialogues[:3]):  # 只取前3个对话
            formatted.append(f"{i+1}. {dialogue}")
        
        return '\n'.join(formatted)