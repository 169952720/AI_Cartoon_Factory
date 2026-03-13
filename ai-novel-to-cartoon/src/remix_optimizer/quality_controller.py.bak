#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
质量控制
负责控制二创内容的质量，包括内容质量、技术质量等
"""

import os
import re
import logging
import json
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class QualityController:
    """质量控制器"""
    
    def __init__(self):
        # 质量评估标准
        self.quality_criteria = {
            "text": {
                "length": {
                    "min": 50,
                    "max": 5000,
                    "weight": 0.2
                },
                "readability": {
                    "min": 0.3,
                    "max": 1.0,
                    "weight": 0.3
                },
                "originality": {
                    "min": 0.4,
                    "max": 1.0,
                    "weight": 0.3
                },
                "coherence": {
                    "min": 0.5,
                    "max": 1.0,
                    "weight": 0.2
                }
            },
            "image": {
                "resolution": {
                    "min": 300,
                    "max": 4096,
                    "weight": 0.3
                },
                "aspect_ratio": {
                    "min": 0.5,
                    "max": 2.0,
                    "weight": 0.1
                },
                "color_balance": {
                    "min": 0.3,
                    "max": 1.0,
                    "weight": 0.2
                },
                "composition": {
                    "min": 0.4,
                    "max": 1.0,
                    "weight": 0.4
                }
            },
            "audio": {
                "duration": {
                    "min": 3,
                    "max": 300,
                    "weight": 0.2
                },
                "quality": {
                    "min": 0.5,
                    "max": 1.0,
                    "weight": 0.4
                },
                "clarity": {
                    "min": 0.4,
                    "max": 1.0,
                    "weight": 0.2
                },
                "originality": {
                    "min": 0.3,
                    "max": 1.0,
                    "weight": 0.2
                }
            }
        }
        
        # 质量等级
        self.quality_levels = {
            "excellent": 0.85,
            "good": 0.7,
            "fair": 0.5,
            "poor": 0.3,
            "bad": 0.0
        }
    
    def evaluate_text_quality(self, text: str) -> Dict[str, Any]:
        """
        评估文本质量
        
        Args:
            text: 要评估的文本
            
        Returns:
            质量评估结果
        """
        try:
            evaluations = {}
            
            # 长度评估
            length = len(text)
            length_score = self._evaluate_criteria(
                length, 
                self.quality_criteria["text"]["length"]["min"],
                self.quality_criteria["text"]["length"]["max"]
            )
            evaluations["length"] = {
                "score": length_score,
                "actual": length,
                "min": self.quality_criteria["text"]["length"]["min"],
                "max": self.quality_criteria["text"]["length"]["max"]
            }
            
            # 可读性评估
            readability_score = self._calculate_readability(text)
            evaluations["readability"] = {
                "score": readability_score
            }
            
            # 原创性评估（简化版，实际应使用更复杂的算法）
            originality_score = self._estimate_originality(text)
            evaluations["originality"] = {
                "score": originality_score
            }
            
            # 连贯性评估
            coherence_score = self._estimate_coherence(text)
            evaluations["coherence"] = {
                "score": coherence_score
            }
            
            # 计算总体质量得分
            overall_score = self._calculate_overall_score(
                evaluations, 
                self.quality_criteria["text"]
            )
            
            # 确定质量等级
            quality_level = self._determine_quality_level(overall_score)
            
            return {
                "evaluations": evaluations,
                "overall_score": overall_score,
                "quality_level": quality_level,
                "suggestions": self._get_quality_suggestions("text", evaluations)
            }
            
        except Exception as e:
            logger.error(f"评估文本质量异常: {e}")
            return {
                "evaluations": {},
                "overall_score": 0.0,
                "quality_level": "poor",
                "suggestions": []
            }
    
    def evaluate_image_quality(self, image_path: str) -> Dict[str, Any]:
        """
        评估图片质量
        
        Args:
            image_path: 图片路径
            
        Returns:
            质量评估结果
        """
        try:
            evaluations = {}
            
            # 检查文件是否存在
            if not os.path.exists(image_path):
                return {
                    "evaluations": {"file_exists": {"score": 0.0}},
                    "overall_score": 0.0,
                    "quality_level": "bad",
                    "suggestions": ["文件不存在，请检查路径"]
                }
            
            # 检查文件类型
            ext = os.path.splitext(image_path)[1].lower()
            if ext not in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
                return {
                    "evaluations": {"file_format": {"score": 0.0}},
                    "overall_score": 0.0,
                    "quality_level": "bad",
                    "suggestions": ["不支持的文件格式"]
                }
            
            # 分辨率评估（简化版，实际应使用图像处理库）
            resolution_score = self._estimate_resolution(image_path)
            evaluations["resolution"] = {
                "score": resolution_score
            }
            
            # 色彩平衡评估
            color_balance_score = self._estimate_color_balance(image_path)
            evaluations["color_balance"] = {
                "score": color_balance_score
            }
            
            # 构图评估
            composition_score = self._estimate_composition(image_path)
            evaluations["composition"] = {
                "score": composition_score
            }
            
            # 计算总体质量得分
            overall_score = self._calculate_overall_score(
                evaluations, 
                self.quality_criteria["image"]
            )
            
            # 确定质量等级
            quality_level = self._determine_quality_level(overall_score)
            
            return {
                "evaluations": evaluations,
                "overall_score": overall_score,
                "quality_level": quality_level,
                "suggestions": self._get_quality_suggestions("image", evaluations)
            }
            
        except Exception as e:
            logger.error(f"评估图片质量异常: {e}")
            return {
                "evaluations": {},
                "overall_score": 0.0,
                "quality_level": "poor",
                "suggestions": []
            }
    
    def evaluate_audio_quality(self, audio_path: str) -> Dict[str, Any]:
        """
        评估音频质量
        
        Args:
            audio_path: 音频路径
            
        Returns:
            质量评估结果
        """
        try:
            evaluations = {}
            
            # 检查文件是否存在
            if not os.path.exists(audio_path):
                return {
                    "evaluations": {"file_exists": {"score": 0.0}},
                    "overall_score": 0.0,
                    "quality_level": "bad",
                    "suggestions": ["文件不存在，请检查路径"]
                }
            
            # 检查文件类型
            ext = os.path.splitext(audio_path)[1].lower()
            if ext not in [".mp3", ".wav", ".aac", ".flac"]:
                return {
                    "evaluations": {"file_format": {"score": 0.0}},
                    "overall_score": 0.0,
                    "quality_level": "bad",
                    "suggestions": ["不支持的文件格式"]
                }
            
            # 时长评估
            duration_score = self._estimate_duration(audio_path)
            evaluations["duration"] = {
                "score": duration_score
            }
            
            # 质量评估
            quality_score = self._estimate_audio_quality(audio_path)
            evaluations["quality"] = {
                "score": quality_score
            }
            
            # 清晰度评估
            clarity_score = self._estimate_clarity(audio_path)
            evaluations["clarity"] = {
                "score": clarity_score
            }
            
            # 原创性评估
            originality_score = self._estimate_audio_originality(audio_path)
            evaluations["originality"] = {
                "score": originality_score
            }
            
            # 计算总体质量得分
            overall_score = self._calculate_overall_score(
                evaluations, 
                self.quality_criteria["audio"]
            )
            
            # 确定质量等级
            quality_level = self._determine_quality_level(overall_score)
            
            return {
                "evaluations": evaluations,
                "overall_score": overall_score,
                "quality_level": quality_level,
                "suggestions": self._get_quality_suggestions("audio", evaluations)
            }
            
        except Exception as e:
            logger.error(f"评估音频质量异常: {e}")
            return {
                "evaluations": {},
                "overall_score": 0.0,
                "quality_level": "poor",
                "suggestions": []
            }
    
    def _evaluate_criteria(self, value: float, min_val: float, max_val: float) -> float:
        """
        评估单个标准
        
        Args:
            value: 实际值
            min_val: 最小值
            max_val: 最大值
            
        Returns:
            评分 (0.0-1.0)
        """
        if value < min_val:
            return 0.0
        elif value > max_val:
            return 1.0
        else:
            return (value - min_val) / (max_val - min_val)
    
    def _calculate_readability(self, text: str) -> float:
        """
        计算文本可读性
        
        Args:
            text: 文本
            
        Returns:
            可读性评分
        """
        # 简化的可读性计算
        words = text.split()
        sentences = re.split(r'[。！？.!?]', text)
        
        if not sentences or not words:
            return 0.0
        
        avg_words_per_sentence = len(words) / len([s for s in sentences if s.strip()])
        
        # 句子长度适中为好
        if 8 <= avg_words_per_sentence <= 20:
            return 1.0
        elif avg_words_per_sentence < 5 or avg_words_per_sentence > 30:
            return 0.3
        else:
            return 0.7
    
    def _estimate_originality(self, text: str) -> float:
        """
        估计文本原创性
        
        Args:
            text: 文本
            
        Returns:
            原创性评分
        """
        # 简化的原创性估计
        # 实际应用中应使用更复杂的算法
        return 0.6  # 默认值
    
    def _estimate_coherence(self, text: str) -> float:
        """
        估计文本连贯性
        
        Args:
            text: 文本
            
        Returns:
            连贯性评分
        """
        # 简化的连贯性估计
        # 实际应用中应使用更复杂的算法
        return 0.7  # 默认值
    
    def _estimate_resolution(self, image_path: str) -> float:
        """
        估计图片分辨率
        
        Args:
            image_path: 图片路径
            
        Returns:
            分辨率评分
        """
        # 简化的分辨率估计
        file_size = os.path.getsize(image_path)
        if file_size > 1024 * 1024:  # 大于1MB
            return 0.9
        elif file_size > 256 * 1024:  # 大于256KB
            return 0.7
        else:
            return 0.4
    
    def _estimate_color_balance(self, image_path: str) -> float:
        """
        估计色彩平衡
        
        Args:
            image_path: 图片路径
            
        Returns:
            色彩平衡评分
        """
        # 简化的色彩平衡估计
        return 0.6  # 默认值
    
    def _estimate_composition(self, image_path: str) -> float:
        """
        估计构图
        
        Args:
            image_path: 图片路径
            
        Returns:
            构图评分
        """
        # 简化的构图估计
        return 0.7  # 默认值
    
    def _estimate_duration(self, audio_path: str) -> float:
        """
        估计音频时长
        
        Args:
            audio_path: 音频路径
            
        Returns:
            时长评分
        """
        # 简化的时长估计
        file_size = os.path.getsize(audio_path)
        # 假设平均码率为128kbps
        estimated_duration = (file_size * 8) / (128 * 1000)
        
        return self._evaluate_criteria(
            estimated_duration,
            self.quality_criteria["audio"]["duration"]["min"],
            self.quality_criteria["audio"]["duration"]["max"]
        )
    
    def _estimate_audio_quality(self, audio_path: str) -> float:
        """
        估计音频质量
        
        Args:
            audio_path: 音频路径
            
        Returns:
            质量评分
        """
        # 简化的音频质量估计
        return 0.7  # 默认值
    
    def _estimate_clarity(self, audio_path: str) -> float:
        """
        估计音频清晰度
        
        Args:
            audio_path: 音频路径
            
        Returns:
            清晰度评分
        """
        # 简化的清晰度估计
        return 0.6  # 默认值
    
    def _estimate_audio_originality(self, audio_path: str) -> float:
        """
        估计音频原创性
        
        Args:
            audio_path: 音频路径
            
        Returns:
            原创性评分
        """
        # 简化的原创性估计
        return 0.5  # 默认值
    
    def _calculate_overall_score(self, evaluations: Dict[str, Any], criteria: Dict[str, Any]) -> float:
        """
        计算总体质量得分
        
        Args:
            evaluations: 各项评估结果
            criteria: 质量标准
            
        Returns:
            总体质量得分
        """
        total_score = 0.0
        total_weight = 0.0
        
        for key, evaluation in evaluations.items():
            if key in criteria:
                score = evaluation.get("score", 0.0)
                weight = criteria[key].get("weight", 0.0)
                total_score += score * weight
                total_weight += weight
        
        if total_weight > 0:
            return min(1.0, total_score / total_weight)
        return 0.0
    
    def _determine_quality_level(self, score: float) -> str:
        """
        确定质量等级
        
        Args:
            score: 质量得分
            
        Returns:
            质量等级
        """
        for level, threshold in sorted(self.quality_levels.items(), key=lambda x: x[1], reverse=True):
            if score >= threshold:
                return level
        return "bad"
    
    def _get_quality_suggestions(self, content_type: str, evaluations: Dict[str, Any]) -> List[str]:
        """
        获取质量改进建议
        
        Args:
            content_type: 内容类型
            evaluations: 评估结果
            
        Returns:
            改进建议列表
        """
        suggestions = []
        
        if content_type == "text":
            if evaluations.get("length", {}).get("score", 0) < 0.5:
                suggestions.append("增加文本长度以提高质量")
            if evaluations.get("readability", {}).get("score", 0) < 0.5:
                suggestions.append("调整句子长度以提高可读性")
            if evaluations.get("originality", {}).get("score", 0) < 0.5:
                suggestions.append("增加原创内容以提高原创性")
        
        elif content_type == "image":
            if evaluations.get("resolution", {}).get("score", 0) < 0.5:
                suggestions.append("提高图片分辨率")
            if evaluations.get("color_balance", {}).get("score", 0) < 0.5:
                suggestions.append("调整色彩平衡")
            if evaluations.get("composition", {}).get("score", 0) < 0.5:
                suggestions.append("改进图片构图")
        
        elif content_type == "audio":
            if evaluations.get("duration", {}).get("score", 0) < 0.5:
                suggestions.append("调整音频时长")
            if evaluations.get("quality", {}).get("score", 0) < 0.5:
                suggestions.append("提高音频质量")
            if evaluations.get("clarity", {}).get("score", 0) < 0.5:
                suggestions.append("提高音频清晰度")
        
        return suggestions
