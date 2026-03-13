#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成主控制器
协调所有模块，生成完整的AI漫剧
"""

import os
import sys
import json
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logger = logging.getLogger(__name__)

# 导入各模块
try:
    from src.visual_generator.scene_generator import SceneGenerator
    from src.visual_generator.video_animator import VideoAnimator
    from src.audio_generator.tts_client import TTSClient, VoiceGender, VoiceEmotion
    from src.audio_generator.voice_designer import VoiceDesigner, VoiceAgeGroup, VoicePersonality, VoiceArchetype
    from src.audio_generator.audio_mixer import AudioMixer
    from src.audio_generator.sound_effect_generator import SoundEffectGenerator, SoundEffectType
    from src.remix_optimizer.thinking_engine import ThinkingEngine
    from src.remix_optimizer.copyright_checker import CopyrightChecker
    from src.remix_optimizer.quality_controller import QualityController
except ImportError as e:
    logger.warning(f"某些模块导入失败: {e}")

try:
    from config import config
except ImportError as e:
    logger.warning(f"配置模块导入失败: {e}")
    config = None

logger = logging.getLogger(__name__)


class AIComicDirector:
    """AI漫剧导演"""
    
    def __init__(self):
        logger.info("初始化AI漫剧导演系统...")
        
        # 初始化思考引擎
        try:
            self.thinking_engine = ThinkingEngine(enable_deep_thinking=True)
        except Exception as e:
            logger.warning(f"思考引擎初始化失败: {e}")
            self.thinking_engine = None
        
        # 初始化各模块
        try:
            self.scene_generator = SceneGenerator()
            self.video_animator = VideoAnimator()
            self.tts_client = TTSClient()
            self.voice_designer = VoiceDesigner()
            self.audio_mixer = AudioMixer()
            self.sound_effect_generator = SoundEffectGenerator()
            self.copyright_checker = CopyrightChecker()
            self.quality_controller = QualityController()
        except Exception as e:
            logger.warning(f"某些模块初始化失败: {e}")
            self.scene_generator = None
            self.video_animator = None
            self.tts_client = None
            self.voice_designer = None
            self.audio_mixer = None
            self.sound_effect_generator = None
            self.copyright_checker = None
            self.quality_controller = None
        
        # 状态管理
        self.current_project = None
        self.project_status = {}
        
        logger.info("AI漫剧导演系统初始化完成！")
    
    def create_comic_project(
        self,
        title: str,
        genre: str = "fantasy",
        style: str = "anime",
        target_audience: str = "young_adult",
        episode_count: int = 1,
        episode_duration: float = 180.0
    ) -> Dict[str, Any]:
        """
        创建漫剧项目
        
        Args:
            title: 项目标题
            genre: 类型 (fantasy, romance, action, etc.)
            style: 风格 (anime, realistic, cartoon, etc.)
            target_audience: 目标受众
            episode_count: 集数
            episode_duration: 每集时长(秒)
            
        Returns:
            项目信息
        """
        logger.info(f"创建漫剧项目: {title}")
        
        thinking_result = None
        if self.thinking_engine:
            thinking_result = self.thinking_engine.think_before_response(
                query={
                    "title": title,
                    "genre": genre,
                    "style": style,
                    "target_audience": target_audience
                },
                query_type="content_generation",
                context={"purpose": "project_planning"}
            )
        
        project_id = f"comic_{int(time.time())}"
        
        self.current_project = {
            "project_id": project_id,
            "title": title,
            "genre": genre,
            "style": style,
            "target_audience": target_audience,
            "episode_count": episode_count,
            "episode_duration": episode_duration,
            "created_at": datetime.now().isoformat(),
            "status": "planning",
            "thinking_insights": thinking_result.get("insights", []) if thinking_result else [],
            "episodes": []
        }
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", project_id)
        os.makedirs(project_dir, exist_ok=True)
        
        project_file = os.path.join(project_dir, "project_info.json")
        with open(project_file, 'w', encoding='utf-8') as f:
            json.dump(self.current_project, f, ensure_ascii=False, indent=2)
        
        logger.info(f"项目创建完成: {project_id}")
        return self.current_project
    
    def generate_episode_script(
        self,
        episode_number: int = 1,
        theme: str = "adventure",
        character_count: int = 3,
        scene_count: int = 5
    ) -> Dict[str, Any]:
        """
        生成剧集剧本
        
        Args:
            episode_number: 集数
            theme: 主题
            character_count: 角色数量
            scene_count: 场景数量
            
        Returns:
            剧本信息
        """
        if not self.current_project:
            logger.error("没有当前项目，请先创建项目")
            return {}
        
        logger.info(f"为第{episode_number}集生成剧本")
        
        thinking_result = None
        if self.thinking_engine:
            thinking_result = self.thinking_engine.think_before_response(
                query={
                    "episode_number": episode_number,
                    "theme": theme,
                    "project_info": self.current_project
                },
                query_type="content_generation",
                context={"purpose": "script_generation"}
            )
        
        script = {
            "episode_number": episode_number,
            "title": f"第{episode_number}集",
            "theme": theme,
            "total_duration": self.current_project["episode_duration"],
            "thinking_insights": thinking_result.get("insights", []) if thinking_result else [],
            "scenes": [],
            "characters": [],
            "dialogues": []
        }
        
        characters = self._generate_characters(character_count)
        script["characters"] = characters
        
        scenes = self._generate_scenes(scene_count, theme, characters)
        script["scenes"] = scenes
        
        dialogues = self._generate_dialogues(scenes, characters)
        script["dialogues"] = dialogues
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
        script_file = os.path.join(project_dir, f"episode_{episode_number}_script.json")
        
        with open(script_file, 'w', encoding='utf-8') as f:
            json.dump(script, f, ensure_ascii=False, indent=2)
        
        if "episodes" not in self.current_project:
            self.current_project["episodes"] = []
        
        self.current_project["episodes"].append({
            "episode_number": episode_number,
            "script_file": script_file,
            "status": "script_generated"
        })
        
        project_file = os.path.join(project_dir, "project_info.json")
        with open(project_file, 'w', encoding='utf-8') as f:
            json.dump(self.current_project, f, ensure_ascii=False, indent=2)
        
        logger.info(f"剧本生成完成: {script_file}")
        return script
    
    def generate_episode_content(
        self,
        episode_number: int = 1,
        generate_visuals: bool = True,
        generate_audio: bool = True
    ) -> Dict[str, Any]:
        """
        生成剧集内容（视觉+音频）
        
        Args:
            episode_number: 集数
            generate_visuals: 是否生成视觉内容
            generate_audio: 是否生成音频内容
            
        Returns:
            生成结果
        """
        if not self.current_project:
            logger.error("没有当前项目")
            return {}
        
        logger.info(f"生成第{episode_number}集内容")
        
        script_file = self._get_script_file(episode_number)
        if not script_file or not os.path.exists(script_file):
            logger.error(f"剧本文件不存在: {script_file}")
            return {}
        
        with open(script_file, 'r', encoding='utf-8') as f:
            script = json.load(f)
        
        result = {
            "episode_number": episode_number,
            "visual_results": [],
            "audio_results": [],
            "generated_files": []
        }
        
        if generate_visuals:
            visual_result = self._generate_visual_content(script, episode_number)
            result["visual_results"] = visual_result
            result["generated_files"].extend(visual_result.get("generated_files", []))
        
        if generate_audio:
            audio_result = self._generate_audio_content(script, episode_number)
            result["audio_results"] = audio_result
            result["generated_files"].extend(audio_result.get("generated_files", []))
        
        if generate_visuals and generate_audio:
            video_result = self._generate_final_video(script, episode_number)
            result["video_result"] = video_result
            result["generated_files"].append(video_result.get("video_path", ""))
        
        self._update_episode_status(episode_number, "content_generated", result)
        
        return result
    
    def _generate_characters(self, count: int) -> List[Dict[str, Any]]:
        """生成角色"""
        characters = []
        
        genre = self.current_project.get("genre", "fantasy")
        style = self.current_project.get("style", "anime")
        
        base_characters = {
            "fantasy": [
                {"name": "勇者", "age_group": "young", "gender": "male", "personality": "brave"},
                {"name": "魔法师", "age_group": "middle", "gender": "female", "personality": "wise"},
                {"name": "精灵", "age_group": "young", "gender": "female", "personality": "cheerful"}
            ],
            "romance": [
                {"name": "男主角", "age_group": "young", "gender": "male", "personality": "gentle"},
                {"name": "女主角", "age_group": "young", "gender": "female", "personality": "kind"}
            ],
            "action": [
                {"name": "特工", "age_group": "young", "gender": "male", "personality": "confident"},
                {"name": "对手", "age_group": "middle", "gender": "male", "personality": "ruthless"}
            ]
        }
        
        char_list = base_characters.get(genre, base_characters["fantasy"])
        
        for i, char_base in enumerate(char_list[:count]):
            char_id = f"character_{i+1:03d}"
            
            voice_profile = None
            if self.voice_designer:
                try:
                    age_group_enum = getattr(VoiceAgeGroup, char_base["age_group"].upper(), VoiceAgeGroup.YOUNG)
                    gender_enum = getattr(VoiceGender, char_base["gender"].upper(), VoiceGender.MALE)
                    personality_enum = getattr(VoicePersonality, char_base["personality"].upper(), VoicePersonality.CALM)
                    archetype = VoiceArchetype.HERO if i == 0 else VoiceArchetype.SIDEKICK
                    
                    voice_profile = self.voice_designer.create_voice_profile(
                        character_name=char_base["name"],
                        age_group=age_group_enum,
                        gender=gender_enum,
                        personality=personality_enum,
                        archetype=archetype,
                        generate_samples=False
                    )
                except Exception as e:
                    logger.warning(f"创建声音配置失败: {e}")
            
            character = {
                "character_id": char_id,
                "name": char_base["name"],
                "age_group": char_base["age_group"],
                "gender": char_base["gender"],
                "personality": char_base["personality"],
                "style": style,
                "voice_profile_id": voice_profile.profile_id if voice_profile else None,
                "appearance_prompt": self._generate_appearance_prompt(char_base, style)
            }
            characters.append(character)
        
        return characters
    
    def _generate_scenes(self, count: int, theme: str, characters: List[Dict]) -> List[Dict[str, Any]]:
        """生成场景"""
        scenes = []
        
        base_scenes = {
            "adventure": [
                {"type": "intro", "description": "故事开始，介绍主角和背景"},
                {"type": "conflict", "description": "遇到第一个挑战或冲突"},
                {"type": "development", "description": "角色发展，学习新技能"},
                {"type": "climax", "description": "高潮战斗或关键转折"},
                {"type": "resolution", "description": "解决问题，故事收尾"}
            ],
            "romance": [
                {"type": "meet", "description": "初次相遇的场景"},
                {"type": "develop", "description": "感情发展的关键场景"},
                {"type": "conflict", "description": "感情出现危机"},
                {"type": "resolution", "description": "和解或结局"}
            ]
        }
        
        scene_list = base_scenes.get(theme, base_scenes["adventure"])
        
        for i, scene_base in enumerate(scene_list[:count]):
            scene_id = f"scene_{i+1:03d}"
            
            total_duration = self.current_project["episode_duration"]
            scene_duration = total_duration / count
            
            start_time = i * scene_duration
            
            scene = {
                "scene_id": scene_id,
                "scene_number": i + 1,
                "type": scene_base["type"],
                "description": scene_base["description"],
                "duration": scene_duration,
                "start_time": start_time,
                "end_time": start_time + scene_duration,
                "characters_in_scene": [char["character_id"] for char in characters[:2]],
                "visual_prompt": self._generate_visual_prompt(scene_base, characters),
                "sound_effects": self._generate_sound_effects(scene_base["type"])
            }
            
            scenes.append(scene)
        
        return scenes
    
    def _generate_dialogues(self, scenes: List[Dict], characters: List[Dict]) -> List[Dict[str, Any]]:
        """生成对话"""
        dialogues = []
        
        dialogue_counter = 1
        
        for scene in scenes:
            dialogue_count = 3
            
            for i in range(dialogue_count):
                speaking_char = characters[i % len(characters)] if characters else characters[0]
                
                dialogue_text = self._generate_dialogue_text(
                    scene["type"],
                    speaking_char["name"],
                    speaking_char["personality"]
                )
                
                scene_start = scene["start_time"]
                scene_duration = scene["duration"]
                dialogue_time = scene_start + (i * scene_duration / dialogue_count)
                
                dialogue = {
                    "dialogue_id": f"dialogue_{dialogue_counter:03d}",
                    "scene_id": scene["scene_id"],
                    "character_id": speaking_char["character_id"],
                    "character_name": speaking_char["name"],
                    "text": dialogue_text,
                    "start_time": dialogue_time,
                    "duration": 3.0,
                    "emotion": self._determine_dialogue_emotion(scene["type"], i)
                }
                
                dialogues.append(dialogue)
                dialogue_counter += 1
        
        return dialogues
    
    def _generate_appearance_prompt(self, character: Dict, style: str) -> str:
        """生成角色外观描述"""
        style_map = {
            "anime": "动漫风格，大眼睛，鲜艳色彩",
            "realistic": "写实风格，细节丰富，真实光影",
            "cartoon": "卡通风格，简洁线条，夸张特征"
        }
        
        prompt = f"{style_map.get(style, '动漫风格')}，{character['age_group']}岁{character['gender']}性，"
        
        if character["personality"] == "brave":
            prompt += "坚毅的表情，自信的站姿，适合冒险的服装"
        elif character["personality"] == "wise":
            prompt += "睿智的眼神，沉稳的气质，学者或法师的装束"
        elif character["personality"] == "cheerful":
            prompt += "开朗的笑容，活泼的姿态，明亮的色彩"
        elif character["personality"] == "gentle":
            prompt += "温柔的表情，优雅的举止，柔和的色调"
        
        return prompt
    
    def _generate_visual_prompt(self, scene: Dict, characters: List[Dict]) -> str:
        """生成视觉提示"""
        prompt = f"{scene['description']}，"
        
        if characters:
            char_names = [char["name"] for char in characters[:2]]
            prompt += f"包含{''.join(char_names)}，"
        
        prompt += f"{self.current_project.get('style', 'anime')}风格，电影级画质，精美细节"
        
        return prompt
    
    def _generate_sound_effects(self, scene_type):
        """生成音效类型"""
        try:
            effect_map = {
                "intro": [SoundEffectType.AMBIENCE, SoundEffectType.WIND],
                "conflict": [SoundEffectType.FOOTSTEP, SoundEffectType.EXPLOSION],
                "climax": [SoundEffectType.EXPLOSION, SoundEffectType.SIREN],
                "resolution": [SoundEffectType.BELL, SoundEffectType.NOTIFICATION]
            }
            
            return [effect.value for effect in effect_map.get(scene_type, [SoundEffectType.AMBIENCE])]
        except NameError:
            sound_effects_map = {
                "intro": ["ambience", "wind"],
                "conflict": ["footstep", "explosion"],
                "development": ["water", "fire"],
                "climax": ["explosion", "siren"],
                "resolution": ["bell", "notification"],
                "meet": ["ambience", "wind"],
                "develop": ["water", "bell"],
                "default": ["ambience"]
            }
            return sound_effects_map.get(scene_type, sound_effects_map["default"])
    
    def _generate_dialogue_text(self, scene_type: str, character_name: str, personality: str) -> str:
        """生成对话文本"""
        dialogue_templates = {
            "intro": {
                "brave": "我是{name}，今天的冒险即将开始！",
                "wise": "{name}在此，让我们思考接下来的计划。",
                "cheerful": "你好呀！我是{name}，很高兴认识你！"
            },
            "conflict": {
                "brave": "我不会退缩的，{name}在此！",
                "wise": "冷静分析，{name}认为我们应该...",
                "confident": "交给我吧，{name}来解决这个问题。"
            }
        }
        
        template = dialogue_templates.get(scene_type, {}).get(
            personality,
            "我是{name}，让我们继续前进。"
        )
        
        return template.format(name=character_name)
    
    def _determine_dialogue_emotion(self, scene_type: str, position: int) -> str:
        """确定对话情感"""
        emotion_map = {
            "intro": ["neutral", "calm", "curious"],
            "conflict": ["angry", "serious", "determined"],
            "climax": ["excited", "fear", "surprise"],
            "resolution": ["happy", "relieved", "peaceful"]
        }
        
        emotions = emotion_map.get(scene_type, ["neutral", "neutral", "neutral"])
        return emotions[position % len(emotions)]
    
    
    
    def _get_script_file(self, episode_number: int) -> Optional[str]:
        """获取剧本文件路径"""
        if not self.current_project:
            return None
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
        return os.path.join(project_dir, f"episode_{episode_number}_script.json")
    

    
    def _get_video_duration(self, video_path: str) -> float:
        """获取视频时长"""
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            
            if fps > 0:
                return frame_count / fps
        except:
            pass
        
        return 0.0
    
    def _generate_visual_content(self, script: Dict, episode_number: int) -> Dict[str, Any]:
        """生成视觉内容"""
        logger.info("开始生成视觉内容...")
        
        result = {
            "scenes_generated": 0,
            "animations_generated": 0,
            "generated_files": []
        }
        
        if not self.scene_generator or not self.video_animator:
            assets_dir = config.ASSETS_DIR if config else './assets'
            project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
            visual_dir = os.path.join(project_dir, "visuals")
            os.makedirs(visual_dir, exist_ok=True)
            result["message"] = "场景生成器或视频动画器未初始化，跳过视觉内容生成"
            return result
        
        for scene in script.get("scenes", []):
            if self.thinking_engine:
                try:
                    self.thinking_engine.think_before_response(
                        query=scene,
                        query_type="content_generation",
                        context={"purpose": "scene_visual_generation"}
                    )
                except Exception as e:
                    logger.warning(f"思考引擎处理场景失败: {e}")
            
            try:
                scene_design = self.scene_generator.generate_scene(
                    scene_name=f"第{episode_number}集-{scene['scene_id']}",
                    scene_type=scene["type"],
                    description=scene["description"],
                    style=self.current_project.get("style", "anime"),
                    include_characters=scene.get("characters_in_scene", []),
                    generate_variations=True
                )
                
                if scene_design:
                    result["scenes_generated"] += 1
                    result["generated_files"].extend(scene_design.generated_images)
                    
                    for img_path in scene_design.generated_images[:1]:
                        animation = self.video_animator.animate_image(
                            image_path=img_path,
                            duration=scene["duration"]
                        )
                        
                        if animation:
                            result["animations_generated"] += 1
                            result["generated_files"].append(animation.output_video)
            except Exception as e:
                logger.warning(f"生成场景视觉内容失败: {e}")
        
        logger.info(f"视觉内容生成完成: {result['scenes_generated']}个场景, {result['animations_generated']}个动画")
        return result
    
    def _generate_audio_content(self, script: Dict, episode_number: int) -> Dict[str, Any]:
        """生成音频内容"""
        logger.info("开始生成音频内容...")
        
        result = {
            "dialogues_generated": 0,
            "sound_effects_generated": 0,
            "generated_files": []
        }
        
        if not self.tts_client or not self.sound_effect_generator or not self.audio_mixer:
            assets_dir = config.ASSETS_DIR if config else './assets'
            project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
            audio_dir = os.path.join(project_dir, "audio")
            os.makedirs(audio_dir, exist_ok=True)
            result["message"] = "音频模块未完全初始化，跳过音频内容生成"
            return result
        
        dialogue_audios = []
        
        for dialogue in script.get("dialogues", []):
            if self.thinking_engine:
                try:
                    self.thinking_engine.think_before_response(
                        query=dialogue,
                        query_type="content_generation",
                        context={"purpose": "dialogue_generation"}
                    )
                except Exception as e:
                    logger.warning(f"思考引擎处理对话失败: {e}")
            
            try:
                audio_path = self.tts_client.generate_character_dialogue({
                    "text": dialogue["text"],
                    "character": dialogue["character_name"],
                    "emotion": dialogue["emotion"]
                })
                
                if audio_path:
                    dialogue_audios.append({
                        "audio_path": audio_path,
                        "start_time": dialogue["start_time"],
                        "duration": dialogue["duration"],
                        "volume": 1.0
                    })
                    result["dialogues_generated"] += 1
                    result["generated_files"].append(audio_path)
            except Exception as e:
                logger.warning(f"生成对话音频失败: {e}")
        
        bgm_path = self._generate_background_music(episode_number, script)
        if bgm_path:
            result["generated_files"].append(bgm_path)
        
        sound_effects = []
        
        for scene in script.get("scenes", []):
            for effect_type in scene.get("sound_effects", []):
                try:
                    effect = self.sound_effect_generator.generate_sound_effect(
                        effect_type=effect_type,
                        duration=2.0
                    )
                    
                    if effect:
                        sound_effects.append({
                            "audio_path": effect.audio_path,
                            "start_time": scene["start_time"] + 1.0,
                            "duration": effect.duration,
                            "volume": 0.5
                        })
                        result["sound_effects_generated"] += 1
                        result["generated_files"].append(effect.audio_path)
                except Exception as e:
                    logger.warning(f"生成音效失败: {e}")
        
        if dialogue_audios or bgm_path or sound_effects:
            try:
                assets_dir = config.ASSETS_DIR if config else './assets'
                mixed_audio = self.audio_mixer.create_dialogue_mix(
                    dialogues=dialogue_audios,
                    background_music=bgm_path,
                    sound_effects=sound_effects,
                    output_path=os.path.join(
                        assets_dir,
                        "projects",
                        self.current_project["project_id"],
                        f"episode_{episode_number}_audio.mp3"
                    )
                )
                
                if mixed_audio:
                    result["mixed_audio"] = mixed_audio
                    result["generated_files"].append(mixed_audio)
            except Exception as e:
                logger.warning(f"混合音频失败: {e}")
        
        logger.info(f"音频内容生成完成: {result['dialogues_generated']}个对话, {result['sound_effects_generated']}个音效")
        return result
    
    def _generate_final_video(self, script: Dict, episode_number: int) -> Dict[str, Any]:
        """生成最终视频"""
        logger.info("合成最终视频...")
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
        output_path = os.path.join(project_dir, f"episode_{episode_number}_final.mp4")
        
        animation_files = []
        try:
            for file in os.listdir(project_dir):
                if file.startswith(f"episode_{episode_number}") and file.endswith(".mp4"):
                    animation_files.append(os.path.join(project_dir, file))
        except Exception as e:
            logger.warning(f"查找动画文件失败: {e}")
        
        audio_file = os.path.join(project_dir, f"episode_{episode_number}_audio.mp3")
        
        if animation_files and os.path.exists(audio_file):
            try:
                import subprocess
                
                cmd = [
                    "ffmpeg", "-y",
                    "-i", animation_files[0],
                    "-i", audio_file,
                    "-c:v", "copy",
                    "-c:a", "aac",
                    "-strict", "experimental",
                    output_path
                ]
                
                subprocess.run(cmd, capture_output=True, timeout=30)
                
                if os.path.exists(output_path):
                    return {
                        "success": True,
                        "video_path": output_path,
                        "duration": self._get_video_duration(output_path),
                        "file_size": os.path.getsize(output_path)
                    }
            except Exception as e:
                logger.error(f"视频合成失败: {e}")
        
        return {"success": False}
    
    def _generate_background_music(self, episode_number: int, script: Dict) -> Optional[str]:
        """生成背景音乐"""
        logger.info("生成背景音乐...")
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
        audio_dir = os.path.join(project_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        
        bgm_path = os.path.join(audio_dir, f"episode_{episode_number}_bgm.mp3")
        
        try:
            if os.path.exists(bgm_path):
                return bgm_path
        except Exception as e:
            logger.warning(f"检查BGM文件失败: {e}")
        
        logger.info("背景音乐生成模拟完成")
        return None
    
    def _update_episode_status(self, episode_number: int, status: str, result: Dict[str, Any]):
        """更新剧集状态"""
        if not self.current_project:
            return
        
        for episode in self.current_project.get("episodes", []):
            if episode.get("episode_number") == episode_number:
                episode["status"] = status
                episode["updated_at"] = datetime.now().isoformat()
                break
        
        assets_dir = config.ASSETS_DIR if config else './assets'
        project_dir = os.path.join(assets_dir, "projects", self.current_project["project_id"])
        project_file = os.path.join(project_dir, "project_info.json")
        
        with open(project_file, 'w', encoding='utf-8') as f:
            json.dump(self.current_project, f, ensure_ascii=False, indent=2)
    
    def get_project_status(self) -> Dict[str, Any]:
        """获取项目状态"""
        if not self.current_project:
            return {"status": "no_project"}
        
        return {
            "project_id": self.current_project.get("project_id"),
            "title": self.current_project.get("title"),
            "status": self.current_project.get("status", "unknown"),
            "episode_count": len(self.current_project.get("episodes", [])),
            "created_at": self.current_project.get("created_at")
        }


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    director = AIComicDirector()
    
    print("=" * 80)
    print("AI漫剧导演系统 - 示例")
    print("=" * 80)
    
    project = director.create_comic_project(
        title="测试漫剧",
        genre="fantasy",
        style="anime",
        target_audience="young_adult",
        episode_count=1,
        episode_duration=180.0
    )
    
    print(f"\n项目创建成功: {project['title']}")
    print(f"项目ID: {project['project_id']}")
    
    script = director.generate_episode_script(
        episode_number=1,
        theme="adventure",
        character_count=3,
        scene_count=5
    )
    
    print(f"\n剧本生成成功: {script['title']}")
    
    status = director.get_project_status()
    print(f"\n项目状态: {status}")
    
    print("\n" + "=" * 80)
    print("示例完成")
    print("=" * 80)
