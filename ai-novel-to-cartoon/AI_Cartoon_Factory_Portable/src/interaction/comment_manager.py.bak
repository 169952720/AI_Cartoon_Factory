
"""
评论管理器
支持用户评论、回复、点赞、举报
"""

import os
import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from pathlib import Path
import uuid

logger = logging.getLogger(__name__)


class CommentStatus(Enum):
    """评论状态"""
    ACTIVE = "active"
    HIDDEN = "hidden"
    REPORTED = "reported"
    DELETED = "deleted"


@dataclass
class Comment:
    """评论"""
    comment_id: str
    project_id: str
    user_id: str
    username: str
    content: str
    episode_number: int = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    status: CommentStatus = CommentStatus.ACTIVE
    likes: int = 0
    replies: list = field(default_factory=list)
    parent_id: str = None
    reported_count: int = 0

    def to_dict(self):
        """转换为字典"""
        return {
            'comment_id': self.comment_id,
            'project_id': self.project_id,
            'user_id': self.user_id,
            'username': self.username,
            'content': self.content,
            'episode_number': self.episode_number,
            'timestamp': self.timestamp,
            'status': self.status.value,
            'likes': self.likes,
            'replies': [r.to_dict() for r in self.replies],
            'parent_id': self.parent_id,
            'reported_count': self.reported_count
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        comment = cls(
            comment_id=data['comment_id'],
            project_id=data['project_id'],
            user_id=data['user_id'],
            username=data['username'],
            content=data['content'],
            episode_number=data.get('episode_number'),
            timestamp=data['timestamp'],
            status=CommentStatus(data.get('status', 'active')),
            likes=data.get('likes', 0),
            parent_id=data.get('parent_id'),
            reported_count=data.get('reported_count', 0)
        )
        comment.replies = [cls.from_dict(r) for r in data.get('replies', [])]
        return comment


class CommentManager:
    """评论管理器"""

    def __init__(self, data_dir='./assets/comments'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.comments_file = self.data_dir / 'comments.json'
        self._comments = {}
        
        self._load_comments()

    def _load_comments(self):
        """加载评论数据"""
        if self.comments_file.exists():
            try:
                with open(self.comments_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for project_id, comments_data in data.items():
                        self._comments[project_id] = [Comment.from_dict(c) for c in comments_data]
                logger.info(f"加载了评论数据")
            except Exception as e:
                logger.error(f"加载评论失败: {e}")

    def _save_comments(self):
        """保存评论数据"""
        try:
            data = {}
            for project_id, comments in self._comments.items():
                data[project_id] = [c.to_dict() for c in comments]
            
            with open(self.comments_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存评论失败: {e}")

    def add_comment(
        self,
        project_id,
        user_id,
        username,
        content,
        episode_number=None,
        parent_id=None
    ):
        """添加评论"""
        comment_id = f"comment_{uuid.uuid4().hex[:8]}"
        comment = Comment(
            comment_id=comment_id,
            project_id=project_id,
            user_id=user_id,
            username=username,
            content=content,
            episode_number=episode_number,
            parent_id=parent_id
        )
        
        if parent_id:
            self._add_reply(project_id, parent_id, comment)
        else:
            if project_id not in self._comments:
                self._comments[project_id] = []
            self._comments[project_id].append(comment)
        
        self._save_comments()
        logger.info(f"添加评论: {comment_id}")
        return comment

    def _add_reply(self, project_id, parent_id, reply):
        """添加回复"""
        if project_id not in self._comments:
            return
        
        for comment in self._comments[project_id]:
            if comment.comment_id == parent_id:
                comment.replies.append(reply)
                return
            
            if self._find_and_add_reply(comment, parent_id, reply):
                return

    def _find_and_add_reply(self, comment, parent_id, reply):
        """递归查找并添加回复"""
        for r in comment.replies:
            if r.comment_id == parent_id:
                r.replies.append(reply)
                return True
            
            if self._find_and_add_reply(r, parent_id, reply):
                return True
        
        return False

    def get_comments(self, project_id, episode_number=None):
        """获取项目评论"""
        comments = self._comments.get(project_id, [])
        
        if episode_number is not None:
            comments = [c for c in comments if c.episode_number == episode_number]
        
        return sorted(comments, key=lambda x: x.timestamp, reverse=True)
