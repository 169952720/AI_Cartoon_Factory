#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
格式转换器
提供视频格式转换功能
"""

import os
import logging
import subprocess
import threading
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class VideoFormat(Enum):
    """视频格式枚举"""
    MP4 = 'mp4'
    WEBM = 'webm'
    MKV = 'mkv'
    AVI = 'avi'
    MOV = 'mov'


class VideoCodec(Enum):
    """视频编码枚举"""
    H264 = 'h264'
    H265 = 'h265'
    VP9 = 'vp9'
    AV1 = 'av1'


class AudioCodec(Enum):
    """音频编码枚举"""
    AAC = 'aac'
    MP3 = 'mp3'
    OPUS = 'opus'
    VORBIS = 'vorbis'


@dataclass
class ConversionOptions:
    """转换选项数据类"""
    output_format: VideoFormat
    video_codec: Optional[VideoCodec] = None
    audio_codec: Optional[AudioCodec] = None
    video_bitrate: Optional[str] = None
    audio_bitrate: Optional[str] = None
    resolution: Optional[str] = None
    fps: Optional[float] = None
    quality: int = 23
    
    def to_ffmpeg_args(self) -> List[str]:
        """转换为FFmpeg参数"""
        args = []
        
        if self.video_codec:
            codec_map = {
                VideoCodec.H264: 'libx264',
                VideoCodec.H265: 'libx265',
                VideoCodec.VP9: 'libvpx-vp9',
                VideoCodec.AV1: 'libaom-av1'
            }
            args.extend(['-c:v', codec_map.get(self.video_codec, 'libx264')])
        
        if self.video_bitrate:
            args.extend(['-b:v', self.video_bitrate])
        
        if self.resolution:
            args.extend(['-s', self.resolution])
        
        if self.fps:
            args.extend(['-r', str(self.fps)])
        
        if self.video_codec == VideoCodec.H264:
            args.extend(['-crf', str(self.quality)])
        
        if self.audio_codec:
            codec_map = {
                AudioCodec.AAC: 'aac',
                AudioCodec.MP3: 'libmp3lame',
                AudioCodec.OPUS: 'libopus',
                AudioCodec.VORBIS: 'libvorbis'
            }
            args.extend(['-c:a', codec_map.get(self.audio_codec, 'aac')])
        
        if self.audio_bitrate:
            args.extend(['-b:a', self.audio_bitrate])
        
        return args


@dataclass
class ConversionTask:
    """转换任务数据类"""
    task_id: str
    input_path: str
    output_path: str
    options: ConversionOptions
    status: str
    progress: float
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error_message: Optional[str] = None


class FormatConverter:
    """格式转换器"""
    
    def __init__(self, output_dir: str = './assets/converted'):
        """
        初始化格式转换器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.tasks: Dict[str, ConversionTask] = {}
        self.active_tasks: set = set()
        self.progress_callbacks: List[Callable] = []
        self.ffmpeg_available = self._check_ffmpeg()
    
    def _check_ffmpeg(self) -> bool:
        """检查FFmpeg是否可用"""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            logger.warning("FFmpeg未找到，格式转换功能不可用")
            return False
    
    def convert(self, input_path: str, 
                options: ConversionOptions,
                output_filename: Optional[str] = None) -> Optional[ConversionTask]:
        """
        转换视频格式
        
        Args:
            input_path: 输入文件路径
            options: 转换选项
            output_filename: 输出文件名
            
        Returns:
            转换任务对象
        """
        import uuid
        
        if not self.ffmpeg_available:
            logger.error("FFmpeg不可用，无法进行格式转换")
            return None
        
        if not os.path.exists(input_path):
            logger.error(f"输入文件不存在: {input_path}")
            return None
        
        task_id = str(uuid.uuid4())[:8]
        
        if not output_filename:
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_filename = f"{base_name}.{options.output_format.value}"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        task = ConversionTask(
            task_id=task_id,
            input_path=input_path,
            output_path=output_path,
            options=options,
            status='pending',
            progress=0.0,
            created_at=datetime.now().isoformat()
        )
        
        self.tasks[task_id] = task
        
        thread = threading.Thread(
            target=self._conversion_worker,
            args=(task,),
            daemon=True
        )
        thread.start()
        
        logger.info(f"开始格式转换: {input_path} -> {output_path}")
        return task
    
    def _conversion_worker(self, task: ConversionTask):
        """转换工作线程"""
        import time
        
        task.status = 'converting'
        task.started_at = datetime.now().isoformat()
        self._notify_progress(task)
        
        try:
            ffmpeg_args = [
                'ffmpeg',
                '-i', task.input_path,
                '-y',
                *task.options.to_ffmpeg_args(),
                task.output_path
            ]
            
            process = subprocess.Popen(
                ffmpeg_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            while process.poll() is None:
                time.sleep(0.1)
                task.progress = min(task.progress + 0.01, 0.99)
                self._notify_progress(task)
            
            if process.returncode == 0:
                task.status = 'completed'
                task.progress = 1.0
                task.completed_at = datetime.now().isoformat()
                logger.info(f"格式转换完成: {task.output_path}")
            else:
                raise Exception(f"FFmpeg返回错误码: {process.returncode}")
        
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            logger.error(f"格式转换失败: {e}")
        
        self._notify_progress(task)
    
    def get_video_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        获取视频信息
        
        Args:
            file_path: 视频文件路径
            
        Returns:
            视频信息字典
        """
        if not self.ffmpeg_available:
            return None
        
        try:
            result = subprocess.run(
                ['ffprobe', '-v', 'quiet', '-print_format', 'json', 
                 '-show_format', '-show_streams', file_path],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                import json
                return json.loads(result.stdout)
        
        except Exception as e:
            logger.error(f"获取视频信息失败: {e}")
        
        return None
    
    def get_task(self, task_id: str) -> Optional[ConversionTask]:
        """
        获取转换任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            转换任务对象
        """
        return self.tasks.get(task_id)
    
    def list_tasks(self) -> List[ConversionTask]:
        """
        列出所有转换任务
        
        Returns:
            转换任务列表
        """
        return list(self.tasks.values())
    
    def register_progress_callback(self, callback: Callable):
        """
        注册进度回调
        
        Args:
            callback: 回调函数
        """
        self.progress_callbacks.append(callback)
    
    def _notify_progress(self, task: ConversionTask):
        """通知进度更新"""
        for callback in self.progress_callbacks:
            try:
                callback(task)
            except Exception as e:
                logger.error(f"进度回调失败: {e}")
    
    @staticmethod
    def get_preset_options(preset: str = 'balanced') -> ConversionOptions:
        """
        获取预设转换选项
        
        Args:
            preset: 预设名称
            
        Returns:
            转换选项对象
        """
        presets = {
            'fast': ConversionOptions(
                output_format=VideoFormat.MP4,
                video_codec=VideoCodec.H264,
                audio_codec=AudioCodec.AAC,
                quality=28
            ),
            'balanced': ConversionOptions(
                output_format=VideoFormat.MP4,
                video_codec=VideoCodec.H264,
                audio_codec=AudioCodec.AAC,
                quality=23
            ),
            'high_quality': ConversionOptions(
                output_format=VideoFormat.MP4,
                video_codec=VideoCodec.H264,
                audio_codec=AudioCodec.AAC,
                quality=18
            ),
            'web': ConversionOptions(
                output_format=VideoFormat.WEBM,
                video_codec=VideoCodec.VP9,
                audio_codec=AudioCodec.OPUS
            )
        }
        
        return presets.get(preset, presets['balanced'])
