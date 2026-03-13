#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户反馈管理器
提供用户反馈收集和分析功能
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FeedbackType(Enum):
    """反馈类型枚举"""
    BUG = 'bug'
    FEATURE_REQUEST = 'feature_request'
    GENERAL = 'general'
    CONTENT_QUALITY = 'content_quality'
    USER_EXPERIENCE = 'user_experience'


class FeedbackStatus(Enum):
    """反馈状态枚举"""
    NEW = 'new'
    REVIEWING = 'reviewing'
    IN_PROGRESS = 'in_progress'
    RESOLVED = 'resolved'
    CLOSED = 'closed'


@dataclass
class UserFeedback:
    """用户反馈"""
    feedback_id: str
    user_id: Optional[str]
    type: FeedbackType
    rating: Optional[int]
    content: str
    status: FeedbackStatus
    created_at: str
    updated_at: str
    tags: List[str]
    project_id: Optional[str] = None
    episode_number: Optional[int] = None
    response: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'feedback_id': self.feedback_id,
            'user_id': self.user_id,
            'type': self.type.value,
            'rating': self.rating,
            'content': self.content,
            'status': self.status.value,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'tags': self.tags,
            'project_id': self.project_id,
            'episode_number': self.episode_number,
            'response': self.response
        }


class UserFeedbackManager:
    """用户反馈管理器"""
    
    def __init__(self, feedback_dir: str = './assets/user_feedback'):
        """
        初始化用户反馈管理器
        
        Args:
            feedback_dir: 反馈保存目录
        """
        self.feedback_dir = feedback_dir
        os.makedirs(feedback_dir, exist_ok=True)
        self._feedback: Dict[str, UserFeedback] = {}
        self._load_feedback()
    
    def _load_feedback(self) -> None:
        """加载反馈"""
        if os.path.exists(self.feedback_dir):
            for filename in os.listdir(self.feedback_dir):
                if filename.endswith('.json'):
                    feedback_path = os.path.join(self.feedback_dir, filename)
                    try:
                        with open(feedback_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            feedback = self._dict_to_feedback(data)
                            self._feedback[feedback.feedback_id] = feedback
                    except Exception as e:
                        logger.error(f"加载反馈失败: {filename}, 错误: {e}")
    
    def _dict_to_feedback(self, data: Dict[str, Any]) -> UserFeedback:
        """字典转换为反馈"""
        return UserFeedback(
            feedback_id=data['feedback_id'],
            user_id=data.get('user_id'),
            type=FeedbackType(data['type']),
            rating=data.get('rating'),
            content=data['content'],
            status=FeedbackStatus(data['status']),
            created_at=data['created_at'],
            updated_at=data['updated_at'],
            tags=data.get('tags', []),
            project_id=data.get('project_id'),
            episode_number=data.get('episode_number'),
            response=data.get('response')
        )
    
    def _save_feedback(self, feedback: UserFeedback) -> None:
        """保存反馈"""
        feedback_path = os.path.join(self.feedback_dir, f'{feedback.feedback_id}.json')
        try:
            with open(feedback_path, 'w', encoding='utf-8') as f:
                json.dump(feedback.to_dict(), f, ensure_ascii=False, indent=2)
            self._feedback[feedback.feedback_id] = feedback
            logger.info(f"用户反馈保存成功: {feedback.feedback_id}")
        except Exception as e:
            logger.error(f"保存用户反馈失败: {e}")
    
    def submit_feedback(self, content: str, 
                       feedback_type: FeedbackType = FeedbackType.GENERAL,
                       rating: Optional[int] = None,
                       user_id: Optional[str] = None,
                       project_id: Optional[str] = None,
                       episode_number: Optional[int] = None,
                       tags: Optional[List[str]] = None) -> UserFeedback:
        """
        提交反馈
        
        Args:
            content: 反馈内容
            feedback_type: 反馈类型
            rating: 评分 (1-5)
            user_id: 用户ID
            project_id: 项目ID
            episode_number: 集数
            tags: 标签列表
            
        Returns:
            用户反馈对象
        """
        import uuid
        
        feedback_id = str(uuid.uuid4())[:8]
        
        feedback = UserFeedback(
            feedback_id=feedback_id,
            user_id=user_id,
            type=feedback_type,
            rating=rating,
            content=content,
            status=FeedbackStatus.NEW,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            tags=tags or [],
            project_id=project_id,
            episode_number=episode_number
        )
        
        self._save_feedback(feedback)
        return feedback
    
    def update_status(self, feedback_id: str, 
                     status: FeedbackStatus) -> bool:
        """
        更新状态
        
        Args:
            feedback_id: 反馈ID
            status: 新状态
            
        Returns:
            是否成功
        """
        feedback = self._feedback.get(feedback_id)
        if not feedback:
            return False
        
        feedback.status = status
        feedback.updated_at = datetime.now().isoformat()
        self._save_feedback(feedback)
        return True
    
    def add_response(self, feedback_id: str, 
                    response: str) -> bool:
        """
        添加回复
        
        Args:
            feedback_id: 反馈ID
            response: 回复内容
            
        Returns:
            是否成功
        """
        feedback = self._feedback.get(feedback_id)
        if not feedback:
            return False
        
        feedback.response = response
        feedback.updated_at = datetime.now().isoformat()
        self._save_feedback(feedback)
        return True
    
    def add_tags(self, feedback_id: str, 
                tags: List[str]) -> bool:
        """
        添加标签
        
        Args:
            feedback_id: 反馈ID
            tags: 标签列表
            
        Returns:
            是否成功
        """
        feedback = self._feedback.get(feedback_id)
        if not feedback:
            return False
        
        for tag in tags:
            if tag not in feedback.tags:
                feedback.tags.append(tag)
        
        feedback.updated_at = datetime.now().isoformat()
        self._save_feedback(feedback)
        return True
    
    def get_feedback(self, feedback_id: str) -> Optional[UserFeedback]:
        """
        获取反馈
        
        Args:
            feedback_id: 反馈ID
            
        Returns:
            用户反馈对象
        """
        return self._feedback.get(feedback_id)
    
    def list_feedback(self, 
                     type_filter: Optional[FeedbackType] = None,
                     status_filter: Optional[FeedbackStatus] = None,
                     project_id: Optional[str] = None,
                     limit: int = 100) -> List[UserFeedback]:
        """
        列出反馈
        
        Args:
            type_filter: 类型过滤
            status_filter: 状态过滤
            project_id: 项目ID过滤
            limit: 返回数量限制
            
        Returns:
            反馈列表
        """
        feedbacks = list(self._feedback.values())
        
        if type_filter:
            feedbacks = [f for f in feedbacks if f.type == type_filter]
        
        if status_filter:
            feedbacks = [f for f in feedbacks if f.status == status_filter]
        
        if project_id:
            feedbacks = [f for f in feedbacks if f.project_id == project_id]
        
        feedbacks.sort(key=lambda x: x.created_at, reverse=True)
        
        return feedbacks[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        if not self._feedback:
            return {'total_feedback': 0}
        
        type_counts = {}
        status_counts = {}
        ratings = []
        
        for feedback in self._feedback.values():
            f_type = feedback.type.value
            type_counts[f_type] = type_counts.get(f_type, 0) + 1
            
            f_status = feedback.status.value
            status_counts[f_status] = status_counts.get(f_status, 0) + 1
            
            if feedback.rating:
                ratings.append(feedback.rating)
        
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        return {
            'total_feedback': len(self._feedback),
            'type_distribution': type_counts,
            'status_distribution': status_counts,
            'average_rating': round(avg_rating, 2) if avg_rating > 0 else None
        }
    
    def delete_feedback(self, feedback_id: str) -> bool:
        """
        删除反馈
        
        Args:
            feedback_id: 反馈ID
            
        Returns:
            是否成功
        """
        feedback = self._feedback.get(feedback_id)
        if not feedback:
            return False
        
        feedback_path = os.path.join(self.feedback_dir, f'{feedback_id}.json')
        if os.path.exists(feedback_path):
            os.remove(feedback_path)
        
        del self._feedback[feedback_id]
        return True
