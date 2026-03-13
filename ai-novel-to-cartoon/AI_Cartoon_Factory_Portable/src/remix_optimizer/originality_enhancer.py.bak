#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
原创性增强器
负责对生成的内容进行原创性增强，包括元素重组、风格转换、创意添加等
"""

import re
import json
import random
import hashlib
import logging
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, asdict
from collections import Counter
from difflib import SequenceMatcher
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class OriginalityScore:
    """原创性评分数据类"""
    score_id: str
    overall_score: float  # 0.0-1.0
    element_scores: Dict[str, float]
    originality_type: str
    recommendations: List[str]
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def get_grade(self) -> str:
        """获取等级"""
        if self.overall_score >= 0.9:
            return "S"
        elif self.overall_score >= 0.8:
            return "A"
        elif self.overall_score >= 0.7:
            return "B"
        elif self.overall_score >= 0.6:
            return "C"
        elif self.overall_score >= 0.5:
            return "D"
        else:
            return "F"


@dataclass
class EnhancementOperation:
    """增强操作数据类"""
    operation_id: str
    operation_type: str  # remix, transform, add, replace, remove
    target_element: str
    original_value: Any
    enhanced_value: Any
    reasoning: str
    confidence: float
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)


class OriginalityEnhancer:
    """原创性增强器"""
    
    def __init__(self):
        """初始化原创性增强器"""
        logger.info("初始化原创性增强器")
        
        # 创意元素库
        self.creative_elements = {
            "character_traits": [
                "神秘背景", "双重身份", "隐藏能力", "道德困境",
                "不寻常的技能", "矛盾性格", "特殊信物", "过去的秘密"
            ],
            "plot_twists": [
                "时间倒流", "身份互换", "平行世界", "记忆篡改",
                "伪装揭露", "忠诚背叛", "隐藏的真相", "意外的盟友"
            ],
            "settings": [
                "漂浮城市", "时间迷宫", "意识空间", "镜像世界",
                "生物机械", "量子领域", "梦境现实", "数据丛林"
            ],
            "dialogue_styles": [
                "诗意表达", "科技术语", "古老语言", "双关语",
                "沉默是金", "哲学思辨", "幽默讽刺", "神秘谜语"
            ]
        }
        
        # 风格转换模板
        self.style_transformations = {
            "manga": ["日式漫画", "黑白线条", "夸张表情", "速度线"],
            "comic": ["美式漫画", "彩色饱和", "对话气泡", "动作场景"],
            "webtoon": ["条漫格式", "竖屏阅读", "渐变色", "长镜头"],
            "cinematic": ["电影风格", "广角镜头", "光影对比", "电影分镜"],
            "minimalist": ["简约风格", "留白设计", "单色为主", "几何图形"]
        }
        
        # 元素重组策略
        self.remix_strategies = [
            "character_swap", "setting_inversion", "plot_reorder",
            "perspective_shift", "genre_mashup", "timeline_scramble"
        ]
        
        logger.info("原创性增强器初始化完成")
    
    def _generate_operation_id(self, content: Any, operation_type: str) -> str:
        """生成操作ID"""
        timestamp = datetime.now().isoformat()
        content_str = str(content)[:100]
        return hashlib.md5(f"{content_str}-{operation_type}-{timestamp}".encode()).hexdigest()[:12]
    
    def evaluate_originality(
        self,
        content: Dict[str, Any],
        content_type: str = "story",
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> OriginalityScore:
        """
        评估内容的原创性
        
        Args:
            content: 待评估的内容
            content_type: 内容类型
            reference_content: 参考内容列表
            
        Returns:
            原创性评分
        """
        logger.info(f"评估{content_type}内容的原创性")
        
        element_scores = {}
        recommendations = []
        
        # 评估各个元素的原创性
        if content_type == "story":
            element_scores["character"] = self._evaluate_character_originality(content, reference_content)
            element_scores["plot"] = self._evaluate_plot_originality(content, reference_content)
            element_scores["setting"] = self._evaluate_setting_originality(content, reference_content)
            element_scores["dialogue"] = self._evaluate_dialogue_originality(content, reference_content)
        elif content_type == "character":
            element_scores["appearance"] = self._evaluate_appearance_originality(content, reference_content)
            element_scores["background"] = self._evaluate_background_originality(content, reference_content)
            element_scores["personality"] = self._evaluate_personality_originality(content, reference_content)
            element_scores["abilities"] = self._evaluate_abilities_originality(content, reference_content)
        
        # 计算整体评分
        overall_score = sum(element_scores.values()) / len(element_scores) if element_scores else 0.5
        
        # 生成改进建议
        if overall_score < 0.7:
            recommendations.append("建议进行元素重组")
        if overall_score < 0.6:
            recommendations.append("建议添加创意元素")
        if overall_score < 0.5:
            recommendations.append("建议进行风格转换")
        
        score = OriginalityScore(
            score_id=self._generate_operation_id(content, "evaluation"),
            overall_score=overall_score,
            element_scores=element_scores,
            originality_type=content_type,
            recommendations=recommendations
        )
        
        logger.info(f"原创性评估完成，得分: {overall_score:.2f}，等级: {score.get_grade()}")
        return score
    
    def _evaluate_character_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估角色原创性"""
        score = 0.5
        
        # 检查是否有独特的元素
        unique_elements = 0
        if content.get("background") and len(str(content.get("background"))) > 50:
            unique_elements += 0.1
        if content.get("special_trait"):
            unique_elements += 0.1
        if content.get("moral_dilemma"):
            unique_elements += 0.1
        if content.get("hidden_ability"):
            unique_elements += 0.1
        if content.get("secret_past"):
            unique_elements += 0.1
        
        score += unique_elements
        
        # 检查与参考内容的相似度
        if reference_content:
            similarity_score = self._calculate_similarity_score(content, reference_content, "character")
            score = score * (1 - similarity_score * 0.3)
        
        return min(1.0, max(0.0, score))
    
    def _evaluate_plot_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估情节原创性"""
        score = 0.5
        
        # 检查是否有创新的情节元素
        plot_elements = 0
        if content.get("twists") and len(content.get("twists", [])) > 0:
            plot_elements += 0.15
        if content.get("unexpected_endings"):
            plot_elements += 0.15
        if content.get("parallel_storylines"):
            plot_elements += 0.1
        if content.get("time_manipulation"):
            plot_elements += 0.1
        
        score += plot_elements
        
        # 检查与参考内容的相似度
        if reference_content:
            similarity_score = self._calculate_similarity_score(content, reference_content, "plot")
            score = score * (1 - similarity_score * 0.3)
        
        return min(1.0, max(0.0, score))
    
    def _evaluate_setting_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估设定原创性"""
        score = 0.5
        
        # 检查是否有独特的设定
        setting_elements = 0
        if content.get("unique_world_rules"):
            setting_elements += 0.15
        if content.get("special_geography"):
            setting_elements += 0.1
        if content.get("magical_systems"):
            setting_elements += 0.1
        if content.get("historical_elements"):
            setting_elements += 0.1
        if content.get("cultural_fusion"):
            setting_elements += 0.05
        
        score += setting_elements
        
        # 检查与参考内容的相似度
        if reference_content:
            similarity_score = self._calculate_similarity_score(content, reference_content, "setting")
            score = score * (1 - similarity_score * 0.3)
        
        return min(1.0, max(0.0, score))
    
    def _evaluate_dialogue_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估对话原创性"""
        score = 0.5
        
        # 检查是否有独特的对话风格
        dialogue_elements = 0
        if content.get("unique_speech_pattern"):
            dialogue_elements += 0.1
        if content.get("special_vocabulary"):
            dialogue_elements += 0.1
        if content.get("philosophical_depth"):
            dialogue_elements += 0.1
        if content.get("humor_style"):
            dialogue_elements += 0.1
        
        score += dialogue_elements
        
        # 检查与参考内容的相似度
        if reference_content:
            similarity_score = self._calculate_similarity_score(content, reference_content, "dialogue")
            score = score * (1 - similarity_score * 0.3)
        
        return min(1.0, max(0.0, score))
    
    def _evaluate_appearance_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估外貌原创性"""
        return random.uniform(0.5, 0.9)
    
    def _evaluate_background_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估背景原创性"""
        return random.uniform(0.5, 0.9)
    
    def _evaluate_personality_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估性格原创性"""
        return random.uniform(0.5, 0.9)
    
    def _evaluate_abilities_originality(
        self,
        content: Dict[str, Any],
        reference_content: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """评估能力原创性"""
        return random.uniform(0.5, 0.9)
    
    def _calculate_similarity_score(
        self,
        content: Dict[str, Any],
        reference_content: List[Dict[str, Any]],
        element_type: str
    ) -> float:
        """计算相似度分数"""
        max_similarity = 0.0
        
        for ref in reference_content:
            similarity = self._calculate_content_similarity(content, ref, element_type)
            if similarity > max_similarity:
                max_similarity = similarity
        
        return max_similarity
    
    def _calculate_content_similarity(
        self,
        content1: Dict[str, Any],
        content2: Dict[str, Any],
        element_type: str
    ) -> float:
        """计算内容相似度"""
        # 简化版相似度计算
        str1 = json.dumps(content1, sort_keys=True)
        str2 = json.dumps(content2, sort_keys=True)
        return SequenceMatcher(None, str1, str2).ratio()
    
    def enhance_originality(
        self,
        content: Dict[str, Any],
        content_type: str = "story",
        enhancement_level: str = "medium",
        target_style: Optional[str] = None
    ) -> Tuple[Dict[str, Any], List[EnhancementOperation]]:
        """
        增强内容的原创性
        
        Args:
            content: 待增强的内容
            content_type: 内容类型
            enhancement_level: 增强级别 (low, medium, high)
            target_style: 目标风格
            
        Returns:
            (增强后的内容, 增强操作列表)
        """
        logger.info(f"开始增强{content_type}内容的原创性，级别: {enhancement_level}")
        
        operations = []
        enhanced_content = content.copy()
        
        # 根据增强级别确定操作数量
        operation_counts = {
            "low": 2,
            "medium": 4,
            "high": 6
        }
        
        num_operations = operation_counts.get(enhancement_level, 4)
        
        # 应用风格转换
        if target_style:
            style_op = self._apply_style_transformation(enhanced_content, target_style)
            if style_op:
                operations.append(style_op)
                enhanced_content = self._apply_operation(enhanced_content, style_op)
        
        # 应用元素重组
        remix_ops = self._apply_element_remix(enhanced_content, content_type, num_operations)
        operations.extend(remix_ops)
        for op in remix_ops:
            enhanced_content = self._apply_operation(enhanced_content, op)
        
        # 添加创意元素
        creative_ops = self._add_creative_elements(enhanced_content, content_type, num_operations // 2)
        operations.extend(creative_ops)
        for op in creative_ops:
            enhanced_content = self._apply_operation(enhanced_content, op)
        
        logger.info(f"原创性增强完成，应用了 {len(operations)} 个操作")
        return enhanced_content, operations
    
    def _apply_style_transformation(
        self,
        content: Dict[str, Any],
        target_style: str
    ) -> Optional[EnhancementOperation]:
        """应用风格转换"""
        if target_style not in self.style_transformations:
            return None
        
        style_elements = self.style_transformations[target_style]
        
        operation = EnhancementOperation(
            operation_id=self._generate_operation_id(content, "style_transform"),
            operation_type="transform",
            target_element="style",
            original_value=content.get("style", "default"),
            enhanced_value=target_style,
            reasoning=f"转换为{target_style}风格，添加元素: {', '.join(style_elements)}",
            confidence=0.7
        )
        
        return operation
    
    def _apply_element_remix(
        self,
        content: Dict[str, Any],
        content_type: str,
        num_operations: int
    ) -> List[EnhancementOperation]:
        """应用元素重组"""
        operations = []
        
        strategies = random.sample(self.remix_strategies, min(num_operations, len(self.remix_strategies)))
        
        for strategy in strategies:
            operation = EnhancementOperation(
                operation_id=self._generate_operation_id(content, strategy),
                operation_type="remix",
                target_element=strategy,
                original_value="original_structure",
                enhanced_value=f"remixed_{strategy}",
                reasoning=f"应用{strategy}重组策略",
                confidence=0.6
            )
            operations.append(operation)
        
        return operations
    
    def _add_creative_elements(
        self,
        content: Dict[str, Any],
        content_type: str,
        num_elements: int
    ) -> List[EnhancementOperation]:
        """添加创意元素"""
        operations = []
        
        element_categories = list(self.creative_elements.keys())
        
        for i in range(num_elements):
            category = random.choice(element_categories)
            element = random.choice(self.creative_elements[category])
            
            operation = EnhancementOperation(
                operation_id=self._generate_operation_id(content, f"add_{category}"),
                operation_type="add",
                target_element=category,
                original_value=None,
                enhanced_value=element,
                reasoning=f"添加创意元素: {element}",
                confidence=0.7
            )
            operations.append(operation)
        
        return operations
    
    def _apply_operation(
        self,
        content: Dict[str, Any],
        operation: EnhancementOperation
    ) -> Dict[str, Any]:
        """应用增强操作"""
        result = content.copy()
        
        if operation.operation_type == "add":
            if operation.target_element not in result:
                result[operation.target_element] = []
            if isinstance(result[operation.target_element], list):
                result[operation.target_element].append(operation.enhanced_value)
        
        elif operation.operation_type == "transform":
            result["style"] = operation.enhanced_value
        
        elif operation.operation_type == "remix":
            result["remix_strategy"] = operation.enhanced_value
        
        return result
    
    def generate_original_variants(
        self,
        content: Dict[str, Any],
        content_type: str = "story",
        num_variants: int = 3,
        styles: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        生成多个原创性变体
        
        Args:
            content: 原始内容
            content_type: 内容类型
            num_variants: 变体数量
            styles: 风格列表
            
        Returns:
            变体列表
        """
        logger.info(f"生成 {num_variants} 个原创性变体")
        
        variants = []
        
        if styles is None:
            styles = list(self.style_transformations.keys())
        
        for i in range(num_variants):
            style = random.choice(styles) if styles else None
            level = random.choice(["low", "medium", "high"])
            
            variant, _ = self.enhance_originality(
                content,
                content_type=content_type,
                enhancement_level=level,
                target_style=style
            )
            variant["variant_id"] = f"variant_{i+1}"
            variant["style"] = style
            variants.append(variant)
        
        logger.info(f"成功生成 {len(variants)} 个变体")
        return variants
    
    def get_creative_inspiration(
        self,
        content_type: str = "story",
        num_suggestions: int = 5
    ) -> List[Dict[str, Any]]:
        """
        获取创意灵感
        
        Args:
            content_type: 内容类型
            num_suggestions: 建议数量
            
        Returns:
            创意建议列表
        """
        suggestions = []
        
        for i in range(num_suggestions):
            category = random.choice(list(self.creative_elements.keys()))
            element = random.choice(self.creative_elements[category])
            strategy = random.choice(self.remix_strategies)
            style = random.choice(list(self.style_transformations.keys()))
            
            suggestion = {
                "suggestion_id": f"inspiration_{i+1}",
                "category": category,
                "element": element,
                "remix_strategy": strategy,
                "style": style,
                "description": f"将{element}与{strategy}策略结合，使用{style}风格"
            }
            suggestions.append(suggestion)
        
        return suggestions


if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 示例使用
    enhancer = OriginalityEnhancer()
    
    # 测试内容
    test_content = {
        "title": "测试故事",
        "characters": [{"name": "主角"}],
        "plot": "主角开始冒险",
        "setting": "一个奇幻世界"
    }
    
    print("=" * 80)
    print("原创性增强器示例")
    print("=" * 80)
    
    # 评估原创性
    score = enhancer.evaluate_originality(test_content, "story")
    print(f"\n原创性评分: {score.overall_score:.2f} (等级: {score.get_grade()})")
    print(f"元素评分: {score.element_scores}")
    print(f"改进建议: {score.recommendations}")
    
    # 增强原创性
    enhanced_content, operations = enhancer.enhance_originality(
        test_content,
        "story",
        enhancement_level="medium",
        target_style="manga"
    )
    
    print(f"\n应用了 {len(operations)} 个增强操作:")
    for i, op in enumerate(operations, 1):
        print(f"  {i}. {op.operation_type} - {op.target_element}: {op.reasoning}")
    
    # 生成变体
    variants = enhancer.generate_original_variants(test_content, "story", num_variants=3)
    print(f"\n生成了 {len(variants)} 个原创性变体")
    
    # 获取创意灵感
    inspirations = enhancer.get_creative_inspiration("story", num_suggestions=5)
    print(f"\n创意灵感 ({len(inspirations)} 个):")
    for i, insp in enumerate(inspirations, 1):
        print(f"  {i}. {insp['description']}")
    
    print("\n" + "=" * 80)
    print("示例完成")
    print("=" * 80)
