
"""
点赞管理器
支持用户点赞、收藏、分享
"""

import os
import json
import logging
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class LikeType(Enum):
    """点赞类型"""
    PROJECT = "project"
    EPISODE = "episode"
    COMMENT = "comment"
    SCENE = "scene"


class SharePlatform(Enum):
    """分享平台"""
    WECHAT = "wechat"
    WEIBO = "weibo"
    QQ = "qq"
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    COPY_LINK = "copy_link"


@dataclass
class LikeRecord:
    """点赞记录"""
    user_id: str
    target_type: LikeType
    target_id: str
    timestamp: str
    project_id: str = None


@dataclass
class FavoriteRecord:
    """收藏记录"""
    user_id: str
    project_id: str
    timestamp: str
    notes: str = None


@dataclass
class ShareRecord:
    """分享记录"""
    user_id: str
    project_id: str
    platform: SharePlatform
    timestamp: str


class LikeManager:
    """点赞管理器"""

    def __init__(self, data_dir='./assets/interaction'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.likes_file = self.data_dir / 'likes.json'
        self.favorites_file = self.data_dir / 'favorites.json'
        self.shares_file = self.data_dir / 'shares.json'
        
        self._likes = {}
        self._favorites = {}
        self._shares = {}
        
        self._load_data()

    def _load_data(self):
        """加载数据"""
        if self.likes_file.exists():
            try:
                with open(self.likes_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key, user_ids in data.items():
                        self._likes[key] = set(user_ids)
            except Exception as e:
                logger.error(f"加载点赞数据失败: {e}")
        
        if self.favorites_file.exists():
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for user_id, favorites in data.items():
                        self._favorites[user_id] = [
                            FavoriteRecord(
                                user_id=fav['user_id'],
                                project_id=fav['project_id'],
                                timestamp=fav['timestamp'],
                                notes=fav.get('notes')
                            )
                            for fav in favorites
                        ]
            except Exception as e:
                logger.error(f"加载收藏数据失败: {e}")
        
        if self.shares_file.exists():
            try:
                with open(self.shares_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for project_id, shares in data.items():
                        self._shares[project_id] = [
                            ShareRecord(
                                user_id=share['user_id'],
                                project_id=share['project_id'],
                                platform=SharePlatform(share['platform']),
                                timestamp=share['timestamp']
                            )
                            for share in shares
                        ]
            except Exception as e:
                logger.error(f"加载分享数据失败: {e}")

    def _get_like_key(self, target_type, target_id):
        """获取点赞键"""
        return f"{target_type.value}:{target_id}"

    def like(self, user_id, target_type, target_id):
        """点赞"""
        key = self._get_like_key(target_type, target_id)
        
        if key not in self._likes:
            self._likes[key] = set()
        
        if user_id in self._likes[key]:
            return False
        
        self._likes[key].add(user_id)
        self._save_likes()
        logger.info(f"用户 {user_id} 点赞了 {target_type.value}:{target_id}")
        return True

    def unlike(self, user_id, target_type, target_id):
        """取消点赞"""
        key = self._get_like_key(target_type, target_id)
        
        if key not in self._likes or user_id not in self._likes[key]:
            return False
        
        self._likes[key].remove(user_id)
        self._save_likes()
        logger.info(f"用户 {user_id} 取消点赞了 {target_type.value}:{target_id}")
        return True

    def is_liked(self, user_id, target_type, target_id):
        """检查是否已点赞"""
        key = self._get_like_key(target_type, target_id)
        return user_id in self._likes.get(key, set())

    def get_like_count(self, target_type, target_id):
        """获取点赞数"""
        key = self._get_like_key(target_type, target_id)
        return len(self._likes.get(key, set()))

    def add_favorite(self, user_id, project_id, notes=None):
        """添加收藏"""
        if user_id not in self._favorites:
            self._favorites[user_id] = []
        
        for fav in self._favorites[user_id]:
            if fav.project_id == project_id:
                return False
        
        self._favorites[user_id].append(FavoriteRecord(
            user_id=user_id,
            project_id=project_id,
            timestamp=datetime.now().isoformat(),
            notes=notes
        ))
        
        self._save_favorites()
        logger.info(f"用户 {user_id} 收藏了项目 {project_id}")
        return True

    def is_favorited(self, user_id, project_id):
        """检查是否已收藏"""
        if user_id not in self._favorites:
            return False
        
        return any(fav.project_id == project_id for fav in self._favorites[user_id])

    def get_user_favorites(self, user_id):
        """获取用户收藏"""
        return self._favorites.get(user_id, [])

    def record_share(self, user_id, project_id, platform):
        """记录分享"""
        record = ShareRecord(
            user_id=user_id,
            project_id=project_id,
            platform=platform,
            timestamp=datetime.now().isoformat()
        )
        
        if project_id not in self._shares:
            self._shares[project_id] = []
        
        self._shares[project_id].append(record)
        self._save_shares()
        
        logger.info(f"用户 {user_id} 分享了项目 {project_id} 到 {platform.value}")
        return record

    def get_share_count(self, project_id):
        """获取分享数"""
        return len(self._shares.get(project_id, []))

    def get_project_stats(self, project_id):
        """获取项目统计"""
        return {
            'project_likes': self.get_like_count(LikeType.PROJECT, project_id),
            'shares': self.get_share_count(project_id)
        }

    def _save_likes(self):
        """保存点赞数据"""
        try:
            data = {key: list(user_ids) for key, user_ids in self._likes.items()}
            with open(self.likes_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存点赞数据失败: {e}")

    def _save_favorites(self):
        """保存收藏数据"""
        try:
            data = {}
            for user_id, favorites in self._favorites.items():
                data[user_id] = [
                    {
                        'user_id': fav.user_id,
                        'project_id': fav.project_id,
                        'timestamp': fav.timestamp,
                        'notes': fav.notes
                    }
                    for fav in favorites
                ]
            with open(self.favorites_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存收藏数据失败: {e}")

    def _save_shares(self):
        """保存分享数据"""
        try:
            data = {}
            for project_id, shares in self._shares.items():
                data[project_id] = [
                    {
                        'user_id': share.user_id,
                        'project_id': share.project_id,
                        'platform': share.platform.value,
                        'timestamp': share.timestamp
                    }
                    for share in shares
                ]
            with open(self.shares_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存分享数据失败: {e}")
