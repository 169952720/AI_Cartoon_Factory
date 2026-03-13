#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
声音设计师
负责设计和管理角色声音特征，包括音色、语调、语速、情感表达等
"""

import os
import json
import time
import logging
import hashlib
from typing import Dict, List, Optional, Any, Tuple, Set
from pathlib import Path
from dataclasses import dataclass, asdict, field
from enum import Enum
import numpy as np

from config import config
from src.audio_generator.tts_client import TTSClient, VoiceGender, VoiceEmotion
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)

class VoiceAgeGroup(Enum):
    """声音年龄组"""
    CHILD = "child"      # 儿童 (0-12岁)
    TEEN = "teen"        # 青少年 (13-19岁)
    YOUNG = "young"      # 青年 (20-35岁)
    MIDDLE = "middle"    # 中年 (36-60岁)
    ELDER = "elder"      # 老年 (61岁以上)

class VoicePersonality(Enum):
    """声音性格"""
    CHEERFUL = "cheerful"      # 开朗活泼
    SERIOUS = "serious"        # 严肃认真
    CALM = "calm"              # 冷静沉稳
    ANXIOUS = "anxious"        # 焦虑紧张
    CONFIDENT = "confident"    # 自信满满
    SHY = "shy"                # 害羞内向
    MISCHIEVOUS = "mischievous" # 调皮捣蛋
    NOBLE = "noble"            # 高贵优雅
    ROUGH = "rough"            # 粗犷豪放
    GENTLE = "gentle"          # 温柔体贴

class VoiceArchetype(Enum):
    """声音原型"""
    HERO = "hero"              # 英雄
    VILLAIN = "villain"        # 反派
    MENTOR = "mentor"          # 导师
    SIDEKICK = "sidekick"      # 伙伴
    LOVE_INTEREST = "love_interest"  # 爱人
    COMIC_RELIEF = "comic_relief"    # 喜剧角色
    MYSTERY = "mystery"        # 神秘角色
    MONSTER = "monster"        # 怪物
    ROYALTY = "royalty"        # 皇室
    COMMONER = "commoner"      # 平民

@dataclass
class VoiceProfile:
    """声音配置文件"""
    profile_id: str
    character_name: str
    base_voice_model: str
    age_group: VoiceAgeGroup
    gender: VoiceGender
    personality: VoicePersonality
    archetype: VoiceArchetype
    vocal_characteristics: Dict[str, Any] = field(default_factory=dict)
    emotion_settings: Dict[str, Dict[str, float]] = field(default_factory=dict)
    sample_audio_files: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['age_group'] = self.age_group.value
        data['gender'] = self.gender.value
        data['personality'] = self.personality.value
        data['archetype'] = self.archetype.value
        return data
    
    def save(self, filepath: str) -> bool:
        """保存到文件"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存声音配置失败: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['VoiceProfile']:
        """从文件加载"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            data['age_group'] = VoiceAgeGroup(data['age_group'])
            data['gender'] = VoiceGender(data['gender'])
            data['personality'] = VoicePersonality(data['personality'])
            data['archetype'] = VoiceArchetype(data['archetype'])
            
            return cls(**data)
        except Exception as e:
            logger.error(f"加载声音配置失败: {e}")
            return None

class VoiceDesigner:
    """声音设计师"""
    
    def __init__(self):
        self.tts_client = TTSClient()
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # 声音配置存储目录
        self.profiles_dir = os.path.join(config.ASSETS_DIR, "voice_profiles")
        os.makedirs(self.profiles_dir, exist_ok=True)
        
        # 样本音频存储目录
        self.samples_dir = os.path.join(config.ASSETS_DIR, "voice_samples")
        os.makedirs(self.samples_dir, exist_ok=True)
        
        # 声音特征配置
        self.vocal_characteristics_config = {
            "pitch": {
                "description": "音高",
                "min": 0.5,
                "max": 2.0,
                "default": 1.0
            },
            "speed": {
                "description": "语速",
                "min": 0.5,
                "max": 2.0,
                "default": 1.0
            },
            "volume": {
                "description": "音量",
                "min": 0.1,
                "max": 2.0,
                "default": 1.0
            },
            "breathiness": {
                "description": "呼吸声",
                "min": 0.0,
                "max": 1.0,
                "default": 0.1
            },
            "brightness": {
                "description": "明亮度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.5
            },
            "warmth": {
                "description": "温暖度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.5
            },
            "clarity": {
                "description": "清晰度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.8
            },
            "raspiness": {
                "description": "沙哑度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.0
            },
            "nasality": {
                "description": "鼻音度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.0
            },
            "tremor": {
                "description": "颤抖度",
                "min": 0.0,
                "max": 1.0,
                "default": 0.0
            }
        }
        
        # 情感设置配置
        self.emotion_config = {
            "neutral": {
                "description": "中性",
                "pitch": 1.0,
                "speed": 1.0,
                "volume": 1.0
            },
            "happy": {
                "description": "开心",
                "pitch": 1.1,
                "speed": 1.1,
                "volume": 1.1
            },
            "sad": {
                "description": "悲伤",
                "pitch": 0.9,
                "speed": 0.9,
                "volume": 0.9
            },
            "angry": {
                "description": "愤怒",
                "pitch": 1.2,
                "speed": 1.2,
                "volume": 1.3
            },
            "fearful": {
                "description": "恐惧",
                "pitch": 1.1,
                "speed": 1.3,
                "volume": 0.8
            },
            "surprised": {
                "description": "惊讶",
                "pitch": 1.3,
                "speed": 1.2,
                "volume": 1.2
            },
            "disgusted": {
                "description": "厌恶",
                "pitch": 0.8,
                "speed": 0.9,
                "volume": 0.9
            },
            "calm": {
                "description": "平静",
                "pitch": 0.95,
                "speed": 0.85,
                "volume": 0.9
            },
            "excited": {
                "description": "兴奋",
                "pitch": 1.2,
                "speed": 1.2,
                "volume": 1.2
            },
            "serious": {
                "description": "严肃",
                "pitch": 0.9,
                "speed": 0.9,
                "volume": 1.0
            }
        }
        
        # 默认声音映射
        self.default_voice_mapping = {
            VoiceAgeGroup.CHILD: {
                VoiceGender.MALE: "zh_male_xiaozhi",
                VoiceGender.FEMALE: "zh_female_xiaoyu"
            },
            VoiceAgeGroup.TEEN: {
                VoiceGender.MALE: "zh_male_xiaozhi",
                VoiceGender.FEMALE: "zh_female_xiaoyu"
            },
            VoiceAgeGroup.YOUNG: {
                VoiceGender.MALE: "zh_male_haoran",
                VoiceGender.FEMALE: "zh_female_xiaoxiao"
            },
            VoiceAgeGroup.MIDDLE: {
                VoiceGender.MALE: "zh_male_weilun",
                VoiceGender.FEMALE: "zh_female_xiaobei"
            },
            VoiceAgeGroup.ELDER: {
                VoiceGender.MALE: "zh_male_laozhe",
                VoiceGender.FEMALE: "zh_female_xiaobei"  # 可能需要调整
            }
        }
        
        # 性格对声音特征的影响
        self.personality_effects = {
            VoicePersonality.CHEERFUL: {
                "pitch": 1.1,
                "speed": 1.2,
                "brightness": 0.8
            },
            VoicePersonality.SERIOUS: {
                "pitch": 0.9,
                "speed": 0.9,
                "warmth": 0.3
            },
            VoicePersonality.CALM: {
                "pitch": 1.0,
                "speed": 0.9,
                "warmth": 0.6
            },
            VoicePersonality.ANXIOUS: {
                "pitch": 1.1,
                "speed": 1.3,
                "tremor": 0.3
            },
            VoicePersonality.CONFIDENT: {
                "pitch": 0.95,
                "speed": 1.0,
                "clarity": 0.9
            },
            VoicePersonality.SHY: {
                "pitch": 0.9,
                "speed": 0.8,
                "volume": 0.8
            },
            VoicePersonality.MISCHIEVOUS: {
                "pitch": 1.05,
                "speed": 1.1,
                "brightness": 0.7
            },
            VoicePersonality.NOBLE: {
                "pitch": 1.0,
                "speed": 0.8,
                "clarity": 0.9
            },
            VoicePersonality.ROUGH: {
                "pitch": 0.8,
                "raspiness": 0.4,
                "warmth": 0.3
            },
            VoicePersonality.GENTLE: {
                "pitch": 1.0,
                "speed": 0.9,
                "warmth": 0.8
            }
        }
        
        # 原型对声音特征的影响
        self.archetype_effects = {
            VoiceArchetype.HERO: {
                "pitch": 1.0,
                "speed": 1.0,
                "clarity": 0.9,
                "brightness": 0.7
            },
            VoiceArchetype.VILLAIN: {
                "pitch": 0.9,
                "speed": 0.9,
                "raspiness": 0.3,
                "warmth": 0.2
            },
            VoiceArchetype.MENTOR: {
                "pitch": 0.95,
                "speed": 0.8,
                "warmth": 0.7,
                "clarity": 0.9
            },
            VoiceArchetype.SIDEKICK: {
                "pitch": 1.05,
                "speed": 1.1,
                "brightness": 0.8
            },
            VoiceArchetype.LOVE_INTEREST: {
                "pitch": 1.0,
                "speed": 0.9,
                "warmth": 0.8,
                "brightness": 0.6
            },
            VoiceArchetype.COMIC_RELIEF: {
                "pitch": 1.1,
                "speed": 1.2,
                "brightness": 0.9
            },
            VoiceArchetype.MYSTERY: {
                "pitch": 0.9,
                "speed": 0.8,
                "volume": 0.8,
                "warmth": 0.3
            },
            VoiceArchetype.MONSTER: {
                "pitch": 0.7,
                "raspiness": 0.6,
                "nasality": 0.3,
                "volume": 1.2
            },
            VoiceArchetype.ROYALTY: {
                "pitch": 1.0,
                "speed": 0.8,
                "clarity": 0.9,
                "warmth": 0.5
            },
            VoiceArchetype.COMMONER: {
                "pitch": 1.0,
                "speed": 1.0,
                "raspiness": 0.1,
                "warmth": 0.6
            }
        }
    
    def create_voice_profile(
        self,
        character_name: str,
        age_group: VoiceAgeGroup,
        gender: VoiceGender,
        personality: VoicePersonality,
        archetype: VoiceArchetype,
        base_voice_model: Optional[str] = None,
        generate_samples: bool = True
    ) -> Optional[VoiceProfile]:
        """
        创建声音配置
        
        Args:
            character_name: 角色名
            age_group: 年龄组
            gender: 性别
            personality: 性格
            archetype: 原型
            base_voice_model: 基础声音模型
            generate_samples: 是否生成样本音频
            
        Returns:
            声音配置对象
        """
        logger.info(f"创建声音配置: {character_name}")
        
        try:
            # 生成配置ID
            profile_id = self._generate_profile_id(character_name, age_group, gender)
            
            # 获取基础声音模型
            if not base_voice_model:
                base_voice_model = self._get_default_voice_model(age_group, gender)
            
            # 创建初始声音特征
            vocal_characteristics = self._create_vocal_characteristics(
                age_group, gender, personality, archetype
            )
            
            # 创建情感设置
            emotion_settings = self._create_emotion_settings(
                personality, archetype, vocal_characteristics
            )
            
            # 创建声音配置
            profile = VoiceProfile(
                profile_id=profile_id,
                character_name=character_name,
                base_voice_model=base_voice_model,
                age_group=age_group,
                gender=gender,
                personality=personality,
                archetype=archetype,
                vocal_characteristics=vocal_characteristics,
                emotion_settings=emotion_settings,
                metadata={
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "version": "1.0"
                }
            )
            
            # 生成样本音频
            if generate_samples:
                sample_files = self._generate_voice_samples(profile)
                profile.sample_audio_files = sample_files
            
            # 保存配置
            profile_file = os.path.join(self.profiles_dir, f"{profile_id}_profile.json")
            profile.save(profile_file)
            
            logger.info(f"声音配置创建完成: {profile_id}")
            return profile
            
        except Exception as e:
            logger.error(f"创建声音配置异常: {e}")
            return None
    
    def get_voice_profile(self, profile_id: str) -> Optional[VoiceProfile]:
        """
        获取声音配置
        
        Args:
            profile_id: 配置ID
            
        Returns:
            声音配置文件
        """
        try:
            # 尝试新的命名格式
            file_path = os.path.join(self.profiles_dir, f"{profile_id}_profile.json")
            if os.path.exists(file_path):
                return VoiceProfile.load(file_path)
            
            # 兼容旧的命名格式
            old_file_path = os.path.join(self.profiles_dir, f"{profile_id}.json")
            if os.path.exists(old_file_path):
                return VoiceProfile.load(old_file_path)
            
            logger.error(f"声音配置文件不存在: {file_path}")
            return None
        except Exception as e:
            logger.error(f"获取声音配置失败: {e}")
            return None
    
    def list_voice_profiles(self) -> List[VoiceProfile]:
        """
        列出所有声音配置
        
        Returns:
            声音配置列表
        """
        profiles = []
        
        try:
            for file in os.listdir(self.profiles_dir):
                if file.endswith('.json'):
                    file_path = os.path.join(self.profiles_dir, file)
                    profile = VoiceProfile.load(file_path)
                    if profile:
                        profiles.append(profile)
        except Exception as e:
            logger.error(f"列出声音配置失败: {e}")
        
        return profiles
    
    def update_voice_profile(
        self,
        profile_id: str,
        **kwargs
    ) -> Optional[VoiceProfile]:
        """
        更新声音配置
        
        Args:
            profile_id: 配置ID
            **kwargs: 要更新的参数
            
        Returns:
            更新后的声音配置
        """
        logger.info(f"更新声音配置: {profile_id}")
        
        try:
            # 获取现有配置
            profile = self.get_voice_profile(profile_id)
            if not profile:
                return None
            
            # 更新参数
            for key, value in kwargs.items():
                if hasattr(profile, key):
                    setattr(profile, key, value)
            
            # 更新元数据
            if profile.metadata:
                profile.metadata["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            else:
                profile.metadata = {
                    "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
            
            # 保存更新后的配置
            save_path = os.path.join(self.profiles_dir, f"{profile_id}_profile.json")
            if profile.save(save_path):
                logger.info(f"声音配置已更新: {save_path}")
                return profile
            else:
                logger.error("保存声音配置失败")
                return None
                
        except Exception as e:
            logger.error(f"更新声音配置失败: {e}")
            return None
    
    def delete_voice_profile(self, profile_id: str) -> bool:
        """
        删除声音配置
        
        Args:
            profile_id: 配置ID
            
        Returns:
            是否删除成功
        """
        logger.info(f"删除声音配置: {profile_id}")
        
        try:
            # 尝试新的命名格式
            file_path = os.path.join(self.profiles_dir, f"{profile_id}_profile.json")
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"声音配置已删除: {file_path}")
                return True
            
            # 兼容旧的命名格式
            old_file_path = os.path.join(self.profiles_dir, f"{profile_id}.json")
            if os.path.exists(old_file_path):
                os.remove(old_file_path)
                logger.info(f"声音配置已删除: {old_file_path}")
                return True
            
            logger.error(f"声音配置文件不存在: {file_path}")
            return False
        except Exception as e:
            logger.error(f"删除声音配置失败: {e}")
            return False
    
    def test_voice_profile(
        self,
        profile: VoiceProfile,
        test_text: str = "您好，这是一个声音测试。",
        emotion: str = "neutral"
    ) -> Optional[str]:
        """
        测试声音配置
        
        Args:
            profile: 声音配置
            test_text: 测试文本
            emotion: 情感
            
        Returns:
            生成的音频路径
        """
        logger.info(f"测试声音配置: {profile.character_name}")
        
        try:
            # 获取情感设置
            emotion_settings = profile.emotion_settings.get(emotion, {})
            
            # 合并基础特征和情感设置
            pitch = emotion_settings.get("pitch", profile.vocal_characteristics.get("pitch", 1.0))
            speed = emotion_settings.get("speed", profile.vocal_characteristics.get("speed", 1.0))
            volume = emotion_settings.get("volume", profile.vocal_characteristics.get("volume", 1.0))
            
            # 生成测试音频
            audio_path = self.tts_client.text_to_speech(
                text=test_text,
                voice=profile.base_voice_model,
                emotion=VoiceEmotion(emotion) if emotion in [e.value for e in VoiceEmotion] else VoiceEmotion.NEUTRAL,
                speed=speed,
                pitch=pitch,
                volume=volume
            )
            
            if audio_path:
                # 保存样本音频
                sample_name = f"{profile.profile_id}_{emotion}_{int(time.time())}.mp3"
                sample_path = os.path.join(self.samples_dir, sample_name)
                import shutil
                shutil.copy2(audio_path, sample_path)
                
                # 更新配置的样本音频列表
                if sample_path not in profile.sample_audio_files:
                    profile.sample_audio_files.append(sample_path)
                    profile.save(os.path.join(self.profiles_dir, f"{profile.profile_id}.json"))
                
                logger.info(f"声音测试完成: {sample_path}")
                return sample_path
            else:
                logger.error("声音测试失败")
                return None
                
        except Exception as e:
            logger.error(f"测试声音配置失败: {e}")
            return None
    
    def generate_voice_for_character(
        self,
        character_name: str,
        character_description: str,
        age_group: VoiceAgeGroup,
        gender: VoiceGender,
        personality: VoicePersonality,
        archetype: VoiceArchetype
    ) -> Optional[VoiceProfile]:
        """
        为角色生成声音配置
        
        Args:
            character_name: 角色名称
            character_description: 角色描述
            age_group: 年龄组
            gender: 性别
            personality: 性格
            archetype: 原型
            
        Returns:
            声音配置文件
        """
        logger.info(f"为角色生成声音配置: {character_name}")
        
        try:
            # 选择基础声音模型
            base_voice_model = self._select_base_voice_model(gender, age_group)
            
            # 创建声音配置
            profile = self.create_voice_profile(
                character_name=character_name,
                base_voice_model=base_voice_model,
                age_group=age_group,
                gender=gender,
                personality=personality,
                archetype=archetype
            )
            
            if profile:
                # 更新元数据
                profile.metadata["character_description"] = character_description
                profile.save(os.path.join(self.profiles_dir, f"{profile.profile_id}.json"))
                
                logger.info(f"角色声音配置生成完成: {profile.profile_id}")
                return profile
            else:
                logger.error("生成角色声音配置失败")
                return None
                
        except Exception as e:
            logger.error(f"为角色生成声音配置失败: {e}")
            return None
    
    def _select_base_voice_model(self, gender: VoiceGender, age_group: VoiceAgeGroup) -> str:
        """
        选择基础声音模型
        
        Args:
            gender: 性别
            age_group: 年龄组
            
        Returns:
            声音模型ID
        """
        return self._get_default_voice_model(age_group, gender)
    
    def _get_default_vocal_characteristics(self) -> Dict[str, Any]:
        """
        获取默认声音特征
        
        Returns:
            默认声音特征
        """
        return {
            key: char_config["default"]
            for key, char_config in self.vocal_characteristics_config.items()
        }
    
    def _get_default_emotion_settings(self) -> Dict[str, Dict[str, float]]:
        """
        获取默认情感设置
        
        Returns:
            默认情感设置
        """
        return self.emotion_config.copy()
    
    def get_vocal_characteristics_config(self) -> Dict[str, Dict[str, Any]]:
        """
        获取声音特征配置
        
        Returns:
            声音特征配置
        """
        return self.vocal_characteristics_config
    
    def get_emotion_config(self) -> Dict[str, Dict[str, Any]]:
        """
        获取情感配置
        
        Returns:
            情感配置
        """
        return self.emotion_config
    
    def get_archetype_presets(self) -> Dict[VoiceArchetype, Dict[str, Any]]:
        """
        获取原型预设
        
        Returns:
            原型预设
        """
        return self.archetype_effects
    
    def _generate_profile_id(
        self,
        character_name: str,
        age_group: VoiceAgeGroup,
        gender: VoiceGender
    ) -> str:
        """生成配置ID"""
        import re
        
        # 清理角色名
        clean_name = re.sub(r'[^\w]', '_', character_name)
        
        # 生成哈希
        hash_input = f"{clean_name}_{age_group.value}_{gender.value}_{int(time.time())}"
        hash_obj = hashlib.md5(hash_input.encode())
        hash_hex = hash_obj.hexdigest()[:8]
        
        return f"{clean_name}_{hash_hex}"
    
    def _get_default_voice_model(
        self,
        age_group: VoiceAgeGroup,
        gender: VoiceGender
    ) -> str:
        """获取默认声音模型"""
        if age_group in self.default_voice_mapping:
            age_mapping = self.default_voice_mapping[age_group]
            if gender in age_mapping:
                return age_mapping[gender]
        
        # 默认返回青年男性声音
        return "zh_male_haoran"
    
    def _create_vocal_characteristics(
        self,
        age_group: VoiceAgeGroup,
        gender: VoiceGender,
        personality: VoicePersonality,
        archetype: VoiceArchetype
    ) -> Dict[str, Any]:
        """创建声音特征"""
        # 从默认值开始
        characteristics = {}
        
        for char_name, config in self.vocal_characteristics_config.items():
            characteristics[char_name] = config["default"]
        
        # 根据年龄组调整
        age_adjustments = self._get_age_adjustments(age_group)
        for key, value in age_adjustments.items():
            if key in characteristics:
                characteristics[key] *= value
        
        # 根据性别调整
        gender_adjustments = self._get_gender_adjustments(gender)
        for key, value in gender_adjustments.items():
            if key in characteristics:
                characteristics[key] *= value
        
        # 根据性格调整
        if personality in self.personality_effects:
            personality_effects = self.personality_effects[personality]
            for key, value in personality_effects.items():
                if key in characteristics:
                    characteristics[key] *= value
        
        # 根据原型调整
        if archetype in self.archetype_effects:
            archetype_effects = self.archetype_effects[archetype]
            for key, value in archetype_effects.items():
                if key in characteristics:
                    characteristics[key] *= value
        
        # 确保值在有效范围内
        for char_name, config in self.vocal_characteristics_config.items():
            if char_name in characteristics:
                min_val = config["min"]
                max_val = config["max"]
                characteristics[char_name] = max(min_val, min(max_val, characteristics[char_name]))
        
        return characteristics
    
    def _get_age_adjustments(self, age_group: VoiceAgeGroup) -> Dict[str, float]:
        """获取年龄调整系数"""
        adjustments = {}
        
        if age_group == VoiceAgeGroup.CHILD:
            adjustments = {
                "pitch": 1.3,
                "speed": 1.1,
                "brightness": 0.9
            }
        elif age_group == VoiceAgeGroup.TEEN:
            adjustments = {
                "pitch": 1.2,
                "speed": 1.1,
                "brightness": 0.8
            }
        elif age_group == VoiceAgeGroup.YOUNG:
            adjustments = {
                "pitch": 1.0,
                "speed": 1.0,
                "clarity": 0.9
            }
        elif age_group == VoiceAgeGroup.MIDDLE:
            adjustments = {
                "pitch": 0.9,
                "speed": 0.95,
                "warmth": 0.7
            }
        elif age_group == VoiceAgeGroup.ELDER:
            adjustments = {
                "pitch": 0.8,
                "speed": 0.9,
                "raspiness": 0.3,
                "tremor": 0.2
            }
        
        return adjustments
    
    def _get_gender_adjustments(self, gender: VoiceGender) -> Dict[str, float]:
        """获取性别调整系数"""
        adjustments = {}
        
        if gender == VoiceGender.MALE:
            adjustments = {
                "pitch": 0.9,
                "warmth": 0.6
            }
        elif gender == VoiceGender.FEMALE:
            adjustments = {
                "pitch": 1.1,
                "brightness": 0.9
            }
        elif gender == VoiceGender.CHILD:
            adjustments = {
                "pitch": 1.3,
                "brightness": 1.0
            }
        elif gender == VoiceGender.ELDER:
            adjustments = {
                "pitch": 0.8,
                "raspiness": 0.4
            }
        
        return adjustments
    
    def _create_emotion_settings(
        self,
        personality: VoicePersonality,
        archetype: VoiceArchetype,
        base_characteristics: Dict[str, float]
    ) -> Dict[str, Dict[str, float]]:
        """创建情感设置"""
        emotion_settings = {}
        
        # 基础情感
        base_emotions = [
            VoiceEmotion.NEUTRAL,
            VoiceEmotion.HAPPY,
            VoiceEmotion.SAD,
            VoiceEmotion.ANGRY,
            VoiceEmotion.FEAR,
            VoiceEmotion.SURPRISE
        ]
        
        for emotion in base_emotions:
            settings = self._calculate_emotion_settings(
                emotion, personality, archetype, base_characteristics
            )
            emotion_settings[emotion.value] = settings
        
        return emotion_settings
    
    def _calculate_emotion_settings(
        self,
        emotion: VoiceEmotion,
        personality: VoicePersonality,
        archetype: VoiceArchetype,
        base_characteristics: Dict[str, float]
    ) -> Dict[str, float]:
        """计算情感设置"""
        # 基础情感效果
        emotion_effects = {
            VoiceEmotion.NEUTRAL: {
                "speed": 1.0,
                "pitch": 1.0,
                "volume": 1.0
            },
            VoiceEmotion.HAPPY: {
                "speed": 1.2,
                "pitch": 1.1,
                "volume": 1.1,
                "brightness": 1.2
            },
            VoiceEmotion.SAD: {
                "speed": 0.8,
                "pitch": 0.9,
                "volume": 0.9,
                "warmth": 0.7
            },
            VoiceEmotion.ANGRY: {
                "speed": 1.3,
                "pitch": 0.9,
                "volume": 1.3,
                "raspiness": 1.5
            },
            VoiceEmotion.FEAR: {
                "speed": 1.4,
                "pitch": 1.2,
                "volume": 0.7,
                "tremor": 1.5
            },
            VoiceEmotion.SURPRISE: {
                "speed": 1.1,
                "pitch": 1.3,
                "volume": 1.2
            }
        }
        
        # 获取基础效果
        if emotion not in emotion_effects:
            return {}
        
        effects = emotion_effects[emotion].copy()
        
        # 根据性格调整情感表达强度
        personality_intensity = self._get_personality_intensity(personality, emotion)
        for key in effects:
            if key != "speed":  # 语速调整特殊处理
                effects[key] = self._apply_intensity(effects[key], personality_intensity)
        
        # 根据原型调整
        archetype_adjustment = self._get_archetype_adjustment(archetype, emotion)
        for key, adjustment in archetype_adjustment.items():
            if key in effects:
                effects[key] *= adjustment
        
        return effects
    
    def _get_personality_intensity(
        self,
        personality: VoicePersonality,
        emotion: VoiceEmotion
    ) -> float:
        """获取性格对情感表达的强度影响"""
        # 性格的情感表达强度映射
        intensity_map = {
            VoicePersonality.CHEERFUL: {
                VoiceEmotion.HAPPY: 1.3,
                VoiceEmotion.SAD: 0.7,
                VoiceEmotion.ANGRY: 0.8
            },
            VoicePersonality.SERIOUS: {
                VoiceEmotion.HAPPY: 0.8,
                VoiceEmotion.SAD: 1.2,
                VoiceEmotion.ANGRY: 1.1
            },
            VoicePersonality.CALM: {
                VoiceEmotion.HAPPY: 0.9,
                VoiceEmotion.SAD: 0.9,
                VoiceEmotion.ANGRY: 0.9
            },
            VoicePersonality.ANXIOUS: {
                VoiceEmotion.FEAR: 1.4,
                VoiceEmotion.SURPRISE: 1.3
            },
            VoicePersonality.CONFIDENT: {
                VoiceEmotion.HAPPY: 1.0,
                VoiceEmotion.FEAR: 0.6
            },
            VoicePersonality.SHY: {
                VoiceEmotion.HAPPY: 0.8,
                VoiceEmotion.FEAR: 1.2
            }
        }
        
        if personality in intensity_map and emotion in intensity_map[personality]:
            return intensity_map[personality][emotion]
        
        return 1.0  # 默认强度
    
    def _apply_intensity(self, value: float, intensity: float) -> float:
        """应用强度调整"""
        if value >= 1.0:
            # 增强效果
            adjusted = 1.0 + (value - 1.0) * intensity
        else:
            # 减弱效果
            adjusted = 1.0 - (1.0 - value) * intensity
        
        return adjusted
    
    def _get_archetype_adjustment(
        self,
        archetype: VoiceArchetype,
        emotion: VoiceEmotion
    ) -> Dict[str, float]:
        """获取原型对情感表达的调整"""
        adjustments = {}
        
        if archetype == VoiceArchetype.VILLAIN:
            if emotion == VoiceEmotion.ANGRY:
                adjustments = {"raspiness": 1.3, "volume": 1.2}
            elif emotion == VoiceEmotion.HAPPY:
                adjustments = {"pitch": 0.9, "warmth": 0.7}
        
        elif archetype == VoiceArchetype.HERO:
            if emotion == VoiceEmotion.HAPPY:
                adjustments = {"brightness": 1.2, "volume": 1.1}
            elif emotion == VoiceEmotion.ANGRY:
                adjustments = {"clarity": 1.2, "volume": 1.2}
        
        elif archetype == VoiceArchetype.COMIC_RELIEF:
            if emotion == VoiceEmotion.HAPPY:
                adjustments = {"speed": 1.3, "pitch": 1.2}
            elif emotion == VoiceEmotion.SAD:
                adjustments = {"speed": 0.9, "pitch": 0.8}
        
        return adjustments
    
    def _generate_voice_samples(
        self,
        profile: VoiceProfile
    ) -> List[str]:
        """生成声音样本"""
        logger.info(f"为角色 {profile.character_name} 生成声音样本")
        
        sample_texts = [
            "你好，我叫{name}。",  # 自我介绍
            "今天天气真好。",      # 中性陈述
            "真是太棒了！",        # 高兴
            "我很难过。",          # 悲伤
            "我生气了！",          # 愤怒
            "这是什么？"           # 惊讶
        ]
        
        sample_files = []
        
        for i, text in enumerate(sample_texts):
            # 替换角色名
            sample_text = text.format(name=profile.character_name)
            
            # 确定情感
            emotion = VoiceEmotion.NEUTRAL
            if "好" in sample_text or "棒" in sample_text:
                emotion = VoiceEmotion.HAPPY
            elif "难过" in sample_text:
                emotion = VoiceEmotion.SAD
            elif "生气" in sample_text:
                emotion = VoiceEmotion.ANGRY
            elif "什么" in sample_text:
                emotion = VoiceEmotion.SURPRISE
            
            # 获取声音参数
            tts_params = self.get_tts_parameters(profile, emotion)
            
            # 生成样本文件名
            sample_name = f"{profile.profile_id}_sample_{i+1:02d}_{emotion.value}"
            sample_path = os.path.join(self.samples_dir, f"{sample_name}.mp3")
            
            # 生成语音
            audio_path = self.tts_client.text_to_speech(
                text=sample_text,
                voice_model=profile.base_voice_model,
                emotion=emotion,
                speed=tts_params["speed"],
                pitch=tts_params["pitch"],
                volume=tts_params["volume"],
                save_path=sample_path
            )
            
            if audio_path:
                sample_files.append(audio_path)
                
                # 保存样本元数据
                metadata = {
                    "profile_id": profile.profile_id,
                    "character_name": profile.character_name,
                    "sample_text": sample_text,
                    "emotion": emotion.value,
                    "tts_params": tts_params,
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                metadata_path = audio_path.replace(".mp3", "_metadata.json")
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            # 避免请求过快
            time.sleep(0.5)
        
        return sample_files
    
    def get_tts_parameters(
        self,
        profile: VoiceProfile,
        emotion: VoiceEmotion = VoiceEmotion.NEUTRAL
    ) -> Dict[str, float]:
        """
        获取TTS参数
        
        Args:
            profile: 声音配置
            emotion: 情感类型
            
        Returns:
            TTS参数
        """
        # 基础特征
        characteristics = profile.vocal_characteristics
        
        # 默认参数
        params = {
            "speed": characteristics.get("speed", 1.0),
            "pitch": characteristics.get("pitch", 1.0),
            "volume": characteristics.get("volume", 1.0)
        }
        
        # 应用情感调整
        emotion_key = emotion.value
        if emotion_key in profile.emotion_settings:
            emotion_settings = profile.emotion_settings[emotion_key]
            
            for key in ["speed", "pitch", "volume"]:
                if key in emotion_settings:
                    params[key] *= emotion_settings[key]
        
        # 确保参数在合理范围内
        params["speed"] = max(0.5, min(2.0, params["speed"]))
        params["pitch"] = max(0.5, min(2.0, params["pitch"]))
        params["volume"] = max(0.1, min(2.0, params["volume"]))
        
        return params
    
    def design_voice_for_character(
        self,
        character_info: Dict[str, Any]
    ) -> Optional[VoiceProfile]:
        """
        为角色设计声音
        
        Args:
            character_info: 角色信息
            
        Returns:
            声音配置
        """
        logger.info(f"为角色设计声音: {character_info.get('name', '未知角色')}")
        
        try:
            # 提取角色特征
            name = character_info.get("name", "未知角色")
            age = character_info.get("age", "20")
            gender_str = character_info.get("gender", "unknown")
            personality_str = character_info.get("personality", "")
            role = character_info.get("role", "")
            
            # 确定年龄组
            age_group = self._determine_age_group(age)
            
            # 确定性别
            gender = self._determine_gender(gender_str)
            
            # 确定性格
            personality = self._determine_personality(personality_str)
            
            # 确定原型
            archetype = self._determine_archetype(role, personality)
            
            # 创建声音配置
            profile = self.create_voice_profile(
                character_name=name,
                age_group=age_group,
                gender=gender,
                personality=personality,
                archetype=archetype
            )
            
            return profile
            
        except Exception as e:
            logger.error(f"为角色设计声音异常: {e}")
            return None
    
    def _determine_age_group(self, age: Any) -> VoiceAgeGroup:
        """确定年龄组"""
        try:
            if isinstance(age, str):
                # 提取数字
                import re
                numbers = re.findall(r'\d+', age)
                if numbers:
                    age_num = int(numbers[0])
                else:
                    age_num = 20
            elif isinstance(age, (int, float)):
                age_num = int(age)
            else:
                age_num = 20
            
            if age_num <= 12:
                return VoiceAgeGroup.CHILD
            elif age_num <= 19:
                return VoiceAgeGroup.TEEN
            elif age_num <= 35:
                return VoiceAgeGroup.YOUNG
            elif age_num <= 60:
                return VoiceAgeGroup.MIDDLE
            else:
                return VoiceAgeGroup.ELDER
                
        except:
            return VoiceAgeGroup.YOUNG  # 默认青年
    
    def _determine_gender(self, gender_str: str) -> VoiceGender:
        """确定性别"""
        gender_str = gender_str.lower()
        
        if "男" in gender_str or "male" in gender_str:
            return VoiceGender.MALE
        elif "女" in gender_str or "female" in gender_str:
            return VoiceGender.FEMALE
        elif "孩" in gender_str or "child" in gender_str:
            return VoiceGender.CHILD
        elif "老" in gender_str or "elder" in gender_str:
            return VoiceGender.ELDER
        else:
            return VoiceGender.MALE  # 默认男性
    
    def _determine_personality(self, personality_str: str) -> VoicePersonality:
        """确定性格"""
        personality_str = personality_str.lower()
        
        personality_mapping = {
            "开朗": VoicePersonality.CHEERFUL,
            "活泼": VoicePersonality.CHEERFUL,
            "cheerful": VoicePersonality.CHEERFUL,
            
            "严肃": VoicePersonality.SERIOUS,
            "认真": VoicePersonality.SERIOUS,
            "serious": VoicePersonality.SERIOUS,
            
            "冷静": VoicePersonality.CALM,
            "沉稳": VoicePersonality.CALM,
            "calm": VoicePersonality.CALM,
            
            "焦虑": VoicePersonality.ANXIOUS,
            "紧张": VoicePersonality.ANXIOUS,
            "anxious": VoicePersonality.ANXIOUS,
            
            "自信": VoicePersonality.CONFIDENT,
            "confident": VoicePersonality.CONFIDENT,
            
            "害羞": VoicePersonality.SHY,
            "内向": VoicePersonality.SHY,
            "shy": VoicePersonality.SHY,
            
            "调皮": VoicePersonality.MISCHIEVOUS,
            "捣蛋": VoicePersonality.MISCHIEVOUS,
            "mischievous": VoicePersonality.MISCHIEVOUS,
            
            "高贵": VoicePersonality.NOBLE,
            "优雅": VoicePersonality.NOBLE,
            "noble": VoicePersonality.NOBLE,
            
            "粗犷": VoicePersonality.ROUGH,
            "豪放": VoicePersonality.ROUGH,
            "rough": VoicePersonality.ROUGH,
            
            "温柔": VoicePersonality.GENTLE,
            "体贴": VoicePersonality.GENTLE,
            "gentle": VoicePersonality.GENTLE
        }
        
        for key, value in personality_mapping.items():
            if key in personality_str:
                return value
        
        return VoicePersonality.CALM  # 默认冷静
    
    def _determine_archetype(
        self,
        role: str,
        personality: VoicePersonality
    ) -> VoiceArchetype:
        """确定原型"""
        role = role.lower()
        
        archetype_mapping = {
            "主角": VoiceArchetype.HERO,
            "英雄": VoiceArchetype.HERO,
            "hero": VoiceArchetype.HERO,
            
            "反派": VoiceArchetype.VILLAIN,
            "恶人": VoiceArchetype.VILLAIN,
            "villain": VoiceArchetype.VILLAIN,
            
            "导师": VoiceArchetype.MENTOR,
            "师父": VoiceArchetype.MENTOR,
            "mentor": VoiceArchetype.MENTOR,
            
            "伙伴": VoiceArchetype.SIDEKICK,
            "朋友": VoiceArchetype.SIDEKICK,
            "sidekick": VoiceArchetype.SIDEKICK,
            
            "爱人": VoiceArchetype.LOVE_INTEREST,
            "情侣": VoiceArchetype.LOVE_INTEREST,
            "love": VoiceArchetype.LOVE_INTEREST,
            
            "喜剧": VoiceArchetype.COMIC_RELIEF,
            "搞笑": VoiceArchetype.COMIC_RELIEF,
            "comic": VoiceArchetype.COMIC_RELIEF,
            
            "神秘": VoiceArchetype.MYSTERY,
            "神秘人": VoiceArchetype.MYSTERY,
            "mystery": VoiceArchetype.MYSTERY,
            
            "怪物": VoiceArchetype.MONSTER,
            "妖兽": VoiceArchetype.MONSTER,
            "monster": VoiceArchetype.MONSTER,
            
            "皇室": VoiceArchetype.ROYALTY,
            "贵族": VoiceArchetype.ROYALTY,
            "royalty": VoiceArchetype.ROYALTY,
            
            "平民": VoiceArchetype.COMMONER,
            "百姓": VoiceArchetype.COMMONER,
            "commoner": VoiceArchetype.COMMONER
        }
        
        for key, value in archetype_mapping.items():
            if key in role:
                return value
        
        # 根据性格推断
        if personality == VoicePersonality.COMIC_RELIEF:
            return VoiceArchetype.COMIC_RELIEF
        elif personality == VoicePersonality.NOBLE:
            return VoiceArchetype.ROYALTY
        elif personality == VoicePersonality.ROUGH:
            return VoiceArchetype.COMMONER
        
        return VoiceArchetype.COMMONER  # 默认平民
    

    
    def compare_profiles(
        self,
        profile1: VoiceProfile,
        profile2: VoiceProfile
    ) -> Dict[str, Any]:
        """
        比较两个声音配置
        
        Args:
            profile1: 配置1
            profile2: 配置2
            
        Returns:
            比较结果
        """
        try:
            differences = {
                "basic_info": {},
                "vocal_characteristics": {},
                "emotion_settings": {}
            }
            
            # 比较基本信息
            basic_fields = ["character_name", "base_voice_model", "age_group", "gender", "personality", "archetype"]
            for field in basic_fields:
                val1 = getattr(profile1, field)
                val2 = getattr(profile2, field)
                
                if isinstance(val1, Enum):
                    val1 = val1.value
                if isinstance(val2, Enum):
                    val2 = val2.value
                
                if val1 != val2:
                    differences["basic_info"][field] = {
                        "profile1": val1,
                        "profile2": val2
                    }
            
            # 比较声音特征
            for char_name in self.vocal_characteristics_config:
                val1 = profile1.vocal_characteristics.get(char_name, 0)
                val2 = profile2.vocal_characteristics.get(char_name, 0)
                
                if abs(val1 - val2) > 0.01:  # 差异超过1%
                    differences["vocal_characteristics"][char_name] = {
                        "profile1": val1,
                        "profile2": val2,
                        "difference": val2 - val1
                    }
            
            # 比较情感设置
            all_emotions = set(profile1.emotion_settings.keys()) | set(profile2.emotion_settings.keys())
            for emotion in all_emotions:
                settings1 = profile1.emotion_settings.get(emotion, {})
                settings2 = profile2.emotion_settings.get(emotion, {})
                
                for param in ["speed", "pitch", "volume"]:
                    val1 = settings1.get(param, 1.0)
                    val2 = settings2.get(param, 1.0)
                    
                    if abs(val1 - val2) > 0.01:
                        if emotion not in differences["emotion_settings"]:
                            differences["emotion_settings"][emotion] = {}
                        
                        differences["emotion_settings"][emotion][param] = {
                            "profile1": val1,
                            "profile2": val2,
                            "difference": val2 - val1
                        }
            
            return differences
            
        except Exception as e:
            logger.error(f"比较声音配置异常: {e}")
            return {"error": str(e)}
    
    def export_profile_config(
        self,
        profile: VoiceProfile,
        format: str = "json"
    ) -> Optional[str]:
        """
        导出声音配置
        
        Args:
            profile: 声音配置
            format: 导出格式
            
        Returns:
            导出的配置字符串
        """
        try:
            if format == "json":
                return json.dumps(profile.to_dict(), ensure_ascii=False, indent=2)
            elif format == "yaml":
                import yaml
                return yaml.dump(profile.to_dict(), allow_unicode=True, sort_keys=False)
            else:
                logger.error(f"不支持的格式: {format}")
                return None
                
        except Exception as e:
            logger.error(f"导出声音配置异常: {e}")
            return None
    
    def import_profile_config(
        self,
        config_str: str,
        format: str = "json"
    ) -> Optional[VoiceProfile]:
        """
        导入声音配置
        
        Args:
            config_str: 配置字符串
            format: 配置格式
            
        Returns:
            导入的声音配置
        """
        try:
            if format == "json":
                data = json.loads(config_str)
            elif format == "yaml":
                import yaml
                data = yaml.safe_load(config_str)
            else:
                logger.error(f"不支持的格式: {format}")
                return None
            
            # 检查必需字段
            required_fields = ["profile_id", "character_name", "base_voice_model"]
            for field in required_fields:
                if field not in data:
                    logger.error(f"缺少必需字段: {field}")
                    return None
            
            # 转换枚举类型
            if "age_group" in data:
                data["age_group"] = VoiceAgeGroup(data["age_group"])
            if "gender" in data:
                data["gender"] = VoiceGender(data["gender"])
            if "personality" in data:
                data["personality"] = VoicePersonality(data["personality"])
            if "archetype" in data:
                data["archetype"] = VoiceArchetype(data["archetype"])
            
            profile = VoiceProfile(**data)
            
            # 保存到文件
            profile_file = os.path.join(self.profiles_dir, f"{profile.profile_id}_profile.json")
            profile.save(profile_file)
            
            return profile
            
        except Exception as e:
            logger.error(f"导入声音配置异常: {e}")
            return None
    

    
    def get_profile_statistics(self) -> Dict[str, Any]:
        """获取声音配置统计"""
        profiles = self.list_profiles()
        
        if not profiles:
            return {"total_profiles": 0}
        
        # 统计年龄组分布
        age_group_dist = {}
        gender_dist = {}
        personality_dist = {}
        archetype_dist = {}
        
        for profile in profiles:
            age_group = profile.age_group.value
            gender = profile.gender.value
            personality = profile.personality.value
            archetype = profile.archetype.value
            
            age_group_dist[age_group] = age_group_dist.get(age_group, 0) + 1
            gender_dist[gender] = gender_dist.get(gender, 0) + 1
            personality_dist[personality] = personality_dist.get(personality, 0) + 1
            archetype_dist[archetype] = archetype_dist.get(archetype, 0) + 1
        
        return {
            "total_profiles": len(profiles),
            "age_group_distribution": age_group_dist,
            "gender_distribution": gender_dist,
            "personality_distribution": personality_dist,
            "archetype_distribution": archetype_dist,
            "sample_audio_count": sum(len(p.sample_audio_files) for p in profiles),
            "latest_profiles": [
                {
                    "profile_id": p.profile_id,
                    "character_name": p.character_name,
                    "age_group": p.age_group.value,
                    "gender": p.gender.value,
                    "created_at": p.metadata.get("created_at", "unknown")
                }
                for p in profiles[-5:]
            ]
        }
    
    def find_similar_profiles(
        self,
        profile: VoiceProfile,
        max_results: int = 5
    ) -> List[Tuple[VoiceProfile, float]]:
        """
        查找相似的声音配置
        
        Args:
            profile: 参考配置
            max_results: 最大结果数
            
        Returns:
            (声音配置, 相似度) 列表
        """
        try:
            all_profiles = self.list_profiles()
            
            # 排除自身
            other_profiles = [p for p in all_profiles if p.profile_id != profile.profile_id]
            
            if not other_profiles:
                return []
            
            # 计算相似度
            similarities = []
            for other_profile in other_profiles:
                similarity = self._calculate_profile_similarity(profile, other_profile)
                similarities.append((other_profile, similarity))
            
            # 按相似度排序
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            return similarities[:max_results]
            
        except Exception as e:
            logger.error(f"查找相似配置异常: {e}")
            return []
    
    def _calculate_profile_similarity(
        self,
        profile1: VoiceProfile,
        profile2: VoiceProfile
    ) -> float:
        """计算配置相似度"""
        similarity_score = 0.0
        total_weight = 0.0
        
        # 1. 基本特征相似度 (权重: 0.3)
        basic_similarity = 0.0
        basic_fields = ["age_group", "gender", "personality", "archetype"]
        
        for field in basic_fields:
            val1 = getattr(profile1, field)
            val2 = getattr(profile2, field)
            
            if val1 == val2:
                basic_similarity += 1.0
        
        basic_similarity = basic_similarity / len(basic_fields)
        similarity_score += basic_similarity * 0.3
        total_weight += 0.3
        
        # 2. 声音特征相似度 (权重: 0.4)
        vocal_similarity = 0.0
        char_count = 0
        
        for char_name in self.vocal_characteristics_config:
            if char_name in profile1.vocal_characteristics and char_name in profile2.vocal_characteristics:
                val1 = profile1.vocal_characteristics[char_name]
                val2 = profile2.vocal_characteristics[char_name]
                
                # 计算差异 (0-1之间，1表示完全相同)
                diff = 1.0 - abs(val1 - val2) / (self.vocal_characteristics_config[char_name]["max"] -
                                                self.vocal_characteristics_config[char_name]["min"])
                vocal_similarity += max(0, diff)  # 确保非负
                char_count += 1
        
        if char_count > 0:
            vocal_similarity = vocal_similarity / char_count
            similarity_score += vocal_similarity * 0.4
            total_weight += 0.4
        
        # 3. 情感设置相似度 (权重: 0.3)
        emotion_similarity = 0.0
        emotion_count = 0
        
        all_emotions = set(profile1.emotion_settings.keys()) | set(profile2.emotion_settings.keys())
        for emotion in all_emotions:
            settings1 = profile1.emotion_settings.get(emotion, {})
            settings2 = profile2.emotion_settings.get(emotion, {})
            
            param_similarity = 0.0
            param_count = 0
            
            for param in ["speed", "pitch", "volume"]:
                val1 = settings1.get(param, 1.0)
                val2 = settings2.get(param, 1.0)
                
                # 计算差异
                diff = 1.0 - abs(val1 - val2)  # 参数范围通常为0.5-2.0
                param_similarity += max(0, diff)
                param_count += 1
            
            if param_count > 0:
                emotion_similarity += param_similarity / param_count
                emotion_count += 1
        
        if emotion_count > 0:
            emotion_similarity = emotion_similarity / emotion_count
            similarity_score += emotion_similarity * 0.3
            total_weight += 0.3
        
        # 计算最终相似度
        if total_weight > 0:
            final_similarity = similarity_score / total_weight
        else:
            final_similarity = 0.0
        
        return max(0.0, min(1.0, final_similarity))
    
    def batch_design_voices(
        self,
        characters: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        批量设计角色声音
        
        Args:
            characters: 角色信息列表
            
        Returns:
            设计结果列表
        """
        logger.info(f"批量设计角色声音: {len(characters)} 个角色")
        
        results = []
        
        for i, character_info in enumerate(characters):
            try:
                profile = self.design_voice_for_character(character_info)
                
                result = {
                    "character_name": character_info.get("name", "未知角色"),
                    "success": profile is not None,
                    "profile": profile.to_dict() if profile else None,
                    "index": i + 1
                }
                
                results.append(result)
                
            except Exception as e:
                logger.error(f"设计角色声音异常: {e}")
                results.append({
                    "character_name": character_info.get("name", "未知角色"),
                    "success": False,
                    "error": str(e),
                    "index": i + 1
                })
        
        return results
