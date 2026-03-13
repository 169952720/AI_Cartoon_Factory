"""
TTS客户端
用于调用文本转语音服务生成角色配音
"""

import requests
import json
import base64
import time
import logging
import os
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from urllib.parse import urljoin
from enum import Enum

from config import config
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)


class VoiceGender(Enum):
    """声音性别"""
    MALE = "male"
    FEMALE = "female"
    CHILD = "child"
    ELDER = "elder"


class VoiceEmotion(Enum):
    """声音情感"""
    NEUTRAL = "neutral"      # 中性
    HAPPY = "happy"          # 高兴
    SAD = "sad"              # 悲伤
    ANGRY = "angry"          # 愤怒
    FEAR = "fear"            # 恐惧
    SURPRISE = "surprise"    # 惊讶
    CALM = "calm"            # 平静
    EXCITED = "excited"      # 兴奋
    ROMANTIC = "romantic"    # 浪漫
    SERIOUS = "serious"      # 严肃


class TTSClient:
    """TTS客户端（文本转语音）"""
    
    def __init__(self):
        self.access_key = config.VOLC_ACCESS_KEY
        self.secret_key = config.VOLC_SECRET_KEY
        self.endpoint_id = config.VOLC_ENDPOINT_ID
        
        # 火山引擎TTS服务端点
        self.base_url = "https://openspeech.bytedance.com"
        
        if not all([self.access_key, self.secret_key, self.endpoint_id]):
            raise ValueError("请配置火山引擎API密钥和Endpoint ID")
        
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # API端点
        self.tts_url = f"{self.base_url}/api/v1/tts"
        
        # 请求头
        self.headers = {
            "Content-Type": "application/json"
        }
        
        # 默认参数
        self.default_params = {
            "format": "mp3",
            "sample_rate": 24000,
            "speed": 1.0,
            "pitch": 1.0,
            "volume": 1.0
        }
        
        # 情感参数映射
        self.emotion_params = {
            VoiceEmotion.HAPPY: {
                "speed": 1.2,
                "pitch": 1.1,
                "volume": 1.1
            },
            VoiceEmotion.SAD: {
                "speed": 0.8,
                "pitch": 0.9,
                "volume": 0.9
            },
            VoiceEmotion.ANGRY: {
                "speed": 1.3,
                "pitch": 0.8,
                "volume": 1.3
            },
            VoiceEmotion.FEAR: {
                "speed": 1.4,
                "pitch": 1.2,
                "volume": 0.7
            },
            VoiceEmotion.SURPRISE: {
                "speed": 1.1,
                "pitch": 1.3,
                "volume": 1.2
            },
            VoiceEmotion.CALM: {
                "speed": 0.9,
                "pitch": 1.0,
                "volume": 0.8
            },
            VoiceEmotion.EXCITED: {
                "speed": 1.4,
                "pitch": 1.2,
                "volume": 1.2
            },
            VoiceEmotion.ROMANTIC: {
                "speed": 0.7,
                "pitch": 1.1,
                "volume": 0.9
            },
            VoiceEmotion.SERIOUS: {
                "speed": 1.0,
                "pitch": 0.9,
                "volume": 1.0
            }
        }
        
        # 声音模型映射
        self.voice_models = {
            # 中文声音
            "zh_male_haoran": {
                "model": "haoran",
                "language": "zh",
                "gender": VoiceGender.MALE,
                "description": "浩然 - 青年男性，声音清晰有力"
            },
            "zh_female_xiaoxiao": {
                "model": "xiaoxiao", 
                "language": "zh",
                "gender": VoiceGender.FEMALE,
                "description": "晓晓 - 青年女性，声音甜美"
            },
            "zh_male_yeting": {
                "model": "yeting",
                "language": "zh", 
                "gender": VoiceGender.MALE,
                "description": "夜庭 - 深沉男性，适合反派"
            },
            "zh_female_xiaobei": {
                "model": "xiaobei",
                "language": "zh",
                "gender": VoiceGender.FEMALE,
                "description": "小北 - 御姐声，成熟女性"
            },
            "zh_male_laozhe": {
                "model": "laozhe",
                "language": "zh",
                "gender": VoiceGender.ELDER,
                "description": "老者 - 老人声，沧桑稳重"
            },
            "zh_male_xiaozhi": {
                "model": "xiaozhi",
                "language": "zh",
                "gender": VoiceGender.MALE,
                "description": "小智 - 少年声，活泼开朗"
            },
            "zh_female_xiaoyu": {
                "model": "xiaoyu",
                "language": "zh",
                "gender": VoiceGender.FEMALE,
                "description": "小羽 - 少女声，清新可爱"
            },
            "zh_male_weilun": {
                "model": "weilun",
                "language": "zh",
                "gender": VoiceGender.MALE,
                "description": "伟伦 - 中年男性，沉稳可靠"
            },
            
            # 英文声音
            "en_male_matthew": {
                "model": "matthew",
                "language": "en",
                "gender": VoiceGender.MALE,
                "description": "Matthew - 美式英语男性"
            },
            "en_female_ava": {
                "model": "ava",
                "language": "en",
                "gender": VoiceGender.FEMALE,
                "description": "Ava - 美式英语女性"
            },
            "en_male_ryan": {
                "model": "ryan",
                "language": "en",
                "gender": VoiceGender.MALE,
                "description": "Ryan - 英式英语男性"
            },
            
            # 日语声音
            "jp_female_haruka": {
                "model": "haruka",
                "language": "jp",
                "gender": VoiceGender.FEMALE,
                "description": "Haruka - 日语女性"
            },
            "jp_male_takeru": {
                "model": "takeru",
                "language": "jp",
                "gender": VoiceGender.MALE,
                "description": "Takeru - 日语男性"
            }
        }
    
    def _calculate_speed(self, base_speed: float, emotion: VoiceEmotion) -> float:
        """计算语速"""
        if emotion != VoiceEmotion.NEUTRAL and emotion in self.emotion_params:
            return base_speed * self.emotion_params[emotion]["speed"]
        return base_speed
    
    def _calculate_pitch(self, base_pitch: float, emotion: VoiceEmotion) -> float:
        """计算音高"""
        if emotion != VoiceEmotion.NEUTRAL and emotion in self.emotion_params:
            return base_pitch * self.emotion_params[emotion]["pitch"]
        return base_pitch
    
    def _calculate_volume(self, base_volume: float, emotion: VoiceEmotion) -> float:
        """计算音量"""
        if emotion != VoiceEmotion.NEUTRAL and emotion in self.emotion_params:
            return base_volume * self.emotion_params[emotion]["volume"]
        return base_volume
    
    def text_to_speech(
        self,
        text: str,
        voice_model: str = "zh_male_haoran",
        emotion: VoiceEmotion = VoiceEmotion.NEUTRAL,
        speed: float = 1.0,
        pitch: float = 1.0,
        volume: float = 1.0,
        save_path: Optional[str] = None,
        **kwargs
    ) -> Optional[str]:
        """
        文本转语音
        
        Args:
            text: 要转换的文本
            voice_model: 声音模型
            emotion: 情感类型
            speed: 语速 (0.5-2.0)
            pitch: 音高 (0.5-2.0)
            volume: 音量 (0.0-2.0)
            save_path: 保存路径
            **kwargs: 其他参数
            
        Returns:
            生成的音频文件路径
        """
        logger.info(f"文本转语音: {text[:50]}...")
        
        try:
            # 检查文本长度
            if len(text) > 1000:
                logger.warning(f"文本过长 ({len(text)} 字符)，将截断")
                text = text[:1000]
            
            # 获取声音模型配置
            if voice_model not in self.voice_models:
                logger.warning(f"未知的声音模型: {voice_model}，使用默认模型")
                voice_model = "zh_male_haoran"
            
            model_config = self.voice_models[voice_model]
            
            # 构建认证头
            auth_headers = self.headers.copy()
            auth_headers["Authorization"] = f"Bearer {self.access_key}:{self.secret_key}"
            
            # 准备请求数据
            payload = {
                "text": text,
                "voice": model_config["model"],
                "emotion": emotion.value,
                "format": kwargs.get("format", self.default_params["format"]),
                "sample_rate": kwargs.get("sample_rate", self.default_params["sample_rate"]),
                "speed": self._calculate_speed(speed, emotion),
                "pitch": self._calculate_pitch(pitch, emotion),
                "volume": self._calculate_volume(volume, emotion),
                "language": model_config["language"],
                "endpoint_id": self.endpoint_id
            }
            
            # 添加可选参数
            optional_params = ["style", "duration", "pause"]
            for param in optional_params:
                if param in kwargs:
                    payload[param] = kwargs[param]
            
            logger.debug(f"TTS请求参数: 文本长度 {len(text)} 字符")
            
            # 发送请求
            start_time = time.time()
            response = requests.post(
                self.tts_url,
                headers=auth_headers,
                json=payload,
                timeout=30
            )
            response_time = time.time() - start_time
            
            # 处理响应
            if response.status_code == 200:
                result = response.json()
                
                # 检查响应格式
                if "code" not in result:
                    logger.error("TTS API返回格式错误")
                    return None
                
                if result["code"] != 0:
                    logger.error(f"TTS API返回错误: {result.get('message', '未知错误')}")
                    return None
                
                if "data" in result and "audio" in result["data"]:
                    audio_data = result["data"]["audio"]
                    
                    # 解码base64音频
                    audio_bytes = base64.b64decode(audio_data)
                    
                    # 生成文件名
                    if save_path:
                        audio_path = save_path
                    else:
                        timestamp = int(time.time())
                        filename = f"tts_{voice_model}_{timestamp}.{payload['format']}"
                        audio_path = os.path.join(config.ASSETS_DIR, "audio", "tts", filename)
                    
                    # 确保目录存在
                    os.makedirs(os.path.dirname(audio_path), exist_ok=True)
                    
                    # 保存音频文件
                    with open(audio_path, 'wb') as f:
                        f.write(audio_bytes)
                    
                    logger.info(f"TTS成功: {audio_path} ({response_time:.2f}秒)")
                    return audio_path
                
                logger.error(f"TTS响应格式错误: {result}")
                return None
            else:
                logger.error(f"TTS请求失败: {response.status_code} - {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("TTS请求超时")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("TTS网络连接错误")
            return None
        except Exception as e:
            logger.error(f"TTS异常: {e}")
            return None
    
    def get_available_voices(self) -> Dict[str, Dict[str, Any]]:
        """
        获取可用的声音模型
        
        Returns:
            声音模型字典
        """
        return self.voice_models
    
    def get_voices_by_gender(self, gender: VoiceGender) -> Dict[str, Dict[str, Any]]:
        """
        根据性别获取声音模型
        
        Args:
            gender: 声音性别
            
        Returns:
            声音模型字典
        """
        return {
            key: value for key, value in self.voice_models.items() 
            if value["gender"] == gender
        }
    
    def get_voices_by_language(self, language: str) -> Dict[str, Dict[str, Any]]:
        """
        根据语言获取声音模型
        
        Args:
            language: 语言代码
            
        Returns:
            声音模型字典
        """
        return {
            key: value for key, value in self.voice_models.items() 
            if value["language"] == language
        }
    
    def batch_text_to_speech(
        self,
        texts: List[str],
        voice_model: str = "zh_male_haoran",
        emotion: VoiceEmotion = VoiceEmotion.NEUTRAL,
        speed: float = 1.0,
        pitch: float = 1.0,
        volume: float = 1.0,
        output_dir: Optional[str] = None,
        **kwargs
    ) -> List[Optional[str]]:
        """
        批量文本转语音
        
        Args:
            texts: 文本列表
            voice_model: 声音模型
            emotion: 情感类型
            speed: 语速
            pitch: 音调
            volume: 音量
            output_dir: 输出目录
            **kwargs: 其他参数
            
        Returns:
            生成的音频文件路径列表
        """
        logger.info(f"批量文本转语音: {len(texts)} 条")
        
        results = []
        
        for i, text in enumerate(texts):
            # 进度更新
            progress = (i + 1) / len(texts) * 100
            self.progress.update(f"处理文本 {i+1}/{len(texts)}", progress)
            
            # 设置输出路径
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                timestamp = int(time.time())
                filename = f"tts_{i}_{voice_model}_{timestamp}.{kwargs.get('format', 'mp3')}"
                save_path = os.path.join(output_dir, filename)
            else:
                save_path = None
            
            # 生成语音
            audio_path = self.text_to_speech(
                text=text,
                voice_model=voice_model,
                emotion=emotion,
                speed=speed,
                pitch=pitch,
                volume=volume,
                save_path=save_path,
                **kwargs
            )
            
            results.append(audio_path)
            
            # 避免请求过快
            time.sleep(1)
        
        success_count = sum(1 for r in results if r is not None)
        logger.info(f"批量文本转语音完成: 成功 {success_count}/{len(texts)} 条")
        return results
    
    def generate_character_dialogue(
        self,
        dialogue_info: Dict[str, Any],
        voice_assignment: Optional[Dict[str, str]] = None,
        save_path: Optional[str] = None
    ) -> Optional[str]:
        """
        生成角色对话音频
        
        Args:
            dialogue_info: 对话信息
            voice_assignment: 角色声音分配
            save_path: 保存路径
            
        Returns:
            生成的音频文件路径
        """
        logger.info(f"生成角色对话: {dialogue_info.get('character', '未知角色')}")
        
        try:
            # 提取对话信息
            text = dialogue_info.get("text", "")
            character = dialogue_info.get("character", "")
            emotion = dialogue_info.get("emotion", "neutral")
            context = dialogue_info.get("context", "")
            
            if not text:
                logger.error("对话文本为空")
                return None
            
            # 获取角色声音
            voice_model = self._get_character_voice(character, voice_assignment)
            
            # 获取情感类型
            voice_emotion = self._parse_emotion(emotion)
            
            # 根据上下文调整参数
            speed, pitch, volume = self._adjust_by_context(context)
            
            # 生成语音
            audio_path = self.text_to_speech(
                text=text,
                voice_model=voice_model,
                emotion=voice_emotion,
                speed=speed,
                pitch=pitch,
                volume=volume,
                save_path=save_path
            )
            
            if audio_path:
                # 保存对话元数据
                metadata = {
                    "dialogue_info": dialogue_info,
                    "voice_model": voice_model,
                    "emotion": voice_emotion.value,
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                metadata_path = audio_path.replace(".mp3", "_metadata.json")
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            return audio_path
            
        except Exception as e:
            logger.error(f"生成角色对话异常: {e}")
            return None
    
    def _get_character_voice(
        self,
        character: str,
        voice_assignment: Optional[Dict[str, str]] = None
    ) -> str:
        """获取角色声音"""
        if voice_assignment and character in voice_assignment:
            return voice_assignment[character]
        
        # 根据角色名称推断声音
        character_lower = character.lower()
        
        # 常见角色类型映射
        if any(word in character_lower for word in ["主角", "男主", "英雄", "侠"]):
            return "zh_male_haoran"
        elif any(word in character_lower for word in ["女主", "女侠", "姑娘", "仙子"]):
            return "zh_female_xiaoxiao"
        elif any(word in character_lower for word in ["反派", "恶人", "魔王", "妖怪"]):
            return "zh_male_yeting"
        elif any(word in character_lower for word in ["老人", "前辈", "长老", "师父"]):
            return "zh_male_laozhe"
        elif any(word in character_lower for word in ["少年", "徒弟", "小弟", "小"]):
            return "zh_male_xiaozhi"
        elif any(word in character_lower for word in ["少女", "妹妹", "小妹", "姑娘"]):
            return "zh_female_xiaoyu"
        elif any(word in character_lower for word in ["中年", "大叔", "壮年", "将军"]):
            return "zh_male_weilun"
        elif any(word in character_lower for word in ["御姐", "女王", "夫人", "女将"]):
            return "zh_female_xiaobei"
        
        # 默认声音
        return "zh_male_haoran"
    
    def _parse_emotion(self, emotion_str: str) -> VoiceEmotion:
        """解析情感字符串"""
        emotion_str = emotion_str.lower()
        
        emotion_mapping = {
            "高兴": VoiceEmotion.HAPPY,
            "快乐": VoiceEmotion.HAPPY,
            "开心": VoiceEmotion.HAPPY,
            "悲伤": VoiceEmotion.SAD,
            "难过": VoiceEmotion.SAD,
            "伤心": VoiceEmotion.SAD,
            "愤怒": VoiceEmotion.ANGRY,
            "生气": VoiceEmotion.ANGRY,
            "恐惧": VoiceEmotion.FEAR,
            "害怕": VoiceEmotion.FEAR,
            "惊讶": VoiceEmotion.SURPRISE,
            "吃惊": VoiceEmotion.SURPRISE,
            "平静": VoiceEmotion.CALM,
            "冷静": VoiceEmotion.CALM,
            "兴奋": VoiceEmotion.EXCITED,
            "激动": VoiceEmotion.EXCITED,
            "浪漫": VoiceEmotion.ROMANTIC,
            "温馨": VoiceEmotion.ROMANTIC,
            "严肃": VoiceEmotion.SERIOUS,
            "庄重": VoiceEmotion.SERIOUS
        }
        
        for key, value in emotion_mapping.items():
            if key in emotion_str:
                return value
        
        return VoiceEmotion.NEUTRAL
    
    def _adjust_by_context(self, context: str) -> Tuple[float, float, float]:
        """根据上下文调整参数"""
        context_lower = context.lower()
        
        # 默认参数
        speed = 1.0
        pitch = 1.0
        volume = 1.0
        
        # 根据上下文调整
        if any(word in context_lower for word in ["紧急", "快速", "匆忙"]):
            speed = 1.3
        elif any(word in context_lower for word in ["缓慢", "悠闲", "放松"]):
            speed = 0.8
        
        if any(word in context_lower for word in ["高声", "大喊", "吼叫"]):
            pitch = 0.9
            volume = 1.3
        elif any(word in context_lower for word in ["低声", "耳语", "悄悄"]):
            pitch = 1.1
            volume = 0.7
        
        if any(word in context_lower for word in ["激动", "兴奋", "热烈"]):
            pitch = 1.1
            speed = 1.2
        
        return speed, pitch, volume
    
    def batch_generate_dialogues(
        self,
        dialogues: List[Dict[str, Any]],
        voice_assignment: Optional[Dict[str, str]] = None,
        output_dir: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        批量生成对话音频
        
        Args:
            dialogues: 对话列表
            voice_assignment: 角色声音分配
            output_dir: 输出目录
            
        Returns:
            生成结果列表
        """
        logger.info(f"批量生成对话音频: {len(dialogues)} 个对话")
        
        results = []
        
        for i, dialogue in enumerate(dialogues):
            logger.info(f"生成对话 {i+1}/{len(dialogues)}: {dialogue.get('character', '未知角色')}")
            
            # 设置输出路径
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                timestamp = int(time.time())
                filename = f"dialogue_{i+1:03d}_{timestamp}.mp3"
                save_path = os.path.join(output_dir, filename)
            else:
                save_path = None
            
            # 生成对话
            audio_path = self.generate_character_dialogue(dialogue, voice_assignment, save_path)
            
            result = {
                "dialogue_info": dialogue,
                "success": audio_path is not None,
                "audio_path": audio_path,
                "index": i + 1
            }
            
            results.append(result)
            
            # 进度更新
            progress = (i + 1) / len(dialogues) * 100
            self.progress.update(f"批量生成对话 {i+1}/{len(dialogues)}", progress)
            
            # 避免请求过快
            time.sleep(1)
        
        # 统计结果
        success_count = sum(1 for r in results if r["success"])
        logger.info(f"批量生成完成: 成功 {success_count}/{len(dialogues)} 个")
        
        return results
    
    def generate_narration(
        self,
        text: str,
        narrator_type: str = "storyteller",
        pace: str = "normal",
        save_path: Optional[str] = None
    ) -> Optional[str]:
        """
        生成旁白音频
        
        Args:
            text: 旁白文本
            narrator_type: 旁白类型
            pace: 节奏
            save_path: 保存路径
            
        Returns:
            生成的音频文件路径
        """
        logger.info(f"生成旁白音频: {text[:50]}...")
        
        try:
            # 旁白声音映射
            narrator_voices = {
                "storyteller": "zh_male_laozhe",  # 讲故事的人
                "documentary": "zh_male_weilun",   # 纪录片风格
                "cinematic": "zh_female_xiaobei",  # 电影风格
                "friendly": "zh_female_xiaoxiao",  # 友好风格
                "mysterious": "zh_male_yeting"     # 神秘风格
            }
            
            # 节奏参数映射
            pace_params = {
                "slow": 0.8,
                "normal": 1.0,
                "fast": 1.2
            }
            
            # 获取声音模型
            voice_model = narrator_voices.get(narrator_type, "zh_male_laozhe")
            
            # 获取语速
            speed = pace_params.get(pace, 1.0)
            
            # 生成旁白
            audio_path = self.text_to_speech(
                text=text,
                voice_model=voice_model,
                emotion=VoiceEmotion.NEUTRAL,
                speed=speed,
                pitch=1.0,
                volume=1.0,
                save_path=save_path
            )
            
            if audio_path:
                # 保存旁白元数据
                metadata = {
                    "text": text,
                    "narrator_type": narrator_type,
                    "pace": pace,
                    "voice_model": voice_model,
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                metadata_path = audio_path.replace(".mp3", "_metadata.json")
                with open(metadata_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            return audio_path
            
        except Exception as e:
            logger.error(f"生成旁白音频异常: {e}")
            return None
    
    def analyze_text_for_tts(
        self,
        text: str
    ) -> Dict[str, Any]:
        """
        分析文本以优化TTS
        
        Args:
            text: 要分析的文本
            
        Returns:
            分析结果
        """
        try:
            # 分析文本特征
            sentences = self._split_into_sentences(text)
            words = self._split_into_words(text)
            
            # 计算统计信息
            char_count = len(text)
            sentence_count = len(sentences)
            word_count = len(words)
            
            # 检测情感
            detected_emotion = self._detect_emotion_from_text(text)
            
            # 检测标点
            punctuation_info = self._count_punctuation(text)
            punctuation_count = sum(punctuation_info.values())
            
            # 建议的TTS参数
            suggested_params = self._suggest_tts_params(text)
            
            return {
                "statistics": {
                    "character_count": char_count,
                    "sentence_count": sentence_count,
                    "word_count": word_count,
                    "average_sentence_length": char_count / max(sentence_count, 1)
                },
                "analysis": {
                    "detected_emotion": detected_emotion,
                    "punctuation_count": punctuation_count,
                    "punctuation_details": punctuation_info,
                    "complexity": self._assess_complexity(text)
                },
                "suggested_tts_params": suggested_params,
                "processing_suggestions": self._generate_processing_suggestions(text)
            }
            
        except Exception as e:
            logger.error(f"分析文本异常: {e}")
            return {}
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """分割句子"""
        import re
        sentence_endings = r'[。！？!?]'
        sentences = re.split(sentence_endings, text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _split_into_words(self, text: str) -> List[str]:
        """分割词语"""
        import re
        # 简单的中文分词
        words = re.findall(r'[\u4e00-\u9fa5]+|[a-zA-Z]+|\d+', text)
        return words
    
    def _detect_emotion_from_text(self, text: str) -> str:
        """从文本检测情感"""
        emotion_keywords = {
            "happy": ["高兴", "快乐", "开心", "喜悦", "幸福", "笑"],
            "sad": ["悲伤", "难过", "伤心", "痛苦", "泪", "哭"],
            "angry": ["愤怒", "生气", "怒火", "恨", "讨厌", "可恶"],
            "fear": ["恐惧", "害怕", "恐怖", "惊慌", "担心", "怕"],
            "surprise": ["惊讶", "吃惊", "震惊", "意外", "居然", "竟然"]
        }
        
        text_lower = text.lower()
        emotion_counts = {emotion: 0 for emotion in emotion_keywords}
        
        for emotion, keywords in emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    emotion_counts[emotion] += 1
        
        # 找到最显著的情感
        max_emotion = "neutral"
        max_count = 0
        
        for emotion, count in emotion_counts.items():
            if count > max_count:
                max_count = count
                max_emotion = emotion
        
        return max_emotion if max_count > 0 else "neutral"
    
    def _count_punctuation(self, text: str) -> Dict[str, int]:
        """统计标点"""
        punctuation = {
            "period": text.count("。") + text.count("."),
            "comma": text.count("，") + text.count(","),
            "exclamation": text.count("！") + text.count("!"),
            "question": text.count("？") + text.count("?"),
            "colon": text.count("：") + text.count(":"),
            "semicolon": text.count("；") + text.count(";"),
            "quotes": text.count("“") + text.count("”") + text.count('"'),
            "ellipsis": text.count("……") + text.count("...")
        }
        
        return punctuation
    
    def _assess_complexity(self, text: str) -> str:
        """评估复杂度"""
        char_count = len(text)
        sentence_count = len(self._split_into_sentences(text))
        
        if sentence_count == 0:
            return "simple"
        
        avg_sentence_length = char_count / sentence_count
        
        if avg_sentence_length < 20:
            return "simple"
        elif avg_sentence_length < 50:
            return "medium"
        else:
            return "complex"
    
    def _suggest_tts_params(self, text: str) -> Dict[str, Any]:
        """建议TTS参数"""
        emotion = self._detect_emotion_from_text(text)
        complexity = self._assess_complexity(text)
        
        params = {
            "speed": 1.0,
            "pitch": 1.0,
            "volume": 1.0,
            "pause_duration": 0.5
        }
        
        # 根据情感调整
        if emotion == "happy":
            params["speed"] = 1.2
            params["pitch"] = 1.1
        elif emotion == "sad":
            params["speed"] = 0.8
            params["pitch"] = 0.9
        elif emotion == "angry":
            params["speed"] = 1.3
            params["pitch"] = 0.9
            params["volume"] = 1.2
        elif emotion == "fear":
            params["speed"] = 1.4
            params["pitch"] = 1.2
            params["volume"] = 0.8
        
        # 根据复杂度调整
        if complexity == "complex":
            params["speed"] *= 0.9
            params["pause_duration"] = 0.8
        elif complexity == "simple":
            params["speed"] *= 1.1
            params["pause_duration"] = 0.3
        
        return params
    
    def _generate_processing_suggestions(self, text: str) -> List[str]:
        """生成处理建议"""
        suggestions = []
        
        # 检查文本长度
        if len(text) > 500:
            suggestions.append("文本过长，建议分段处理")
        
        # 检查标点
        if "..." in text or "……" in text:
            suggestions.append("包含省略号，建议在TTS中添加适当停顿")
        
        # 检查问句
        if "？" in text or "?" in text:
            suggestions.append("包含问句，建议调整语调")
        
        # 检查感叹句
        if "！" in text or "!" in text:
            suggestions.append("包含感叹句，建议加强情感表达")
        
        return suggestions
    
    def test_connection(self) -> Dict[str, Any]:
        """
        测试API连接
        
        Returns:
            连接测试结果
        """
        logger.info("测试TTS API连接")
        
        try:
            test_text = "这是一段测试语音。"
            
            # 构建认证头
            auth_headers = self.headers.copy()
            auth_headers["Authorization"] = f"Bearer {self.access_key}:{self.secret_key}"
            
            payload = {
                "text": test_text,
                "model": "haoran",
                "format": "mp3",
                "sample_rate": 24000,
                "speed": 1.0,
                "pitch": 1.0,
                "volume": 1.0,
                "language": "zh",
                "endpoint_id": self.endpoint_id
            }
            
            response = requests.post(
                self.tts_url,
                headers=auth_headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": "TTS API连接正常",
                    "service": "ByteDance TTS"
                }
            else:
                return {
                    "success": False,
                    "message": f"TTS API连接测试失败: {response.status_code}",
                    "response": response.text[:200]
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"TTS API连接测试异常: {str(e)}"
            }
    
    def get_available_voices(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        获取可用声音列表
        
        Returns:
            声音列表
        """
        voices_by_language = {}
        
        for voice_id, config in self.voice_models.items():
            language = config["language"]
            
            if language not in voices_by_language:
                voices_by_language[language] = []
            
            voice_info = {
                "id": voice_id,
                "model": config["model"],
                "gender": config["gender"].value,
                "description": config["description"]
            }
            
            voices_by_language[language].append(voice_info)
        
        return voices_by_language
    
    def estimate_duration(
        self,
        text: str,
        speed: float = 1.0
    ) -> float:
        """
        估算音频时长
        
        Args:
            text: 文本
            speed: 语速
            
        Returns:
            估算的时长（秒）
        """
        # 平均语速：每秒4个汉字
        base_characters_per_second = 4.0
        
        # 计算字符数（汉字、数字、字母）
        import re
        characters = re.findall(r'[\u4e00-\u9fa5]|[a-zA-Z]|\d', text)
        char_count = len(characters)
        
        # 计算基础时长
        base_duration = char_count / base_characters_per_second
        
        # 根据语速调整
        adjusted_duration = base_duration / speed
        
        # 添加标点停顿
        punctuation = self._count_punctuation(text)
        pause_time = sum(punctuation.values()) * 0.3
        
        total_duration = adjusted_duration + pause_time
        
        # 最小时长
        return max(1.0, total_duration)