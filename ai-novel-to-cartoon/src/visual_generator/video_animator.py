#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频动画师
负责将静态图片转化为动态视频，添加各种动画效果
"""

import os
import json
import time
import subprocess
import logging
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from dataclasses import dataclass, asdict, field
import random
from enum import Enum
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from config import config
from src.visual_generator.jimeng_client import JimengClient
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)


class AnimationType(Enum):
    """动画类型枚举"""
    PAN_LEFT = "pan_left"          # 向左平移
    PAN_RIGHT = "pan_right"        # 向右平移
    PAN_UP = "pan_up"              # 向上平移
    PAN_DOWN = "pan_down"          # 向下平移
    ZOOM_IN = "zoom_in"            # 放大
    ZOOM_OUT = "zoom_out"          # 缩小
    ROTATE = "rotate"              # 旋转
    SHAKE = "shake"                # 抖动
    FLOAT = "float"                # 浮动
    PULSE = "pulse"                # 脉冲
    DRIFT = "drift"                # 漂移
    CUSTOM = "custom"              # 自定义


class TransitionType(Enum):
    """转场类型枚举"""
    CUT = "cut"                    # 硬切
    FADE = "fade"                  # 淡入淡出
    DISSOLVE = "dissolve"          # 溶解
    WIPE = "wipe"                  # 划像
    PUSH = "push"                  # 推动
    SLIDE = "slide"                # 滑动
    ZOOM = "zoom"                  # 缩放
    ROTATE = "rotate"              # 旋转


@dataclass
class AnimationParams:
    """动画参数"""
    duration: float = 5.0          # 动画时长（秒）
    fps: int = 30                  # 帧率
    start_scale: float = 1.0       # 起始缩放
    end_scale: float = 1.2         # 结束缩放
    pan_distance: float = 0.2      # 平移距离（百分比）
    rotation_angle: float = 5.0    # 旋转角度
    shake_intensity: float = 0.01  # 抖动强度
    float_amplitude: float = 0.02  # 浮动幅度
    pulse_frequency: float = 1.0   # 脉冲频率
    drift_speed: float = 0.1       # 漂移速度
    ease_type: str = "sine_in_out" # 缓动类型


@dataclass
class VideoAnimation:
    """视频动画数据类"""
    animation_id: str
    source_image: str
    animation_type: AnimationType
    output_video: str
    params: AnimationParams
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['animation_type'] = self.animation_type.value
        return data
    
    def save(self, filepath: str) -> bool:
        """保存到文件"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存视频动画失败: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['VideoAnimation']:
        """从文件加载"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            data['animation_type'] = AnimationType(data['animation_type'])
            data['params'] = AnimationParams(**data['params'])
            
            return cls(**data)
        except Exception as e:
            logger.error(f"加载视频动画失败: {e}")
            return None


class VideoAnimator:
    """视频动画师"""
    
    def __init__(self, jimeng_client: Optional[JimengClient] = None, output_dir: Optional[str] = None):
        """
        初始化视频动画师
        
        Args:
            jimeng_client: Jimeng API客户端
            output_dir: 输出目录
        """
        self.jimeng_client = jimeng_client or JimengClient()
        self.output_dir = output_dir or os.path.join(config.ASSETS_DIR, "video_animations")
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # 确保目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 动画模板
        self.animation_templates = {
            "basic": {
                "name": "基础动画",
                "description": "简单的角色动画",
                "duration": 3,
                "style": "anime"
            },
            "action": {
                "name": "动作动画",
                "description": "激烈的动作场景",
                "duration": 5,
                "style": "dynamic"
            },
            "emotional": {
                "name": "情感动画",
                "description": "情感表达场景",
                "duration": 4,
                "style": "expressive"
            },
            "cinematic": {
                "name": "电影风格",
                "description": "电影级别的动画效果",
                "duration": 6,
                "style": "cinematic"
            }
        }
        
        # 动画配置
        self.animation_configs = {
            AnimationType.PAN_LEFT: {
                "description": "向左平移",
                "default_params": AnimationParams(pan_distance=0.2),
                "motion_prompt": "镜头缓慢向左平移，展示全景"
            },
            AnimationType.PAN_RIGHT: {
                "description": "向右平移",
                "default_params": AnimationParams(pan_distance=-0.2),
                "motion_prompt": "镜头缓慢向右平移，展示全景"
            },
            AnimationType.PAN_UP: {
                "description": "向上平移",
                "default_params": AnimationParams(pan_distance=0.1),
                "motion_prompt": "镜头缓慢向上平移，展示细节"
            },
            AnimationType.PAN_DOWN: {
                "description": "向下平移",
                "default_params": AnimationParams(pan_distance=-0.1),
                "motion_prompt": "镜头缓慢向下平移，展示环境"
            },
            AnimationType.ZOOM_IN: {
                "description": "放大",
                "default_params": AnimationParams(end_scale=1.5),
                "motion_prompt": "镜头缓慢推近，突出主体"
            },
            AnimationType.ZOOM_OUT: {
                "description": "缩小",
                "default_params": AnimationParams(end_scale=0.8),
                "motion_prompt": "镜头缓慢拉远，展示环境"
            },
            AnimationType.ROTATE: {
                "description": "旋转",
                "default_params": AnimationParams(rotation_angle=10.0),
                "motion_prompt": "镜头缓慢旋转，增加动态感"
            },
            AnimationType.SHAKE: {
                "description": "抖动",
                "default_params": AnimationParams(shake_intensity=0.02),
                "motion_prompt": "轻微抖动，增加紧张感"
            },
            AnimationType.FLOAT: {
                "description": "浮动",
                "default_params": AnimationParams(float_amplitude=0.03),
                "motion_prompt": "轻微浮动，梦幻效果"
            },
            AnimationType.PULSE: {
                "description": "脉冲",
                "default_params": AnimationParams(pulse_frequency=2.0),
                "motion_prompt": "脉冲效果，节奏感强"
            },
            AnimationType.DRIFT: {
                "description": "漂移",
                "default_params": AnimationParams(drift_speed=0.15),
                "motion_prompt": "缓慢漂移，电影感"
            }
        }
        
        # 转场配置
        self.transition_configs = {
            TransitionType.FADE: {
                "description": "淡入淡出",
                "duration": 1.0
            },
            TransitionType.DISSOLVE: {
                "description": "溶解",
                "duration": 1.5
            },
            TransitionType.WIPE: {
                "description": "划像",
                "duration": 1.0
            },
            TransitionType.PUSH: {
                "description": "推动",
                "duration": 1.0
            }
        }
        
        # 检查FFmpeg
        self.ffmpeg_available = self._check_ffmpeg()
        
    def _check_ffmpeg(self) -> bool:
        """检查FFmpeg是否可用"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except FileNotFoundError:
            logger.warning("FFmpeg未找到，部分功能将不可用")
            return False
        except Exception as e:
            logger.error(f"检查FFmpeg失败: {e}")
            return False
    
    def animate_image(
        self,
        image_path: str,
        animation_type: AnimationType = AnimationType.PAN_LEFT,
        duration: float = 5.0,
        output_path: Optional[str] = None,
        use_ai_generation: bool = True
    ) -> Optional[VideoAnimation]:
        """
        为图片添加动画
        
        Args:
            image_path: 图片路径
            animation_type: 动画类型
            duration: 动画时长
            output_path: 输出路径
            use_ai_generation: 是否使用AI生成
            
        Returns:
            视频动画对象
        """
        logger.info(f"为图片添加动画: {image_path} ({animation_type.value})")
        
        try:
            # 检查图片文件
            if not os.path.exists(image_path):
                logger.error(f"图片文件不存在: {image_path}")
                return None
            
            # 生成动画ID
            animation_id = self._generate_animation_id(image_path, animation_type)
            
            # 获取动画参数
            if animation_type in self.animation_configs:
                config = self.animation_configs[animation_type]
                params = config["default_params"]
                params.duration = duration
            else:
                params = AnimationParams(duration=duration)
            
            # 生成输出路径
            if not output_path:
                timestamp = int(time.time())
                filename = f"{animation_id}_{timestamp}.mp4"
                output_path = os.path.join(self.output_dir, filename)
            
            # 生成视频
            if use_ai_generation and animation_type != AnimationType.CUSTOM:
                # 使用AI生成视频
                video_path = self._generate_ai_animation(
                    image_path, animation_type, duration, output_path
                )
            else:
                # 使用程序化生成视频
                video_path = self._generate_procedural_animation(
                    image_path, animation_type, params, output_path
                )
            
            if not video_path or not os.path.exists(video_path):
                logger.error("视频生成失败")
                return None
            
            # 创建动画对象
            resolution = self._get_video_resolution(video_path)
            animation = VideoAnimation(
                animation_id=animation_id,
                source_image=image_path,
                animation_type=animation_type,
                output_video=video_path,
                params=params,
                metadata={
                    "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "duration": duration,
                    "fps": params.fps,
                    "resolution": f"{resolution[0]}x{resolution[1]}",
                    "use_ai_generation": use_ai_generation
                }
            )
            
            # 保存动画信息
            info_file = os.path.join(self.output_dir, f"{animation_id}_info.json")
            animation.save(info_file)
            
            logger.info(f"动画生成完成: {video_path}")
            return animation
            
        except Exception as e:
            logger.error(f"为图片添加动画异常: {e}")
            return None
    
    def _generate_animation_id(self, image_path: str, animation_type: AnimationType) -> str:
        """
        生成动画ID
        
        Args:
            image_path: 图片路径
            animation_type: 动画类型
            
        Returns:
            动画ID
        """
        image_name = os.path.basename(image_path).split('.')[0]
        timestamp = int(time.time())
        random_str = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=6))
        return f"anim_{image_name}_{animation_type.value}_{timestamp}_{random_str}"
    
    def _generate_ai_animation(
        self,
        image_path: str,
        animation_type: AnimationType,
        duration: float,
        output_path: str
    ) -> Optional[str]:
        """使用AI生成动画"""
        try:
            # 获取运动描述
            if animation_type in self.animation_configs:
                motion_prompt = self.animation_configs[animation_type]["motion_prompt"]
            else:
                motion_prompt = "镜头缓慢平移，电影感运镜"
            
            # 计算帧数
            fps = 24
            num_frames = int(duration * fps)
            
            # 生成视频
            video_path = self.jimeng_client.image_to_video(
                image_path=image_path,
                motion_prompt=motion_prompt,
                width=1080,
                height=1920,
                save_path=output_path,
                num_frames=num_frames,
                fps=fps
            )
            
            return video_path
            
        except Exception as e:
            logger.error(f"AI生成动画失败: {e}")
            return None
    
    def _generate_procedural_animation(
        self,
        image_path: str,
        animation_type: AnimationType,
        params: AnimationParams,
        output_path: str
    ) -> Optional[str]:
        """使用程序化生成动画"""
        try:
            # 加载图片
            img = Image.open(image_path)
            width, height = img.size
            
            # 计算总帧数
            total_frames = int(params.duration * params.fps)
            
            # 创建视频写入器
            if self.ffmpeg_available:
                return self._create_ffmpeg_animation(
                    img, animation_type, params, output_path, total_frames
                )
            else:
                return self._create_opencv_animation(
                    img, animation_type, params, output_path, total_frames
                )
                
        except Exception as e:
            logger.error(f"程序化生成动画失败: {e}")
            return None
    
    def _create_ffmpeg_animation(
        self,
        img: Image.Image,
        animation_type: AnimationType,
        params: AnimationParams,
        output_path: str,
        total_frames: int
    ) -> Optional[str]:
        """使用FFmpeg创建动画"""
        try:
            # 创建临时目录
            temp_dir = os.path.join(config.TEMP_DIR, "animation_frames")
            os.makedirs(temp_dir, exist_ok=True)
            
            # 生成所有帧
            frames = []
            for i in range(total_frames):
                # 计算进度
                progress = i / (total_frames - 1) if total_frames > 1 else 0
                
                # 生成变换后的图片
                transformed = self._transform_image(img, animation_type, params, progress)
                
                # 保存帧
                frame_path = os.path.join(temp_dir, f"frame_{i:06d}.png")
                transformed.save(frame_path)
                frames.append(frame_path)
            
            # 使用FFmpeg合成视频
            cmd = [
                "ffmpeg",
                "-y",  # 覆盖输出文件
                "-framerate", str(params.fps),
                "-i", os.path.join(temp_dir, "frame_%06d.png"),
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                output_path
            ]
            
            logger.debug(f"执行FFmpeg命令: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                logger.error(f"FFmpeg失败: {result.stderr}")
                return None
            
            # 清理临时文件
            for frame in frames:
                if os.path.exists(frame):
                    os.remove(frame)
            
            return output_path
            
        except subprocess.TimeoutExpired:
            logger.error("FFmpeg超时")
            return None
        except Exception as e:
            logger.error(f"使用FFmpeg创建动画失败: {e}")
            return None
    
    def _create_opencv_animation(
        self,
        img: Image.Image,
        animation_type: AnimationType,
        params: AnimationParams,
        output_path: str,
        total_frames: int
    ) -> Optional[str]:
        """使用OpenCV创建动画"""
        try:
            # 转换图片为OpenCV格式
            img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            height, width = img_cv.shape[:2]
            
            # 创建视频写入器
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(
                output_path,
                fourcc,
                params.fps,
                (width, height)
            )
            
            if not video_writer.isOpened():
                logger.error("无法创建视频写入器")
                return None
            
            # 生成所有帧
            for i in range(total_frames):
                # 计算进度
                progress = i / (total_frames - 1) if total_frames > 1 else 0
                
                # 生成变换后的图片
                transformed = self._transform_image(img, animation_type, params, progress)
                frame_cv = cv2.cvtColor(np.array(transformed), cv2.COLOR_RGB2BGR)
                
                # 写入帧
                video_writer.write(frame_cv)
                
                # 进度更新
                if i % 10 == 0:
                    self.progress.update(f"生成动画帧 {i+1}/{total_frames}", (i+1)/total_frames*100)
            
            # 释放视频写入器
            video_writer.release()
            
            return output_path
            
        except Exception as e:
            logger.error(f"使用OpenCV创建动画失败: {e}")
            return None
    
    def _transform_image(
        self,
        img: Image.Image,
        animation_type: AnimationType,
        params: AnimationParams,
        progress: float
    ) -> Image.Image:
        """变换图片"""
        # 应用缓动函数
        t = self._apply_easing(progress, params.ease_type)
        
        # 计算变换参数
        if animation_type == AnimationType.PAN_LEFT:
            return self._apply_pan(img, params, t, direction="left")
        elif animation_type == AnimationType.PAN_RIGHT:
            return self._apply_pan(img, params, t, direction="right")
        elif animation_type == AnimationType.PAN_UP:
            return self._apply_pan(img, params, t, direction="up")
        elif animation_type == AnimationType.PAN_DOWN:
            return self._apply_pan(img, params, t, direction="down")
        elif animation_type == AnimationType.ZOOM_IN:
            return self._apply_zoom(img, params, t, zoom_in=True)
        elif animation_type == AnimationType.ZOOM_OUT:
            return self._apply_zoom(img, params, t, zoom_in=False)
        elif animation_type == AnimationType.ROTATE:
            return self._apply_rotate(img, params, t)
        elif animation_type == AnimationType.SHAKE:
            return self._apply_shake(img, params, t)
        elif animation_type == AnimationType.FLOAT:
            return self._apply_float(img, params, t)
        elif animation_type == AnimationType.PULSE:
            return self._apply_pulse(img, params, t)
        elif animation_type == AnimationType.DRIFT:
            return self._apply_drift(img, params, t)
        else:
            return img  # 默认不变换
    
    def _apply_pan(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float,
        direction: str = "left"
    ) -> Image.Image:
        """应用平移"""
        width, height = img.size
        
        # 计算平移距离
        pan_x = 0
        pan_y = 0
        
        if direction == "left":
            pan_x = -params.pan_distance * width * t
        elif direction == "right":
            pan_x = params.pan_distance * width * t
        elif direction == "up":
            pan_y = -params.pan_distance * height * t
        elif direction == "down":
            pan_y = params.pan_distance * height * t
        
        # 创建变换后的图片
        new_width = int(width + abs(pan_x))
        new_height = int(height + abs(pan_y))
        
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # 计算位置
        if pan_x < 0:
            x_offset = 0
        else:
            x_offset = int(pan_x)
        
        if pan_y < 0:
            y_offset = 0
        else:
            y_offset = int(pan_y)
        
        result.paste(img, (x_offset, y_offset))
        
        # 裁剪到原始尺寸
        if pan_x < 0:
            x1 = 0
            x2 = width
        else:
            x1 = int(pan_x)
            x2 = int(pan_x) + width
        
        if pan_y < 0:
            y1 = 0
            y2 = height
        else:
            y1 = int(pan_y)
            y2 = int(pan_y) + height
        
        return result.crop((x1, y1, x2, y2))
    
    def _apply_zoom(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float,
        zoom_in: bool = True
    ) -> Image.Image:
        """应用缩放"""
        width, height = img.size
        
        # 计算缩放比例
        if zoom_in:
            scale = params.start_scale + (params.end_scale - params.start_scale) * t
        else:
            scale = params.end_scale + (params.start_scale - params.end_scale) * t
        
        # 计算新尺寸
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        # 缩放图片
        resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # 裁剪到中心
        left = (new_width - width) // 2
        top = (new_height - height) // 2
        right = left + width
        bottom = top + height
        
        return resized.crop((left, top, right, bottom))
    
    def _apply_rotate(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float
    ) -> Image.Image:
        """应用旋转"""
        # 计算旋转角度
        angle = params.rotation_angle * t
        
        # 旋转图片
        rotated = img.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        
        # 裁剪到原始尺寸
        width, height = img.size
        rot_width, rot_height = rotated.size
        
        left = (rot_width - width) // 2
        top = (rot_height - height) // 2
        right = left + width
        bottom = top + height
        
        return rotated.crop((left, top, right, bottom))
    
    def _apply_shake(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float
    ) -> Image.Image:
        """应用抖动"""
        width, height = img.size
        
        # 计算抖动偏移
        import math
        offset_x = math.sin(t * math.pi * 10) * params.shake_intensity * width
        offset_y = math.cos(t * math.pi * 8) * params.shake_intensity * height
        
        # 创建变换后的图片
        new_width = int(width + abs(offset_x) * 2)
        new_height = int(height + abs(offset_y) * 2)
        
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # 计算位置
        x_offset = int((new_width - width) // 2 + offset_x)
        y_offset = int((new_height - height) // 2 + offset_y)
        
        result.paste(img, (x_offset, y_offset))
        
        # 裁剪到中心
        left = (new_width - width) // 2
        top = (new_height - height) // 2
        right = left + width
        bottom = top + height
        
        return result.crop((left, top, right, bottom))
    
    def _apply_float(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float
    ) -> Image.Image:
        """应用浮动"""
        width, height = img.size
        
        # 计算浮动偏移
        import math
        offset_x = math.sin(t * math.pi * 2) * params.float_amplitude * width
        offset_y = math.cos(t * math.pi * 2) * params.float_amplitude * height
        
        # 创建变换后的图片
        new_width = int(width + abs(offset_x) * 2)
        new_height = int(height + abs(offset_y) * 2)
        
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # 计算位置
        x_offset = int((new_width - width) // 2 + offset_x)
        y_offset = int((new_height - height) // 2 + offset_y)
        
        result.paste(img, (x_offset, y_offset))
        
        # 裁剪到中心
        left = (new_width - width) // 2
        top = (new_height - height) // 2
        right = left + width
        bottom = top + height
        
        return result.crop((left, top, right, bottom))
    
    def _apply_pulse(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float
    ) -> Image.Image:
        """应用脉冲"""
        # 计算脉冲缩放
        import math
        pulse = 1.0 + 0.1 * math.sin(t * math.pi * 2 * params.pulse_frequency)
        
        # 计算新尺寸
        width, height = img.size
        new_width = int(width * pulse)
        new_height = int(height * pulse)
        
        # 缩放图片
        resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # 裁剪到中心
        left = (new_width - width) // 2
        top = (new_height - height) // 2
        right = left + width
        bottom = top + height
        
        return resized.crop((left, top, right, bottom))
    
    def _apply_drift(
        self,
        img: Image.Image,
        params: AnimationParams,
        t: float
    ) -> Image.Image:
        """应用漂移"""
        width, height = img.size
        
        # 计算漂移偏移
        offset_x = t * params.drift_speed * width
        offset_y = t * params.drift_speed * height * 0.5
        
        # 创建变换后的图片
        new_width = int(width + abs(offset_x))
        new_height = int(height + abs(offset_y))
        
        result = Image.new('RGB', (new_width, new_height), (0, 0, 0))
        
        # 计算位置
        x_offset = int(offset_x) if offset_x > 0 else 0
        y_offset = int(offset_y) if offset_y > 0 else 0
        
        result.paste(img, (x_offset, y_offset))
        
        # 裁剪到原始尺寸
        if offset_x < 0:
            x1 = 0
            x2 = width
        else:
            x1 = int(offset_x)
            x2 = int(offset_x) + width
        
        if offset_y < 0:
            y1 = 0
            y2 = height
        else:
            y1 = int(offset_y)
            y2 = int(offset_y) + height
        
        return result.crop((x1, y1, x2, y2))
    
    def _apply_easing(self, t: float, ease_type: str) -> float:
        """应用缓动函数"""
        import math
        
        if ease_type == "linear":
            return t
        elif ease_type == "sine_in":
            return 1 - math.cos((t * math.pi) / 2)
        elif ease_type == "sine_out":
            return math.sin((t * math.pi) / 2)
        elif ease_type == "sine_in_out":
            return -(math.cos(math.pi * t) - 1) / 2
        elif ease_type == "quad_in":
            return t * t
        elif ease_type == "quad_out":
            return 1 - (1 - t) * (1 - t)
        elif ease_type == "quad_in_out":
            if t < 0.5:
                return 2 * t * t
            else:
                return 1 - pow(-2 * t + 2, 2) / 2
        elif ease_type == "cubic_in":
            return t * t * t
        elif ease_type == "cubic_out":
            return 1 - pow(1 - t, 3)
        elif ease_type == "cubic_in_out":
            if t < 0.5:
                return 4 * t * t * t
            else:
                return 1 - pow(-2 * t + 2, 3) / 2
        elif ease_type == "expo_in":
            if t == 0:
                return 0
            else:
                return pow(2, 10 * t - 10)
        elif ease_type == "expo_out":
            if t == 1:
                return 1
            else:
                return 1 - pow(2, -10 * t)
        elif ease_type == "expo_in_out":
            if t == 0:
                return 0
            elif t == 1:
                return 1
            elif t < 0.5:
                return pow(2, 20 * t - 10) / 2
            else:
                return (2 - pow(2, -20 * t + 10)) / 2
        else:
            return t
    
    def _generate_animation_id(
        self,
        image_path: str,
        animation_type: AnimationType
    ) -> str:
        """生成动画ID"""
        image_name = Path(image_path).stem
        animation_name = animation_type.value
        timestamp = int(time.time() * 1000) % 1000000
        return f"{image_name}_{animation_name}_{timestamp}"
    
    def _get_video_resolution(self, video_path: str) -> Tuple[int, int]:
        """获取视频分辨率"""
        try:
            if not os.path.exists(video_path):
                return (0, 0)
            
            # 使用OpenCV获取视频信息
            cap = cv2.VideoCapture(video_path)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            cap.release()
            
            return (width, height)
        except:
            return (0, 0)
    
    def create_scene_sequence(
        self,
        scene_images: List[str],
        animations: List[AnimationType],
        durations: List[float],
        output_path: str,
        add_transitions: bool = True
    ) -> Optional[str]:
        """
        创建场景序列
        
        Args:
            scene_images: 场景图片列表
            animations: 动画类型列表
            durations: 动画时长列表
            output_path: 输出路径
            add_transitions: 是否添加转场
            
        Returns:
            视频路径
        """
        logger.info(f"创建场景序列: {len(scene_images)} 个场景")
        
        try:
            if len(scene_images) != len(animations) or len(scene_images) != len(durations):
                logger.error("输入列表长度不一致")
                return None
            
            if not self.ffmpeg_available:
                logger.error("FFmpeg不可用，无法创建场景序列")
                return None
            
            # 生成所有动画
            animation_videos = []
            animation_info = []
            
            for i, (image, anim_type, duration) in enumerate(zip(scene_images, animations, durations)):
                logger.info(f"生成场景 {i+1}/{len(scene_images)}: {anim_type.value}")
                
                # 为每个场景生成动画
                animation = self.animate_image(
                    image_path=image,
                    animation_type=anim_type,
                    duration=duration,
                    use_ai_generation=False
                )
                
                if animation and os.path.exists(animation.output_video):
                    animation_videos.append(animation.output_video)
                    animation_info.append({ 
                        "scene_index": i + 1,
                        "animation_type": anim_type.value,
                        "duration": duration,
                        "video_path": animation.output_video
                    })
                else:
                    logger.error(f"场景 {i+1} 动画生成失败")
            
            if not animation_videos:
                logger.error("没有成功的动画视频")
                return None
            
            # 创建视频列表文件
            list_file = os.path.join(config.TEMP_DIR, f"video_list_{int(time.time())}.txt")
            with open(list_file, 'w', encoding='utf-8') as f:
                for video in animation_videos:
                    f.write(f"file '{os.path.abspath(video)}'\n")
            
            # 使用FFmpeg拼接视频
            cmd = [
                "ffmpeg",
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", list_file,
                "-c", "copy",
                output_path
            ]
            
            # 添加转场效果
            if add_transitions and len(animation_videos) > 1:
                temp_output = os.path.join(config.TEMP_DIR, f"temp_combined_{int(time.time())}.mp4")
                cmd[-1] = temp_output
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                
                if result.returncode == 0 and os.path.exists(temp_output):
                    # 为拼接后的视频添加转场效果
                    final_output = self._add_transitions(temp_output, output_path)
                    if final_output and os.path.exists(final_output):
                        output_path = final_output
                    
                    # 清理临时文件
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                else:
                    logger.error(f"拼接视频失败: {result.stderr}")
                    return None
            else:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                
                if result.returncode != 0:
                    logger.error(f"拼接视频失败: {result.stderr}")
                    return None
            
            # 清理列表文件
            if os.path.exists(list_file):
                os.remove(list_file)
            
            # 保存序列信息
            seq_info = {
                "total_scenes": len(animation_videos),
                "total_duration": sum(durations),
                "output_path": output_path,
                "scenes": animation_info,
                "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
            info_file = output_path.replace('.mp4', '_info.json')
            with open(info_file, 'w', encoding='utf-8') as f:
                json.dump(seq_info, f, ensure_ascii=False, indent=2)
            
            logger.info(f"场景序列创建完成: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"创建场景序列异常: {e}")
            return None
    
    def _add_transitions(
        self,
        input_video: str,
        output_video: str
    ) -> Optional[str]:
        """添加转场效果"""
        try:
            # 获取视频信息
            cap = cv2.VideoCapture(input_video)
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            
            if total_frames == 0:
                return input_video
            
            # 计算转场位置（在视频中间添加淡入淡出）
            transition_frames = int(fps * 1.0)  # 1秒转场
            half_frames = total_frames // 2
            
            # 创建转场效果
            cmd = [
                "ffmpeg",
                "-y",
                "-i", input_video,
                "-vf", f"fade=t=in:st=0:d=1,fade=t=out:st={(total_frames-transition_frames)/fps}:d=1",
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                output_video
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                return output_video
            else:
                logger.error(f"添加转场失败: {result.stderr}")
                return None
                
        except Exception as e:
            logger.error(f"添加转场效果异常: {e}")
            return None
    
    def batch_animate_images(
        self,
        images: List[str],
        animation_type: AnimationType = AnimationType.PAN_LEFT,
        duration: float = 5.0,
        output_dir: Optional[str] = None
    ) -> List[VideoAnimation]:
        """
        批量动画化图片
        
        Args:
            images: 图片列表
            animation_type: 动画类型
            duration: 动画时长
            output_dir: 输出目录
            
        Returns:
            动画列表
        """
        logger.info(f"批量动画化图片: {len(images)} 张")
        
        animations = []
        
        for i, image in enumerate(images):
            logger.info(f"处理图片 {i+1}/{len(images)}: {image}")
            
            # 设置输出目录
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                image_name = Path(image).stem
                output_path = os.path.join(output_dir, f"{image_name}_animated.mp4")
            else:
                output_path = None
            
            # 生成动画
            animation = self.animate_image(
                image_path=image,
                animation_type=animation_type,
                duration=duration,
                output_path=output_path,
                use_ai_generation=False
            )
            
            if animation:
                animations.append(animation)
            
            # 进度更新
            progress = (i + 1) / len(images) * 100
            self.progress.update(f"批量动画化 {i+1}/{len(images)}", progress)
            
            # 避免处理过快
            time.sleep(1)
        
        logger.info(f"批量动画化完成: 成功 {len(animations)}/{len(images)} 个")
        return animations
    
    def create_placeholder_animation(
        self,
        text: str,
        duration: float = 5.0,
        output_path: Optional[str] = None
    ) -> Optional[str]:
        """
        创建占位动画
        
        Args:
            text: 占位文本
            duration: 动画时长
            output_path: 输出路径
            
        Returns:
            视频路径
        """
        try:
            # 创建占位图片
            width, height = 1920, 1080
            
            # 创建画布
            img = Image.new('RGB', (width, height), (50, 50, 50))
            draw = ImageDraw.Draw(img)
            
            # 添加文字
            try:
                font = ImageFont.truetype("arial.ttf", 60)
            except:
                font = ImageFont.load_default()
            
            # 绘制标题
            title = "占位动画"
            title_bbox = draw.textbbox((0, 0), title, font=font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (width - title_width) // 2
            title_y = height // 3
            
            draw.text((title_x, title_y), title, fill=(255, 255, 255), font=font)
            
            # 绘制文本
            try:
                font_small = ImageFont.truetype("arial.ttf", 30)
            except:
                font_small = ImageFont.load_default()
            
            text_bbox = draw.textbbox((0, 0), text, font=font_small)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = (width - text_width) // 2
            text_y = title_y + 100
            
            draw.text((text_x, text_y), text, fill=(200, 200, 200), font=font_small)
            
            # 保存临时图片
            temp_image = os.path.join(config.TEMP_DIR, f"placeholder_{int(time.time())}.png")
            img.save(temp_image)
            
            # 创建动画
            if not output_path:
                output_path = os.path.join(config.TEMP_DIR, f"placeholder_animation_{int(time.time())}.mp4")
            
            # 使用平移动画
            animation = self.animate_image(
                image_path=temp_image,
                animation_type=AnimationType.PAN_LEFT,
                duration=duration,
                output_path=output_path,
                use_ai_generation=False
            )
            
            # 清理临时图片
            if os.path.exists(temp_image):
                os.remove(temp_image)
            
            if animation and os.path.exists(animation.output_video):
                return animation.output_video
            else:
                return None
                
        except Exception as e:
            logger.error(f"创建占位动画失败: {e}")
            return None
    
    def load_animation(self, animation_id: str) -> Optional[VideoAnimation]:
        """加载动画"""
        info_file = os.path.join(self.output_dir, f"{animation_id}_info.json")
        
        if os.path.exists(info_file):
            return VideoAnimation.load(info_file)
        
        return None
    
    def list_animations(self) -> List[VideoAnimation]:
        """列出所有动画"""
        animations = []
        
        for file in os.listdir(self.output_dir):
            if file.endswith("_info.json"):
                info_path = os.path.join(self.output_dir, file)
                animation = VideoAnimation.load(info_path)
                if animation:
                    animations.append(animation)
        
        return animations
    
    def get_animation_statistics(self) -> Dict[str, Any]:
        """获取动画统计"""
        animations = self.list_animations()
        
        if not animations:
            return {"total_animations": 0, "animations_by_type": {}}
        
        # 统计动画类型
        animations_by_type = {}
        total_duration = 0
        
        for anim in animations:
            anim_type = anim.animation_type.value
            animations_by_type[anim_type] = animations_by_type.get(anim_type, 0) + 1
            total_duration += anim.params.duration
        
        return {
            "total_animations": len(animations),
            "animations_by_type": animations_by_type,
            "total_duration": total_duration,
            "average_duration": total_duration / len(animations) if animations else 0,
            "latest_animations": [
                {
                    "id": a.animation_id,
                    "type": a.animation_type.value,
                    "duration": a.params.duration,
                    "created_at": a.metadata.get("generated_at", "unknown")
                }
                for a in animations[-5:]
            ]
        }

    def animate_character(
        self,
        character_design: Dict[str, Any],
        animation_type: str = "basic",
        duration: int = 3
    ) -> Optional[str]:
        """
        为角色生成动画
        
        Args:
            character_design: 角色设计信息
            animation_type: 动画类型
            duration: 动画时长（秒）
            
        Returns:
            生成的视频路径
        """
        logger.info(f"为角色生成动画: {character_design.get('name', '未知角色')}")
        
        try:
            # 获取动画模板
            template = self.animation_templates.get(animation_type, self.animation_templates["basic"])
            
            # 获取角色图片
            character_image = character_design.get('front_view_path')
            if not character_image:
                logger.error("角色没有正面视图，无法生成动画")
                return None
            
            # 构建提示词
            prompt = f"角色动画，{character_design.get('name', '角色')}，"
            prompt += f"{character_design.get('description', '')}，"
            prompt += f"{template['description']}，"
            prompt += f"时长 {duration} 秒，高质量动画"
            
            # 生成文件名
            timestamp = int(time.time())
            filename = f"character_animation_{timestamp}.mp4"
            save_path = os.path.join(self.output_dir, filename)
            
            # 生成动画
            video_path = self.jimeng_client.image_to_video(
                image_path=character_image,
                prompt=prompt,
                duration=duration,
                style=template["style"],
                save_path=save_path
            )
            
            if video_path:
                logger.info(f"角色动画已生成: {video_path}")
                return video_path
            
            return None
            
        except Exception as e:
            logger.error(f"生成角色动画失败: {e}")
            return None
    
    def animate_scene(
        self,
        scene_info: Dict[str, Any],
        animation_type: str = "cinematic",
        duration: int = 5
    ) -> Optional[str]:
        """
        为场景生成动画
        
        Args:
            scene_info: 场景信息
            animation_type: 动画类型
            duration: 动画时长（秒）
            
        Returns:
            生成的视频路径
        """
        logger.info(f"为场景生成动画: {scene_info.get('name', '未知场景')}")
        
        try:
            # 获取动画模板
            template = self.animation_templates.get(animation_type, self.animation_templates["cinematic"])
            
            # 获取场景图片
            scene_image = scene_info.get('image_path')
            if not scene_image:
                logger.error("场景没有图片，无法生成动画")
                return None
            
            # 构建提示词
            prompt = f"场景动画，{scene_info.get('name', '场景')}，"
            prompt += f"{scene_info.get('description', '')}，"
            prompt += f"{template['description']}，"
            prompt += f"时长 {duration} 秒，高质量动画"
            
            # 生成文件名
            timestamp = int(time.time())
            filename = f"scene_animation_{timestamp}.mp4"
            save_path = os.path.join(self.output_dir, filename)
            
            # 生成动画
            video_path = self.jimeng_client.image_to_video(
                image_path=scene_image,
                prompt=prompt,
                duration=duration,
                style=template["style"],
                save_path=save_path
            )
            
            if video_path:
                logger.info(f"场景动画已生成: {video_path}")
                return video_path
            
            return None
            
        except Exception as e:
            logger.error(f"生成场景动画失败: {e}")
            return None
    
    def animate_storyboard(
        self,
        storyboard: List[Dict[str, Any]],
        animation_type: str = "cinematic"
    ) -> Optional[str]:
        """
        为故事板生成动画序列
        
        Args:
            storyboard: 故事板帧列表
            animation_type: 动画类型
            
        Returns:
            生成的视频路径
        """
        logger.info(f"为故事板生成动画序列: {len(storyboard)} 帧")
        
        try:
            if not storyboard:
                logger.error("故事板为空，无法生成动画")
                return None
            
            # 为每一帧生成动画
            frame_videos = []
            
            for i, frame in enumerate(storyboard):
                self.progress.update(i + 1, len(storyboard), f"生成帧 {i+1}/{len(storyboard)}")
                
                # 根据帧类型生成动画
                if 'character' in frame:
                    video_path = self.animate_character(
                        character_design=frame['character'],
                        animation_type=animation_type,
                        duration=3
                    )
                elif 'scene' in frame:
                    video_path = self.animate_scene(
                        scene_info=frame['scene'],
                        animation_type=animation_type,
                        duration=4
                    )
                else:
                    logger.warning(f"帧 {i} 类型未知，跳过")
                    continue
                
                if video_path:
                    frame_videos.append(video_path)
                
                # 避免请求过快
                time.sleep(2)
            
            if not frame_videos:
                logger.error("没有成功生成的帧动画")
                return None
            
            # 合并视频（这里简化处理，实际项目中需要使用视频编辑库）
            # 这里返回第一个视频作为示例
            merged_video = frame_videos[0]
            
            logger.info(f"故事板动画序列已生成: {merged_video}")
            return merged_video
            
        except Exception as e:
            logger.error(f"生成故事板动画失败: {e}")
            return None
    
    def batch_animate_characters(
        self,
        character_designs: List[Dict[str, Any]],
        animation_type: str = "basic"
    ) -> List[Optional[str]]:
        """
        批量为角色生成动画
        
        Args:
            character_designs: 角色设计列表
            animation_type: 动画类型
            
        Returns:
            生成的视频路径列表
        """
        logger.info(f"批量为角色生成动画: {len(character_designs)} 个角色")
        
        results = []
        
        for i, character in enumerate(character_designs):
            self.progress.update(i + 1, len(character_designs), f"为角色 {i+1}/{len(character_designs)} 生成动画")
            
            video_path = self.animate_character(
                character_design=character,
                animation_type=animation_type
            )
            results.append(video_path)
            
            # 避免请求过快
            time.sleep(3)
        
        logger.info(f"批量角色动画生成完成")
        return results
    
    def batch_animate_scenes(
        self,
        scenes: List[Dict[str, Any]],
        animation_type: str = "cinematic"
    ) -> List[Optional[str]]:
        """
        批量为场景生成动画
        
        Args:
            scenes: 场景列表
            animation_type: 动画类型
            
        Returns:
            生成的视频路径列表
        """
        logger.info(f"批量为场景生成动画: {len(scenes)} 个场景")
        
        results = []
        
        for i, scene in enumerate(scenes):
            self.progress.update(i + 1, len(scenes), f"为场景 {i+1}/{len(scenes)} 生成动画")
            
            video_path = self.animate_scene(
                scene_info=scene,
                animation_type=animation_type
            )
            results.append(video_path)
            
            # 避免请求过快
            time.sleep(3)
        
        logger.info(f"批量场景动画生成完成")
        return results
    
    def get_animation_templates(self) -> Dict[str, Dict[str, Any]]:
        """
        获取可用的动画模板
        
        Returns:
            动画模板字典
        """
        return self.animation_templates
    
    def estimate_animation_cost(
        self,
        animation_type: str = "basic",
        duration: int = 3
    ) -> float:
        """
        估算动画生成成本
        
        Args:
            animation_type: 动画类型
            duration: 动画时长（秒）
            
        Returns:
            估算成本
        """
        # 这里根据实际API的定价策略来估算
        # 以下是一个示例实现
        template = self.animation_templates.get(animation_type, self.animation_templates["basic"])
        base_cost = 0.1  # 基础成本
        duration_cost = duration * 0.05  # 每秒钟的成本
        
        return base_cost + duration_cost
