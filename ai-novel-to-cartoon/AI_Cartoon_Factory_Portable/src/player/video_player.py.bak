#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频播放器核心模块
提供基础播放控制、画质切换等功能
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class VideoQuality(Enum):
    """视频画质枚举"""
    SD = 'sd'
    HD = 'hd'
    FHD = 'fhd'
    QHD = 'qhd'
    UHD = 'uhd'


class PlaybackState(Enum):
    """播放状态枚举"""
    STOPPED = 'stopped'
    PLAYING = 'playing'
    PAUSED = 'paused'
    BUFFERING = 'buffering'
    ENDED = 'ended'


@dataclass
class VideoInfo:
    """视频信息数据类"""
    video_id: str
    title: str
    file_path: str
    duration: float
    width: int
    height: int
    fps: float
    file_size: int
    quality: VideoQuality
    thumbnail_path: Optional[str] = None
    created_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['quality'] = self.quality.value
        return data


class VideoPlayer:
    """视频播放器类"""
    
    def __init__(self, videos_dir: str = './assets/videos'):
        """
        初始化视频播放器
        
        Args:
            videos_dir: 视频文件目录
        """
        self.videos_dir = videos_dir
        os.makedirs(videos_dir, exist_ok=True)
        self.current_video: Optional[VideoInfo] = None
        self.playback_state: PlaybackState = PlaybackState.STOPPED
        self.current_time: float = 0.0
        self.playback_speed: float = 1.0
        self.volume: float = 1.0
        self.is_muted: bool = False
        self.current_quality: VideoQuality = VideoQuality.HD
        self.play_history: List[Dict[str, Any]] = []
        self._load_play_history()
    
    def _load_play_history(self):
        """加载播放历史"""
        history_file = os.path.join(self.videos_dir, 'play_history.json')
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    self.play_history = json.load(f)
            except Exception as e:
                logger.error(f"加载播放历史失败: {e}")
    
    def _save_play_history(self):
        """保存播放历史"""
        history_file = os.path.join(self.videos_dir, 'play_history.json')
        try:
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.play_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存播放历史失败: {e}")
    
    def load_video(self, video_path: str) -> Optional[VideoInfo]:
        """
        加载视频文件
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频信息对象
        """
        try:
            if not os.path.exists(video_path):
                logger.error(f"视频文件不存在: {video_path}")
                return None
            
            video_id = os.path.splitext(os.path.basename(video_path))[0]
            
            video_info = VideoInfo(
                video_id=video_id,
                title=video_id,
                file_path=video_path,
                duration=self._get_video_duration(video_path),
                width=1920,
                height=1080,
                fps=24.0,
                file_size=os.path.getsize(video_path),
                quality=self.current_quality,
                created_at=os.path.getctime(video_path)
            )
            
            self.current_video = video_info
            self.current_time = 0.0
            self.playback_state = PlaybackState.STOPPED
            
            logger.info(f"视频加载成功: {video_path}")
            return video_info
            
        except Exception as e:
            logger.error(f"加载视频失败: {e}")
            return None
    
    def _get_video_duration(self, video_path: str) -> float:
        """
        获取视频时长（简化版）
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频时长（秒）
        """
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            cap.release()
            if fps > 0:
                return frame_count / fps
        except ImportError:
            pass
        except Exception as e:
            logger.error(f"获取视频时长失败: {e}")
        
        return 60.0
    
    def play(self):
        """开始播放"""
        if self.current_video:
            self.playback_state = PlaybackState.PLAYING
            self._add_to_history()
            logger.info(f"开始播放: {self.current_video.title}")
    
    def pause(self):
        """暂停播放"""
        if self.playback_state == PlaybackState.PLAYING:
            self.playback_state = PlaybackState.PAUSED
            logger.info(f"暂停播放: {self.current_video.title if self.current_video else ''}")
    
    def stop(self):
        """停止播放"""
        self.playback_state = PlaybackState.STOPPED
        self.current_time = 0.0
        logger.info("停止播放")
    
    def seek(self, time_seconds: float):
        """
        跳转到指定时间
        
        Args:
            time_seconds: 目标时间（秒）
        """
        if self.current_video:
            self.current_time = max(0, min(time_seconds, self.current_video.duration))
            logger.info(f"跳转到: {self.current_time:.1f}秒")
    
    def set_playback_speed(self, speed: float):
        """
        设置播放速度
        
        Args:
            speed: 播放速度（0.5x - 2.0x）
        """
        self.playback_speed = max(0.5, min(speed, 2.0))
        logger.info(f"播放速度: {self.playback_speed}x")
    
    def set_volume(self, volume: float):
        """
        设置音量
        
        Args:
            volume: 音量（0.0 - 1.0）
        """
        self.volume = max(0.0, min(volume, 1.0))
        if self.volume > 0:
            self.is_muted = False
        logger.info(f"音量: {self.volume:.1%}")
    
    def toggle_mute(self):
        """切换静音状态"""
        self.is_muted = not self.is_muted
        logger.info(f"静音: {self.is_muted}")
    
    def set_quality(self, quality: VideoQuality):
        """
        设置画质
        
        Args:
            quality: 画质等级
        """
        self.current_quality = quality
        logger.info(f"画质: {quality.value}")
    
    def _add_to_history(self):
        """添加到播放历史"""
        if self.current_video:
            from datetime import datetime
            record = {
                'video_id': self.current_video.video_id,
                'title': self.current_video.title,
                'watched_at': datetime.now().isoformat(),
                'duration': self.current_video.duration
            }
            self.play_history.insert(0, record)
            if len(self.play_history) > 100:
                self.play_history = self.play_history[:100]
            self._save_play_history()
    
    def get_play_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取播放历史
        
        Args:
            limit: 返回记录数量限制
            
        Returns:
            播放历史列表
        """
        return self.play_history[:limit]
    
    def get_current_state(self) -> Dict[str, Any]:
        """
        获取当前播放状态
        
        Returns:
            播放状态字典
        """
        return {
            'video': self.current_video.to_dict() if self.current_video else None,
            'state': self.playback_state.value,
            'current_time': self.current_time,
            'speed': self.playback_speed,
            'volume': self.volume,
            'is_muted': self.is_muted,
            'quality': self.current_quality.value
        }
    
    def list_videos(self) -> List[VideoInfo]:
        """
        列出所有可用视频
        
        Returns:
            视频信息列表
        """
        videos = []
        if os.path.exists(self.videos_dir):
            for filename in os.listdir(self.videos_dir):
                if filename.endswith(('.mp4', '.webm', '.mkv', '.avi')):
                    video_path = os.path.join(self.videos_dir, filename)
                    video_info = self.load_video(video_path)
                    if video_info:
                        videos.append(video_info)
        
        return videos
