#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示工程师
专门为不同AI任务设计和优化提示词
"""

import json
import re
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TaskType(Enum):
    """任务类型枚举"""
    NOVEL_ANALYSIS = "novel_analysis"
    CHAPTER_OUTLINE = "chapter_outline"
    SHOT_LIST = "shot_list"
    DIALOGUE_SCRIPT = "dialogue_script"
    SHOOTING_PLAN = "shooting_plan"
    CHARACTER_DESIGN = "character_design"
    SCENE_GENERATION = "scene_generation"
    VIDEO_GENERATION = "video_generation"
    STORY_SUMMARY = "story_summary"
    EMOTIONAL_ANALYSIS = "emotional_analysis"
    WORLD_BUILDING = "world_building"
    VISUAL_STYLE = "visual_style"

@dataclass
class PromptTemplate:
    """提示词模板"""
    task_type: TaskType
    system_role: str
    system_instruction: str
    user_template: str
    output_format: str
    temperature: float = 0.7
    max_tokens: int = 2000
    examples: List[Dict] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "task_type": self.task_type.value,
            "system_role": self.system_role,
            "system_instruction": self.system_instruction,
            "user_template": self.user_template,
            "output_format": self.output_format,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "examples": self.examples or []
        }

class PromptEngineer:
    """提示工程师"""
    
    def __init__(self):
        self.templates = self._load_templates()
        self.prompt_history = []
    
    def _load_templates(self) -> Dict[TaskType, PromptTemplate]:
        """加载所有提示词模板"""
        templates = {
            TaskType.NOVEL_ANALYSIS: PromptTemplate(
                task_type=TaskType.NOVEL_ANALYSIS,
                system_role="小说分析师",
                system_instruction="你是一位专业的小说分析师，擅长深度分析小说内容，提取关键元素，并生成结构化分析报告。请以JSON格式返回结果，不要有任何其他文字。",
                user_template="""请分析以下小说内容：

 小说标题：{title}
 作者：{author}
 内容：{content}

 请生成详细的分析报告，包括以下部分：
 1. 故事梗概（300字以内）
 2. 主要角色分析（至少3个角色）
 3. 故事类型和主题
 4. 世界观设定
 5. 关键场景
 6. 情感基调
 7. 目标受众
 8. 推荐的视觉风格

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "title": "小说标题",
     "author": "作者",
     "summary": "故事梗概（300字以内）",
     "genre": ["类型1", "类型2"],
     "theme": ["主题1", "主题2"],
     "main_characters": [
         {{
             "name": "角色名",
             "age": "年龄",
             "gender": "性别",
             "appearance": "外貌特征",
             "personality": "性格特点",
             "background": "背景故事",
             "role": "角色定位（主角/配角/反派）",
             "relationships": "与其他角色的关系"
         }}
     ],
     "world_setting": "世界观设定（时代、地点、社会背景等）",
     "story_arc": "故事脉络（开端、发展、高潮、结局）",
     "key_scenes": ["关键场景1", "关键场景2", "关键场景3"],
     "emotional_tone": "情感基调（欢乐/悲伤/紧张/悬疑等）",
     "target_audience": "目标受众",
     "recommended_style": "推荐的视觉风格（如：仙侠风、玄幻风、现代风等）"
 }}""",
                temperature=0.7,
                max_tokens=3000
            ),
            
            TaskType.CHAPTER_OUTLINE: PromptTemplate(
                task_type=TaskType.CHAPTER_OUTLINE,
                system_role="小说编剧",
                system_instruction="你是一位专业的小说编剧，擅长将小说内容转化为章节大纲。请以JSON格式返回结果，确保结构清晰、逻辑连贯。",
                user_template="""请生成第{chapter_number}章的详细大纲，包括：
 1. 章节标题
 2. 章节概述
 3. 分场景列表
 4. 关键对话
 5. 冲突点
 6. 悬念设计
 7. 视觉风格建议

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "chapter_number": {chapter_number},
     "chapter_title": "章节标题（富有吸引力）",
     "overview": "本章概述（200字以内）",
     "duration_minutes": {duration_minutes},
     "scene_count": {scene_count},
     "scenes": [
         {{
             "scene_number": 1,
             "title": "场景标题",
             "purpose": "场景目的（如：介绍角色、推进剧情、制造冲突等）",
             "location": "场景地点",
             "time": "时间（如：白天、夜晚、黎明等）",
             "characters": ["出场角色"],
             "key_events": ["关键事件1", "关键事件2"],
             "emotional_tone": "情感基调",
             "duration_seconds": 15
         }}
     ],
     "key_dialogues": [
         {{
             "character": "角色名",
             "dialogue": "重要台词",
             "context": "对话背景"
         }}
     ],
     "conflicts": ["本章冲突点"],
     "cliffhanger": "本章悬念（用于吸引观众继续观看）",
     "visual_style": "本章视觉风格建议"
 }}""",
                temperature=0.7,
                max_tokens=2500
            ),
            
            TaskType.SHOT_LIST: PromptTemplate(
                task_type=TaskType.SHOT_LIST,
                system_role="电影分镜师",
                system_instruction="你是一位专业的电影分镜师，擅长将文字场景转化为详细的分镜脚本。请以JSON数组格式返回分镜列表。",
                user_template="""为以下场景生成详细的分镜列表：

 场景信息：
 - 场景编号：{scene_number}
 - 场景标题：{scene_title}
 - 场景地点：{location}
 - 场景时间：{time}
 - 场景目的：{purpose}
 - 关键事件：{key_events}
 - 出场角色：{characters}
 - 情感基调：{emotional_tone}
 - 场景时长：{duration_seconds}秒

 请生成{shot_count}个分镜（每个分镜约5秒），要求：
 1. 详细的视觉描述
 2. 镜头运动和角度
 3. 构图和光影
 4. 对话和音效
 5. 转场效果
 6. 制作难度评估

 {output_format}""",
                output_format="""请以以下JSON数组格式返回：
 [
     {{
         "shot_id": "场景序号-分镜序号（如：1-1）",
         "shot_type": "景别（特写/近景/中景/全景/远景/大特写）",
         "camera_angle": "镜头角度（平视/仰视/俯视/鸟瞰/倾斜）",
         "camera_movement": "镜头运动（固定/推/拉/摇/移/跟/升降）",
         "composition": "构图（中心/三分/对称/框架/引导线/留白）",
         "lighting": "光影效果（自然光/戏剧光/柔光/硬光/逆光/侧光）",
         "color_tone": "色彩色调（暖色/冷色/高饱和/低饱和/单色/对比色）",
         "focus": "焦点（人物/环境/物体/前景/背景）",
         "action_description": "动作描述（详细描述人物动作、表情、互动）",
         "visual_details": "视觉细节（服装、道具、环境细节等）",
         "emotional_impact": "情感冲击（这个镜头要传达的情感）",
         "duration_seconds": 5,
         "transition_in": "入镜转场（切/淡入/溶解/划像/推进/拉出）",
         "transition_out": "出镜转场（切/淡出/溶解/划像/推进/拉出）",
         "dialogue": {{
             "character": "说话角色",
             "text": "台词内容",
             "emotion": "台词情感",
             "voice_tone": "语音语调"
         }},
         "sound_effects": ["建议的音效"],
         "background_music": "建议的背景音乐类型",
         "special_effects": ["建议的特效"],
         "difficulty_level": "制作难度（1-5，1最简单）",
         "importance": "重要性（1-5，5最重要）"
     }}
 ]""",
                temperature=0.7,
                max_tokens=2000
            ),
            
            TaskType.DIALOGUE_SCRIPT: PromptTemplate(
                task_type=TaskType.DIALOGUE_SCRIPT,
                system_role="表演指导",
                system_instruction="你是一位专业的表演指导，擅长分析角色对话，提供详细的表演指导。请以JSON格式返回结果。",
                user_template="""为以下对话提供详细的表演指导：

 对话信息：
 - 场景：{scene_title}
 - 角色：{character}
 - 台词：{dialogue_text}
 - 情感基调：{emotional_tone}
 - 上下文：{context}

 请提供以下指导：
 1. 潜台词分析
 2. 情绪状态
 3. 语音表演指导
 4. 肢体表演指导
 5. 时间控制
 6. 配音演员注意事项

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "shot_id": "{shot_id}",
     "dialogue_analysis": {{
         "subtext": "潜台词（角色真正想表达的意思）",
         "emotional_state": "情绪状态（详细描述）",
         "relationship_dynamic": "关系动态（与对话对象的关系变化）",
         "objective": "对话目标（角色想通过对话达到什么目的）",
         "obstacle": "障碍（实现目标的障碍）"
     }},
     "vocal_performance": {{
         "pace": "语速（慢/中/快/变化）",
         "volume": "音量（轻声/正常/大声/变化）",
         "pitch": "音高（低/中/高/变化）",
         "tone": "语气（温柔/强硬/讽刺/真诚等）",
         "emphasis": "重音词（需要强调的词语）",
         "pauses": "停顿建议（在哪些词后停顿）",
         "breathing": "呼吸建议（急促/平稳/喘息等）"
     }},
     "physical_performance": {{
         "facial_expressions": "面部表情（详细描述）",
         "eye_movement": "眼神（凝视/回避/转动等）",
         "body_language": "肢体语言（姿势、手势、动作）",
         "proximity": "距离（与对话对象的距离）",
         "touch": "接触（是否有身体接触）"
     }},
     "timing": {{
         "pre_dialogue_pause": "对话前停顿（秒）",
         "post_dialogue_pause": "对话后停顿（秒）",
         "overall_timing": "整体节奏控制"
     }},
     "voice_actor_notes": "配音演员注意事项"
 }}""",
                temperature=0.7,
                max_tokens=1500
            ),
            
            TaskType.SHOOTING_PLAN: PromptTemplate(
                task_type=TaskType.SHOOTING_PLAN,
                system_role="制片人",
                system_instruction="你是一位经验丰富的制片人，擅长制定详细的拍摄计划。请以JSON格式返回结果。",
                user_template="""基于以下信息制定AI拍摄计划：

 项目信息：
 - 分镜数量：{shot_count}
 - 预计总时长：{total_duration}秒
 - 可用资源：{resources}
 - 项目复杂度：{complexity_level}

 请制定详细的拍摄计划，包括：
 1. 项目概述
 2. 拍摄时间表
 3. 资源分配
 4. 质量控制
 5. 风险管理
 6. 优化建议

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "project_overview": {{
         "total_shots": {shot_count},
         "estimated_duration": "{total_duration}秒",
         "complexity_level": "{complexity_level}",
         "resource_requirements": "资源需求概述"
     }},
     "shooting_schedule": [
         {{
             "batch_id": 1,
             "name": "批次名称",
             "shots": ["要拍摄的分镜ID列表"],
             "estimated_time": "预计耗时（小时）",
             "priority": "优先级（高/中/低）",
             "resources_needed": ["需要的资源"],
             "dependencies": ["依赖的前置批次"],
             "notes": "注意事项"
         }}
     ],
     "resource_allocation": {{
         "ai_compute_hours": "预计AI计算小时数",
         "storage_required": "预计存储空间（GB）",
         "api_calls_estimate": "预计API调用次数",
         "cost_estimate": "成本估算"
     }},
     "quality_control": [
         {{
             "checkpoint": "检查点",
             "criteria": "质量标准",
             "responsibility": "负责人",
             "timing": "检查时机"
         }}
     ],
     "risk_management": [
         {{
             "risk": "风险描述",
             "probability": "发生概率（高/中/低）",
             "impact": "影响程度（高/中/低）",
             "mitigation": "缓解措施"
         }}
     ],
     "optimization_suggestions": [
         "优化建议1",
         "优化建议2"
     ]
 }}""",
                temperature=0.6,
                max_tokens=2000
            ),
            
            TaskType.CHARACTER_DESIGN: PromptTemplate(
                task_type=TaskType.CHARACTER_DESIGN,
                system_role="角色设计师",
                system_instruction="你是一位专业的角色设计师，擅长根据文字描述设计视觉角色。请以JSON格式返回详细的角色设计说明。",
                user_template="""为以下角色设计视觉形象：

 角色信息：
 - 姓名：{name}
 - 年龄：{age}
 - 性别：{gender}
 - 外貌特征：{appearance}
 - 性格特点：{personality}
 - 背景故事：{background}
 - 角色定位：{role}
 - 作品类型：{genre}

 请设计详细的角色形象，包括：
 1. 面部特征
 2. 发型发色
 3. 服装风格
 4. 配饰道具
 5. 色彩方案
 6. 风格参考
 7. 表情示例
 8. 动作姿态

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "character_name": "{name}",
     "design_overview": "角色设计概述",
     "facial_features": {{
         "face_shape": "脸型",
         "eyes": "眼睛（形状、颜色、特征）",
         "nose": "鼻子",
         "mouth": "嘴巴",
         "eyebrows": "眉毛",
         "distinctive_features": "显著特征"
     }},
     "hair": {{
         "style": "发型",
         "color": "发色",
         "length": "长度",
         "texture": "发质"
     }},
     "body_type": {{
         "height": "身高",
         "build": "体型",
         "posture": "体态"
     }},
     "clothing": {{
         "upper_body": "上衣",
         "lower_body": "下装",
         "footwear": "鞋履",
         "outwear": "外套"
     }},
     "accessories": [
         {{
             "item": "饰品/道具名",
             "description": "描述",
             "significance": "象征意义"
         }}
     ],
     "color_scheme": {{
         "primary_color": "主色调",
         "secondary_color": "辅助色",
         "accent_color": "强调色",
         "color_meaning": "色彩含义"
     }},
     "style_references": [
         "风格参考1",
         "风格参考2"
     ],
     "expression_examples": [
         {{
             "expression": "表情名称",
             "description": "描述",
             "usage": "使用场景"
         }}
     ],
     "pose_examples": [
         {{
             "pose": "姿态名称",
             "description": "描述",
             "usage": "使用场景"
         }}
     ],
     "design_notes": "设计注意事项"
 }}""",
                temperature=0.7,
                max_tokens=2000
            ),
            
            TaskType.SCENE_GENERATION: PromptTemplate(
                task_type=TaskType.SCENE_GENERATION,
                system_role="场景设计师",
                system_instruction="你是一位专业的场景设计师，擅长根据文字描述设计详细的场景视觉。请以JSON格式返回结果。",
                user_template="""为以下场景设计详细的视觉描述：

 场景信息：
 - 场景名称：{scene_name}
 - 场景地点：{location}
 - 时间：{time}
 - 情感基调：{emotional_tone}
 - 关键事件：{key_events}
 - 出场角色：{characters}
 - 作品类型：{genre}
 - 视觉风格：{visual_style}

 请设计详细的场景视觉，包括：
 1. 环境描述
 2. 光影效果
 3. 色彩方案
 4. 构图建议
 5. 细节元素
 6. 氛围营造
 7. 视觉焦点
 8. 镜头建议

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "scene_name": "{scene_name}",
     "environment_description": "环境详细描述",
     "lighting": {{
         "type": "光线类型",
         "direction": "光线方向",
         "intensity": "强度",
         "color": "色温",
         "mood": "营造的氛围"
     }},
     "color_palette": {{
         "dominant_colors": ["主色1", "主色2"],
         "accent_colors": ["强调色1", "强调色2"],
         "color_mood": "色彩情感"
     }},
     "composition": {{
         "rule": "构图法则",
         "focal_points": ["焦点1", "焦点2"],
         "depth": "景深效果",
         "perspective": "透视角度"
     }},
     "details": [
         {{
             "element": "细节元素",
             "description": "描述",
             "importance": "重要性（高/中/低）"
         }}
     ],
     "atmosphere": {{
         "density": "空气密度/透明度",
         "weather": "天气效果",
         "particles": "粒子效果（如：灰尘、雾气）"
     }},
     "visual_focus": {{
         "primary": "主要视觉焦点",
         "secondary": "次要视觉焦点",
         "movement": "视觉动线"
     }},
     "camera_suggestions": [
         {{
             "shot_type": "建议镜头类型",
             "angle": "建议角度",
             "movement": "建议运动",
             "reason": "理由"
         }}
     ],
     "design_notes": "设计注意事项"
 }}""",
                temperature=0.7,
                max_tokens=2000
            ),
            
            TaskType.VIDEO_GENERATION: PromptTemplate(
                task_type=TaskType.VIDEO_GENERATION,
                system_role="视频导演",
                system_instruction="你是一位专业的视频导演，擅长根据分镜描述生成视频生成提示。请以JSON格式返回结果。",
                user_template="""为以下分镜生成视频生成提示：

 分镜信息：
 - 分镜ID：{shot_id}
 - 景别：{shot_type}
 - 镜头角度：{camera_angle}
 - 镜头运动：{camera_movement}
 - 动作描述：{action_description}
 - 视觉细节：{visual_details}
 - 情感冲击：{emotional_impact}
 - 特殊效果：{special_effects}
 - 场景风格：{scene_style}

 请生成视频生成提示，包括：
 1. 主提示词
 2. 负面提示词
 3. 运动描述
 4. 风格参数
 5. 技术参数
 6. 质量要求

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "shot_id": "{shot_id}",
     "main_prompt": "主提示词（详细描述画面内容、风格、情感）",
     "negative_prompt": "负面提示词（不希望出现的元素）",
     "motion_description": "运动描述（镜头运动、人物动作、特效动画）",
     "style_parameters": {{
         "art_style": "艺术风格（如：动漫、写实、油画等）",
         "color_style": "色彩风格",
         "lighting_style": "光影风格",
         "composition_style": "构图风格"
     }},
     "technical_parameters": {{
         "resolution": "分辨率",
         "aspect_ratio": "宽高比",
         "fps": "帧率",
         "duration": "时长（秒）"
     }},
     "quality_requirements": {{
         "detail_level": "细节等级（高/中/低）",
         "consistency": "一致性要求",
         "realism": "真实感要求",
         "artistic_style": "艺术风格要求"
     }},
     "generation_notes": "生成注意事项"
 }}""",
                temperature=0.6,
                max_tokens=1500
            ),
            
            TaskType.STORY_SUMMARY: PromptTemplate(
                task_type=TaskType.STORY_SUMMARY,
                system_role="故事总结专家",
                system_instruction="你是一位专业的故事总结专家，擅长从复杂文本中提取核心信息。请以JSON格式返回结果。",
                user_template="""请总结以下故事内容：

 故事标题：{title}
 故事内容：{content}

 请生成故事总结，包括：
 1. 核心情节
 2. 主要角色
 3. 关键转折
 4. 主题思想
 5. 情感走向
 6. 目标受众
 7. 改编建议

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "title": "故事标题",
     "core_plot": "核心情节总结（200字以内）",
     "main_characters": [
         {{
             "name": "角色名",
             "role": "角色定位",
             "arc": "角色弧光"
         }}
     ],
     "key_turning_points": [
         "转折点1",
         "转折点2",
         "转折点3"
     ],
     "themes": ["主题1", "主题2"],
     "emotional_journey": "情感走向（从...到...）",
     "target_audience": "目标受众",
     "adaptation_suggestions": [
         "改编建议1",
         "改编建议2"
     ]
 }}""",
                temperature=0.6,
                max_tokens=1500
            ),
            
            TaskType.EMOTIONAL_ANALYSIS: PromptTemplate(
                task_type=TaskType.EMOTIONAL_ANALYSIS,
                system_role="情感分析师",
                system_instruction="你是一位专业的情感分析师，擅长分析文本中的情感变化。请以JSON格式返回结果。",
                user_template="""请分析以下文本的情感变化：

 文本标题：{title}
 文本内容：{content}

 请分析情感变化，包括：
 1. 整体情感基调
 2. 情感变化曲线
 3. 情感峰值点
 4. 情感转折点
 5. 情感密度分布
 6. 情感词汇分析
 7. 情感建议

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "title": "文本标题",
     "overall_tone": "整体情感基调",
     "emotional_curve": [
         {{
             "segment": "段落1",
             "emotional_tone": "情感基调",
             "intensity": "强度（1-10）",
             "keywords": ["情感关键词1", "情感关键词2"]
         }}
     ],
     "emotional_peaks": [
         {{
             "position": "位置",
             "intensity": "强度",
             "description": "描述"
         }}
     ],
     "emotional_turning_points": [
         {{
             "position": "位置",
             "from": "从...情感",
             "to": "到...情感",
             "trigger": "触发因素"
         }}
     ],
     "emotional_density": {{
         "high_density_segments": ["高密度段落"],
         "low_density_segments": ["低密度段落"],
         "average_density": "平均密度"
     }},
     "emotional_vocabulary": {{
         "positive_words": ["正面词汇"],
         "negative_words": ["负面词汇"],
         "neutral_words": ["中性词汇"],
         "emotional_richness": "情感丰富度"
     }},
     "emotional_suggestions": [
         "情感建议1",
         "情感建议2"
     ]
 }}""",
                temperature=0.6,
                max_tokens=2000
            ),
            
            TaskType.WORLD_BUILDING: PromptTemplate(
                task_type=TaskType.WORLD_BUILDING,
                system_role="世界观构建师",
                system_instruction="你是一位专业的世界观构建师，擅长构建详细、自洽的幻想世界。请以JSON格式返回结果。",
                user_template="""请为以下故事构建详细的世界观：

 故事信息：
 - 标题：{title}
 - 类型：{genre}
 - 核心设定：{core_setting}
 - 现有内容：{content}

 请构建详细的世界观，包括：
 1. 地理环境
 2. 社会结构
 3. 文化习俗
 4. 政治体系
 5. 经济系统
 6. 科技/魔法体系
 7. 历史背景
 8. 种族/物种
 9. 信仰体系
 10. 视觉特征

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "world_name": "世界观名称",
     "geography": {{
         "continents": ["大陆1", "大陆2"],
         "climates": ["气候带1", "气候带2"],
         "landmarks": ["地标1", "地标2"],
         "natural_resources": ["自然资源"]
     }},
     "society": {{
         "social_classes": ["社会阶级1", "社会阶级2"],
         "family_structure": "家庭结构",
         "education_system": "教育体系",
         "justice_system": "司法体系"
     }},
     "culture": {{
         "languages": ["语言1", "语言2"],
         "religions": ["宗教1", "宗教2"],
         "festivals": ["节日1", "节日2"],
         "arts": ["艺术形式1", "艺术形式2"],
         "cuisine": "饮食文化"
     }},
     "politics": {{
         "governments": ["政体1", "政体2"],
         "laws": ["重要法律1", "重要法律2"],
         "diplomacy": "外交关系",
         "military": "军事力量"
     }},
     "economy": {{
         "currency": "货币体系",
         "trade_routes": ["贸易路线"],
         "industries": ["主要产业"],
         "resources": "资源分布"
     }},
     "technology_magic": {{
         "system_name": "体系名称",
         "rules": "规则体系",
         "limitations": "限制条件",
         "applications": ["应用领域"]
     }},
     "history": {{
         "eras": [
             {{
                 "era_name": "时代名称",
                 "duration": "持续时间",
                 "key_events": ["关键事件"]
             }}
         ],
         "current_age": "当前时代"
     }},
     "races_species": [
         {{
             "name": "种族/物种名",
             "appearance": "外貌特征",
             "abilities": "特殊能力",
             "culture": "文化特点",
             "population": "人口分布"
         }}
     ],
     "belief_systems": [
         {{
             "name": "信仰体系名称",
             "deities": ["神祇"],
             "teachings": "教义",
             "practices": "实践方式"
         }}
     ],
     "visual_characteristics": {{
         "architectural_style": "建筑风格",
         "clothing_style": "服装风格",
         "art_style": "艺术风格",
         "color_palette": "色彩方案"
     }},
     "world_notes": "世界观注意事项"
 }}""",
                temperature=0.8,
                max_tokens=3000
            ),
            
            TaskType.VISUAL_STYLE: PromptTemplate(
                task_type=TaskType.VISUAL_STYLE,
                system_role="视觉风格设计师",
                system_instruction="你是一位专业的视觉风格设计师，擅长为故事设计独特的视觉风格。请以JSON格式返回结果。",
                user_template="""请为以下故事设计视觉风格：

 故事信息：
 - 标题：{title}
 - 类型：{genre}
 - 主题：{themes}
 - 情感基调：{emotional_tone}
 - 目标受众：{target_audience}
 - 参考风格：{reference_styles}

 请设计详细的视觉风格，包括：
 1. 整体风格定位
 2. 色彩方案
 3. 光影风格
 4. 构图原则
 5. 材质质感
 6. 字体选择
 7. 动态效果
 8. 参考作品

 {output_format}""",
                output_format="""请以以下JSON格式返回：
 {{
     "style_name": "风格名称",
     "overall_style": "整体风格定位描述",
     "color_scheme": {{
         "primary_palette": ["主色1", "主色2", "主色3"],
         "secondary_palette": ["辅助色1", "辅助色2"],
         "accent_colors": ["强调色1", "强调色2"],
         "color_rules": "色彩使用规则",
         "emotional_associations": "色彩情感关联"
     }},
     "lighting_style": {{
         "type": "光线类型",
         "quality": "光线质量（硬/柔）",
         "directionality": "方向性",
         "contrast": "对比度",
         "mood_lighting": "氛围光效"
     }},
     "composition_principles": {{
         "framing": "取景原则",
         "balance": "平衡原则",
         "hierarchy": "视觉层级",
         "movement": "视觉动线",
         "negative_space": "负空间使用"
     }},
     "texture_material": {{
         "surface_qualities": ["表面质感"],
         "material_types": ["材质类型"],
         "texture_patterns": ["纹理图案"],
         "wear_tear": "磨损痕迹风格"
     }},
     "typography": {{
         "font_families": ["字体家族"],
         "hierarchy": "字体层级",
         "color_usage": "字体颜色使用",
         "effects": "字体效果"
     }},
     "motion_effects": {{
         "animation_style": "动画风格",
         "transition_effects": "转场效果",
         "camera_moves": "镜头运动风格",
         "particle_effects": "粒子效果风格"
     }},
     "reference_works": [
         {{
             "title": "参考作品标题",
             "medium": "媒介",
             "style_aspects": "借鉴的风格方面"
         }}
     ],
     "style_guidelines": [
         "风格指南1",
         "风格指南2"
     ],
     "production_notes": "制作注意事项"
 }}""",
                temperature=0.7,
                max_tokens=2000
            )
        }
        return templates
    
    def generate_prompt(self, task_type: TaskType, **kwargs) -> Dict[str, Any]:
        """
        生成完整的提示词
        
        Args:
            task_type: 任务类型
            **kwargs: 模板变量
            
        Returns:
            包含系统提示和用户提示的字典
        """
        template = self.get_template(task_type)
        
        try:
            # 格式化用户提示 - 只替换明确的占位符
            user_prompt = template.user_template
            
            # 处理output_format占位符
            if "{output_format}" in user_prompt:
                # 不格式化output_format，直接替换
                user_prompt = user_prompt.replace("{output_format}", template.output_format)
            
            # 替换明确的占位符
            for key, value in kwargs.items():
                placeholder = f"{{{key}}}"
                if placeholder in user_prompt:
                    user_prompt = user_prompt.replace(placeholder, str(value))
            
            # 记录提示历史
            prompt_data = {
                "task_type": task_type.value,
                "template": template.to_dict(),
                "variables": kwargs,
                "generated_prompt": {
                    "system_role": template.system_role,
                    "system_instruction": template.system_instruction,
                    "user_prompt": user_prompt
                },
                "parameters": {
                    "temperature": template.temperature,
                    "max_tokens": template.max_tokens
                }
            }
            
            self.prompt_history.append(prompt_data)
            
            return {
                "system_prompt": f"你是一个{template.system_role}。{template.system_instruction}",
                "user_prompt": user_prompt,
                "temperature": template.temperature,
                "max_tokens": template.max_tokens,
                "task_type": task_type.value
            }
            
        except KeyError as e:
            logger.error(f"生成提示词时缺少变量: {e}")
            raise ValueError(f"缺少必要的模板变量: {e}")
        except Exception as e:
            logger.error(f"生成提示词失败: {e}")
            raise
    
    def get_template(self, task_type: TaskType) -> PromptTemplate:
        """
        获取指定任务的提示词模板
        
        Args:
            task_type: 任务类型
            
        Returns:
            提示词模板
        """
        if task_type not in self.templates:
            raise ValueError(f"未找到任务类型 {task_type} 的模板")
        
        return self.templates[task_type]
    
    def update_template(self, task_type: Union[TaskType, str], **kwargs) -> bool:
        """
        更新模板参数
        
        Args:
            task_type: 任务类型
            **kwargs: 要更新的参数
            
        Returns:
            是否更新成功
        """
        try:
            if isinstance(task_type, str):
                task_type = TaskType(task_type)
            
            template = self.templates.get(task_type)
            if not template:
                return False
            
            # 更新参数
            for key, value in kwargs.items():
                if hasattr(template, key):
                    setattr(template, key, value)
            
            logger.info(f"更新任务类型 {task_type.value} 的模板")
            return True
            
        except Exception as e:
            logger.error(f"更新模板异常: {e}")
            return False
    
    def add_custom_template(self, template: PromptTemplate) -> bool:
        """
        添加自定义模板
        
        Args:
            template: 提示词模板
            
        Returns:
            是否添加成功
        """
        try:
            self.templates[template.task_type] = template
            logger.info(f"添加自定义模板: {template.task_type.value}")
            return True
        except Exception as e:
            logger.error(f"添加自定义模板异常: {e}")
            return False
    
    def list_tasks(self) -> List[str]:
        """
        列出所有支持的任务类型
        
        Returns:
            任务类型列表
        """
        return [task.value for task in TaskType]
    
    def get_task_parameters(self, task_type: TaskType) -> Dict[str, Any]:
        """
        获取任务的推荐参数
        
        Args:
            task_type: 任务类型
            
        Returns:
            推荐参数
        """
        template = self.get_template(task_type)
        
        return {
            "temperature": template.temperature,
            "max_tokens": template.max_tokens,
            "system_role": template.system_role
        }
    
    def optimize_prompt(self, prompt: str, task_type: TaskType) -> str:
        """
        优化提示词
        
        Args:
            prompt: 原始提示词
            task_type: 任务类型
            
        Returns:
            优化后的提示词
        """
        optimization_rules = {
            TaskType.NOVEL_ANALYSIS: [
                ("添加", "增加具体细节和例子"),
                ("模糊", "明确具体要求和标准"),
                ("简短", "提供更详细的描述")
            ],
            TaskType.CHAPTER_OUTLINE: [
                ("简单", "添加更多的情节转折和冲突"),
                ("笼统", "具体化场景和角色互动"),
                ("直接", "增加戏剧性和悬念")
            ],
            TaskType.SHOT_LIST: [
                ("静态", "增加镜头运动和动态描述"),
                ("简单", "添加更多的视觉细节和特效"),
                ("普通", "增强情感冲击和视觉冲击力")
            ]
        }
        
        # 基础优化
        optimized = prompt
        
        # 根据任务类型应用优化规则
        if task_type in optimization_rules:
            for find, replace in optimization_rules[task_type]:
                if find in prompt:
                    optimized = optimized.replace(find, replace)
        
        # 确保提示词以明确的要求结束
        if not any(phrase in optimized for phrase in ["请以JSON", "返回JSON", "格式如下"]):
            optimized += "\n\n请以JSON格式返回结果。"
        
        return optimized
    
    def validate_prompt(self, prompt: Dict[str, Any]) -> List[str]:
        """
        验证提示词的有效性
        
        Args:
            prompt: 提示词字典
            
        Returns:
            验证错误列表
        """
        errors = []
        
        # 检查必填字段
        required_fields = ["system_prompt", "user_prompt"]
        for field in required_fields:
            if field not in prompt or not prompt[field]:
                errors.append(f"缺少必填字段: {field}")
        
        # 检查系统提示
        if "system_prompt" in prompt:
            sys_prompt = prompt["system_prompt"]
            if len(sys_prompt) < 20:
                errors.append("系统提示过短")
            if "JSON" not in sys_prompt and "格式" not in sys_prompt:
                errors.append("系统提示中未指定输出格式")
        
        # 检查用户提示
        if "user_prompt" in prompt:
            user_prompt = prompt["user_prompt"]
            if len(user_prompt) < 50:
                errors.append("用户提示过短")
            if "{" in user_prompt and "}" not in user_prompt:
                errors.append("用户提示中的模板变量未闭合")
        
        return errors
    
    def save_prompt_history(self, filepath: str) -> bool:
        """
        保存提示历史
        
        Args:
            filepath: 文件路径
            
        Returns:
            是否保存成功
        """
        try:
            import json
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.prompt_history, f, ensure_ascii=False, indent=2)
            logger.info(f"提示历史已保存到: {filepath}")
            return True
        except Exception as e:
            logger.error(f"保存提示历史失败: {e}")
            return False
    
    def load_prompt_history(self, filepath: str) -> bool:
        """
        加载提示历史
        
        Args:
            filepath: 文件路径
            
        Returns:
            是否加载成功
        """
        try:
            import json
            with open(filepath, 'r', encoding='utf-8') as f:
                self.prompt_history = json.load(f)
            logger.info(f"提示历史已从 {filepath} 加载")
            return True
        except Exception as e:
            logger.error(f"加载提示历史失败: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取使用统计
        
        Returns:
            使用统计
        """
        if not self.prompt_history:
            return {"total_prompts": 0, "task_distribution": {}}
        
        # 统计各任务类型的使用次数
        task_counts = {}
        for prompt in self.prompt_history:
            task_type = prompt.get("task_type", "unknown")
            task_counts[task_type] = task_counts.get(task_type, 0) + 1
        
        return {
            "total_prompts": len(self.prompt_history),
            "task_distribution": task_counts,
            "recent_tasks": [p.get("task_type") for p in self.prompt_history[-5:]]
        }
    
    def create_custom_template(
        self,
        task_name: str,
        system_role: str,
        system_instruction: str,
        user_template: str,
        output_format: str,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> bool:
        """
        创建自定义模板
        
        Args:
            task_name: 任务名称
            system_role: 系统角色
            system_instruction: 系统指令
            user_template: 用户模板
            output_format: 输出格式
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            是否创建成功
        """
        try:
            # 创建新的任务类型
            new_task_type = TaskType(task_name)
            
            # 创建新模板
            new_template = PromptTemplate(
                task_type=new_task_type,
                system_role=system_role,
                system_instruction=system_instruction,
                user_template=user_template,
                output_format=output_format,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 添加到模板字典
            self.templates[new_task_type] = new_template
            
            logger.info(f"自定义模板已创建: {task_name}")
            return True
            
        except Exception as e:
            logger.error(f"创建自定义模板失败: {e}")
            return False
    
    def export_template(self, task_type: TaskType) -> Dict[str, Any]:
        """
        导出模板
        
        Args:
            task_type: 任务类型
            
        Returns:
            模板数据
        """
        if task_type not in self.templates:
            raise ValueError(f"未找到任务类型 {task_type} 的模板")
        
        template = self.templates[task_type]
        return template.to_dict()
    
    def import_template(self, template_data: Dict[str, Any]) -> bool:
        """
        导入模板
        
        Args:
            template_data: 模板数据
            
        Returns:
            是否导入成功
        """
        try:
            task_type = TaskType(template_data.get("task_type"))
            
            template = PromptTemplate(
                task_type=task_type,
                system_role=template_data.get("system_role"),
                system_instruction=template_data.get("system_instruction"),
                user_template=template_data.get("user_template"),
                output_format=template_data.get("output_format"),
                temperature=template_data.get("temperature", 0.7),
                max_tokens=template_data.get("max_tokens", 2000),
                examples=template_data.get("examples", [])
            )
            
            self.templates[task_type] = template
            logger.info(f"模板已导入: {task_type.value}")
            return True
            
        except Exception as e:
            logger.error(f"导入模板失败: {e}")
            return False
    
    def get_prompt_history(self) -> List[Dict]:
        """
        获取提示词历史记录
        
        Returns:
            历史记录列表
        """
        return self.prompt_history
    
    def generate_novel_analysis_prompt(self, title: str, content: str, author: str = "未知") -> Dict[str, Any]:
        """生成小说分析提示词"""
        return self.generate_prompt(
            TaskType.NOVEL_ANALYSIS,
            title=title,
            content=content[:3000],  # 限制内容长度
            author=author
        )
    
    def generate_chapter_outline_prompt(
        self,
        chapter_number: int,
        novel_title: str,
        genres: List[str],
        themes: List[str],
        characters: List[str],
        chapter_overview: str = "",
        duration_minutes: int = 3,
        scene_count: int = 10
    ) -> Dict[str, Any]:
        """生成章节大纲提示词"""
        return self.generate_prompt(
            TaskType.CHAPTER_OUTLINE,
            chapter_number=chapter_number,
            novel_title=novel_title,
            genres=", ".join(genres),
            themes=", ".join(themes),
            characters=", ".join(characters),
            chapter_overview=chapter_overview,
            duration_minutes=duration_minutes,
            scene_count=scene_count
        )
    
    def generate_shot_list_prompt(
        self,
        scene_number: int,
        scene_title: str,
        location: str,
        time: str,
        purpose: str,
        key_events: List[str],
        characters: List[str],
        emotional_tone: str,
        duration_seconds: int
    ) -> Dict[str, Any]:
        """生成分镜列表提示词"""
        shot_count = max(duration_seconds // 5, 1)  # 每5秒一个分镜
        
        return self.generate_prompt(
            TaskType.SHOT_LIST,
            scene_number=scene_number,
            scene_title=scene_title,
            location=location,
            time=time,
            purpose=purpose,
            key_events=", ".join(key_events),
            characters=", ".join(characters),
            emotional_tone=emotional_tone,
            duration_seconds=duration_seconds,
            shot_count=shot_count
        )
    
    def generate_dialogue_script_prompt(
        self,
        shot_id: str,
        scene_title: str,
        character: str,
        dialogue_text: str,
        emotional_tone: str,
        context: str = ""
    ) -> Dict[str, Any]:
        """生成对话脚本提示词"""
        return self.generate_prompt(
            TaskType.DIALOGUE_SCRIPT,
            shot_id=shot_id,
            scene_title=scene_title,
            character=character,
            dialogue_text=dialogue_text,
            emotional_tone=emotional_tone,
            context=context
        )
    
    def generate_shooting_plan_prompt(
        self,
        shot_count: int,
        total_duration: int,
        resources: str,
        complexity_level: str = "中等"
    ) -> Dict[str, Any]:
        """生成拍摄计划提示词"""
        return self.generate_prompt(
            TaskType.SHOOTING_PLAN,
            shot_count=shot_count,
            total_duration=total_duration,
            resources=resources,
            complexity_level=complexity_level
        )
    
    def generate_character_design_prompt(
        self,
        name: str,
        age: str,
        gender: str,
        appearance: str,
        personality: str,
        background: str,
        role: str,
        genre: str
    ) -> Dict[str, Any]:
        """生成角色设计提示词"""
        return self.generate_prompt(
            TaskType.CHARACTER_DESIGN,
            name=name,
            age=age,
            gender=gender,
            appearance=appearance,
            personality=personality,
            background=background,
            role=role,
            genre=genre
        )
    
    def generate_scene_generation_prompt(
        self,
        scene_name: str,
        location: str,
        time: str,
        emotional_tone: str,
        key_events: List[str],
        characters: List[str],
        genre: str,
        visual_style: str
    ) -> Dict[str, Any]:
        """生成场景生成提示词"""
        return self.generate_prompt(
            TaskType.SCENE_GENERATION,
            scene_name=scene_name,
            location=location,
            time=time,
            emotional_tone=emotional_tone,
            key_events=", ".join(key_events),
            characters=", ".join(characters),
            genre=genre,
            visual_style=visual_style
        )
    
    def generate_video_generation_prompt(
        self,
        shot_id: str,
        shot_type: str,
        camera_angle: str,
        camera_movement: str,
        action_description: str,
        visual_details: str,
        emotional_impact: str,
        special_effects: List[str],
        scene_style: str
    ) -> Dict[str, Any]:
        """生成视频生成提示词"""
        return self.generate_prompt(
            TaskType.VIDEO_GENERATION,
            shot_id=shot_id,
            shot_type=shot_type,
            camera_angle=camera_angle,
            camera_movement=camera_movement,
            action_description=action_description,
            visual_details=visual_details,
            emotional_impact=emotional_impact,
            special_effects=", ".join(special_effects),
            scene_style=scene_style
        )
    
    def generate_story_summary_prompt(
        self,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """生成故事总结提示词"""
        return self.generate_prompt(
            TaskType.STORY_SUMMARY,
            title=title,
            content=content[:3000]  # 限制内容长度
        )
    
    def generate_emotional_analysis_prompt(
        self,
        title: str,
        content: str
    ) -> Dict[str, Any]:
        """生成情感分析提示词"""
        return self.generate_prompt(
            TaskType.EMOTIONAL_ANALYSIS,
            title=title,
            content=content[:3000]  # 限制内容长度
        )
    
    def generate_world_building_prompt(
        self,
        title: str,
        genre: str,
        core_setting: str,
        content: str
    ) -> Dict[str, Any]:
        """生成世界观构建提示词"""
        return self.generate_prompt(
            TaskType.WORLD_BUILDING,
            title=title,
            genre=genre,
            core_setting=core_setting,
            content=content[:3000]  # 限制内容长度
        )
    
    def generate_visual_style_prompt(
        self,
        title: str,
        genre: str,
        themes: List[str],
        emotional_tone: str,
        target_audience: str,
        reference_styles: List[str]
    ) -> Dict[str, Any]:
        """生成视觉风格提示词"""
        return self.generate_prompt(
            TaskType.VISUAL_STYLE,
            title=title,
            genre=genre,
            themes=", ".join(themes),
            emotional_tone=emotional_tone,
            target_audience=target_audience,
            reference_styles=", ".join(reference_styles)
        )
    
    def clear_history(self) -> bool:
        """
        清除提示词历史记录
        
        Returns:
            是否清除成功
        """
        try:
            self.prompt_history = []
            logger.info("清除提示词历史记录")
            return True
        except Exception as e:
            logger.error(f"清除历史记录异常: {e}")
            return False
