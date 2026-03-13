import os
import json
import logging

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from pathlib import Path
import uuid


弹幕管理器
支持视频弹幕发送、显示、管理
"""


logger = logging.getLogger(__name__)


class DanmakuPosition(Enum):
    """弹幕位置"""
    TOP = "top"
    MIDDLE = "middle"
    BOTTOM = "bottom"
    SCROLL = "scroll"


class DanmakuColor(Enum):
    """弹幕颜色"""
    WHITE = "#FFFFFF"
    RED = "#FF0000"
    GREEN = "#00FF00"
    BLUE = "#0000FF"
    YELLOW = "#FFFF00"
    CYAN = "#00FFFF"
    MAGENTA = "#FF00FF"
    ORANGE = "#FFA500"
    PURPLE = "#800080"
    PINK = "#FFC0CB"


@dataclass
class Danmaku:
    """弹幕"""
    danmaku_id: str
    project_id: str
    episode_number: int
    user_id: str
    username: str
    content: str
    timestamp: float
    position: DanmakuPosition = DanmakuPosition.SCROLL
    color: DanmakuColor = DanmakuColor.WHITE
    font_size: int = 24
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    is_blocked: bool = False

    def to_dict(self):
        """转换为字典"""
        return {
            'danmaku_id': self.danmaku_id,
            'project_id': self.project_id,
            'episode_number': self.episode_number,
            'user_id': self.user_id,
            'username': self.username,
            'content': self.content,
            'timestamp': self.timestamp,
            'position': self.position.value,
            'color': self.color.value,
            'font_size': self.font_size,
            'created_at': self.created_at,
            'is_blocked': self.is_blocked
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        return cls(
            danmaku_id=data['danmaku_id'],
            project_id=data['project_id'],
            episode_number=data['episode_number'],
            user_id=data['user_id'],
            username=data['username'],
            content=data['content'],
            timestamp=data['timestamp'],
            position=DanmakuPosition(data.get('position', 'scroll')),
            color=DanmakuColor(data.get('color', '#FFFFFF')),
            font_size=data.get('font_size', 24),
            created_at=data['created_at'],
            is_blocked=data.get('is_blocked', False)
        )


class DanmakuManager:
    """弹幕管理器"""

    def __init__(self, data_dir='./assets/danmaku'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self._danmaku = {}
        self._load_all_danmaku()

    def _get_danmaku_file(self, project_id):
        """获取弹幕文件路径"""
        return self.data_dir / f"{project_id}_danmaku.json"

    def _load_all_danmaku(self):
        """加载所有弹幕"""
        for danmaku_file in self.data_dir.glob("*_danmaku.json"):
            project_id = danmaku_file.stem.replace("_danmaku", "")
            self._load_project_danmaku(project_id)

    def _load_project_danmaku(self, project_id):
        """加载项目弹幕"""
        danmaku_file = self._get_danmaku_file(project_id)
        
        if not danmaku_file.exists():
            return
        
        try:
            with open(danmaku_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if project_id not in self._danmaku:
                    self._danmaku[project_id] = {}
                
                for episode_str, danmaku_list in data.items():
                    episode_number = int(episode_str)
                    self._danmaku[project_id][episode_number] = [
                        Danmaku.from_dict(d) for d in danmaku_list
                    ]
            
            logger.info(f"加载了项目 {project_id} 的弹幕")
        except Exception as e:
            logger.error(f"加载弹幕失败: {project_id} - {e}")

    def _save_project_danmaku(self, project_id):
        """保存项目弹幕"""
        if project_id not in self._danmaku:
            return
        
        danmaku_file = self._get_danmaku_file(project_id)
        
        try:
            data = {}
            for episode_number, danmaku_list in self._danmaku[project_id].items():
                data[str(episode_number)] = [d.to_dict() for d in danmaku_list]
            
            with open(danmaku_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存弹幕失败: {project_id} - {e}")

    def send_danmaku(
        self,
        project_id,
        episode_number,
        user_id,
        username,
        content,
        timestamp,
        position=DanmakuPosition.SCROLL,
        color=DanmakuColor.WHITE,
        font_size=24
    ):
        """发送弹幕"""
        danmaku_id = f"danmaku_{uuid.uuid4().hex[:8]}"
        
        danmaku = Danmaku(
            danmaku_id=danmaku_id,
            project_id=project_id,
            episode_number=episode_number,
            user_id=user_id,
            username=username,
            content=content,
            timestamp=timestamp,
            position=position,
            color=color,
            font_size=font_size
        )
        
        if project_id not in self._danmaku:
            self._danmaku[project_id] = {}
        
        if episode_number not in self._danmaku[project_id]:
            self._danmaku[project_id][episode_number] = []
        
        self._danmaku[project_id][episode_number].append(danmaku)
        self._save_project_danmaku(project_id)
        
        logger.info(f"发送弹幕: {danmaku_id}")
        return danmaku

    def get_danmaku(
        self,
        project_id,
        episode_number,
        start_time=None,
        end_time=None
    ):
        """获取弹幕"""
        if project_id not in self._danmaku:
            return []
        
        if episode_number not in self._danmaku[project_id]:
            return []
        
        danmaku_list = [
            d for d in self._danmaku[project_id][episode_number]
            if not d.is_blocked
        ]
        
        if start_time is not None:
            danmaku_list = [d for d in danmaku_list if d.timestamp &gt;= start_time]
        
        if end_time is not None:
            danmaku_list = [d for d in danmaku_list if d.timestamp &lt;= end_time]
        
        return sorted(danmaku_list, key=lambda x: x.timestamp)

    def get_danmaku_count(self, project_id, episode_number=None):
        """获取弹幕数量"""
        if project_id not in self._danmaku:
            return 0
        
        if episode_number is not None:
            if episode_number not in self._danmaku[project_id]:
                return 0
            return len(self._danmaku[project_id][episode_number])
        
        total = 0
        for danmaku_list in self._danmaku[project_id].values():
            total += len(danmaku_list)
        return total

    def block_danmaku(self, danmaku_id, project_id=None):
        """屏蔽弹幕"""
        projects = [project_id] if project_id else self._danmaku.keys()
        
        for pid in projects:
            for episode_number in self._danmaku.get(pid, {}):
                for danmaku in self._danmaku[pid][episode_number]:
                    if danmaku.danmaku_id == danmaku_id:
                        danmaku.is_blocked = True
                        self._save_project_danmaku(pid)
                        logger.info(f"屏蔽弹幕: {danmaku_id}")
                        return True
        
        return False

    def delete_danmaku(self, danmaku_id, project_id=None):
        """删除弹幕"""
        projects = [project_id] if project_id else self._danmaku.keys()
        
        for pid in projects:
            for episode_number in self._danmaku.get(pid, {}):
                original_length = len(self._danmaku[pid][episode_number])
                self._danmaku[pid][episode_number] = [
                    d for d in self._danmaku[pid][episode_number]
                    if d.danmaku_id != danmaku_id
                ]
                
                if len(self._danmaku[pid][episode_number]) &lt; original_length:
                    self._save_project_danmaku(pid)
                    logger.info(f"删除弹幕: {danmaku_id}")
                    return True
        
        return False

    def get_hot_danmaku(self, project_id, episode_number, limit=10):
        """获取热门弹幕（基于内容长度和时间分布）"""
        danmaku_list = self.get_danmaku(project_id, episode_number)
        
        scored_danmaku = []
        for danmaku in danmaku_list:
            score = len(danmaku.content)
            scored_danmaku.append((score, danmaku))
        
        scored_danmaku.sort(key=lambda x: x[0], reverse=True)
        return [d for _, d in scored_danmaku[:limit]]

    def clear_episode_danmaku(self, project_id, episode_number):
        """清空剧集弹幕"""
        if project_id not in self._danmaku:
            return False
        
        if episode_number not in self._danmaku[project_id]:
            return False
        
        del self._danmaku[project_id][episode_number]
        self._save_project_danmaku(project_id)
        logger.info(f"清空剧集弹幕: {project_id} - {episode_number}")
        return True

