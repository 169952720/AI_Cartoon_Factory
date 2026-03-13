#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
剧本格式化器
将AI生成的剧本格式化为标准化的数据结构
"""

import json
import re
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path

from src.utils.file_manager import FileManager

logger = logging.getLogger(__name__)

class ScriptFormatter:
    """剧本格式化器"""
    
    def __init__(self):
        self.file_manager = FileManager()
        
        # 标准化的镜头类型映射
        self.shot_type_mapping = {
            '特写': ['特写', 'close-up', 'close up', 'cu'],
            '近景': ['近景', 'medium close-up', 'medium close up', 'mcu'],
            '中景': ['中景', 'medium shot', 'ms'],
            '全景': ['全景', 'full shot', 'fs', 'wide shot', 'ws'],
            '远景': ['远景', 'long shot', 'ls', 'extreme wide shot', 'ews'],
            '大特写': ['大特写', 'extreme close-up', 'extreme close up', 'ecu']
        }
        
        # 镜头角度映射
        self.angle_mapping = {
            '平视': ['平视', 'eye level', 'eye-level', 'normal'],
            '仰视': ['仰视', 'low angle', 'worm\'s eye', 'below'],
            '俯视': ['俯视', 'high angle', 'bird\'s eye', 'above'],
            '倾斜': ['倾斜', 'dutch angle', 'oblique', 'tilted']
        }
        
        # 镜头运动映射
        self.movement_mapping = {
            '固定': ['固定', '固定镜头', 'fixed', 'still', 'static'],
            '推': ['推', '推进', 'zoom in', 'dolly in', 'push in'],
            '拉': ['拉', '拉出', 'zoom out', 'dolly out', 'pull out'],
            '摇': ['摇', '摇镜头', 'pan', 'panning'],
            '移': ['移', '移动', 'track', 'tracking', 'dolly'],
            '跟': ['跟', '跟随', 'follow', 'following'],
            '升降': ['升降', '升降镜头', 'crane', 'boom', 'pedestal']
        }
        
        # 转场效果映射
        self.transition_mapping = {
            '切': ['切', '硬切', 'cut', 'hard cut'],
            '淡入': ['淡入', '淡入淡出', 'fade in', 'fade'],
            '淡出': ['淡出', 'fade out'],
            '溶解': ['溶解', '交叉溶解', 'dissolve', 'cross dissolve'],
            '划像': ['划像', '划入', '划出', 'wipe'],
            '推进': ['推进转场', 'push transition'],
            '拉出': ['拉出转场', 'pull transition']
        }
    
    def format_novel_analysis(self, analysis_data: Dict) -> Dict:
        """
        格式化小说分析结果
        
        Args:
            analysis_data: 原始分析数据
            
        Returns:
            格式化后的分析结果
        """
        logger.info("格式化小说分析结果")
        
        try:
            formatted = {
                "metadata": {
                    "formatted_at": datetime.now().isoformat(),
                    "version": "1.0",
                    "format": "standard_novel_analysis"
                },
                "novel_info": {
                    "title": self._safe_get(analysis_data, "title", "未知小说"),
                    "author": self._safe_get(analysis_data, "author", "未知作者"),
                    "summary": self._safe_get(analysis_data, "summary", ""),
                    "genre": self._format_list(analysis_data.get("genre", [])),
                    "theme": self._format_list(analysis_data.get("theme", [])),
                    "world_setting": self._safe_get(analysis_data, "world_setting", ""),
                    "story_arc": self._safe_get(analysis_data, "story_arc", ""),
                    "emotional_tone": self._safe_get(analysis_data, "emotional_tone", ""),
                    "target_audience": self._safe_get(analysis_data, "target_audience", ""),
                    "recommended_style": self._safe_get(analysis_data, "recommended_style", "")
                },
                "characters": {
                    "main_characters": self._format_characters(analysis_data.get("main_characters", [])),
                    "supporting_characters": self._format_supporting_characters(analysis_data.get("supporting_characters", [])),
                    "character_relationships": self._analyze_relationships(analysis_data.get("main_characters", []))
                },
                "story_elements": {
                    "key_scenes": self._format_list(analysis_data.get("key_scenes", [])),
                    "conflicts": self._extract_conflicts(analysis_data.get("story_arc", "")),
                    "plot_points": self._extract_plot_points(analysis_data)
                },
                "production_notes": {
                    "visual_style": self._generate_visual_style_notes(analysis_data),
                    "audio_style": self._generate_audio_style_notes(analysis_data),
                    "target_duration": "3分钟",
                    "estimated_scenes": 10
                }
            }
            
            # 保存格式化结果
            self.file_manager.save_json(
                formatted,
                f"formatted_analysis_{int(datetime.now().timestamp())}.json",
                "analysis"
            )
            
            return formatted
            
        except Exception as e:
            logger.error(f"格式化小说分析失败: {e}")
            return self._create_error_format("novel_analysis", str(e))
    
    def format_chapter_outline(self, outline_data: Dict) -> Dict:
        """
        格式化章节大纲
        
        Args:
            outline_data: 原始大纲数据
            
        Returns:
            格式化后的大纲
        """
        logger.info("格式化章节大纲")
        
        try:
            formatted = {
                "metadata": {
                    "formatted_at": datetime.now().isoformat(),
                    "version": "1.0",
                    "format": "standard_chapter_outline"
                },
                "chapter_info": {
                    "chapter_number": self._safe_get(outline_data, "chapter_number", 1),
                    "chapter_title": self._safe_get(outline_data, "chapter_title", "未知章节"),
                    "overview": self._safe_get(outline_data, "overview", ""),
                    "duration_minutes": self._safe_get(outline_data, "duration_minutes", 3),
                    "scene_count": self._safe_get(outline_data, "scene_count", 10)
                },
                "scenes": self._format_scenes(outline_data.get("scenes", [])),
                "dialogues": self._format_dialogues(outline_data.get("key_dialogues", [])),
                "story_elements": {
                    "conflicts": self._format_list(outline_data.get("conflicts", [])),
                    "cliffhanger": self._safe_get(outline_data, "cliffhanger", ""),
                    "key_moments": self._extract_key_moments(outline_data.get("scenes", []))
                },
                "production_guidelines": {
                    "visual_style": self._safe_get(outline_data, "visual_style", "默认风格"),
                    "pacing": self._calculate_pacing(outline_data.get("scenes", [])),
                    "emotional_arc": self._analyze_emotional_arc(outline_data.get("scenes", [])),
                    "character_development": self._track_character_development(outline_data)
                }
            }
            
            # 保存格式化结果
            self.file_manager.save_json(
                formatted,
                f"formatted_outline_{int(datetime.now().timestamp())}.json",
                "outlines"
            )
            
            return formatted
            
        except Exception as e:
            logger.error(f"格式化章节大纲失败: {e}")
            return self._create_error_format("chapter_outline", str(e))
    
    def format_shot_list(self, shot_list: List[Dict]) -> List[Dict]:
        """
        格式化分镜列表
        
        Args:
            shot_list: 原始分镜列表
            
        Returns:
            格式化后的分镜列表
        """
        logger.info(f"格式化分镜列表 ({len(shot_list)}个分镜)")
        
        try:
            formatted_shots = []
            
            for i, shot in enumerate(shot_list):
                formatted_shot = self._format_single_shot(shot, i + 1)
                if formatted_shot:
                    formatted_shots.append(formatted_shot)
            
            # 创建分镜序列
            sequence = {
                "metadata": {
                    "formatted_at": datetime.now().isoformat(),
                    "total_shots": len(formatted_shots),
                    "total_duration": sum(s.get("duration_seconds", 5) for s in formatted_shots),
                    "average_shot_duration": self._calculate_average_duration(formatted_shots)
                },
                "shots": formatted_shots,
                "production_summary": self._generate_production_summary(formatted_shots)
            }
            
            # 保存分镜序列
            self.file_manager.save_json(
                sequence,
                f"formatted_shot_sequence_{int(datetime.now().timestamp())}.json",
                "shots"
            )
            
            return sequence
            
        except Exception as e:
            logger.error(f"格式化分镜列表失败: {e}")
            return self._create_error_format("shot_list", str(e))
    
    def format_dialogue_script(self, dialogue_script: List[Dict]) -> Dict:
        """
        格式化对话脚本
        
        Args:
            dialogue_script: 原始对话脚本
            
        Returns:
            格式化后的对话脚本
        """
        logger.info(f"格式化对话脚本 ({len(dialogue_script)}个对话)")
        
        try:
            formatted = {
                "metadata": {
                    "formatted_at": datetime.now().isoformat(),
                    "total_dialogues": len(dialogue_script),
                    "characters_involved": self._extract_characters_from_dialogues(dialogue_script)
                },
                "dialogues": self._format_dialogue_details(dialogue_script),
                "character_analysis": self._analyze_dialogue_patterns(dialogue_script),
                "performance_notes": self._generate_performance_notes(dialogue_script),
                "timing_analysis": self._analyze_dialogue_timing(dialogue_script)
            }
            
            return formatted
            
        except Exception as e:
            logger.error(f"格式化对话脚本失败: {e}")
            return self._create_error_format("dialogue_script", str(e))
    
    def format_shooting_plan(self, shooting_plan: Dict) -> Dict:
        """
        格式化拍摄计划
        
        Args:
            shooting_plan: 原始拍摄计划
            
        Returns:
            格式化后的拍摄计划
        """
        logger.info("格式化拍摄计划")
        
        try:
            formatted = {
                "metadata": {
                    "formatted_at": datetime.now().isoformat(),
                    "plan_version": "1.0",
                    "generated_from": "AI漫剧生成系统"
                },
                "project_overview": self._format_project_overview(shooting_plan.get("project_overview", {})),
                "schedule": self._format_schedule(shooting_plan.get("shooting_schedule", [])),
                "resources": self._format_resources(shooting_plan.get("resource_allocation", {})),
                "quality_control": self._format_quality_control(shooting_plan.get("quality_control", [])),
                "risk_management": self._format_risk_management(shooting_plan.get("risk_management", [])),
                "optimizations": self._format_optimizations(shooting_plan.get("optimization_suggestions", []))
            }
            
            # 保存格式化结果
            self.file_manager.save_json(
                formatted,
                f"formatted_shooting_plan_{int(datetime.now().timestamp())}.json",
                "plans"
            )
            
            return formatted
            
        except Exception as e:
            logger.error(f"格式化拍摄计划失败: {e}")
            return self._create_error_format("shooting_plan", str(e))
    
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
                return self.format_to_text(script_data)
            elif format_type == "json":
                return self.format_to_json(script_data)
            elif format_type == "screenplay":
                return self.format_to_screenplay(script_data)
            else:
                logger.warning(f"未知的格式类型: {format_type}")
                return self.format_to_text(script_data)
                
        except Exception as e:
            logger.error(f"格式化剧本异常: {e}")
            return ""
    
    def format_to_text(self, script_data: Dict) -> str:
        """
        将剧本数据格式化为文本格式
        
        Args:
            script_data: 剧本数据
            
        Returns:
            格式化后的文本
        """
        try:
            text = []
            
            # 添加标题和作者
            text.append(f"标题: {script_data.get('title', '未知标题')}")
            text.append(f"作者: {script_data.get('author', '未知作者')}")
            text.append("")
            
            # 添加场景
            scenes = script_data.get('scenes', [])
            for i, scene in enumerate(scenes):
                text.append(f"场景 {i+1}")
                text.append("-" * 40)
                
                # 添加场景标题
                if 'title' in scene:
                    text.append(scene['title'])
                    text.append("")
                
                # 添加动作描述
                if 'actions' in scene:
                    for action in scene['actions']:
                        text.append(f"【{action}】")
                    text.append("")
                
                # 添加对话
                if 'dialogues' in scene:
                    for dialogue in scene['dialogues']:
                        character = dialogue.get('character', '未知角色')
                        content = dialogue.get('content', '')
                        text.append(f"{character}: {content}")
                    text.append("")
            
            return '\n'.join(text)
            
        except Exception as e:
            logger.error(f"文本格式转换异常: {e}")
            return ""
    
    def format_to_json(self, script_data: Dict) -> str:
        """
        将剧本数据格式化为JSON格式
        
        Args:
            script_data: 剧本数据
            
        Returns:
            格式化后的JSON字符串
        """
        try:
            return json.dumps(script_data, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"JSON格式转换异常: {e}")
            return "{}"
    
    def format_to_screenplay(self, script_data: Dict) -> str:
        """
        将剧本数据格式化为标准剧本格式
        
        Args:
            script_data: 剧本数据
            
        Returns:
            格式化后的剧本
        """
        try:
            text = []
            
            # 添加标题页
            text.append(f"标题: {script_data.get('title', '未知标题')}")
            text.append(f"作者: {script_data.get('author', '未知作者')}")
            text.append("")
            text.append("=" * 60)
            text.append("")
            
            # 添加场景
            scenes = script_data.get('scenes', [])
            for i, scene in enumerate(scenes):
                # 场景标题
                scene_title = scene.get('title', f"场景 {i+1}")
                text.append(f"#{scene_title}")
                text.append("")
                
                # 动作描述
                if 'actions' in scene:
                    for action in scene['actions']:
                        text.append(f"{action}")
                        text.append("")
                
                # 对话
                if 'dialogues' in scene:
                    for dialogue in scene['dialogues']:
                        character = dialogue.get('character', '未知角色')
                        content = dialogue.get('content', '')
                        text.append(f"{character.upper()}")
                        text.append(f"    {content}")
                        text.append("")
                
                text.append("-" * 40)
                text.append("")
            
            return '\n'.join(text)
            
        except Exception as e:
            logger.error(f"剧本格式转换异常: {e}")
            return ""
    
    def extract_scenes(self, script_text: str) -> List[Dict]:
        """
        从剧本文本中提取场景
        
        Args:
            script_text: 剧本文本
            
        Returns:
            场景列表
        """
        logger.info("从剧本文本中提取场景")
        
        try:
            scenes = []
            lines = script_text.split('\n')
            current_scene = None
            current_actions = []
            current_dialogues = []
            
            for line in lines:
                line = line.strip()
                
                # 检测场景开始
                if line.startswith('场景 ') or line.startswith('#'):
                    # 保存当前场景
                    if current_scene:
                        scenes.append({
                            "title": current_scene,
                            "actions": current_actions,
                            "dialogues": current_dialogues
                        })
                    
                    # 开始新场景
                    current_scene = line.lstrip('# ')
                    current_actions = []
                    current_dialogues = []
                
                # 检测动作描述
                elif line.startswith('【') and line.endswith('】'):
                    action = line.strip('【】')
                    current_actions.append(action)
                
                # 检测对话
                elif ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        character = parts[0].strip()
                        content = parts[1].strip()
                        current_dialogues.append({
                            "character": character,
                            "content": content
                        })
            
            # 保存最后一个场景
            if current_scene:
                scenes.append({
                    "title": current_scene,
                    "actions": current_actions,
                    "dialogues": current_dialogues
                })
            
            return scenes
            
        except Exception as e:
            logger.error(f"场景提取异常: {e}")
            return []
    
    def validate_script(self, script_data: Dict) -> bool:
        """
        验证剧本数据的完整性
        
        Args:
            script_data: 剧本数据
            
        Returns:
            是否有效
        """
        logger.info("验证剧本数据")
        
        try:
            # 检查必要字段
            if 'title' not in script_data:
                return False
            
            if 'scenes' not in script_data or not isinstance(script_data['scenes'], list):
                return False
            
            # 检查每个场景
            for scene in script_data['scenes']:
                if not isinstance(scene, dict):
                    return False
                if 'title' not in scene:
                    return False
                if 'actions' not in scene:
                    scene['actions'] = []
                if 'dialogues' not in scene:
                    scene['dialogues'] = []
            
            return True
            
        except Exception as e:
            logger.error(f"剧本验证异常: {e}")
            return False
    
    def _safe_get(self, data: Dict, key: str, default: Any = None) -> Any:
        """安全获取字典值"""
        if isinstance(data, dict):
            return data.get(key, default)
        return default
    
    def _format_list(self, items: List) -> List:
        """格式化列表"""
        if not isinstance(items, list):
            return []
        
        formatted = []
        for item in items:
            if isinstance(item, (str, int, float, bool)):
                formatted.append(str(item))
            elif isinstance(item, dict):
                formatted.append(json.dumps(item, ensure_ascii=False))
        
        return formatted
    
    def _format_characters(self, characters: List[Dict]) -> List[Dict]:
        """格式化角色信息"""
        formatted = []
        
        for char in characters:
            if isinstance(char, dict):
                formatted_char = {
                    "name": self._safe_get(char, "name", "未知角色"),
                    "age": self._safe_get(char, "age", "未知"),
                    "gender": self._safe_get(char, "gender", "未知"),
                    "appearance": self._safe_get(char, "appearance", ""),
                    "personality": self._safe_get(char, "personality", ""),
                    "background": self._safe_get(char, "background", ""),
                    "role": self._safe_get(char, "role", "配角"),
                    "relationships": self._safe_get(char, "relationships", ""),
                    "visual_description": self._generate_visual_description(char)
                }
                formatted.append(formatted_char)
        
        return formatted
    
    def _format_supporting_characters(self, characters: List[Dict]) -> List[Dict]:
        """格式化配角信息"""
        formatted = []
        
        for char in characters:
            if isinstance(char, dict):
                formatted_char = {
                    "name": self._safe_get(char, "name", "未知角色"),
                    "role": self._safe_get(char, "role", "配角"),
                    "description": self._safe_get(char, "description", ""),
                    "importance": self._calculate_character_importance(char)
                }
                formatted.append(formatted_char)
        
        return formatted
    
    def _analyze_relationships(self, characters: List[Dict]) -> List[Dict]:
        """分析角色关系"""
        relationships = []
        
        for i, char1 in enumerate(characters[:5]):  # 只分析前5个角色
            for j, char2 in enumerate(characters[:5]):
                if i != j and isinstance(char1, dict) and isinstance(char2, dict):
                    name1 = char1.get("name", f"角色{i+1}")
                    name2 = char2.get("name", f"角色{j+1}")
                    
                    relationships.append({
                        "character_a": name1,
                        "character_b": name2,
                        "relationship_type": self._infer_relationship_type(char1, char2),
                        "description": f"{name1}和{name2}的关系"
                    })
        
        return relationships[:10]  # 最多10个关系
    
    def _extract_conflicts(self, story_arc: str) -> List[str]:
        """
        提取冲突
        
        Args:
            story_arc: 故事弧线
            
        Returns:
            冲突列表
        """
        conflicts = []
        
        # 常见冲突关键词
        conflict_keywords = ['冲突', '矛盾', '对抗', '战斗', '竞争', '仇恨', '对立']
        
        for keyword in conflict_keywords:
            if keyword in story_arc:
                # 提取包含关键词的句子
                sentences = re.split(r'[。！？;；]', story_arc)
                for sentence in sentences:
                    if keyword in sentence and len(sentence) > 10:
                        conflicts.append(sentence.strip())
        
        return conflicts[:5]  # 最多5个冲突
    
    def _extract_plot_points(self, analysis_data: Dict) -> List[Dict]:
        """提取情节要点"""
        plot_points = []
        
        # 从关键场景提取
        key_scenes = analysis_data.get("key_scenes", [])
        for i, scene in enumerate(key_scenes[:5]):
            if isinstance(scene, str):
                plot_points.append({
                    "point_id": f"plot_{i+1}",
                    "description": scene,
                    "type": self._classify_plot_point(scene),
                    "importance": "高" if i < 3 else "中"
                })
        
        return plot_points
    
    def _generate_visual_style_notes(self, analysis_data: Dict) -> Dict:
        """生成视觉风格说明"""
        genre = analysis_data.get("genre", [])
        theme = analysis_data.get("theme", [])
        recommended_style = analysis_data.get("recommended_style", "")
        
        notes = {
            "primary_style": recommended_style or "通用动漫风格",
            "color_palette": self._determine_color_palette(genre, theme),
            "lighting_style": self._determine_lighting_style(theme),
            "composition_style": "动态构图",
            "special_effects": self._determine_special_effects(genre)
        }
        
        return notes
    
    def _generate_audio_style_notes(self, analysis_data: Dict) -> Dict:
        """生成音频风格说明"""
        genre = analysis_data.get("genre", [])
        emotional_tone = analysis_data.get("emotional_tone", "")
        
        notes = {
            "music_style": self._determine_music_style(genre, emotional_tone),
            "sound_effects": self._determine_sound_effects(genre),
            "voice_style": "专业配音，情感丰富",
            "ambient_sounds": self._determine_ambient_sounds(genre)
        }
        
        return notes
    
    def _format_scenes(self, scenes: List[Dict]) -> List[Dict]:
        """格式化场景"""
        formatted = []
        
        for i, scene in enumerate(scenes):
            if isinstance(scene, dict):
                formatted_scene = {
                    "scene_number": self._safe_get(scene, "scene_number", i + 1),
                    "scene_id": f"scene_{i+1:03d}",
                    "title": self._safe_get(scene, "title", f"场景{i+1}"),
                    "purpose": self._safe_get(scene, "purpose", ""),
                    "location": self._safe_get(scene, "location", ""),
                    "time": self._safe_get(scene, "time", ""),
                    "characters": self._format_list(scene.get("characters", [])),
                    "key_events": self._format_list(scene.get("key_events", [])),
                    "emotional_tone": self._safe_get(scene, "emotional_tone", ""),
                    "duration_seconds": self._safe_get(scene, "duration_seconds", 15),
                    "visual_notes": self._generate_scene_visual_notes(scene)
                }
                formatted.append(formatted_scene)
        
        return formatted
    
    def _create_error_format(self, format_type: str, error_message: str) -> Dict:
        """
        创建错误格式
        
        Args:
            format_type: 格式类型
            error_message: 错误信息
            
        Returns:
            错误格式数据
        """
        return {
            "metadata": {
                "formatted_at": datetime.now().isoformat(),
                "version": "1.0",
                "format": format_type,
                "error": error_message
            }
        }
    
    def _format_dialogues(self, dialogues: List[Dict]) -> List[Dict]:
        """
        格式化对话
        
        Args:
            dialogues: 对话列表
            
        Returns:
            格式化后的对话列表
        """
        formatted = []
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                formatted.append({
                    "character": self._safe_get(dialogue, "character", "未知角色"),
                    "content": self._safe_get(dialogue, "content", ""),
                    "emotion": self._safe_get(dialogue, "emotion", "中性"),
                    "duration_seconds": self._safe_get(dialogue, "duration_seconds", 3)
                })
        return formatted
    
    def _extract_key_moments(self, scenes: List[Dict]) -> List[str]:
        """
        提取关键场景
        
        Args:
            scenes: 场景列表
            
        Returns:
            关键场景列表
        """
        key_moments = []
        for scene in scenes:
            if isinstance(scene, dict):
                title = self._safe_get(scene, "title", "")
                if title:
                    key_moments.append(title)
        return key_moments[:5]  # 最多返回5个关键场景
    
    def _calculate_pacing(self, scenes: List[Dict]) -> str:
        """
        计算节奏
        
        Args:
            scenes: 场景列表
            
        Returns:
            节奏描述
        """
        if not scenes:
            return "中等"
        
        total_duration = sum(self._safe_get(scene, "duration_seconds", 15) for scene in scenes)
        avg_duration = total_duration / len(scenes)
        
        if avg_duration < 10:
            return "快速"
        elif avg_duration > 20:
            return "缓慢"
        else:
            return "中等"
    
    def _analyze_emotional_arc(self, scenes: List[Dict]) -> List[int]:
        """
        分析情感弧线
        
        Args:
            scenes: 场景列表
            
        Returns:
            情感强度列表
        """
        emotional_arc = []
        for scene in scenes:
            intensity = self._safe_get(scene, "emotional_intensity", 5)
            emotional_arc.append(intensity)
        return emotional_arc
    
    def _track_character_development(self, outline_data: Dict) -> List[Dict]:
        """
        跟踪角色发展
        
        Args:
            outline_data: 大纲数据
            
        Returns:
            角色发展列表
        """
        characters = outline_data.get("characters", [])
        development = []
        for character in characters:
            if isinstance(character, dict):
                development.append({
                    "name": self._safe_get(character, "name", "未知角色"),
                    "development": self._safe_get(character, "development", ""),
                    "arc": self._safe_get(character, "arc", ""),
                    "growth": self._safe_get(character, "growth", 0)
                })
        return development
    
    def _format_single_shot(self, shot: Dict, shot_number: int) -> Dict:
        """
        格式化单个分镜
        
        Args:
            shot: 分镜数据
            shot_number: 分镜编号
            
        Returns:
            格式化后的分镜
        """
        if not isinstance(shot, dict):
            return None
        
        return {
            "shot_id": f"shot_{shot_number}",
            "shot_number": shot_number,
            "description": self._safe_get(shot, "description", ""),
            "shot_type": self._map_shot_type(self._safe_get(shot, "shot_type", "中景")),
            "angle": self._map_angle(self._safe_get(shot, "angle", "平视")),
            "movement": self._map_movement(self._safe_get(shot, "movement", "固定")),
            "duration_seconds": self._safe_get(shot, "duration_seconds", 5),
            "camera_notes": self._safe_get(shot, "camera_notes", ""),
            "lighting": self._safe_get(shot, "lighting", "标准"),
            "audio": self._safe_get(shot, "audio", ""),
            "transitions": self._map_transition(self._safe_get(shot, "transition", "切"))
        }
    
    def _map_shot_type(self, shot_type: str) -> str:
        """
        映射镜头类型
        
        Args:
            shot_type: 原始镜头类型
            
        Returns:
            标准化的镜头类型
        """
        for key, values in self.shot_type_mapping.items():
            for value in values:
                if value.lower() in shot_type.lower():
                    return key
        return "中景"
    
    def _map_angle(self, angle: str) -> str:
        """
        映射镜头角度
        
        Args:
            angle: 原始镜头角度
            
        Returns:
            标准化的镜头角度
        """
        for key, values in self.angle_mapping.items():
            for value in values:
                if value.lower() in angle.lower():
                    return key
        return "平视"
    
    def _map_movement(self, movement: str) -> str:
        """
        映射镜头运动
        
        Args:
            movement: 原始镜头运动
            
        Returns:
            标准化的镜头运动
        """
        for key, values in self.movement_mapping.items():
            for value in values:
                if value.lower() in movement.lower():
                    return key
        return "固定"
    
    def _map_transition(self, transition: str) -> str:
        """
        映射转场效果
        
        Args:
            transition: 原始转场效果
            
        Returns:
            标准化的转场效果
        """
        for key, values in self.transition_mapping.items():
            for value in values:
                if value.lower() in transition.lower():
                    return key
        return "切"
    
    def _calculate_average_duration(self, shots: List[Dict]) -> float:
        """
        计算平均时长
        
        Args:
            shots: 分镜列表
            
        Returns:
            平均时长
        """
        if not shots:
            return 0.0
        total_duration = sum(s.get("duration_seconds", 5) for s in shots)
        return round(total_duration / len(shots), 2)
    
    def _generate_production_summary(self, shots: List[Dict]) -> Dict:
        """
        生成制作摘要
        
        Args:
            shots: 分镜列表
            
        Returns:
            制作摘要
        """
        shot_types = {}
        for shot in shots:
            shot_type = shot.get("shot_type", "中景")
            shot_types[shot_type] = shot_types.get(shot_type, 0) + 1
        
        return {
            "total_shots": len(shots),
            "shot_type_distribution": shot_types,
            "estimated_total_time": sum(s.get("duration_seconds", 5) for s in shots),
            "complexity": self._assess_complexity(shots)
        }
    
    def _assess_complexity(self, shots: List[Dict]) -> str:
        """
        评估复杂度
        
        Args:
            shots: 分镜列表
            
        Returns:
            复杂度评估
        """
        complex_shots = 0
        for shot in shots:
            if shot.get("movement", "固定") != "固定":
                complex_shots += 1
        
        if complex_shots / len(shots) > 0.6:
            return "高"
        elif complex_shots / len(shots) > 0.3:
            return "中"
        else:
            return "低"
    
    def _extract_characters_from_dialogues(self, dialogues: List[Dict]) -> List[str]:
        """
        从对话中提取角色
        
        Args:
            dialogues: 对话列表
            
        Returns:
            角色列表
        """
        characters = set()
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                character = self._safe_get(dialogue, "character", "")
                if character:
                    characters.add(character)
        return list(characters)
    
    def _format_dialogue_details(self, dialogues: List[Dict]) -> List[Dict]:
        """
        格式化对话细节
        
        Args:
            dialogues: 对话列表
            
        Returns:
            格式化后的对话列表
        """
        formatted = []
        for i, dialogue in enumerate(dialogues):
            if isinstance(dialogue, dict):
                formatted.append({
                    "id": f"dialogue_{i+1}",
                    "character": self._safe_get(dialogue, "character", "未知角色"),
                    "content": self._safe_get(dialogue, "content", ""),
                    "emotion": self._safe_get(dialogue, "emotion", "中性"),
                    "duration_seconds": self._safe_get(dialogue, "duration_seconds", 3),
                    "context": self._safe_get(dialogue, "context", ""),
                    "stage_directions": self._safe_get(dialogue, "stage_directions", "")
                })
        return formatted
    
    def _analyze_dialogue_patterns(self, dialogues: List[Dict]) -> Dict:
        """
        分析对话模式
        
        Args:
            dialogues: 对话列表
            
        Returns:
            对话模式分析
        """
        character_lines = {}
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                character = self._safe_get(dialogue, "character", "未知角色")
                character_lines[character] = character_lines.get(character, 0) + 1
        
        return {
            "character_line_count": character_lines,
            "total_lines": len(dialogues),
            "average_lines_per_character": round(len(dialogues) / len(character_lines), 2) if character_lines else 0
        }
    
    def _generate_performance_notes(self, dialogues: List[Dict]) -> List[Dict]:
        """
        生成表演笔记
        
        Args:
            dialogues: 对话列表
            
        Returns:
            表演笔记列表
        """
        notes = []
        for i, dialogue in enumerate(dialogues):
            if isinstance(dialogue, dict):
                notes.append({
                    "dialogue_id": f"dialogue_{i+1}",
                    "character": self._safe_get(dialogue, "character", "未知角色"),
                    "emotion": self._safe_get(dialogue, "emotion", "中性"),
                    "delivery_note": self._generate_delivery_note(dialogue),
                    "timing_note": self._generate_timing_note(dialogue)
                })
        return notes
    
    def _generate_delivery_note(self, dialogue: Dict) -> str:
        """
        生成 delivery 笔记
        
        Args:
            dialogue: 对话数据
            
        Returns:
            delivery 笔记
        """
        emotion = self._safe_get(dialogue, "emotion", "中性")
        if emotion == "愤怒":
            return "语气强硬，语速快"
        elif emotion == "悲伤":
            return "语气低沉，语速慢"
        elif emotion == "高兴":
            return "语气轻快，语速适中"
        else:
            return "语气自然，语速适中"
    
    def _generate_timing_note(self, dialogue: Dict) -> str:
        """
        生成 timing 笔记
        
        Args:
            dialogue: 对话数据
            
        Returns:
            timing 笔记
        """
        duration = self._safe_get(dialogue, "duration_seconds", 3)
        if duration < 2:
            return "快速对话，不要停顿"
        elif duration > 5:
            return "慢速对话，注意情感表达"
        else:
            return "正常语速，自然停顿"
    
    def _analyze_dialogue_timing(self, dialogues: List[Dict]) -> Dict:
        """
        分析对话 timing
        
        Args:
            dialogues: 对话列表
            
        Returns:
            timing 分析
        """
        total_duration = sum(self._safe_get(d, "duration_seconds", 3) for d in dialogues)
        avg_duration = total_duration / len(dialogues) if dialogues else 0
        
        return {
            "total_duration_seconds": total_duration,
            "average_duration_seconds": round(avg_duration, 2),
            "dialogue_count": len(dialogues),
            "estimated_time_minutes": round(total_duration / 60, 2)
        }
    
    def _format_daily_schedule(self, daily_schedule: List[Dict]) -> List[Dict]:
        """
        格式化每日计划
        
        Args:
            daily_schedule: 每日计划列表
            
        Returns:
            格式化后的每日计划列表
        """
        formatted = []
        for i, day in enumerate(daily_schedule):
            if isinstance(day, dict):
                formatted.append({
                    "day": i + 1,
                    "date": self._safe_get(day, "date", ""),
                    "scenes": self._safe_get(day, "scenes", []),
                    "start_time": self._safe_get(day, "start_time", "09:00"),
                    "end_time": self._safe_get(day, "end_time", "18:00"),
                    "notes": self._safe_get(day, "notes", "")
                })
        return formatted
    
    def _format_locations(self, locations: List[Dict]) -> List[Dict]:
        """
        格式化地点
        
        Args:
            locations: 地点列表
            
        Returns:
            格式化后的地点列表
        """
        formatted = []
        for location in locations:
            if isinstance(location, dict):
                formatted.append({
                    "name": self._safe_get(location, "name", "未知地点"),
                    "address": self._safe_get(location, "address", ""),
                    "type": self._safe_get(location, "type", "室内"),
                    "availability": self._safe_get(location, "availability", "全天"),
                    "notes": self._safe_get(location, "notes", "")
                })
        return formatted
    
    def _format_equipment(self, equipment: List[Dict]) -> List[Dict]:
        """
        格式化设备
        
        Args:
            equipment: 设备列表
            
        Returns:
            格式化后的设备列表
        """
        formatted = []
        for item in equipment:
            if isinstance(item, dict):
                formatted.append({
                    "name": self._safe_get(item, "name", "未知设备"),
                    "type": self._safe_get(item, "type", ""),
                    "quantity": self._safe_get(item, "quantity", 1),
                    "status": self._safe_get(item, "status", "可用"),
                    "notes": self._safe_get(item, "notes", "")
                })
        return formatted
    
    def _format_personnel(self, personnel: List[Dict]) -> List[Dict]:
        """
        格式化人员
        
        Args:
            personnel: 人员列表
            
        Returns:
            格式化后的人员列表
        """
        formatted = []
        for person in personnel:
            if isinstance(person, dict):
                formatted.append({
                    "name": self._safe_get(person, "name", "未知人员"),
                    "role": self._safe_get(person, "role", ""),
                    "responsibilities": self._safe_get(person, "responsibilities", []),
                    "availability": self._safe_get(person, "availability", "全天"),
                    "contact": self._safe_get(person, "contact", "")
                })
        return formatted
    
    def _format_shooting_scenes(self, scenes: List[Dict]) -> List[Dict]:
        """
        格式化拍摄场景
        
        Args:
            scenes: 场景列表
            
        Returns:
            格式化后的场景列表
        """
        formatted = []
        for scene in scenes:
            if isinstance(scene, dict):
                formatted.append({
                    "scene_id": self._safe_get(scene, "scene_id", ""),
                    "title": self._safe_get(scene, "title", "未知场景"),
                    "location": self._safe_get(scene, "location", ""),
                    "day_night": self._safe_get(scene, "day_night", "白天"),
                    "duration_estimate": self._safe_get(scene, "duration_estimate", "1小时"),
                    "required_equipment": self._safe_get(scene, "required_equipment", []),
                    "required_personnel": self._safe_get(scene, "required_personnel", []),
                    "notes": self._safe_get(scene, "notes", "")
                })
        return formatted
    
    def _format_budget(self, budget: Dict) -> Dict:
        """
        格式化预算
        
        Args:
            budget: 预算数据
            
        Returns:
            格式化后的预算
        """
        return {
            "total": self._safe_get(budget, "total", 0),
            "breakdown": {
                "equipment": self._safe_get(budget, "equipment", 0),
                "personnel": self._safe_get(budget, "personnel", 0),
                "locations": self._safe_get(budget, "locations", 0),
                "post_production": self._safe_get(budget, "post_production", 0),
                "other": self._safe_get(budget, "other", 0)
            },
            "currency": self._safe_get(budget, "currency", "CNY")
        }
    
    def _assess_risks(self, shooting_plan: Dict) -> List[Dict]:
        """
        评估风险
        
        Args:
            shooting_plan: 拍摄计划
            
        Returns:
            风险评估列表
        """
        risks = []
        
        # 检查场景数量
        scene_count = len(shooting_plan.get("scenes", []))
        if scene_count > 20:
            risks.append({
                "risk": "场景数量过多",
                "level": "高",
                "mitigation": "考虑分批次拍摄或简化场景"
            })
        
        # 检查地点数量
        location_count = len(shooting_plan.get("locations", []))
        if location_count > 5:
            risks.append({
                "risk": "地点过多",
                "level": "中",
                "mitigation": "优化地点选择，减少转场时间"
            })
        
        # 检查预算
        budget = shooting_plan.get("budget", {})
        if budget.get("total", 0) < 10000:
            risks.append({
                "risk": "预算不足",
                "level": "高",
                "mitigation": "重新评估预算，调整拍摄计划"
            })
        
        return risks
    
    def _generate_visual_description(self, character: Dict) -> str:
        """生成视觉描述"""
        parts = []
        
        # 外貌
        appearance = character.get("appearance", "")
        if appearance:
            parts.append(f"外貌：{appearance}")
        
        # 年龄性别
        age = character.get("age", "")
        gender = character.get("gender", "")
        if age or gender:
            parts.append(f"基本信息：{age}{gender}")
        
        # 性格
        personality = character.get("personality", "")
        if personality:
            parts.append(f"性格：{personality}")
        
        return "；".join(parts)
    
    def _calculate_character_importance(self, character: Dict) -> str:
        """计算角色重要性"""
        role = character.get("role", "").lower()
        
        if any(word in role for word in ["主角", "主要", "重要"]):
            return "高"
        elif any(word in role for word in ["配角", "次要"]):
            return "中"
        else:
            return "低"
    
    def _infer_relationship_type(self, char1: Dict, char2: Dict) -> str:
        """推断关系类型"""
        role1 = char1.get("role", "").lower()
        role2 = char2.get("role", "").lower()
        
        if "反派" in role1 or "反派" in role2:
            return "敌对"
        elif "主角" in role1 and "主角" in role2:
            return "同伴"
        elif "主角" in role1 and "配角" in role2:
            return "主从"
        elif "配角" in role1 and "主角" in role2:
            return "从主"
        
        return "未知"
    
    def _format_project_overview(self, project_overview: Dict) -> Dict:
        """格式化项目概述"""
        return {
            "project_name": self._safe_get(project_overview, "project_name", "AI漫剧项目"),
            "description": self._safe_get(project_overview, "description", ""),
            "target_audience": self._safe_get(project_overview, "target_audience", ""),
            "genre": self._safe_get(project_overview, "genre", ""),
            "total_duration": self._safe_get(project_overview, "total_duration", "3分钟"),
            "quality_requirement": self._safe_get(project_overview, "quality_requirement", "标准"),
            "special_notes": self._safe_get(project_overview, "special_notes", "")
        }
    
    def _format_schedule(self, shooting_schedule: List[Dict]) -> Dict:
        """格式化拍摄计划"""
        formatted_schedule = []
        
        for i, schedule in enumerate(shooting_schedule):
            if isinstance(schedule, dict):
                formatted_schedule.append({
                    "day": i + 1,
                    "date": self._safe_get(schedule, "date", ""),
                    "start_time": self._safe_get(schedule, "start_time", "09:00"),
                    "end_time": self._safe_get(schedule, "end_time", "18:00"),
                    "scenes": self._safe_get(schedule, "scenes", []),
                    "tasks": self._safe_get(schedule, "tasks", []),
                    "notes": self._safe_get(schedule, "notes", "")
                })
        
        return {
            "total_days": len(formatted_schedule),
            "daily_schedule": formatted_schedule,
            "total_scenes": sum(len(day.get("scenes", [])) for day in formatted_schedule),
            "estimated_total_hours": len(formatted_schedule) * 8  # 每天8小时
        }
    
    def _format_resources(self, resource_allocation: Dict) -> Dict:
        """格式化资源分配"""
        return {
            "locations": self._format_locations(resource_allocation.get("locations", [])),
            "equipment": self._format_equipment(resource_allocation.get("equipment", [])),
            "personnel": self._format_personnel(resource_allocation.get("personnel", [])),
            "budget": self._format_budget(resource_allocation.get("budget", {})),
            "total_resources": len(resource_allocation.get("locations", [])) + len(resource_allocation.get("equipment", [])) + len(resource_allocation.get("personnel", []))
        }
    
    def _format_quality_control(self, quality_control: List[Dict]) -> List[Dict]:
        """格式化质量控制"""
        formatted = []
        
        for item in quality_control:
            if isinstance(item, dict):
                formatted.append({
                    "aspect": self._safe_get(item, "aspect", "未知"),
                    "standard": self._safe_get(item, "standard", "标准"),
                    "inspection_method": self._safe_get(item, "inspection_method", "人工检查"),
                    "responsible_person": self._safe_get(item, "responsible_person", ""),
                    "notes": self._safe_get(item, "notes", "")
                })
        
        return formatted
    
    def _format_risk_management(self, risk_management: List[Dict]) -> List[Dict]:
        """格式化风险管理"""
        formatted = []
        
        for item in risk_management:
            if isinstance(item, dict):
                formatted.append({
                    "risk": self._safe_get(item, "risk", "未知风险"),
                    "level": self._safe_get(item, "level", "中"),
                    "probability": self._safe_get(item, "probability", "中等"),
                    "impact": self._safe_get(item, "impact", "中等"),
                    "mitigation": self._safe_get(item, "mitigation", ""),
                    "contingency": self._safe_get(item, "contingency", "")
                })
        
        return formatted
    

    
    def _format_resources(self, resources: Dict) -> Dict:
        """格式化资源分配"""
        if isinstance(resources, dict):
            return {
                "ai_compute_hours": self._safe_get(resources, "ai_compute_hours", "未知"),
                "storage_required": self._safe_get(resources, "storage_required", "未知"),
                "api_calls_estimate": self._safe_get(resources, "api_calls_estimate", 0),
                "cost_estimate": self._safe_get(resources, "cost_estimate", "未知")
            }
        else:
            return {
                "ai_compute_hours": "未知",
                "storage_required": "未知",
                "api_calls_estimate": 0,
                "cost_estimate": "未知"
            }
    
    def _format_quality_control(self, qc_list: List[Dict]) -> List[Dict]:
        """格式化质量控制"""
        formatted = []
        
        for i, qc in enumerate(qc_list):
            if isinstance(qc, dict):
                formatted_qc = {
                    "checkpoint": self._safe_get(qc, "checkpoint", f"检查点{i+1}"),
                    "criteria": self._safe_get(qc, "criteria", ""),
                    "responsibility": self._safe_get(qc, "responsibility", "制作团队"),
                    "timing": self._safe_get(qc, "timing", "制作完成后")
                }
                formatted.append(formatted_qc)
        
        return formatted
    
    def _format_risk_management(self, risks: List[Dict]) -> List[Dict]:
        """格式化风险管理"""
        formatted = []
        
        for i, risk in enumerate(risks):
            if isinstance(risk, dict):
                formatted_risk = {
                    "risk_id": f"risk_{i+1:03d}",
                    "risk": self._safe_get(risk, "risk", ""),
                    "probability": self._safe_get(risk, "probability", "中"),
                    "impact": self._safe_get(risk, "impact", "中"),
                    "mitigation": self._safe_get(risk, "mitigation", "")
                }
                formatted.append(formatted_risk)
        
        return formatted
    
    def _format_optimizations(self, optimizations: List) -> List[str]:
        """格式化优化建议"""
        formatted = []
        
        for opt in optimizations:
            if isinstance(opt, str) and opt.strip():
                formatted.append(opt.strip())
        
        return formatted[:5]  # 最多5个优化建议
    
    def _create_error_format(self, format_type: str, error: str) -> Dict:
        """创建错误格式"""
        return {
            "metadata": {
                "formatted_at": datetime.now().isoformat(),
                "format_type": format_type,
                "status": "error",
                "error": error
            },
            "data": {},
            "message": f"格式化失败: {error}"
        }
    
    def _classify_plot_point(self, scene: str) -> str:
        """分类情节要点"""
        scene_lower = scene.lower()
        
        if any(word in scene_lower for word in ['开始', '开端', '起始']):
            return "开端"
        elif any(word in scene_lower for word in ['冲突', '矛盾', '问题']):
            return "冲突"
        elif any(word in scene_lower for word in ['高潮', '巅峰', '转折']):
            return "高潮"
        elif any(word in scene_lower for word in ['解决', '结局', '结束']):
            return "结局"
        
        return "发展"
    
    def _determine_color_palette(self, genre: List, theme: List) -> str:
        """确定色彩方案"""
        genre_str = ' '.join(genre).lower()
        theme_str = ' '.join(theme).lower()
        
        if any(word in genre_str for word in ['仙侠', '玄幻', '奇幻']):
            return "梦幻色彩，高饱和度，金色和紫色为主"
        elif any(word in genre_str for word in ['科幻', '未来', '科技']):
            return "冷色调，蓝色和银色为主，霓虹色点缀"
        elif any(word in genre_str for word in ['恐怖', '惊悚', '悬疑']):
            return "暗色调，低饱和度，阴影对比强烈"
        elif any(word in theme_str for word in ['爱情', '温馨', '治愈']):
            return "暖色调，柔和色彩，粉色和黄色为主"
        
        return "自然色彩，中等饱和度"
    
    def _determine_lighting_style(self, theme: List) -> str:
        """确定光影风格"""
        theme_str = ' '.join(theme).lower()
        
        if any(word in theme_str for word in ['黑暗', '悲剧', '恐怖']):
            return "高对比度，戏剧性光影，强烈阴影"
        elif any(word in theme_str for word in ['欢乐', '喜剧', '轻松']):
            return "均匀照明，柔和光影，明亮色调"
        elif any(word in theme_str for word in ['神秘', '悬疑', '奇幻']):
            return "氛围照明，局部高光，神秘光影"
        
        return "自然照明，适度对比"
    
    def _determine_special_effects(self, genre: List) -> List[str]:
        """确定特效需求"""
        genre_str = ' '.join(genre).lower()
        effects = []
        
        if any(word in genre_str for word in ['仙侠', '玄幻', '魔法']):
            effects.extend(["魔法光效", "粒子效果", "能量场", "飞行特效"])
        elif any(word in genre_str for word in ['科幻', '未来']):
            effects.extend(["全息投影", "能量护盾", "激光特效", "机械特效"])
        elif any(word in genre_str for word in ['动作', '战斗']):
            effects.extend(["爆炸特效", "速度线", "冲击波", "慢动作"])
        
        return effects[:3]  # 最多3个特效
    
    def _determine_music_style(self, genre: List, emotional_tone: str) -> str:
        """确定音乐风格"""
        genre_str = ' '.join(genre).lower()
        tone = emotional_tone.lower()
        
        if any(word in genre_str for word in ['仙侠', '玄幻', '古风']):
            return "中国风交响乐，古筝、笛子等民乐元素"
        elif any(word in genre_str for word in ['科幻', '未来']):
            return "电子音乐，合成器音效，未来感强"
        elif any(word in genre_str for word in ['悬疑', '恐怖']):
            return "氛围音乐，紧张悬疑的弦乐"
        elif '欢乐' in tone or '喜剧' in genre_str:
            return "轻快活泼的流行音乐"
        elif '悲伤' in tone or '悲剧' in genre_str:
            return "抒情缓慢的钢琴曲"
        
        return "通用电影配乐"
    
    def _determine_sound_effects(self, genre: List) -> List[str]:
        """确定音效需求"""
        genre_str = ' '.join(genre).lower()
        effects = []
        
        if any(word in genre_str for word in ['仙侠', '玄幻', '魔法']):
            effects.extend(["魔法施放音效", "武器碰撞音效", "飞行音效"])
        elif any(word in genre_str for word in ['科幻', '未来']):
            effects.extend(["激光音效", "机械运转音效", "全息投影音效"])
        elif any(word in genre_str for word in ['动作', '战斗']):
            effects.extend(["拳脚碰撞音效", "爆炸音效", "武器声"])
        
        return effects[:5]  # 最多5个音效
    
    def _determine_ambient_sounds(self, genre: List) -> List[str]:
        """确定环境音"""
        genre_str = ' '.join(genre).lower()
        sounds = []
        
        if any(word in genre_str for word in ['仙侠', '玄幻']):
            sounds.extend(["风声", "流水声", "鸟鸣声", "寺庙钟声"])
        elif any(word in genre_str for word in ['科幻', '未来']):
            sounds.extend(["机器运转声", "电子音", "飞船引擎声"])
        elif any(word in genre_str for word in ['都市', '现代']):
            sounds.extend(["城市交通声", "人群嘈杂声", "办公室环境音"])
        
        return sounds[:3]  # 最多3个环境音
    
    def _generate_scene_visual_notes(self, scene: Dict) -> str:
        """生成场景视觉说明"""
        notes = []
        
        location = scene.get("location", "")
        if location:
            notes.append(f"地点：{location}")
        
        time = scene.get("time", "")
        if time:
            notes.append(f"时间：{time}")
        
        emotional_tone = scene.get("emotional_tone", "")
        if emotional_tone:
            notes.append(f"情感基调：{emotional_tone}")
        
        return "；".join(notes)
    
    def _format_dialogues(self, dialogues: List[Dict]) -> List[Dict]:
        """格式化对话"""
        formatted = []
        
        for i, dialogue in enumerate(dialogues):
            if isinstance(dialogue, dict):
                formatted_dialogue = {
                    "dialogue_id": f"dialogue_{i+1:03d}",
                    "character": self._safe_get(dialogue, "character", "未知角色"),
                    "dialogue": self._safe_get(dialogue, "dialogue", ""),
                    "context": self._safe_get(dialogue, "context", ""),
                    "emotional_tone": self._infer_dialogue_emotion(dialogue.get("dialogue", "")),
                    "importance": self._assess_dialogue_importance(dialogue)
                }
                formatted.append(formatted_dialogue)
        
        return formatted
    
    def _infer_dialogue_emotion(self, dialogue: str) -> str:
        """推断对话情感"""
        dialogue_lower = dialogue.lower()
        
        emotion_keywords = {
            '愤怒': ['愤怒', '生气', '发火', '怒吼'],
            '悲伤': ['悲伤', '难过', '哭泣', '伤心'],
            '高兴': ['高兴', '快乐', '开心', '喜悦'],
            '恐惧': ['恐惧', '害怕', '惊慌', '恐怖'],
            '惊讶': ['惊讶', '吃惊', '震惊', '意外']
        }
        
        for emotion, keywords in emotion_keywords.items():
            for keyword in keywords:
                if keyword in dialogue_lower:
                    return emotion
        
        return "中性"
    
    def _assess_dialogue_importance(self, dialogue: Dict) -> str:
        """评估对话重要性"""
        text = dialogue.get("dialogue", "")
        
        if len(text) > 50:  # 长对话通常更重要
            return "高"
        elif any(word in text for word in ['爱', '恨', '死', '杀', '秘密']):  # 关键词
            return "高"
        elif len(text) > 20:
            return "中"
        
        return "低"
    
    def _extract_key_moments(self, scenes: List[Dict]) -> List[Dict]:
        """提取关键时刻"""
        key_moments = []
        
        for scene in scenes:
            if isinstance(scene, dict):
                key_events = scene.get("key_events", [])
                for event in key_events[:2]:  # 每个场景最多2个关键时刻
                    if isinstance(event, str) and len(event) > 5:
                        key_moments.append({
                            "scene": scene.get("title", "未知场景"),
                            "moment": event,
                            "type": self._classify_moment_type(event)
                        })
        
        return key_moments[:10]  # 最多10个关键时刻
    
    def _classify_moment_type(self, moment: str) -> str:
        """分类时刻类型"""
        moment_lower = moment.lower()
        
        if any(word in moment_lower for word in ['战斗', '打斗', '冲突']):
            return "动作"
        elif any(word in moment_lower for word in ['对话', '谈话', '交流']):
            return "对话"
        elif any(word in moment_lower for word in ['发现', '揭示', '秘密']):
            return "揭示"
        elif any(word in moment_lower for word in ['决定', '选择', '转折']):
            return "转折"
        
        return "发展"
    
    def _calculate_pacing(self, scenes: List[Dict]) -> Dict:
        """计算节奏"""
        if not scenes:
            return {"overall_pace": "中等", "notes": "无场景数据"}
        
        total_duration = sum(scene.get("duration_seconds", 15) for scene in scenes)
        avg_duration = total_duration / len(scenes)
        
        if avg_duration < 10:
            pace = "快速"
        elif avg_duration > 20:
            pace = "缓慢"
        else:
            pace = "中等"
        
        return {
            "overall_pace": pace,
            "average_scene_duration": f"{avg_duration:.1f}秒",
            "total_duration": f"{total_duration}秒",
            "scene_count": len(scenes)
        }
    
    def _analyze_emotional_arc(self, scenes: List[Dict]) -> List[Dict]:
        """分析情感弧线"""
        emotional_arc = []
        
        for i, scene in enumerate(scenes):
            if isinstance(scene, dict):
                emotional_arc.append({
                    "scene_number": i + 1,
                    "scene_title": scene.get("title", f"场景{i+1}"),
                    "emotional_tone": scene.get("emotional_tone", "中性"),
                    "intensity": self._assess_emotional_intensity(scene.get("emotional_tone", "")),
                    "duration": scene.get("duration_seconds", 15)
                })
        
        return emotional_arc
    
    def _assess_emotional_intensity(self, tone: str) -> int:
        """评估情感强度"""
        tone_lower = tone.lower()
        
        high_intensity = ['愤怒', '恐惧', '狂喜', '绝望']
        medium_intensity = ['高兴', '悲伤', '惊讶', '紧张']
        
        for word in high_intensity:
            if word in tone_lower:
                return 3
        
        for word in medium_intensity:
            if word in tone_lower:
                return 2
        
        return 1
    
    def _track_character_development(self, outline_data: Dict) -> List[Dict]:
        """追踪角色发展"""
        characters = set()
        
        # 从场景中提取角色
        scenes = outline_data.get("scenes", [])
        for scene in scenes:
            if isinstance(scene, dict):
                scene_chars = scene.get("characters", [])
                for char in scene_chars:
                    if isinstance(char, str):
                        characters.add(char)
        
        # 从对话中提取角色
        dialogues = outline_data.get("key_dialogues", [])
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                char = dialogue.get("character", "")
                if char:
                    characters.add(char)
        
        development = []
        for char in list(characters)[:5]:  # 最多追踪5个角色
            development.append({
                "character": char,
                "appearances": self._count_character_appearances(char, scenes, dialogues),
                "key_moments": self._extract_character_moments(char, scenes, dialogues),
                "development_arc": "待分析"
            })
        
        return development
    
    def _count_character_appearances(self, character: str, scenes: List[Dict], dialogues: List[Dict]) -> int:
        """统计角色出现次数"""
        count = 0
        
        for scene in scenes:
            if isinstance(scene, dict):
                characters = scene.get("characters", [])
                if character in characters:
                    count += 1
        
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                if dialogue.get("character") == character:
                    count += 1
        
        return count
    
    def _extract_character_moments(self, character: str, scenes: List[Dict], dialogues: List[Dict]) -> List[str]:
        """提取角色关键时刻"""
        moments = []
        
        for scene in scenes:
            if isinstance(scene, dict):
                characters = scene.get("characters", [])
                if character in characters:
                    key_events = scene.get("key_events", [])
                    for event in key_events[:2]:
                        if isinstance(event, str):
                            moments.append(f"场景「{scene.get('title', '')}」：{event}")
        
        for dialogue in dialogues:
            if isinstance(dialogue, dict) and dialogue.get("character") == character:
                dialogue_text = dialogue.get("dialogue", "")
                if dialogue_text:
                    moments.append(f"对话：「{dialogue_text[:50]}...」")
        
        return moments[:3]  # 最多3个时刻
    
    def _format_single_shot(self, shot: Dict, shot_number: int) -> Optional[Dict]:
        """格式化单个分镜"""
        if not isinstance(shot, dict):
            return None
        
        try:
            # 标准化镜头类型
            shot_type = self._standardize_shot_type(shot.get("shot_type", ""))
            
            formatted_shot = {
                "shot_id": self._safe_get(shot, "shot_id", f"shot_{shot_number:03d}"),
                "scene_number": self._safe_get(shot, "scene_number", 1),
                "scene_title": self._safe_get(shot, "scene_title", ""),
                "shot_number": shot_number,
                "shot_type": shot_type,
                "camera_angle": self._standardize_camera_angle(shot.get("camera_angle", "")),
                "camera_movement": self._standardize_camera_movement(shot.get("camera_movement", "")),
                "composition": self._safe_get(shot, "composition", "中心构图"),
                "lighting": self._safe_get(shot, "lighting", "自然光"),
                "color_tone": self._safe_get(shot, "color_tone", "自然色调"),
                "focus": self._safe_get(shot, "focus", "人物"),
                "action_description": self._safe_get(shot, "action_description", ""),
                "visual_details": self._safe_get(shot, "visual_details", ""),
                "emotional_impact": self._safe_get(shot, "emotional_impact", ""),
                "duration_seconds": self._safe_get(shot, "duration_seconds", 5),
                "transition_in": self._standardize_transition(shot.get("transition_in", "")),
                "transition_out": self._standardize_transition(shot.get("transition_out", "")),
                "dialogue": self._format_shot_dialogue(shot.get("dialogue", {})),
                "sound_effects": self._format_list(shot.get("sound_effects", [])),
                "background_music": self._safe_get(shot, "background_music", ""),
                "special_effects": self._format_list(shot.get("special_effects", [])),
                "difficulty_level": self._safe_get(shot, "difficulty_level", 3),
                "importance": self._safe_get(shot, "importance", 3),
                "production_notes": self._generate_shot_production_notes(shot)
            }
            
            return formatted_shot
            
        except Exception as e:
            logger.error(f"格式化单个分镜失败: {e}")
            return None
    
    def _standardize_shot_type(self, shot_type: str) -> str:
        """标准化镜头类型"""
        shot_lower = shot_type.lower()
        
        for standard_type, variants in self.shot_type_mapping.items():
            for variant in variants:
                if variant.lower() in shot_lower:
                    return standard_type
        
        return "中景"  # 默认值
    
    def _standardize_camera_angle(self, angle: str) -> str:
        """标准化镜头角度"""
        angle_lower = angle.lower()
        
        for standard_angle, variants in self.angle_mapping.items():
            for variant in variants:
                if variant.lower() in angle_lower:
                    return standard_angle
        
        return "平视"  # 默认值
    
    def _standardize_camera_movement(self, movement: str) -> str:
        """标准化镜头运动"""
        movement_lower = movement.lower()
        
        for standard_move, variants in self.movement_mapping.items():
            for variant in variants:
                if variant.lower() in movement_lower:
                    return standard_move
        
        return "固定"  # 默认值
    
    def _standardize_transition(self, transition: str) -> str:
        """标准化转场效果"""
        transition_lower = transition.lower()
        
        for standard_trans, variants in self.transition_mapping.items():
            for variant in variants:
                if variant.lower() in transition_lower:
                    return standard_trans
        
        return "切"  # 默认值
    
    def _format_shot_dialogue(self, dialogue: Any) -> Dict:
        """格式化分镜对话"""
        if isinstance(dialogue, dict):
            return {
                "character": self._safe_get(dialogue, "character", ""),
                "text": self._safe_get(dialogue, "text", ""),
                "emotion": self._safe_get(dialogue, "emotion", ""),
                "voice_tone": self._safe_get(dialogue, "voice_tone", "")
            }
        elif isinstance(dialogue, str):
            return {
                "text": dialogue,
                "character": "未知角色",
                "emotion": "中性",
                "voice_tone": "正常"
            }
        else:
            return {
                "character": "",
                "text": "",
                "emotion": "",
                "voice_tone": ""
            }
    
    def _generate_shot_production_notes(self, shot: Dict) -> str:
        """生成分镜制作说明"""
        notes = []
        
        # 难度说明
        difficulty = shot.get("difficulty_level", 3)
        if difficulty >= 4:
            notes.append("高难度镜头，需要特别注意")
        elif difficulty <= 2:
            notes.append("简单镜头，可快速完成")
        
        # 重要性说明
        importance = shot.get("importance", 3)
        if importance >= 4:
            notes.append("关键镜头，需重点制作")
        
        # 特效说明
        special_effects = shot.get("special_effects", [])
        if special_effects:
            notes.append(f"需要特效：{', '.join(special_effects[:2])}")
        
        # 动作说明
        action = shot.get("action_description", "")
        if action and len(action) > 20:
            notes.append("包含复杂动作")
        
        return "；".join(notes) if notes else "标准制作"
    
    def _calculate_average_duration(self, shots: List[Dict]) -> float:
        """计算平均时长"""
        if not shots:
            return 0.0
        
        total = sum(shot.get("duration_seconds", 5) for shot in shots)
        return total / len(shots)
    
    def _generate_production_summary(self, shots: List[Dict]) -> Dict:
        """生成制作摘要"""
        if not shots:
            return {"message": "无分镜数据"}
        
        # 统计镜头类型
        shot_types = {}
        for shot in shots:
            shot_type = shot.get("shot_type", "未知")
            shot_types[shot_type] = shot_types.get(shot_type, 0) + 1
        
        # 统计难度分布
        difficulties = [shot.get("difficulty_level", 3) for shot in shots]
        avg_difficulty = sum(difficulties) / len(difficulties) if difficulties else 0
        
        # 统计重要性分布
        importances = [shot.get("importance", 3) for shot in shots]
        avg_importance = sum(importances) / len(importances) if importances else 0
        
        return {
            "total_shots": len(shots),
            "total_duration_seconds": sum(shot.get("duration_seconds", 5) for shot in shots),
            "average_shot_duration": self._calculate_average_duration(shots),
            "shot_type_distribution": shot_types,
            "average_difficulty": round(avg_difficulty, 1),
            "average_importance": round(avg_importance, 1),
            "complex_shots": sum(1 for shot in shots if shot.get("difficulty_level", 3) >= 4),
            "key_shots": sum(1 for shot in shots if shot.get("importance", 3) >= 4)
        }
    
    def _extract_characters_from_dialogues(self, dialogues: List[Dict]) -> List[str]:
        """从对话中提取角色"""
        characters = set()
        
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                char = dialogue.get("character", "")
                if char:
                    characters.add(char)
        
        return list(characters)
    
    def _format_dialogue_details(self, dialogues: List[Dict]) -> List[Dict]:
        """格式化对话详情"""
        formatted = []
        
        for i, dialogue in enumerate(dialogues):
            if isinstance(dialogue, dict):
                formatted_dialogue = {
                    "dialogue_id": f"dialogue_{i+1:03d}",
                    "shot_id": self._safe_get(dialogue, "shot_id", ""),
                    "character": self._safe_get(dialogue, "character", ""),
                    "dialogue_analysis": self._format_dialogue_analysis(dialogue.get("dialogue_analysis", {})),
                    "vocal_performance": self._format_vocal_performance(dialogue.get("vocal_performance", {})),
                    "physical_performance": self._format_physical_performance(dialogue.get("physical_performance", {})),
                    "timing": self._format_timing(dialogue.get("timing", {})),
                    "voice_actor_notes": self._safe_get(dialogue, "voice_actor_notes", "")
                }
                formatted.append(formatted_dialogue)
        
        return formatted
    
    def _format_dialogue_analysis(self, analysis: Dict) -> Dict:
        """格式化对话分析"""
        if isinstance(analysis, dict):
            return {
                "subtext": self._safe_get(analysis, "subtext", ""),
                "emotional_state": self._safe_get(analysis, "emotional_state", ""),
                "relationship_dynamic": self._safe_get(analysis, "relationship_dynamic", ""),
                "objective": self._safe_get(analysis, "objective", ""),
                "obstacle": self._safe_get(analysis, "obstacle", "")
            }
        else:
            return {
                "subtext": "",
                "emotional_state": "",
                "relationship_dynamic": "",
                "objective": "",
                "obstacle": ""
            }
    
    def _format_vocal_performance(self, performance: Dict) -> Dict:
        """格式化语音表演"""
        if isinstance(performance, dict):
            return {
                "pace": self._safe_get(performance, "pace", "正常"),
                "volume": self._safe_get(performance, "volume", "正常"),
                "pitch": self._safe_get(performance, "pitch", "正常"),
                "tone": self._safe_get(performance, "tone", "中性"),
                "emphasis": self._safe_get(performance, "emphasis", ""),
                "pauses": self._safe_get(performance, "pauses", ""),
                "breathing": self._safe_get(performance, "breathing", "平稳")
            }
        else:
            return {
                "pace": "正常",
                "volume": "正常",
                "pitch": "正常",
                "tone": "中性",
                "emphasis": "",
                "pauses": "",
                "breathing": "平稳"
            }
    
    def _format_physical_performance(self, performance: Dict) -> Dict:
        """格式化身体表演"""
        if isinstance(performance, dict):
            return {
                "facial_expressions": self._safe_get(performance, "facial_expressions", ""),
                "eye_movement": self._safe_get(performance, "eye_movement", "平视"),
                "body_language": self._safe_get(performance, "body_language", ""),
                "proximity": self._safe_get(performance, "proximity", "正常距离"),
                "touch": self._safe_get(performance, "touch", "无接触")
            }
        else:
            return {
                "facial_expressions": "",
                "eye_movement": "平视",
                "body_language": "",
                "proximity": "正常距离",
                "touch": "无接触"
            }
    
    def _format_timing(self, timing: Dict) -> Dict:
        """格式化时间控制"""
        if isinstance(timing, dict):
            return {
                "pre_dialogue_pause": self._safe_get(timing, "pre_dialogue_pause", 0.5),
                "post_dialogue_pause": self._safe_get(timing, "post_dialogue_pause", 0.5),
                "overall_timing": self._safe_get(timing, "overall_timing", "正常节奏")
            }
        else:
            return {
                "pre_dialogue_pause": 0.5,
                "post_dialogue_pause": 0.5,
                "overall_timing": "正常节奏"
            }
    
    def _analyze_dialogue_patterns(self, dialogues: List[Dict]) -> Dict:
        """分析对话模式"""
        if not dialogues:
            return {"message": "无对话数据"}
        
        # 统计角色对话次数
        character_counts = {}
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                char = dialogue.get("character", "")
                if char:
                    character_counts[char] = character_counts.get(char, 0) + 1
        
        # 分析情感分布
        emotions = {}
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                analysis = dialogue.get("dialogue_analysis", {})
                if isinstance(analysis, dict):
                    emotion = analysis.get("emotional_state", "")
                    if emotion:
                        emotions[emotion] = emotions.get(emotion, 0) + 1
        
        return {
            "total_dialogues": len(dialogues),
            "characters_with_dialogues": len(character_counts),
            "top_characters": sorted(character_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "emotion_distribution": emotions,
            "average_dialogue_length": self._calculate_average_dialogue_length(dialogues)
        }
    
    def _calculate_average_dialogue_length(self, dialogues: List[Dict]) -> float:
        """计算平均对话长度"""
        if not dialogues:
            return 0.0
        
        total_length = 0
        count = 0
        
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                analysis = dialogue.get("dialogue_analysis", {})
                if isinstance(analysis, dict):
                    subtext = analysis.get("subtext", "")
                    if subtext:
                        total_length += len(subtext)
                        count += 1
        
        return total_length / count if count > 0 else 0.0
    
    def _generate_performance_notes(self, dialogues: List[Dict]) -> List[str]:
        """生成表演说明"""
        notes = []
        
        # 检查是否有特殊表演要求
        for dialogue in dialogues[:5]:  # 只检查前5个对话
            if isinstance(dialogue, dict):
                physical = dialogue.get("physical_performance", {})
                if isinstance(physical, dict):
                    facial = physical.get("facial_expressions", "")
                    if facial and ("复杂" in facial or "变化" in facial):
                        notes.append("部分对话需要复杂的面部表情表演")
                        break
        
        # 检查语音要求
        for dialogue in dialogues[:5]:
            if isinstance(dialogue, dict):
                vocal = dialogue.get("vocal_performance", {})
                if isinstance(vocal, dict):
                    if vocal.get("breathing") in ["急促", "喘息"]:
                        notes.append("部分对话需要特殊的呼吸控制")
                        break
        
        if not notes:
            notes.append("标准表演要求，情感表达自然即可")
        
        return notes
    
    def _analyze_dialogue_timing(self, dialogues: List[Dict]) -> Dict:
        """分析对话时间"""
        if not dialogues:
            return {"message": "无对话数据"}
        
        # 统计停顿时间
        pre_pauses = []
        post_pauses = []
        
        for dialogue in dialogues:
            if isinstance(dialogue, dict):
                timing = dialogue.get("timing", {})
                if isinstance(timing, dict):
                    pre_pause = timing.get("pre_dialogue_pause", 0)
                    post_pause = timing.get("post_dialogue_pause", 0)
                    
                    if isinstance(pre_pause, (int, float)):
                        pre_pauses.append(pre_pause)
                    if isinstance(post_pause, (int, float)):
                        post_pauses.append(post_pause)
        
        # 计算平均值
        avg_pre = sum(pre_pauses) / len(pre_pauses) if pre_pauses else 0.5
        avg_post = sum(post_pauses) / len(post_pauses) if post_pauses else 0.5
        
        return {
            "average_pre_dialogue_pause": f"{avg_pre:.1f}秒",
            "average_post_dialogue_pause": f"{avg_post:.1f}秒",
            "total_pause_time": f"{sum(pre_pauses) + sum(post_pauses):.1f}秒",
            "timing_style": "快速" if avg_pre < 0.3 and avg_post < 0.3 else "正常"
        }
    
    def _format_project_overview(self, overview: Dict) -> Dict:
        """格式化项目概述"""
        if isinstance(overview, dict):
            return {
                "total_shots": self._safe_get(overview, "total_shots", 0),
                "estimated_duration": self._safe_get(overview, "estimated_duration", "未知"),
                "complexity_level": self._safe_get(overview, "complexity_level", 3),
                "resource_requirements": self._safe_get(overview, "resource_requirements", "")
            }
        else:
            return {
                "total_shots": 0,
                "estimated_duration": "未知",
                "complexity_level": 3,
                "resource_requirements": ""
            }
    
    def _format_schedule(self, schedule: List[Dict]) -> List[Dict]:
        """格式化时间表"""
        formatted = []
        
        for i, batch in enumerate(schedule):
            if isinstance(batch, dict):
                formatted_batch = {
                    "batch_id": self._safe_get(batch, "batch_id", i + 1),
                    "name": self._safe_get(batch, "name", f"批次{i+1}"),
                    "shots": self._format_list(batch.get("shots", [])),
                    "estimated_time": self._safe_get(batch, "estimated_time", "未知"),
                    "priority": self._safe_get(batch, "priority", "中"),
                    "resources_needed": self._format_list(batch.get("resources_needed", [])),
                    "dependencies": self._format_list(batch.get("dependencies", [])),
                    "notes": self._safe_get(batch, "notes", "")
                }
                formatted.append(formatted_batch)
        
        return formatted