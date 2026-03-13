#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕管理器
提供字幕加载、显示、多语言支持等功能
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class SubtitleFormat(Enum):
    """字幕格式枚举"""
    SRT = 'srt'
    VTT = 'vtt'
    ASS = 'ass'
    JSON = 'json'


@dataclass
class SubtitleCue:
    """字幕条目数据类"""
    cue_id: str
    start_time: float
    end_time: float
    text: str
    speaker: Optional[str] = None
    style: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)


@dataclass
class SubtitleTrack:
    """字幕轨道数据类"""
    track_id: str
    language: str
    language_name: str
    format: SubtitleFormat
    cues: List[SubtitleCue]
    is_default: bool = False
    is_forced: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'track_id': self.track_id,
            'language': self.language,
            'language_name': self.language_name,
            'format': self.format.value,
            'cues': [cue.to_dict() for cue in self.cues],
            'is_default': self.is_default,
            'is_forced': self.is_forced
        }


class SubtitleManager:
    """字幕管理器"""
    
    def __init__(self, subtitles_dir: str = './assets/subtitles'):
        """
        初始化字幕管理器
        
        Args:
            subtitles_dir: 字幕文件目录
        """
        self.subtitles_dir = subtitles_dir
        os.makedirs(subtitles_dir, exist_ok=True)
        self.current_track: Optional[SubtitleTrack] = None
        self.tracks: Dict[str, SubtitleTrack] = {}
        self.is_enabled: bool = True
        self.font_size: int = 24
        self.font_color: str = '#ffffff'
        self.background_color: str = '#00000080'
    
    def load_subtitle(self, file_path: str, language: str = 'zh', 
                     language_name: str = '中文') -> Optional[SubtitleTrack]:
        """
        加载字幕文件
        
        Args:
            file_path: 字幕文件路径
            language: 语言代码
            language_name: 语言名称
            
        Returns:
            字幕轨道对象
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"字幕文件不存在: {file_path}")
                return None
            
            ext = os.path.splitext(file_path)[1].lower()[1:]
            
            if ext == 'srt':
                cues = self._parse_srt(file_path)
                subtitle_format = SubtitleFormat.SRT
            elif ext == 'vtt':
                cues = self._parse_vtt(file_path)
                subtitle_format = SubtitleFormat.VTT
            elif ext == 'json':
                cues = self._parse_json(file_path)
                subtitle_format = SubtitleFormat.JSON
            else:
                logger.error(f"不支持的字幕格式: {ext}")
                return None
            
            track_id = os.path.splitext(os.path.basename(file_path))[0]
            
            track = SubtitleTrack(
                track_id=track_id,
                language=language,
                language_name=language_name,
                format=subtitle_format,
                cues=cues
            )
            
            self.tracks[track_id] = track
            if not self.current_track:
                self.current_track = track
            
            logger.info(f"字幕加载成功: {file_path}")
            return track
            
        except Exception as e:
            logger.error(f"加载字幕失败: {e}")
            return None
    
    def _parse_srt(self, file_path: str) -> List[SubtitleCue]:
        """
        解析SRT字幕文件
        
        Args:
            file_path: SRT文件路径
            
        Returns:
            字幕条目列表
        """
        cues = []
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        blocks = content.strip().split('\n\n')
        
        for i, block in enumerate(blocks):
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                time_line = lines[1]
                text = '\n'.join(lines[2:])
                
                start_str, end_str = time_line.split(' --> ')
                start_time = self._srt_time_to_seconds(start_str)
                end_time = self._srt_time_to_seconds(end_str)
                
                cue = SubtitleCue(
                    cue_id=f'cue_{i}',
                    start_time=start_time,
                    end_time=end_time,
                    text=text
                )
                cues.append(cue)
        
        return cues
    
    def _srt_time_to_seconds(self, time_str: str) -> float:
        """SRT时间格式转换为秒"""
        parts = time_str.replace(',', '.').split(':')
        hours = float(parts[0])
        minutes = float(parts[1])
        seconds = float(parts[2])
        return hours * 3600 + minutes * 60 + seconds
    
    def _parse_vtt(self, file_path: str) -> List[SubtitleCue]:
        """
        解析VTT字幕文件
        
        Args:
            file_path: VTT文件路径
            
        Returns:
            字幕条目列表
        """
        cues = []
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        current_cue = None
        cue_index = 0
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('WEBVTT'):
                continue
            
            if '-->' in line:
                if current_cue:
                    cues.append(current_cue)
                
                parts = line.split('-->')
                start_str = parts[0].strip()
                end_str = parts[1].split()[0].strip()
                
                start_time = self._vtt_time_to_seconds(start_str)
                end_time = self._vtt_time_to_seconds(end_str)
                
                current_cue = SubtitleCue(
                    cue_id=f'cue_{cue_index}',
                    start_time=start_time,
                    end_time=end_time,
                    text=''
                )
                cue_index += 1
            
            elif current_cue:
                if current_cue.text:
                    current_cue.text += '\n' + line
                else:
                    current_cue.text = line
        
        if current_cue:
            cues.append(current_cue)
        
        return cues
    
    def _vtt_time_to_seconds(self, time_str: str) -> float:
        """VTT时间格式转换为秒"""
        if '.' not in time_str:
            time_str += '.000'
        
        parts = time_str.split(':')
        if len(parts) == 3:
            hours = float(parts[0])
            minutes = float(parts[1])
            seconds = float(parts[2])
        else:
            hours = 0
            minutes = float(parts[0])
            seconds = float(parts[1])
        
        return hours * 3600 + minutes * 60 + seconds
    
    def _parse_json(self, file_path: str) -> List[SubtitleCue]:
        """
        解析JSON字幕文件
        
        Args:
            file_path: JSON文件路径
            
        Returns:
            字幕条目列表
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        cues = []
        for i, cue_data in enumerate(data.get('cues', [])):
            cue = SubtitleCue(
                cue_id=cue_data.get('cue_id', f'cue_{i}'),
                start_time=cue_data.get('start_time', 0),
                end_time=cue_data.get('end_time', 0),
                text=cue_data.get('text', ''),
                speaker=cue_data.get('speaker'),
                style=cue_data.get('style')
            )
            cues.append(cue)
        
        return cues
    
    def create_subtitle_from_script(self, script_data: Dict[str, Any], 
                                   language: str = 'zh',
                                   language_name: str = '中文') -> Optional[SubtitleTrack]:
        """
        从剧本数据创建字幕
        
        Args:
            script_data: 剧本数据
            language: 语言代码
            language_name: 语言名称
            
        Returns:
            字幕轨道对象
        """
        try:
            cues = []
            current_time = 0.0
            
            for i, dialogue in enumerate(script_data.get('dialogues', [])):
                duration = dialogue.get('duration', 3.0)
                text = dialogue.get('text', '')
                speaker = dialogue.get('speaker', '')
                
                cue = SubtitleCue(
                    cue_id=f'cue_{i}',
                    start_time=current_time,
                    end_time=current_time + duration,
                    text=text,
                    speaker=speaker
                )
                cues.append(cue)
                current_time += duration
            
            import time
            track_id = f'subtitle_{int(time.time())}'
            
            track = SubtitleTrack(
                track_id=track_id,
                language=language,
                language_name=language_name,
                format=SubtitleFormat.JSON,
                cues=cues
            )
            
            self.tracks[track_id] = track
            if not self.current_track:
                self.current_track = track
            
            return track
            
        except Exception as e:
            logger.error(f"从剧本创建字幕失败: {e}")
            return None
    
    def get_cue_at_time(self, time_seconds: float) -> Optional[SubtitleCue]:
        """
        获取指定时间的字幕
        
        Args:
            time_seconds: 时间（秒）
            
        Returns:
            字幕条目
        """
        if not self.current_track:
            return None
        
        for cue in self.current_track.cues:
            if cue.start_time <= time_seconds <= cue.end_time:
                return cue
        
        return None
    
    def select_track(self, track_id: str) -> bool:
        """
        选择字幕轨道
        
        Args:
            track_id: 轨道ID
            
        Returns:
            是否选择成功
        """
        if track_id in self.tracks:
            self.current_track = self.tracks[track_id]
            logger.info(f"字幕轨道已选择: {track_id}")
            return True
        return False
    
    def toggle_subtitles(self):
        """切换字幕显示"""
        self.is_enabled = not self.is_enabled
        logger.info(f"字幕: {'开启' if self.is_enabled else '关闭'}")
    
    def set_font_size(self, size: int):
        """
        设置字幕字体大小
        
        Args:
            size: 字体大小
        """
        self.font_size = max(12, min(size, 48))
        logger.info(f"字幕字体大小: {self.font_size}")
    
    def list_tracks(self) -> List[SubtitleTrack]:
        """
        列出所有字幕轨道
        
        Returns:
            字幕轨道列表
        """
        return list(self.tracks.values())
    
    def export_subtitle(self, track_id: str, output_path: str, 
                       format: SubtitleFormat = SubtitleFormat.SRT) -> bool:
        """
        导出字幕
        
        Args:
            track_id: 轨道ID
            output_path: 输出路径
            format: 输出格式
            
        Returns:
            是否导出成功
        """
        if track_id not in self.tracks:
            return False
        
        track = self.tracks[track_id]
        
        try:
            if format == SubtitleFormat.SRT:
                content = self._to_srt(track.cues)
            elif format == SubtitleFormat.VTT:
                content = self._to_vtt(track.cues)
            else:
                content = json.dumps(track.to_dict(), ensure_ascii=False, indent=2)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"字幕导出成功: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出字幕失败: {e}")
            return False
    
    def _to_srt(self, cues: List[SubtitleCue]) -> str:
        """转换为SRT格式"""
        lines = []
        for i, cue in enumerate(cues, 1):
            start_time = self._seconds_to_srt_time(cue.start_time)
            end_time = self._seconds_to_srt_time(cue.end_time)
            lines.append(f"{i}")
            lines.append(f"{start_time} --> {end_time}")
            lines.append(cue.text)
            lines.append("")
        return "\n".join(lines)
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """秒转换为SRT时间格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:06.3f}".replace('.', ',')
    
    def _to_vtt(self, cues: List[SubtitleCue]) -> str:
        """转换为VTT格式"""
        lines = ["WEBVTT", ""]
        for cue in cues:
            start_time = self._seconds_to_vtt_time(cue.start_time)
            end_time = self._seconds_to_vtt_time(cue.end_time)
            lines.append(f"{start_time} --> {end_time}")
            lines.append(cue.text)
            lines.append("")
        return "\n".join(lines)
    
    def _seconds_to_vtt_time(self, seconds: float) -> str:
        """秒转换为VTT时间格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"
        else:
            return f"{minutes:02d}:{secs:06.3f}"
