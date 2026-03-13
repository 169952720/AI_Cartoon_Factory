#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
剧本生成器
从小说内容生成动画剧本
"""

import logging
from typing import Dict, List, Any
from .story_analyzer import StoryAnalyzer
from .script_formatter import ScriptFormatter
from .prompt_engineer import PromptEngineer
from .doubao_client import DoubaoClient

logger = logging.getLogger(__name__)

class ScriptGenerator:
    """剧本生成器"""
    
    def __init__(self, api_key: str, model: str = "doubao-1.0-pro-256k"):
        """
        初始化剧本生成器
        
        Args:
            api_key: 豆包API密钥
            model: 使用的模型
        """
        self.story_analyzer = StoryAnalyzer()
        self.script_formatter = ScriptFormatter()
        self.prompt_engineer = PromptEngineer()
        self.doubao_client = DoubaoClient(api_key, model)
    
    def generate_script(self, novel_content: str, script_type: str = "dialogue") -> Dict:
        """
        生成剧本
        
        Args:
            novel_content: 小说内容
            script_type: 剧本类型 (dialogue, narrative, screenplay)
            
        Returns:
            生成的剧本数据
        """
        logger.info(f"生成{script_type}类型剧本")
        
        try:
            # 分析故事
            story_analysis = self.analyze_story(novel_content)
            
            # 生成提示
            prompt = self.prompt_engineer.generate_novel_analysis_prompt(
                title=story_analysis.get('title', '未知标题'),
                content=novel_content,
                author="未知作者"
            )
            
            # 使用豆包生成剧本
            script_content = self.doubao_client.generate_content(prompt)
            
            # 提取场景
            scenes = self.script_formatter.extract_scenes(script_content)
            
            # 构建剧本数据
            script_data = {
                "title": story_analysis.get('title', '未知标题'),
                "author": "AI Generated",
                "scenes": scenes,
                "story_analysis": story_analysis
            }
            
            # 验证剧本
            if not self.script_formatter.validate_script(script_data):
                logger.warning("生成的剧本数据不完整")
            
            return script_data
            
        except Exception as e:
            logger.error(f"生成剧本异常: {e}")
            return {}
    
    def analyze_story(self, novel_content: str) -> Dict[str, Any]:
        """
        分析小说内容
        
        Args:
            novel_content: 小说内容
            
        Returns:
            分析结果
        """
        logger.info("分析小说内容")
        
        try:
            # 使用故事分析器分析内容
            structure_analysis = self.story_analyzer.analyze_structure(novel_content)
            
            # 提取关键场景
            key_scenes = self.story_analyzer.extract_key_scenes(novel_content, count=5)
            
            # 分析角色
            characters = self.story_analyzer.analyze_characters(novel_content)
            
            # 生成故事节奏表
            beat_sheet = self.story_analyzer.generate_story_beat_sheet(novel_content)
            
            # 提取关键事件
            key_events = structure_analysis.get('key_events', [])
            
            # 计算情感基调
            emotional_arc = structure_analysis.get('emotional_arc', [])
            if emotional_arc:
                # 使用新的score字段
                emotion_score = emotional_arc[0].get('score', 0)
                emotion = '积极' if emotion_score > 0 else '消极'
            else:
                emotion = '消极'
            
            return {
                'title': structure_analysis.get('title', '未知标题'),
                'characters': characters,
                'scenes': [scene['content'] for scene in key_scenes],
                'plot': key_events,
                'emotion': emotion,
                'beat_sheet': beat_sheet
            }
            
        except Exception as e:
            logger.error(f"分析小说异常: {e}")
            return {}
    
    def format_script(self, script_data: Dict, format_type: str = "text") -> str:
        """
        格式化剧本
        
        Args:
            script_data: 剧本数据
            format_type: 格式类型 (text, json, screenplay)
            
        Returns:
            格式化后的剧本
        """
        logger.info(f"格式化剧本为{format_type}格式")
        
        try:
            if format_type == "text":
                return self.script_formatter.format_to_text(script_data)
            elif format_type == "json":
                return self.script_formatter.format_to_json(script_data)
            elif format_type == "screenplay":
                return self.script_formatter.format_to_screenplay(script_data)
            else:
                logger.warning(f"未知的格式类型: {format_type}")
                return self.script_formatter.format_to_text(script_data)
                
        except Exception as e:
            logger.error(f"格式化剧本异常: {e}")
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
            # 生成对话提示
            prompt = self.prompt_engineer.generate_dialogue_script_prompt(
                shot_id="1-1",
                scene_title="场景",
                character=character_name,
                dialogue_text="",
                emotional_tone="中性",
                context=context
            )
            
            # 使用豆包生成对话
            dialogue = self.doubao_client.generate_content(prompt)
            
            return dialogue
            
        except Exception as e:
            logger.error(f"生成对话异常: {e}")
            return ""
    
    def generate_scene_description(self, scene_content: str, scene_index: int, total_scenes: int) -> str:
        """
        生成场景描述
        
        Args:
            scene_content: 场景内容
            scene_index: 场景索引
            total_scenes: 总场景数
            
        Returns:
            生成的场景描述
        """
        logger.info(f"生成第{scene_index+1}场景的描述")
        
        try:
            # 生成场景提示
            prompt = self.prompt_engineer.generate_scene_generation_prompt(
                scene_name=f"场景{scene_index+1}",
                location="未知地点",
                time="未知时间",
                emotional_tone="中性",
                key_events=[scene_content],
                characters=[],
                genre="未知",
                visual_style="默认"
            )
            
            # 使用豆包生成场景描述
            scene_description = self.doubao_client.generate_content(prompt)
            
            return scene_description
            
        except Exception as e:
            logger.error(f"生成场景描述异常: {e}")
            return ""
    
    def generate_title(self, story_content: str) -> str:
        """
        生成故事标题
        
        Args:
            story_content: 故事内容
            
        Returns:
            生成的标题
        """
        logger.info("生成故事标题")
        
        try:
            # 生成标题提示
            prompt = self.prompt_engineer.generate_story_summary_prompt(
                title="未知标题",
                content=story_content
            )
            
            # 使用豆包生成标题
            title_response = self.doubao_client.generate_content(prompt)
            
            # 提取最终标题
            lines = title_response.split('\n')
            for line in lines:
                if '"title"' in line:
                    # 提取JSON中的title字段
                    import json
                    try:
                        data = json.loads(title_response)
                        return data.get('title', '未知标题')
                    except:
                        pass
            
            # 如果没有明确的最终标题，返回第一个候选标题
            for line in lines:
                if line.strip() and not line.strip().startswith('#'):
                    return line.strip()
            
            return "未知标题"
            
        except Exception as e:
            logger.error(f"生成标题异常: {e}")
            return "未知标题"