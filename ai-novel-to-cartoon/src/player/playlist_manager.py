#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
播放列表管理器
提供播放列表创建、管理、章节跳转等功能
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class PlaylistItem:
    """播放列表项数据类"""
    video_id: str
    title: str
    file_path: str
    duration: float
    thumbnail_path: Optional[str] = None
    episode_number: Optional[int] = None
    chapter_title: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)


@dataclass
class Chapter:
    """章节数据类"""
    chapter_id: str
    title: str
    start_time: float
    end_time: float
    thumbnail_path: Optional[str] = None
    description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)


@dataclass
class Playlist:
    """播放列表数据类"""
    playlist_id: str
    name: str
    description: Optional[str]
    items: List[PlaylistItem]
    chapters: List[Chapter]
    created_at: str
    updated_at: str
    is_public: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'playlist_id': self.playlist_id,
            'name': self.name,
            'description': self.description,
            'items': [item.to_dict() for item in self.items],
            'chapters': [chapter.to_dict() for chapter in self.chapters],
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'is_public': self.is_public
        }


class PlaylistManager:
    """播放列表管理器"""
    
    def __init__(self, playlists_dir: str = './assets/playlists'):
        """
        初始化播放列表管理器
        
        Args:
            playlists_dir: 播放列表保存目录
        """
        self.playlists_dir = playlists_dir
        os.makedirs(playlists_dir, exist_ok=True)
        self.current_playlist: Optional[Playlist] = None
        self.current_item_index: int = 0
        self.playlists: Dict[str, Playlist] = {}
        self._load_all_playlists()
    
    def _load_all_playlists(self):
        """加载所有播放列表"""
        if os.path.exists(self.playlists_dir):
            for filename in os.listdir(self.playlists_dir):
                if filename.endswith('.json'):
                    playlist_path = os.path.join(self.playlists_dir, filename)
                    try:
                        with open(playlist_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            playlist = self._dict_to_playlist(data)
                            self.playlists[playlist.playlist_id] = playlist
                    except Exception as e:
                        logger.error(f"加载播放列表失败: {filename}, 错误: {e}")
    
    def _dict_to_playlist(self, data: Dict[str, Any]) -> Playlist:
        """字典转换为播放列表对象"""
        items = [PlaylistItem(**item) for item in data.get('items', [])]
        chapters = [Chapter(**chapter) for chapter in data.get('chapters', [])]
        
        return Playlist(
            playlist_id=data['playlist_id'],
            name=data['name'],
            description=data.get('description'),
            items=items,
            chapters=chapters,
            created_at=data['created_at'],
            updated_at=data['updated_at'],
            is_public=data.get('is_public', False)
        )
    
    def _save_playlist(self, playlist: Playlist):
        """保存播放列表"""
        playlist_file = os.path.join(self.playlists_dir, f'{playlist.playlist_id}.json')
        try:
            with open(playlist_file, 'w', encoding='utf-8') as f:
                json.dump(playlist.to_dict(), f, ensure_ascii=False, indent=2)
            self.playlists[playlist.playlist_id] = playlist
            logger.info(f"播放列表保存成功: {playlist.name}")
        except Exception as e:
            logger.error(f"保存播放列表失败: {e}")
    
    def create_playlist(self, name: str, description: Optional[str] = None) -> Playlist:
        """
        创建播放列表
        
        Args:
            name: 播放列表名称
            description: 播放列表描述
            
        Returns:
            播放列表对象
        """
        import time
        playlist_id = f'playlist_{int(time.time())}'
        
        playlist = Playlist(
            playlist_id=playlist_id,
            name=name,
            description=description,
            items=[],
            chapters=[],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self._save_playlist(playlist)
        return playlist
    
    def add_item(self, playlist_id: str, item: PlaylistItem) -> bool:
        """
        添加项目到播放列表
        
        Args:
            playlist_id: 播放列表ID
            item: 播放列表项
            
        Returns:
            是否添加成功
        """
        if playlist_id not in self.playlists:
            logger.error(f"播放列表不存在: {playlist_id}")
            return False
        
        playlist = self.playlists[playlist_id]
        playlist.items.append(item)
        playlist.updated_at = datetime.now().isoformat()
        self._save_playlist(playlist)
        return True
    
    def remove_item(self, playlist_id: str, index: int) -> bool:
        """
        从播放列表移除项目
        
        Args:
            playlist_id: 播放列表ID
            index: 项目索引
            
        Returns:
            是否移除成功
        """
        if playlist_id not in self.playlists:
            return False
        
        playlist = self.playlists[playlist_id]
        if 0 <= index < len(playlist.items):
            playlist.items.pop(index)
            playlist.updated_at = datetime.now().isoformat()
            self._save_playlist(playlist)
            return True
        
        return False
    
    def add_chapter(self, playlist_id: str, chapter: Chapter) -> bool:
        """
        添加章节
        
        Args:
            playlist_id: 播放列表ID
            chapter: 章节对象
            
        Returns:
            是否添加成功
        """
        if playlist_id not in self.playlists:
            return False
        
        playlist = self.playlists[playlist_id]
        playlist.chapters.append(chapter)
        playlist.updated_at = datetime.now().isoformat()
        self._save_playlist(playlist)
        return True
    
    def load_playlist(self, playlist_id: str) -> Optional[Playlist]:
        """
        加载播放列表
        
        Args:
            playlist_id: 播放列表ID
            
        Returns:
            播放列表对象
        """
        if playlist_id in self.playlists:
            self.current_playlist = self.playlists[playlist_id]
            self.current_item_index = 0
            logger.info(f"播放列表加载成功: {self.current_playlist.name}")
            return self.current_playlist
        return None
    
    def next_item(self) -> Optional[PlaylistItem]:
        """
        下一个项目
        
        Returns:
            下一个播放列表项
        """
        if self.current_playlist and self.current_item_index < len(self.current_playlist.items) - 1:
            self.current_item_index += 1
            return self.current_playlist.items[self.current_item_index]
        return None
    
    def previous_item(self) -> Optional[PlaylistItem]:
        """
        上一个项目
        
        Returns:
            上一个播放列表项
        """
        if self.current_playlist and self.current_item_index > 0:
            self.current_item_index -= 1
            return self.current_playlist.items[self.current_item_index]
        return None
    
    def go_to_item(self, index: int) -> Optional[PlaylistItem]:
        """
        跳转到指定项目
        
        Args:
            index: 项目索引
            
        Returns:
            播放列表项
        """
        if self.current_playlist and 0 <= index < len(self.current_playlist.items):
            self.current_item_index = index
            return self.current_playlist.items[index]
        return None
    
    def go_to_chapter(self, chapter_id: str) -> Optional[Chapter]:
        """
        跳转到指定章节
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            章节对象
        """
        if self.current_playlist:
            for chapter in self.current_playlist.chapters:
                if chapter.chapter_id == chapter_id:
                    return chapter
        return None
    
    def get_current_item(self) -> Optional[PlaylistItem]:
        """
        获取当前项目
        
        Returns:
            当前播放列表项
        """
        if self.current_playlist and 0 <= self.current_item_index < len(self.current_playlist.items):
            return self.current_playlist.items[self.current_item_index]
        return None
    
    def list_playlists(self) -> List[Playlist]:
        """
        列出所有播放列表
        
        Returns:
            播放列表列表
        """
        return list(self.playlists.values())
    
    def delete_playlist(self, playlist_id: str) -> bool:
        """
        删除播放列表
        
        Args:
            playlist_id: 播放列表ID
            
        Returns:
            是否删除成功
        """
        if playlist_id in self.playlists:
            playlist_file = os.path.join(self.playlists_dir, f'{playlist_id}.json')
            if os.path.exists(playlist_file):
                os.remove(playlist_file)
            del self.playlists[playlist_id]
            if self.current_playlist and self.current_playlist.playlist_id == playlist_id:
                self.current_playlist = None
                self.current_item_index = 0
            return True
        return False
