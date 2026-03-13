#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
即梦AI客户端
用于调用火山引擎的即梦AI服务生成图片和视频
"""

import requests
import json
import base64
import time
import logging
import os
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from urllib.parse import urljoin

from config import config
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)

class JimengClient:
    """即梦AI客户端（火山引擎视觉AI服务）"""
    
    def __init__(self):
        self.access_key = config.VOLC_ACCESS_KEY
        self.secret_key = config.VOLC_SECRET_KEY
        self.base_url = config.JIMENG_BASE_URL
        self.t2i_model = config.JIMENG_T2I_MODEL
        self.i2v_model = config.JIMENG_I2V_MODEL
        
        if not all([self.access_key, self.secret_key]):
            raise ValueError("请配置火山引擎API密钥")
        
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # API端点 - 使用VolcEngine标准格式
        self.t2i_url = f"{self.base_url}"
        self.i2v_url = f"{self.base_url}"
        
        # 请求头 - 使用VolcEngine标准认证格式
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"VOLC {self.access_key}:{self.secret_key}"
        }
        
        # 默认参数
        self.default_params = {
            "t2i": {
                "negative_prompt": "低质量，模糊，畸形，多手指，多肢体，水印，文字，logo，丑陋",
                "guidance_scale": 7.5,
                "num_inference_steps": 30
            },
            "i2v": {
                "negative_prompt": "闪烁，抖动，卡顿，低质量，变形，扭曲",
                "guidance_scale": 7.5,
                "num_frames": 48,
                "fps": 24
            }
        }
    
    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """增强提示词"""
        style_prompts = {
            "anime": "动漫风格，二次元，色彩鲜艳，线条清晰，高质量",
            "realistic": "写实风格，逼真，细节丰富，光影效果",
            "cartoon": "卡通风格，手绘感，色彩明快，简洁",
            "3d": "3D渲染，立体效果，材质质感，专业灯光"
        }
        style_prompt = style_prompts.get(style, "")
        return f"{prompt}, {style_prompt}" if style_prompt else prompt
    
    def _save_base64_image(self, b64_data: str, save_path: Optional[str] = None) -> str:
        """保存base64图片"""
        try:
            # 解码base64
            image_data = base64.b64decode(b64_data)
            
            # 生成文件名
            if save_path:
                image_path = save_path
            else:
                timestamp = int(time.time())
                filename = f"image_{timestamp}.png"
                image_path = os.path.join(config.TEMP_DIR, filename)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            # 保存图片
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            logger.debug(f"base64图片已保存: {image_path}")
            return image_path
            
        except Exception as e:
            logger.error(f"保存base64图片失败: {e}")
            return self._create_placeholder_image("base64解码失败", save_path)
    
    def _download_image(self, image_url: str, save_path: Optional[str] = None) -> str:
        """下载图片"""
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # 生成文件名
            if save_path:
                image_path = save_path
            else:
                timestamp = int(time.time())
                filename = f"image_{timestamp}.png"
                image_path = os.path.join(config.TEMP_DIR, filename)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            # 保存图片
            with open(image_path, 'wb') as f:
                f.write(response.content)
            
            logger.debug(f"图片已保存: {image_path}")
            return image_path
            
        except Exception as e:
            logger.error(f"下载图片失败: {e}")
            # 创建占位图片
            return self._create_placeholder_image("下载失败", save_path)
    
    def _download_video(self, video_url: str, save_path: Optional[str] = None) -> str:
        """下载视频"""
        try:
            response = requests.get(video_url, timeout=60)
            response.raise_for_status()
            
            # 生成文件名
            if save_path:
                video_path = save_path
            else:
                timestamp = int(time.time())
                filename = f"video_{timestamp}.mp4"
                video_path = os.path.join(config.TEMP_DIR, filename)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(video_path), exist_ok=True)
            
            # 保存视频
            with open(video_path, 'wb') as f:
                f.write(response.content)
            
            logger.debug(f"视频已保存: {video_path}")
            return video_path
            
        except Exception as e:
            logger.error(f"下载视频失败: {e}")
            # 创建占位视频
            return self._create_placeholder_video("下载失败", save_path)
    
    def _create_placeholder_image(self, message: str, save_path: Optional[str] = None) -> str:
        """创建占位图片"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # 创建图片
            width, height = 512, 512
            img = Image.new('RGB', (width, height), color=(240, 240, 240))
            draw = ImageDraw.Draw(img)
            
            # 添加文字
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            # 绘制消息
            text = f"Placeholder: {message}"
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = (width - text_width) // 2
            text_y = height // 2
            
            draw.text((text_x, text_y), text, fill=(100, 100, 100), font=font)
            
            # 生成文件名
            if save_path:
                image_path = save_path
            else:
                timestamp = int(time.time())
                filename = f"placeholder_{timestamp}.png"
                image_path = os.path.join(config.TEMP_DIR, filename)
            
            # 保存图片
            img.save(image_path)
            
            return image_path
            
        except Exception as e:
            logger.error(f"创建占位图片失败: {e}")
            # 最后的手段：创建空文件
            timestamp = int(time.time())
            filename = f"error_{timestamp}.txt"
            error_path = os.path.join(config.TEMP_DIR, filename)
            
            with open(error_path, 'w') as f:
                f.write(f"Image generation failed: {message}")
            
            return error_path
    
    def _create_placeholder_video(self, message: str, save_path: Optional[str] = None) -> str:
        """创建占位视频"""
        try:
            # 生成文件名
            if save_path:
                video_path = save_path
            else:
                timestamp = int(time.time())
                filename = f"placeholder_{timestamp}.txt"
                video_path = os.path.join(config.TEMP_DIR, filename)
            
            # 创建占位文件
            with open(video_path, 'w') as f:
                f.write(f"Video Placeholder\n")
                f.write(f"================\n")
                f.write(f"Message: {message}\n")
                f.write(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            return video_path
            
        except Exception as e:
            logger.error(f"创建占位视频失败: {e}")
            return ""
    
    def test_connection(self) -> Dict[str, Any]:
        """
        测试API连接
        
        Returns:
            连接测试结果
        """
        logger.info("测试即梦AI API连接")
        
        try:
            # 使用一个简单的提示词测试
            test_prompt = "一只小猫，测试图片"
            
            payload = {
                "model": self.t2i_model,
                "prompt": test_prompt,
                "negative_prompt": "低质量，模糊",
                "width": 512,
                "height": 512,
                "num_inference_steps": 10,
                "guidance_scale": 7.5,
                "num_images": 1
            }
            
            response = requests.post(
                self.t2i_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": "API连接正常",
                    "model": self.t2i_model,
                    "base_url": self.base_url
                }
            else:
                return {
                    "success": False,
                    "message": f"API连接测试失败: {response.status_code}",
                    "response": response.text[:200]
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"API连接测试异常: {str(e)}"
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        获取模型信息
        
        Returns:
            模型信息
        """
        return {
            "text_to_image": {
                "model": self.t2i_model,
                "supported_resolutions": ["512x512", "768x768", "1024x1024", "1080x1920"],
                "max_steps": 50,
                "default_guidance_scale": 7.5
            },
            "image_to_video": {
                "model": self.i2v_model,
                "supported_resolutions": ["512x512", "768x768", "1024x1024", "1080x1920"],
                "max_frames": 100,
                "supported_fps": [8, 16, 24, 30],
                "default_guidance_scale": 7.5
            },
            "rate_limits": {
                "requests_per_minute": 10,
                "max_image_size": "10MB",
                "max_video_duration": 10
            }
        }
    
    def estimate_cost(
        self,
        image_count: int = 0,
        video_count: int = 0,
        image_resolution: str = "1024x1024",
        video_resolution: str = "1024x1024",
        video_duration: int = 5
    ) -> Dict[str, Any]:
        """
        估算生成成本
        
        Args:
            image_count: 图片数量
            video_count: 视频数量
            image_resolution: 图片分辨率
            video_resolution: 视频分辨率
            video_duration: 视频时长（秒）
            
        Returns:
            成本估算
        """
        # 注意：这里的价格是示例，实际价格以火山引擎官方为准
        price_per_image = {
            "512x512": 0.01,
            "768x768": 0.02,
            "1024x1024": 0.03,
            "1080x1920": 0.05
        }
        
        price_per_video_second = {
            "512x512": 0.10,
            "768x768": 0.15,
            "1024x1024": 0.20,
            "1080x1920": 0.30
        }
        
        image_price = price_per_image.get(image_resolution, 0.03) * image_count
        video_price = price_per_video_second.get(video_resolution, 0.20) * video_duration * video_count
        
        total_price = image_price + video_price
        
        return {
            "image_generation": {
                "count": image_count,
                "resolution": image_resolution,
                "price_per_image": price_per_image.get(image_resolution, 0.03),
                "total": image_price
            },
            "video_generation": {
                "count": video_count,
                "resolution": video_resolution,
                "duration_per_video": video_duration,
                "price_per_second": price_per_video_second.get(video_resolution, 0.20),
                "total": video_price
            },
            "total_cost": total_price,
            "currency": "CNY",
            "note": "价格仅供参考，实际价格以火山引擎官方计费为准"
        }
    
    def text_to_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        style: str = "anime",
        save_path: Optional[str] = None,
        **kwargs
    ) -> Optional[str]:
        """
        文生图
        
        Args:
            prompt: 图片描述
            width: 图片宽度
            height: 图片高度
            style: 风格类型
            save_path: 保存路径
            **kwargs: 其他参数
            
        Returns:
            生成的图片路径
        """
        logger.info(f"文生图: {prompt[:50]}...")
        
        try:
            # VolcEngine API 要求 Action 和 Version 在 URL 查询参数中
            url = f"{self.t2i_url}?Action=TextToImage&Version=2024-08-01"
            
            # 准备请求数据
            payload = {
                "Model": self.t2i_model,
                "Prompt": self._enhance_prompt(prompt, style),
                "NegativePrompt": self.default_params["t2i"]["negative_prompt"],
                "Width": width,
                "Height": height,
                "Steps": kwargs.get("num_inference_steps", self.default_params["t2i"]["num_inference_steps"]),
                "GuidanceScale": kwargs.get("guidance_scale", self.default_params["t2i"]["guidance_scale"]),
                "NumImages": kwargs.get("num_images", 1),
                "Seed": kwargs.get("seed", int(time.time()) % 1000000)
            }
            
            logger.debug(f"文生图请求参数: {json.dumps(payload, ensure_ascii=False)[:200]}...")
            
            # 发送请求
            start_time = time.time()
            response = requests.post(
                url,
                headers=self.headers,
                json=payload,
                timeout=60
            )
            response_time = time.time() - start_time
            
            # 处理响应
            if response.status_code == 200:
                result = response.json()
                
                # 检查响应格式
                if "Result" in result and "Images" in result["Result"]:
                    images = result["Result"]["Images"]
                    
                    if images:
                        # 获取图片URL
                        image_url = images[0].get("URL")
                        if not image_url and isinstance(images[0], dict) and "Data" in images[0]:
                            # 处理base64格式
                            return self._save_base64_image(images[0]["Data"], save_path)
                        elif image_url:
                            # 下载图片
                            image_path = self._download_image(image_url, save_path)
                            
                            logger.info(f"文生图成功: {image_path} ({response_time:.2f}秒)")
                            return image_path
                
                logger.error(f"文生图响应格式错误: {result}")
                return None
            else:
                logger.error(f"文生图请求失败: {response.status_code} - {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("文生图请求超时")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("文生图网络连接错误")
            return None
        except Exception as e:
            logger.error(f"文生图异常: {e}")
            return None
    
    def _enhance_motion_prompt(self, motion_prompt: str) -> str:
        """增强运动提示词"""
        motion_descriptions = {
            "缓慢平移": "镜头缓慢平移，平滑运动，电影感运镜，专业摄影",
            "推近": "镜头缓慢推近，焦点逐渐清晰，戏剧性效果",
            "拉远": "镜头缓慢拉远，展示全景，史诗感",
            "摇摄": "镜头缓慢摇摄，跟随运动，流畅转场",
            "固定": "固定镜头，轻微呼吸感，电影质感",
            "旋转": "镜头缓慢旋转，三维空间感，动态视角"
        }
        
        if motion_prompt in motion_descriptions:
            return motion_descriptions[motion_prompt]
        
        return f"{motion_prompt}，平滑运动，电影感，专业运镜"
    
    def _build_character_prompt(self, character_info: Dict, style: str, pose: str) -> str:
        """构建角色描述提示词"""
        parts = []
        
        # 基础信息
        name = character_info.get("name", "")
        if name:
            parts.append(f"角色：{name}")
        
        # 外貌特征
        appearance = character_info.get("appearance", "")
        if appearance:
            parts.append(f"外貌：{appearance}")
        
        # 性格特点
        personality = character_info.get("personality", "")
        if personality:
            parts.append(f"性格：{personality}")
        
        # 年龄性别
        age = character_info.get("age", "")
        gender = character_info.get("gender", "")
        if age or gender:
            parts.append(f"{age}{gender}")
        
        # 角色定位
        role = character_info.get("role", "")
        if role:
            parts.append(f"角色定位：{role}")
        
        # 姿态描述
        if pose:
            parts.append(f"姿态：{pose}")
        
        # 默认描述
        if not parts:
            parts.append("一个虚构角色")
        
        # 组合提示词
        prompt = "，".join(parts)
        
        # 根据风格添加特定要求
        if style == "anime":
            prompt += "，动漫角色设计，二次元，精美立绘"
        elif style == "realistic":
            prompt += "，写实人物肖像，照片级真实感"
        
        return prompt
    
    def image_to_video(
        self,
        image_path: str,
        motion_prompt: str = "缓慢平移",
        width: int = 1024,
        height: int = 1024,
        save_path: Optional[str] = None,
        **kwargs
    ) -> Optional[str]:
        """
        图生视频
        
        Args:
            image_path: 输入图片路径
            motion_prompt: 运动描述
            width: 视频宽度
            height: 视频高度
            save_path: 保存路径
            **kwargs: 其他参数
            
        Returns:
            生成的视频路径
        """
        logger.info(f"图生视频: {image_path}")
        
        try:
            # 检查图片文件
            if not os.path.exists(image_path):
                logger.error(f"图片文件不存在: {image_path}")
                return None
            
            # 读取图片并转为base64
            with open(image_path, "rb") as img_file:
                image_base64 = base64.b64encode(img_file.read()).decode()
            
            # 准备请求数据
            payload = {
                "model": self.i2v_model,
                "image": image_base64,
                "prompt": self._enhance_motion_prompt(motion_prompt),
                "negative_prompt": self.default_params["i2v"]["negative_prompt"],
                "width": width,
                "height": height,
                "num_frames": kwargs.get("num_frames", self.default_params["i2v"]["num_frames"]),
                "fps": kwargs.get("fps", self.default_params["i2v"]["fps"]),
                "guidance_scale": kwargs.get("guidance_scale", self.default_params["i2v"]["guidance_scale"]),
                "num_videos": kwargs.get("num_videos", 1),
                "seed": kwargs.get("seed", int(time.time()) % 1000000)
            }
            
            # 添加可选参数
            optional_params = ["motion_bucket_id", "noise_aug_strength", "decode_chunk_size"]
            for param in optional_params:
                if param in kwargs:
                    payload[param] = kwargs[param]
            
            logger.debug(f"图生视频请求参数: 图片大小 {len(image_base64)} 字节")
            
            # 发送请求
            start_time = time.time()
            response = requests.post(
                self.i2v_url,
                headers=self.headers,
                json=payload,
                timeout=120  # 视频生成需要更长时间
            )
            response_time = time.time() - start_time
            
            # 处理响应
            if response.status_code == 200:
                result = response.json()
                
                # 检查响应格式
                if "data" in result and "videos" in result["data"]:
                    videos = result["data"]["videos"]
                    
                    if videos:
                        # 获取视频URL
                        video_url = videos[0].get("url")
                        if video_url:
                            # 下载视频
                            video_path = self._download_video(video_url, save_path)
                            
                            logger.info(f"图生视频成功: {video_path} ({response_time:.2f}秒)")
                            return video_path
                
                logger.error(f"图生视频响应格式错误: {result}")
                return None
            else:
                logger.error(f"图生视频请求失败: {response.status_code} - {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("图生视频请求超时")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("图生视频网络连接错误")
            return None
        except Exception as e:
            logger.error(f"图生视频异常: {e}")
            return None
    
    def generate_character_image(
        self,
        character_info: Dict,
        style: str = "anime",
        pose: str = "full body",
        save_path: Optional[str] = None
    ) -> Optional[str]:
        """
        生成角色图片
        
        Args:
            character_info: 角色信息
            style: 风格类型
            pose: 姿态描述
            save_path: 保存路径
            
        Returns:
            生成的图片路径
        """
        logger.info(f"生成角色图片: {character_info.get('name', '未知角色')}")
        
        try:
            # 构建角色描述
            prompt = self._build_character_prompt(character_info, style, pose)
            
            # 生成图片
            return self.text_to_image(
                prompt=prompt,
                width=1024,
                height=1024,
                style=style,
                save_path=save_path
            )
            
        except Exception as e:
            logger.error(f"生成角色图片异常: {e}")
            return None
    
    def _build_scene_prompt(self, scene_info: Dict, style: str) -> str:
        """构建场景描述提示词"""
        parts = []
        
        # 场景标题
        title = scene_info.get("title", "")
        if title:
            parts.append(f"场景：{title}")
        
        # 场景描述
        description = scene_info.get("description", "")
        if description:
            parts.append(f"描述：{description}")
        
        # 地点
        location = scene_info.get("location", "")
        if location:
            parts.append(f"地点：{location}")
        
        # 时间
        time_of_day = scene_info.get("time", "")
        if time_of_day:
            parts.append(f"时间：{time_of_day}")
        
        # 情感基调
        emotional_tone = scene_info.get("emotional_tone", "")
        if emotional_tone:
            parts.append(f"情感基调：{emotional_tone}")
        
        # 默认描述
        if not parts:
            parts.append("一个虚构场景")
        
        # 组合提示词
        prompt = "，".join(parts)
        
        # 添加场景特定要求
        prompt += "，场景构图，环境氛围，细节丰富"
        
        # 根据风格调整
        if style == "anime":
            prompt += "，动漫背景，日系场景"
        elif style == "fantasy":
            prompt += "，奇幻场景，魔法氛围"
        
        return prompt
    
    def generate_scene_image(
        self,
        scene_info: Dict,
        style: str = "anime",
        save_path: Optional[str] = None
    ) -> Optional[str]:
        """
        生成场景图片
        
        Args:
            scene_info: 场景信息
            style: 风格类型
            save_path: 保存路径
            
        Returns:
            生成的图片路径
        """
        logger.info(f"生成场景图片: {scene_info.get('title', '未知场景')}")
        
        try:
            # 构建场景描述
            prompt = self._build_scene_prompt(scene_info, style)
            
            # 生成图片（竖屏比例 9:16）
            return self.text_to_image(
                prompt=prompt,
                width=1080,
                height=1920,
                style=style,
                save_path=save_path
            )
            
        except Exception as e:
            logger.error(f"生成场景图片异常: {e}")
            return None
    
    def generate_animated_scene(
        self,
        scene_info: Dict,
        motion_type: str = "slow pan",
        style: str = "anime",
        save_path: Optional[str] = None
    ) -> Optional[Tuple[str, str]]:
        """
        生成动态场景（图片+视频）
        
        Args:
            scene_info: 场景信息
            motion_type: 运动类型
            style: 风格类型
            save_path: 保存路径
            
        Returns:
            (图片路径, 视频路径) 元组
        """
        logger.info(f"生成动态场景: {scene_info.get('title', '未知场景')}")
        
        try:
            # 先生成场景图片
            image_path = self.generate_scene_image(scene_info, style)
            if not image_path:
                logger.error("生成场景图片失败")
                return None
            
            # 再生成动态视频
            video_path = self.image_to_video(
                image_path=image_path,
                motion_prompt=motion_type,
                width=1080,
                height=1920,
                save_path=save_path
            )
            
            if video_path:
                logger.info(f"动态场景生成成功: 图片={image_path}, 视频={video_path}")
                return (image_path, video_path)
            else:
                logger.error("生成动态视频失败")
                return None
                
        except Exception as e:
            logger.error(f"生成动态场景异常: {e}")
            return None
    
    def batch_generate_images(
        self,
        prompts: List[str],
        style: str = "anime",
        width: int = 1024,
        height: int = 1024,
        output_dir: Optional[str] = None
    ) -> List[str]:
        """
        批量生成图片
        
        Args:
            prompts: 提示词列表
            style: 风格类型
            width: 图片宽度
            height: 图片高度
            output_dir: 输出目录
            
        Returns:
            生成的图片路径列表
        """
        logger.info(f"批量生成图片: {len(prompts)} 个")
        
        image_paths = []
        
        for i, prompt in enumerate(prompts):
            logger.info(f"生成图片 {i+1}/{len(prompts)}: {prompt[:50]}...")
            
            # 生成图片
            if output_dir:
                filename = f"batch_image_{i+1:03d}_{int(time.time())}.png"
                save_path = os.path.join(output_dir, filename)
            else:
                save_path = None
            
            image_path = self.text_to_image(
                prompt=prompt,
                width=width,
                height=height,
                style=style,
                save_path=save_path
            )
            
            if image_path:
                image_paths.append(image_path)
            
            # 进度更新
            progress = (i + 1) / len(prompts) * 100
            self.progress.update(f"批量生成图片 {i+1}/{len(prompts)}", progress)
            
            # 避免请求过快
            time.sleep(2)
        
        logger.info(f"批量生成完成: 成功 {len(image_paths)}/{len(prompts)} 个")
        return image_paths
    
    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """增强提示词"""
        style_suffixes = {
            "anime": "动漫风格，二次元，日系，高质量，精细插画，大师作品，8K分辨率",
            "realistic": "照片级真实感，超现实主义，写实风格，细节丰富，电影质感，8K分辨率",
            "fantasy": "奇幻风格，史诗感，神秘氛围，魔法元素，细节丰富，概念艺术",
            "cartoon": "卡通风格，美式卡通，简洁线条，鲜艳色彩，趣味性，儿童插画",
            "watercolor": "水彩画风格，柔和色彩，水墨效果，艺术感，手绘质感",
            "oil_painting": "油画风格，厚重笔触，丰富色彩，古典艺术，大师作品"
        }
        
        style_suffix = style_suffixes.get(style, style_suffixes["anime"])
        
        # 添加通用质量描述
        quality_terms = "，最佳质量，高清，细节丰富，无模糊，无变形"
        
        return f"{prompt}，{style_suffix}{quality_terms}"
    

    
    def batch_image_to_video(
        self,
        image_paths: List[str],
        motion_prompts: Optional[List[str]] = None,
        width: int = 1024,
        height: int = 1024,
        output_dir: str = "output/visuals",
        **kwargs
    ) -> List[Optional[str]]:
        """
        批量图生视频
        
        Args:
            image_paths: 图片路径列表
            motion_prompts: 运动描述列表
            width: 视频宽度
            height: 视频高度
            output_dir: 输出目录
            **kwargs: 其他参数
            
        Returns:
            生成的视频路径列表
        """
        results = []
        total = len(image_paths)
        
        # 如果没有提供运动描述，使用默认值
        if motion_prompts is None:
            motion_prompts = ["缓慢平移"] * total
        
        for i, (image_path, motion_prompt) in enumerate(zip(image_paths, motion_prompts)):
            self.progress.update(i + 1, total, f"处理第 {i + 1}/{total} 个图片")
            
            save_path = f"{output_dir}/video_{i + 1}_{int(time.time())}.mp4"
            result = self.image_to_video(
                image_path=image_path,
                motion_prompt=motion_prompt,
                width=width,
                height=height,
                save_path=save_path,
                **kwargs
            )
            results.append(result)
        
        self.progress.complete("批量图生视频完成")
        return results