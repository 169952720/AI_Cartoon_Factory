#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
质量评估器
提供自动质量评估功能
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class QualityAspect(Enum):
    """质量方面枚举"""
    VISUAL = 'visual'
    AUDIO = 'audio'
    STORY = 'story'
    COHERENCE = 'coherence'
    ORIGINALITY = 'originality'


class QualityRating(Enum):
    """质量评级枚举"""
    POOR = 1
    FAIR = 2
    GOOD = 3
    VERY_GOOD = 4
    EXCELLENT = 5


@dataclass
class QualityScore:
    """质量分数"""
    aspect: QualityAspect
    score: float
    rating: QualityRating
    comment: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'aspect': self.aspect.value,
            'score': self.score,
            'rating': self.rating.value,
            'comment': self.comment
        }


@dataclass
class QualityReport:
    """质量报告"""
    report_id: str
    project_id: str
    episode_number: int
    overall_score: float
    overall_rating: QualityRating
    aspect_scores: List[QualityScore]
    created_at: str
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'report_id': self.report_id,
            'project_id': self.project_id,
            'episode_number': self.episode_number,
            'overall_score': self.overall_score,
            'overall_rating': self.overall_rating.value,
            'aspect_scores': [s.to_dict() for s in self.aspect_scores],
            'created_at': self.created_at,
            'recommendations': self.recommendations
        }


class QualityEvaluator:
    """质量评估器"""
    
    def __init__(self, reports_dir: str = './assets/quality_reports'):
        """
        初始化质量评估器
        
        Args:
            reports_dir: 报告保存目录
        """
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        self._reports: Dict[str, QualityReport] = {}
        self._load_reports()
    
    def _load_reports(self) -> None:
        """加载报告"""
        if os.path.exists(self.reports_dir):
            for filename in os.listdir(self.reports_dir):
                if filename.endswith('.json'):
                    report_path = os.path.join(self.reports_dir, filename)
                    try:
                        with open(report_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            report = self._dict_to_report(data)
                            self._reports[report.report_id] = report
                    except Exception as e:
                        logger.error(f"加载报告失败: {filename}, 错误: {e}")
    
    def _dict_to_report(self, data: Dict[str, Any]) -> QualityReport:
        """字典转换为报告"""
        aspect_scores = []
        for score_data in data.get('aspect_scores', []):
            score = QualityScore(
                aspect=QualityAspect(score_data['aspect']),
                score=score_data['score'],
                rating=QualityRating(score_data['rating']),
                comment=score_data.get('comment')
            )
            aspect_scores.append(score)
        
        return QualityReport(
            report_id=data['report_id'],
            project_id=data['project_id'],
            episode_number=data['episode_number'],
            overall_score=data['overall_score'],
            overall_rating=QualityRating(data['overall_rating']),
            aspect_scores=aspect_scores,
            created_at=data['created_at'],
            recommendations=data.get('recommendations', [])
        )
    
    def _save_report(self, report: QualityReport) -> None:
        """保存报告"""
        report_path = os.path.join(self.reports_dir, f'{report.report_id}.json')
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
            self._reports[report.report_id] = report
            logger.info(f"质量报告保存成功: {report.report_id}")
        except Exception as e:
            logger.error(f"保存质量报告失败: {e}")
    
    def _score_to_rating(self, score: float) -> QualityRating:
        """分数转换为评级"""
        if score >= 4.5:
            return QualityRating.EXCELLENT
        elif score >= 3.5:
            return QualityRating.VERY_GOOD
        elif score >= 2.5:
            return QualityRating.GOOD
        elif score >= 1.5:
            return QualityRating.FAIR
        else:
            return QualityRating.POOR
    
    def evaluate_content(self, project_id: str, episode_number: int,
                        content_data: Dict[str, Any]) -> QualityReport:
        """
        评估内容质量
        
        Args:
            project_id: 项目ID
            episode_number: 集数
            content_data: 内容数据
            
        Returns:
            质量报告
        """
        import uuid
        
        report_id = str(uuid.uuid4())[:8]
        
        aspect_scores = []
        recommendations = []
        
        aspects = [
            QualityAspect.VISUAL,
            QualityAspect.AUDIO,
            QualityAspect.STORY,
            QualityAspect.COHERENCE,
            QualityAspect.ORIGINALITY
        ]
        
        for aspect in aspects:
            score = self._evaluate_aspect(aspect, content_data)
            rating = self._score_to_rating(score)
            comment = self._generate_comment(aspect, score)
            
            aspect_score = QualityScore(
                aspect=aspect,
                score=score,
                rating=rating,
                comment=comment
            )
            aspect_scores.append(aspect_score)
            
            rec = self._generate_recommendation(aspect, score)
            if rec:
                recommendations.append(rec)
        
        overall_score = sum(s.score for s in aspect_scores) / len(aspect_scores)
        overall_rating = self._score_to_rating(overall_score)
        
        report = QualityReport(
            report_id=report_id,
            project_id=project_id,
            episode_number=episode_number,
            overall_score=overall_score,
            overall_rating=overall_rating,
            aspect_scores=aspect_scores,
            created_at=datetime.now().isoformat(),
            recommendations=recommendations
        )
        
        self._save_report(report)
        return report
    
    def _evaluate_aspect(self, aspect: QualityAspect, 
                        content_data: Dict[str, Any]) -> float:
        """
        评估特定方面
        
        Args:
            aspect: 质量方面
            content_data: 内容数据
            
        Returns:
            分数 (1.0 - 5.0)
        """
        import random
        
        base_score = 3.0
        
        if aspect == QualityAspect.VISUAL:
            scenes = content_data.get('scenes', [])
            if len(scenes) >= 3:
                base_score += 0.5
        
        elif aspect == QualityAspect.AUDIO:
            dialogues = content_data.get('dialogues', [])
            if len(dialogues) >= 5:
                base_score += 0.5
        
        elif aspect == QualityAspect.STORY:
            theme = content_data.get('theme', '')
            if theme:
                base_score += 0.3
        
        elif aspect == QualityAspect.COHERENCE:
            characters = content_data.get('characters', [])
            if len(characters) >= 2:
                base_score += 0.4
        
        elif aspect == QualityAspect.ORIGINALITY:
            base_score += 0.2
        
        variation = random.uniform(-0.3, 0.3)
        final_score = max(1.0, min(5.0, base_score + variation))
        
        return round(final_score, 2)
    
    def _generate_comment(self, aspect: QualityAspect, score: float) -> str:
        """生成评价语"""
        comments = {
            QualityAspect.VISUAL: [
                (4.0, "视觉效果出色"),
                (3.0, "视觉效果良好"),
                (2.0, "视觉效果一般"),
                (1.0, "视觉效果需要改进")
            ],
            QualityAspect.AUDIO: [
                (4.0, "音频质量优秀"),
                (3.0, "音频质量良好"),
                (2.0, "音频质量一般"),
                (1.0, "音频质量需要改进")
            ],
            QualityAspect.STORY: [
                (4.0, "故事情节引人入胜"),
                (3.0, "故事情节良好"),
                (2.0, "故事情节一般"),
                (1.0, "故事情节需要改进")
            ],
            QualityAspect.COHERENCE: [
                (4.0, "整体连贯性优秀"),
                (3.0, "整体连贯性良好"),
                (2.0, "整体连贯性一般"),
                (1.0, "整体连贯性需要改进")
            ],
            QualityAspect.ORIGINALITY: [
                (4.0, "原创性很高"),
                (3.0, "原创性良好"),
                (2.0, "原创性一般"),
                (1.0, "原创性需要提高")
            ]
        }
        
        aspect_comments = comments.get(aspect, [])
        for threshold, comment in aspect_comments:
            if score >= threshold:
                return comment
        
        return "需要评估"
    
    def _generate_recommendation(self, aspect: QualityAspect, score: float) -> Optional[str]:
        """生成改进建议"""
        if score >= 4.0:
            return None
        
        recommendations = {
            QualityAspect.VISUAL: "建议增加更多视觉细节和场景变化",
            QualityAspect.AUDIO: "建议优化音频质量和背景音乐",
            QualityAspect.STORY: "建议丰富故事情节和角色发展",
            QualityAspect.COHERENCE: "建议增强各场景之间的过渡和连贯性",
            QualityAspect.ORIGINALITY: "建议增加更多原创元素和创新点"
        }
        
        return recommendations.get(aspect)
    
    def get_report(self, report_id: str) -> Optional[QualityReport]:
        """
        获取报告
        
        Args:
            report_id: 报告ID
            
        Returns:
            质量报告
        """
        return self._reports.get(report_id)
    
    def get_project_reports(self, project_id: str) -> List[QualityReport]:
        """
        获取项目的所有报告
        
        Args:
            project_id: 项目ID
            
        Returns:
            质量报告列表
        """
        reports = [r for r in self._reports.values() if r.project_id == project_id]
        reports.sort(key=lambda x: x.episode_number)
        return reports
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        if not self._reports:
            return {'total_reports': 0}
        
        avg_score = sum(r.overall_score for r in self._reports.values()) / len(self._reports)
        
        rating_counts = {}
        for report in self._reports.values():
            rating = report.overall_rating.value
            rating_counts[rating] = rating_counts.get(rating, 0) + 1
        
        return {
            'total_reports': len(self._reports),
            'average_score': round(avg_score, 2),
            'rating_distribution': rating_counts
        }
