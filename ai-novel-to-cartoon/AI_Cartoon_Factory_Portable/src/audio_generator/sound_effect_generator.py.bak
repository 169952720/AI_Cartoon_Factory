#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音效生成器
负责生成各种音效
"""

import os
import json
import time
import logging
import subprocess
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, asdict
from enum import Enum

from config import config
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)


class SoundEffectType(Enum):
    """音效类型"""
    # 环境音效
    AMBIENCE = "ambience"          # 环境音
    WIND = "wind"                # 风声
    RAIN = "rain"                # 雨声
    THUNDER = "thunder"          # 雷声
    FIRE = "fire"                # 火焰声
    WATER = "water"              # 水声
    
    # 动作音效
    FOOTSTEP = "footstep"        # 脚步声
    DOOR_OPEN = "door_open"      # 开门声
    DOOR_CLOSE = "door_close"    # 关门声
    GLASS_BREAK = "glass_break"  # 玻璃破碎声
    EXPLOSION = "explosion"      # 爆炸声
    GUNSHOT = "gunshot"          # 枪声
    
    # 角色音效
    LAUGH = "laugh"              # 笑声
    CRY = "cry"                  # 哭声
    SCREAM = "scream"            # 尖叫声
    BREATH = "breath"            # 呼吸声
    GRUNT = "grunt"              # 咕哝声
    
    # 机械音效
    ENGINE = "engine"            # 引擎声
    HORN = "horn"                # 喇叭声
    SIREN = "siren"              # 警笛声
    COMPUTER = "computer"        # 电脑声
    
    # 其他
    BELL = "bell"                # 铃声
    CLOCK = "clock"              # 时钟声
    ALARM = "alarm"              # 警报声
    NOTIFICATION = "notification"  # 通知声


@dataclass
class SoundEffect:
    """音效"""
    effect_id: str  # 音效ID
    name: str  # 音效名称
    type: SoundEffectType  # 音效类型
    description: str  # 描述
    duration: float  # 时长
    file_path: str  # 文件路径
    metadata: Dict[str, Any] = None  # 元数据
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['type'] = self.type.value
        return data
    
    def save(self, filepath: str) -> bool:
        """保存到文件"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存音效失败: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['SoundEffect']:
        """从文件加载"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            data['type'] = SoundEffectType(data['type'])
            return cls(**data)
        except Exception as e:
            logger.error(f"加载音效失败: {e}")
            return None


class SoundEffectGenerator:
    """音效生成器"""
    
    def __init__(self):
        """初始化音效生成器"""
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        self.effects_dir = os.path.join(config.ASSETS_DIR, "audio", "sound_effects")
        os.makedirs(self.effects_dir, exist_ok=True)
        
        # 检查FFmpeg是否可用
        self.ffmpeg_available = self._check_ffmpeg()
        
        # 音效配置
        self.effect_configs = {
            SoundEffectType.WIND: {
                "description": "风声",
                "duration": 5.0,
                "frequency": 100,
                "modulation": 0.5
            },
            SoundEffectType.RAIN: {
                "description": "雨声",
                "duration": 10.0,
                "intensity": 0.7
            },
            SoundEffectType.THUNDER: {
                "description": "雷声",
                "duration": 3.0,
                "intensity": 1.0
            },
            SoundEffectType.FIRE: {
                "description": "火焰声",
                "duration": 8.0,
                "intensity": 0.8
            },
            SoundEffectType.WATER: {
                "description": "水声",
                "duration": 6.0,
                "flow_rate": 0.6
            },
            SoundEffectType.FOOTSTEP: {
                "description": "脚步声",
                "duration": 1.0,
                "surface": "concrete"
            },
            SoundEffectType.DOOR_OPEN: {
                "description": "开门声",
                "duration": 2.0,
                "type": "wood"
            },
            SoundEffectType.DOOR_CLOSE: {
                "description": "关门声",
                "duration": 1.5,
                "type": "wood"
            },
            SoundEffectType.GLASS_BREAK: {
                "description": "玻璃破碎声",
                "duration": 1.0,
                "intensity": 0.9
            },
            SoundEffectType.EXPLOSION: {
                "description": "爆炸声",
                "duration": 3.0,
                "intensity": 1.0
            },
            SoundEffectType.GUNSHOT: {
                "description": "枪声",
                "duration": 1.0,
                "type": "pistol"
            },
            SoundEffectType.LAUGH: {
                "description": "笑声",
                "duration": 2.0,
                "type": "happy"
            },
            SoundEffectType.CRY: {
                "description": "哭声",
                "duration": 3.0,
                "intensity": 0.8
            },
            SoundEffectType.SCREAM: {
                "description": "尖叫声",
                "duration": 2.0,
                "intensity": 1.0
            },
            SoundEffectType.BREATH: {
                "description": "呼吸声",
                "duration": 4.0,
                "type": "normal"
            },
            SoundEffectType.GRUNT: {
                "description": "咕哝声",
                "duration": 1.0,
                "type": "effort"
            },
            SoundEffectType.ENGINE: {
                "description": "引擎声",
                "duration": 10.0,
                "type": "car"
            },
            SoundEffectType.HORN: {
                "description": "喇叭声",
                "duration": 2.0,
                "type": "car"
            },
            SoundEffectType.SIREN: {
                "description": "警笛声",
                "duration": 8.0,
                "type": "police"
            },
            SoundEffectType.COMPUTER: {
                "description": "电脑声",
                "duration": 5.0,
                "type": "keyboard"
            },
            SoundEffectType.BELL: {
                "description": "铃声",
                "duration": 2.0,
                "type": "school"
            },
            SoundEffectType.CLOCK: {
                "description": "时钟声",
                "duration": 6.0,
                "type": "ticktock"
            },
            SoundEffectType.ALARM: {
                "description": "警报声",
                "duration": 5.0,
                "type": "smoke"
            },
            SoundEffectType.NOTIFICATION: {
                "description": "通知声",
                "duration": 1.0,
                "type": "message"
            }
        }
    
    def _check_ffmpeg(self) -> bool:
        """检查FFmpeg是否可用"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except FileNotFoundError:
            logger.warning("FFmpeg未找到，部分功能将不可用")
            return False
        except Exception as e:
            logger.error(f"检查FFmpeg失败: {e}")
            return False
    
    def generate_sound_effect(
        self,
        effect_type: SoundEffectType,
        duration: Optional[float] = None,
        output_path: Optional[str] = None,
        **kwargs
    ) -> Optional[SoundEffect]:
        """
        生成音效
        
        Args:
            effect_type: 音效类型
            duration: 时长
            output_path: 输出路径
            **kwargs: 其他参数
            
        Returns:
            音效对象
        """
        logger.info(f"生成音效: {effect_type.value}")
        
        try:
            # 获取音效配置
            if effect_type not in self.effect_configs:
                logger.error(f"不支持的音效类型: {effect_type.value}")
                return None
            
            config = self.effect_configs[effect_type]
            
            # 使用配置的时长或指定的时长
            if duration is None:
                duration = config["duration"]
            
            # 生成输出路径
            if not output_path:
                timestamp = int(time.time())
                filename = f"{effect_type.value}_{timestamp}.wav"
                output_path = os.path.join(self.effects_dir, filename)
            
            # 生成音效
            generated_path = self._generate_effect(effect_type, duration, output_path, **kwargs)
            
            if not generated_path or not os.path.exists(generated_path):
                logger.error("音效生成失败")
                return None
            
            # 生成音效ID
            effect_id = f"effect_{effect_type.value}_{int(time.time())}"
            
            # 创建音效对象
            sound_effect = SoundEffect(
                effect_id=effect_id,
                name=effect_type.value,
                type=effect_type,
                description=config["description"],
                duration=duration,
                file_path=generated_path,
                metadata={
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "params": kwargs,
                    "config": config
                }
            )
            
            # 保存音效信息
            info_file = output_path.replace('.wav', '.json')
            sound_effect.save(info_file)
            
            logger.info(f"音效生成完成: {generated_path}")
            return sound_effect
            
        except Exception as e:
            logger.error(f"生成音效失败: {e}")
            return None
    
    def _generate_effect(
        self,
        effect_type: SoundEffectType,
        duration: float,
        output_path: str,
        **kwargs
    ) -> Optional[str]:
        """
        生成音效实现
        
        Args:
            effect_type: 音效类型
            duration: 时长
            output_path: 输出路径
            **kwargs: 其他参数
            
        Returns:
            生成的音效路径
        """
        try:
            if not self.ffmpeg_available:
                logger.error("FFmpeg不可用，无法生成音效")
                return None
            
            # 这里使用FFmpeg生成音效
            # 实际项目中可能需要更复杂的音效生成逻辑
            
            # 构建FFmpeg命令
            cmd = ["ffmpeg", "-y", "-f", "lavfi"]
            
            # 根据音效类型生成不同的音频
            if effect_type == SoundEffectType.WIND:
                # 生成风声
                frequency = kwargs.get("frequency", 100)
                modulation = kwargs.get("modulation", 0.5)
                cmd.extend(["-i", f"sine=frequency={frequency}:duration={duration}:sample_rate=44100", "-filter", f"tremolo=f={modulation}:depth=0.5,volume=0.5"])
            elif effect_type == SoundEffectType.RAIN:
                # 生成雨声
                intensity = kwargs.get("intensity", 0.7)
                cmd.extend(["-i", f"noise=c=white:r=44100:d={duration}", "-filter", f"lowpass=f=2000,volume={intensity}"])
            elif effect_type == SoundEffectType.THUNDER:
                # 生成雷声
                intensity = kwargs.get("intensity", 1.0)
                cmd.extend(["-i", f"noise=c=brown:r=44100:d={duration}", "-filter", f"lowpass=f=1000,volume={intensity}"])
            else:
                # 默认生成噪音
                cmd.extend(["-i", f"noise=c=white:r=44100:d={duration}", "-filter", "volume=0.5"])
            
            # 设置输出
            cmd.extend(["-c:a", "pcm_s16le", output_path])
            
            logger.debug(f"执行FFmpeg命令: {' '.join(cmd)}")
            
            # 执行命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                logger.error(f"FFmpeg生成音效失败: {result.stderr}")
                return None
            
            return output_path
            
        except Exception as e:
            logger.error(f"生成音效失败: {e}")
            return None
    
    def get_sound_effect(self, effect_id: str) -> Optional[SoundEffect]:
        """
        获取音效
        
        Args:
            effect_id: 音效ID
            
        Returns:
            音效对象
        """
        try:
            # 查找音效文件
            for file in os.listdir(self.effects_dir):
                if file.endswith('.json'):
                    file_path = os.path.join(self.effects_dir, file)
                    effect = SoundEffect.load(file_path)
                    if effect and effect.effect_id == effect_id:
                        return effect
            
            logger.error(f"音效不存在: {effect_id}")
            return None
            
        except Exception as e:
            logger.error(f"获取音效失败: {e}")
            return None
    
    def list_sound_effects(self) -> List[SoundEffect]:
        """
        列出所有音效
        
        Returns:
            音效列表
        """
        effects = []
        
        try:
            for file in os.listdir(self.effects_dir):
                if file.endswith('.json'):
                    file_path = os.path.join(self.effects_dir, file)
                    effect = SoundEffect.load(file_path)
                    if effect:
                        effects.append(effect)
        except Exception as e:
            logger.error(f"列出音效失败: {e}")
        
        return effects
    
    def list_sound_effects_by_type(self, effect_type: SoundEffectType) -> List[SoundEffect]:
        """
        按类型列出音效
        
        Args:
            effect_type: 音效类型
            
        Returns:
            音效列表
        """
        effects = []
        
        try:
            for file in os.listdir(self.effects_dir):
                if file.endswith('.json'):
                    file_path = os.path.join(self.effects_dir, file)
                    effect = SoundEffect.load(file_path)
                    if effect and effect.type == effect_type:
                        effects.append(effect)
        except Exception as e:
            logger.error(f"列出音效失败: {e}")
        
        return effects
    
    def delete_sound_effect(self, effect_id: str) -> bool:
        """
        删除音效
        
        Args:
            effect_id: 音效ID
            
        Returns:
            是否删除成功
        """
        logger.info(f"删除音效: {effect_id}")
        
        try:
            # 查找并删除音效文件
            for file in os.listdir(self.effects_dir):
                if file.endswith('.json'):
                    file_path = os.path.join(self.effects_dir, file)
                    effect = SoundEffect.load(file_path)
                    if effect and effect.effect_id == effect_id:
                        # 删除音效文件和信息文件
                        if os.path.exists(effect.file_path):
                            os.remove(effect.file_path)
                        os.remove(file_path)
                        logger.info(f"音效已删除: {effect_id}")
                        return True
            
            logger.error(f"音效不存在: {effect_id}")
            return False
            
        except Exception as e:
            logger.error(f"删除音效失败: {e}")
            return False
    
    def get_available_effect_types(self) -> List[SoundEffectType]:
        """
        获取可用的音效类型
        
        Returns:
            音效类型列表
        """
        return list(SoundEffectType)
    
    def batch_generate_sound_effects(
        self,
        effect_types: List[SoundEffectType],
        duration: float = 5.0,
        output_dir: Optional[str] = None
    ) -> List[Optional[SoundEffect]]:
        """
        批量生成音效
        
        Args:
            effect_types: 音效类型列表
            duration: 时长
            output_dir: 输出目录
            
        Returns:
            音效列表
        """
        logger.info(f"批量生成音效: {len(effect_types)} 个")
        
        effects = []
        
        for i, effect_type in enumerate(effect_types):
            # 进度更新
            progress = (i + 1) / len(effect_types) * 100
            self.progress.update(f"生成音效 {i+1}/{len(effect_types)}", progress)
            
            # 设置输出路径
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                filename = f"{effect_type.value}_{int(time.time())}.wav"
                output_path = os.path.join(output_dir, filename)
            else:
                output_path = None
            
            # 生成音效
            effect = self.generate_sound_effect(
                effect_type=effect_type,
                duration=duration,
                output_path=output_path
            )
            
            effects.append(effect)
            
            # 避免处理过快
            time.sleep(1)
        
        logger.info(f"批量生成音效完成: 成功 {sum(1 for e in effects if e is not None)}/{len(effect_types)} 个")
        return effects