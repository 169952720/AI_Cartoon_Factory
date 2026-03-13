#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
角色设计师
负责生成和管理角色视觉设计
"""

import os
import json
import time
import logging
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict

from config import config
from src.visual_generator.jimeng_client import JimengClient
from src.utils.file_manager import FileManager
from src.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)

@dataclass
class CharacterDesign:
    """角色设计数据类"""
    character_id: str
    name: str
    description: str
    design_type: str
    front_view_path: Optional[str] = None
    side_view_path: Optional[str] = None
    back_view_path: Optional[str] = None
    expression_sheet_path: Optional[str] = None
    action_sheet_path: Optional[str] = None
    design_sheet_path: Optional[str] = None
    reference_images: List[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.reference_images is None:
            self.reference_images = []
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def save(self, filepath: str) -> bool:
        """保存到文件"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存角色设计失败: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['CharacterDesign']:
        """从文件加载"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls(**data)
        except Exception as e:
            logger.error(f"加载角色设计失败: {e}")
            return None

class CharacterDesigner:
    """角色设计师"""
    
    def __init__(self, jimeng_client: JimengClient, designs_dir: str):
        """
        初始化角色设计师
        
        Args:
            jimeng_client: Jimeng API客户端
            designs_dir: 设计文件保存目录
        """
        self.jimeng_client = jimeng_client
        self.designs_dir = designs_dir
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # 确保目录存在
        os.makedirs(self.designs_dir, exist_ok=True)
        
        # 设计模板
        self.design_templates = {
            "hero": {
                "style": "anime",
                "pose": "heroic stance, confident, powerful",
                "lighting": "dramatic lighting, rim light, heroic"
            },
            "heroine": {
                "style": "anime",
                "pose": "graceful, elegant, beautiful",
                "lighting": "soft lighting, gentle, romantic"
            },
            "villain": {
                "style": "anime",
                "pose": "menacing, intimidating, dark",
                "lighting": "low key lighting, shadows, sinister"
            },
            "supporting": {
                "style": "anime",
                "pose": "casual, natural, everyday",
                "lighting": "natural lighting, even, clear"
            },
            "fantasy": {
                "style": "fantasy",
                "pose": "mystical, magical, otherworldly",
                "lighting": "magical lighting, glowing, ethereal"
            },
            "sci_fi": {
                "style": "sci_fi",
                "pose": "futuristic, technological, advanced",
                "lighting": "neon lighting, cyberpunk, high tech"
            }
        }
    
    def _generate_character_id(self, character_info: Dict[str, Any]) -> str:
        """生成角色ID"""
        if 'id' in character_info:
            return character_info['id']
        name = character_info.get('name', 'unknown')
        # 移除特殊字符，用下划线替换空格
        clean_name = ''.join(c if c.isalnum() else '_' for c in name)
        timestamp = int(time.time())
        return f"{clean_name}_{timestamp}"
    
    def _generate_front_view(
        self,
        character_info: Dict[str, Any],
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成正面视图"""
        try:
            # 构建提示词
            prompt_parts = [
                f"角色正面视图，{character_info.get('name', '角色')}",
                f"外貌：{character_info.get('appearance', '')}",
                f"姿态：{template.get('pose', '')}，正面，全身像",
                f"光线：{template.get('lighting', '')}",
                "高清，细节丰富，角色设计图，白色背景"
            ]
            
            prompt = "，".join([p for p in prompt_parts if p.strip()])
            
            # 生成文件名
            timestamp = int(time.time())
            filename = f"front_view_{timestamp}.png"
            save_path = os.path.join(self.designs_dir, filename)
            
            # 生成图片
            image_path = self.jimeng_client.text_to_image(
                prompt=prompt,
                width=1024,
                height=1024,
                style=template.get("style", "anime"),
                save_path=save_path
            )
            
            return image_path
            
        except Exception as e:
            logger.error(f"生成正面视图失败: {e}")
            return None
    
    def _generate_side_view(
        self,
        character_info: Dict[str, Any],
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成侧面视图"""
        try:
            # 构建提示词
            prompt_parts = [
                f"角色侧面视图，{character_info.get('name', '角色')}",
                f"外貌：{character_info.get('appearance', '')}",
                f"姿态：{template.get('pose', '')}，侧面，全身像",
                f"光线：{template.get('lighting', '')}",
                "高清，细节丰富，角色设计图，白色背景"
            ]
            
            prompt = "，".join([p for p in prompt_parts if p.strip()])
            
            # 生成文件名
            timestamp = int(time.time())
            filename = f"side_view_{timestamp}.png"
            save_path = os.path.join(self.designs_dir, filename)
            
            # 生成图片
            image_path = self.jimeng_client.text_to_image(
                prompt=prompt,
                width=1024,
                height=1024,
                style=template.get("style", "anime"),
                save_path=save_path
            )
            
            return image_path
            
        except Exception as e:
            logger.error(f"生成侧面视图失败: {e}")
            return None
    
    def _generate_back_view(
        self,
        character_info: Dict[str, Any],
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成背面视图"""
        try:
            # 构建提示词
            prompt_parts = [
                f"角色背面视图，{character_info.get('name', '角色')}",
                f"外貌：{character_info.get('appearance', '')}",
                f"姿态：{template.get('pose', '')}，背面，全身像",
                f"光线：{template.get('lighting', '')}",
                "高清，细节丰富，角色设计图，白色背景"
            ]
            
            prompt = "，".join([p for p in prompt_parts if p.strip()])
            
            # 生成文件名
            timestamp = int(time.time())
            filename = f"back_view_{timestamp}.png"
            save_path = os.path.join(self.designs_dir, filename)
            
            # 生成图片
            image_path = self.jimeng_client.text_to_image(
                prompt=prompt,
                width=1024,
                height=1024,
                style=template.get("style", "anime"),
                save_path=save_path
            )
            
            return image_path
            
        except Exception as e:
            logger.error(f"生成背面视图失败: {e}")
            return None
    
    def _generate_design_sheet(
        self,
        design: CharacterDesign,
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成设计表（汇总所有视图）"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # 收集所有图片
            images_to_merge = []
            
            if design.front_view_path:
                images_to_merge.append(design.front_view_path)
            
            if design.side_view_path:
                images_to_merge.append(design.side_view_path)
            
            if design.back_view_path:
                images_to_merge.append(design.back_view_path)
            
            if not images_to_merge:
                return None
            
            # 过滤存在的图片
            valid_image_paths = []
            for img_path in images_to_merge:
                if os.path.exists(img_path):
                    valid_image_paths.append(img_path)
            
            if not valid_image_paths:
                logger.warning("没有有效的视图图片可以合并")
                # 返回第一张图片作为替代
                return images_to_merge[0] if images_to_merge else None
            
            # 加载图片
            loaded_images = []
            for img_path in valid_image_paths:
                try:
                    img = Image.open(img_path)
                    loaded_images.append(img)
                except Exception as e:
                    logger.error(f"加载图片失败 {img_path}: {e}")
                    continue
            
            if not loaded_images:
                logger.warning("没有成功加载的图片")
                # 返回第一张图片作为替代
                return valid_image_paths[0] if valid_image_paths else None
            
            # 获取最大尺寸
            try:
                max_width = max(img.width for img in loaded_images)
                max_height = max(img.height for img in loaded_images)
            except Exception as e:
                logger.error(f"计算图片尺寸失败: {e}")
                # 返回第一张图片作为替代
                return valid_image_paths[0]
            
            # 计算布局
            num_images = len(loaded_images)
            cols = min(3, num_images)
            rows = (num_images + cols - 1) // cols
            
            # 计算画布尺寸
            padding = 20
            text_height = 100
            
            canvas_width = cols * max_width + (cols + 1) * padding
            canvas_height = rows * max_height + (rows + 1) * padding + text_height
            
            # 创建画布
            canvas = Image.new('RGB', (canvas_width, canvas_height), (240, 240, 240))
            draw = ImageDraw.Draw(canvas)
            
            # 添加标题
            try:
                font = ImageFont.truetype("arial.ttf", 30)
            except:
                font = ImageFont.load_default()
            
            title = f"角色设计表 - {design.name}"
            try:
                title_bbox = draw.textbbox((0, 0), title, font=font)
                title_width = title_bbox[2] - title_bbox[0]
                title_x = (canvas_width - title_width) // 2
                title_y = padding
                
                draw.text((title_x, title_y), title, fill=(0, 0, 0), font=font)
            except Exception as e:
                logger.error(f"添加标题失败: {e}")
            
            # 添加副标题
            try:
                small_font = ImageFont.truetype("arial.ttf", 20)
            except:
                small_font = ImageFont.load_default()
            
            subtitle = f"设计类型: {design.metadata.get('design_type', '未知')} | 创建时间: {design.metadata.get('created_at', '未知')}"
            try:
                subtitle_bbox = draw.textbbox((0, 0), subtitle, font=small_font)
                subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
                subtitle_x = (canvas_width - subtitle_width) // 2
                subtitle_y = title_y + 40
                
                draw.text((subtitle_x, subtitle_y), subtitle, fill=(100, 100, 100), font=small_font)
            except Exception as e:
                logger.error(f"添加副标题失败: {e}")
            
            # 放置图片
            for i, img in enumerate(loaded_images):
                try:
                    row = i // cols
                    col = i % cols
                    
                    x = col * max_width + (col + 1) * padding
                    y = row * max_height + (row + 1) * padding + text_height
                    
                    # 居中放置图片
                    img_x = x + (max_width - img.width) // 2
                    img_y = y + (max_height - img.height) // 2
                    
                    canvas.paste(img, (img_x, img_y))
                    
                    # 添加图片标签
                    labels = ["正面视图", "侧面视图", "背面视图", "其他视图"]
                    label = labels[i] if i < len(labels) else f"视图{i+1}"
                    label_bbox = draw.textbbox((0, 0), label, font=small_font)
                    label_width = label_bbox[2] - label_bbox[0]
                    label_x = x + (max_width - label_width) // 2
                    label_y = y + max_height + 5
                    
                    draw.text((label_x, label_y), label, fill=(50, 50, 50), font=small_font)
                except Exception as e:
                    logger.error(f"放置图片失败: {e}")
                    continue
            
            # 保存设计表
            timestamp = int(time.time())
            output_path = os.path.join(self.designs_dir, f"design_sheet_{timestamp}.png")
            try:
                canvas.save(output_path)
                return output_path
            except Exception as e:
                logger.error(f"保存设计表失败: {e}")
                # 返回第一张图片作为替代
                return valid_image_paths[0]
            
        except Exception as e:
            logger.error(f"生成设计表失败: {e}")
            # 如果生成失败，返回第一个视图作为替代
            if design.front_view_path:
                return design.front_view_path
            elif design.side_view_path:
                return design.side_view_path
            elif design.back_view_path:
                return design.back_view_path
            return None
    
    def _determine_design_type(self, character_info: Dict[str, Any]) -> str:
        """确定设计类型"""
        role = character_info.get('role', '').lower()
        description = character_info.get('description', '').lower()
        
        # 首先检查 role 字段
        if any(word in role for word in ['主角', '英雄', '主人公']):
            gender = character_info.get('gender', '').lower()
            if '女' in gender:
                return "heroine"
            else:
                return "hero"
        elif any(word in role for word in ['反派', '敌人', '恶人']):
            return "villain"
        elif any(word in role for word in ['仙侠', '奇幻', '魔法']):
            return "fantasy"
        elif any(word in role for word in ['科幻', '未来', '科技']):
            return "sci_fi"
        
        # 然后检查 description 字段（为了兼容测试用例）
        elif any(keyword in description for keyword in ['女主角', '女性', '公主', '女侠']):
            return 'heroine'
        elif any(keyword in description for keyword in ['英雄', '主角', '正义', '勇敢']):
            return 'hero'
        elif any(keyword in description for keyword in ['反派', '邪恶', '坏人', '敌人']):
            return 'villain'
        elif any(keyword in description for keyword in ['怪物', '怪兽', '异形', '魔兽']):
            return 'monster'
        else:
            return "support"
    
    def design_character(
        self,
        character_info: Dict[str, Any],
        design_type: str = "hero",
        generate_sheet: bool = True,
        save_to_file: bool = True
    ) -> Optional[CharacterDesign]:
        """
        设计角色
        
        Args:
            character_info: 角色信息
            design_type: 设计类型（hero/heroine/villain等）
            generate_sheet: 是否生成设计表
            save_to_file: 是否保存到文件
            
        Returns:
            角色设计对象
        """
        logger.info(f"开始设计角色: {character_info.get('name', '未知角色')}")
        
        try:
            # 生成角色ID
            character_id = self._generate_character_id(character_info)
            
            # 创建角色设计对象
            design = CharacterDesign(
                character_id=character_id,
                name=character_info.get('name', '未知角色'),
                description=character_info.get('description', character_info.get('appearance', '')),
                design_type=design_type,
                reference_images=[],
                metadata={
                    "design_type": design_type,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
            )
            
            # 获取设计模板
            template = self.design_templates.get(design_type, self.design_templates["hero"])
            
            # 生成正面视图
            logger.info(f"生成角色正面视图: {design.name}")
            front_view = self._generate_front_view(character_info, template)
            if front_view:
                design.front_view_path = front_view
                design.reference_images.append(front_view)
            
            # 生成侧面视图
            logger.info(f"生成角色侧面视图: {design.name}")
            side_view = self._generate_side_view(character_info, template)
            if side_view:
                design.side_view_path = side_view
                design.reference_images.append(side_view)
            
            # 生成背面视图
            logger.info(f"生成角色背面视图: {design.name}")
            back_view = self._generate_back_view(character_info, template)
            if back_view:
                design.back_view_path = back_view
                design.reference_images.append(back_view)
            
            # 生成表情表
            if generate_sheet:
                logger.info(f"生成角色表情表: {design.name}")
                expression_sheet = self._generate_expression_sheet(
                    character_info=character_info,
                    template=template
                )
                if expression_sheet:
                    design.expression_sheet_path = expression_sheet
                    design.reference_images.append(expression_sheet)
                
                # 生成动作表
                logger.info(f"生成角色动作表: {design.name}")
                action_sheet = self._generate_action_sheet(
                    character_info=character_info,
                    template=template
                )
                if action_sheet:
                    design.action_sheet_path = action_sheet
                    design.reference_images.append(action_sheet)
                
                # 生成设计表
                logger.info(f"生成角色设计表: {design.name}")
                design_sheet = self._generate_design_sheet(design, template)
                if design_sheet:
                    design.design_sheet_path = design_sheet
            
            # 保存设计文件
            if save_to_file:
                design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
                # 确保 metadata 中没有不可序列化的对象
                design.metadata = {
                    "design_type": design_type,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                if design.save(design_file):
                    logger.info(f"角色设计已保存: {design_file}")
            
            logger.info(f"角色设计完成: {design.name}")
            return design
            
        except Exception as e:
            logger.error(f"设计角色异常: {e}")
            return None
    
    def _generate_character_view(
        self,
        character_info: Dict[str, Any],
        pose: str,
        style: str,
        lighting: str,
        save_path: str
    ) -> Optional[str]:
        """生成角色视图"""
        try:
            # 构建提示词
            prompt = f"{character_info.get('name', '角色')}，"
            prompt += f"{character_info.get('appearance', '')}，"
            prompt += f"{character_info.get('personality', '')}，"
            prompt += f"{pose}，"
            prompt += f"{lighting}，"
            prompt += f"{style}风格，高质量，细节丰富，8K分辨率"
            
            # 生成图片
            return self.jimeng_client.text_to_image(
                prompt=prompt,
                width=1024,
                height=1024,
                style=style,
                save_path=save_path
            )
            
        except Exception as e:
            logger.error(f"生成角色视图失败: {e}")
            return None
    
    def _generate_expression_sheet(
        self,
        character_info: Dict[str, Any],
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成表情表"""
        try:
            # 定义表情列表
            expressions = [
                "平静表情，中性",
                "高兴表情，微笑",
                "生气表情，愤怒",
                "悲伤表情，哭泣",
                "惊讶表情，震惊",
                "害怕表情，恐惧",
                "思考表情，专注"
            ]
            
            # 为每个表情生成图片
            expression_images = []
            
            for i, expression in enumerate(expressions):
                # 构建提示词
                prompt_parts = [
                    f"角色表情，{character_info.get('name', '角色')}",
                    f"外貌：{character_info.get('appearance', '')}",
                    f"表情：{expression}，脸部特写",
                    f"光线：{template.get('lighting', '')}",
                    "高清，细节丰富，表情设计图，白色背景"
                ]
                
                prompt = "，".join([p for p in prompt_parts if p.strip()])
                
                # 生成文件名
                timestamp = int(time.time())
                filename = f"expression_{i+1}_{timestamp}.png"
                save_path = os.path.join(self.designs_dir, filename)
                
                # 生成图片
                image_path = self.jimeng_client.text_to_image(
                    prompt=prompt,
                    width=512,
                    height=512,
                    style=template.get("style", "anime"),
                    save_path=save_path
                )
                
                if image_path:
                    expression_images.append(image_path)
                
                # 避免请求过快
                time.sleep(1)
            
            if expression_images:
                # 合并表情表
                merged_sheet = self._merge_expression_sheet(expression_images)
                return merged_sheet
            
            return None
            
        except Exception as e:
            logger.error(f"生成表情表失败: {e}")
            return None
    
    def _merge_expression_sheet(self, image_paths: List[str]) -> Optional[str]:
        """合并表情表"""
        try:
            from PIL import Image
            
            # 确保有图片
            if not image_paths:
                return None
            
            # 过滤存在的图片
            valid_image_paths = []
            for img_path in image_paths:
                if os.path.exists(img_path):
                    valid_image_paths.append(img_path)
            
            if not valid_image_paths:
                logger.warning("没有有效的表情图片可以合并")
                # 返回第一张图片作为替代
                return image_paths[0] if image_paths else None
            
            # 计算网格布局
            num_images = len(valid_image_paths)
            cols = 4
            rows = (num_images + cols - 1) // cols
            
            # 加载第一张图片获取尺寸
            try:
                sample_image = Image.open(valid_image_paths[0])
                img_width, img_height = sample_image.size
            except Exception as e:
                logger.error(f"加载示例图片失败: {e}")
                # 返回第一张图片作为替代
                return valid_image_paths[0]
            
            # 创建画布
            canvas_width = cols * img_width
            canvas_height = rows * img_height
            canvas = Image.new('RGB', (canvas_width, canvas_height), (255, 255, 255))
            
            # 拼接图片
            for i, img_path in enumerate(valid_image_paths):
                try:
                    img = Image.open(img_path)
                    # 计算位置
                    col = i % cols
                    row = i // cols
                    x = col * img_width
                    y = row * img_height
                    
                    canvas.paste(img, (x, y))
                except Exception as e:
                    logger.error(f"处理图片 {img_path} 失败: {e}")
                    continue
            
            # 保存合并后的图片
            timestamp = int(time.time())
            output_path = os.path.join(self.designs_dir, f"expression_sheet_{timestamp}.png")
            canvas.save(output_path)
            
            return output_path
            
        except Exception as e:
            logger.error(f"合并表情表失败: {e}")
            # 如果合并失败，返回第一张图片作为替代
            return image_paths[0] if image_paths else None
    
    def _generate_action_sheet(
        self,
        character_info: Dict[str, Any],
        template: Dict[str, Any]
    ) -> Optional[str]:
        """生成动作表"""
        try:
            # 定义动作列表
            actions = [
                "站立姿态，放松",
                "行走姿态，动态",
                "奔跑姿态，快速",
                "跳跃姿态，空中",
                "战斗姿态，准备",
                "施法姿态，魔法",
                "休息姿态，坐下"
            ]
            
            # 为每个动作生成图片
            action_images = []
            
            for i, action in enumerate(actions):
                # 构建提示词
                prompt_parts = [
                    f"角色动作，{character_info.get('name', '角色')}",
                    f"外貌：{character_info.get('appearance', '')}",
                    f"动作：{action}，全身像",
                    f"光线：{template.get('lighting', '')}",
                    "高清，细节丰富，动作设计图，白色背景"
                ]
                
                prompt = "，".join([p for p in prompt_parts if p.strip()])
                
                # 生成文件名
                timestamp = int(time.time())
                filename = f"action_{i+1}_{timestamp}.png"
                save_path = os.path.join(self.designs_dir, filename)
                
                # 生成图片
                image_path = self.jimeng_client.text_to_image(
                    prompt=prompt,
                    width=512,
                    height=512,
                    style=template.get("style", "anime"),
                    save_path=save_path
                )
                
                if image_path:
                    action_images.append(image_path)
                
                # 避免请求过快
                time.sleep(1)
            
            if action_images:
                # 合并动作表
                merged_sheet = self._merge_action_sheet(action_images)
                return merged_sheet
            
            return None
            
        except Exception as e:
            logger.error(f"生成动作表失败: {e}")
            return None
    
    def _merge_action_sheet(self, image_paths: List[str]) -> Optional[str]:
        """合并动作表"""
        try:
            from PIL import Image
            
            # 确保有图片
            if not image_paths:
                return None
            
            # 过滤存在的图片
            valid_image_paths = []
            for img_path in image_paths:
                if os.path.exists(img_path):
                    valid_image_paths.append(img_path)
            
            if not valid_image_paths:
                logger.warning("没有有效的动作图片可以合并")
                # 返回第一张图片作为替代
                return image_paths[0] if image_paths else None
            
            # 计算网格布局
            num_images = len(valid_image_paths)
            cols = 4
            rows = (num_images + cols - 1) // cols
            
            # 加载第一张图片获取尺寸
            try:
                sample_image = Image.open(valid_image_paths[0])
                img_width, img_height = sample_image.size
            except Exception as e:
                logger.error(f"加载示例图片失败: {e}")
                # 返回第一张图片作为替代
                return valid_image_paths[0]
            
            # 创建画布
            canvas_width = cols * img_width
            canvas_height = rows * img_height
            canvas = Image.new('RGB', (canvas_width, canvas_height), (255, 255, 255))
            
            # 拼接图片
            for i, img_path in enumerate(valid_image_paths):
                try:
                    img = Image.open(img_path)
                    # 计算位置
                    col = i % cols
                    row = i // cols
                    x = col * img_width
                    y = row * img_height
                    
                    canvas.paste(img, (x, y))
                except Exception as e:
                    logger.error(f"处理图片 {img_path} 失败: {e}")
                    continue
            
            # 保存合并后的图片
            timestamp = int(time.time())
            output_path = os.path.join(self.designs_dir, f"action_sheet_{timestamp}.png")
            canvas.save(output_path)
            
            return output_path
            
        except Exception as e:
            logger.error(f"合并动作表失败: {e}")
            # 如果合并失败，返回第一张图片作为替代
            return image_paths[0] if image_paths else None
    
    def batch_design_characters(
        self,
        characters_info: List[Dict[str, Any]],
        design_types: Optional[List[str]] = None
    ) -> List[CharacterDesign]:
        """
        批量设计角色
        
        Args:
            characters_info: 角色信息列表
            design_types: 设计类型列表（与角色一一对应）
            
        Returns:
            角色设计列表
        """
        logger.info(f"批量设计角色: {len(characters_info)} 个")
        
        designs = []
        
        for i, char_info in enumerate(characters_info):
            # 获取设计类型
            if design_types and i < len(design_types):
                design_type = design_types[i]
            else:
                design_type = self._determine_design_type(char_info)
            
            logger.info(f"设计角色 {i+1}/{len(characters_info)}: {char_info.get('name', '未知角色')} ({design_type})")
            
            # 设计角色
            design = self.design_character(char_info, design_type, save_to_file=True)
            if design:
                designs.append(design)
            
            # 避免请求过快
            time.sleep(3)
            
            # 进度更新
            progress = (i + 1) / len(characters_info) * 100
            self.progress.update(f"批量设计角色 {i+1}/{len(characters_info)}", progress)
        
        logger.info(f"批量设计完成: 成功 {len(designs)}/{len(characters_info)} 个")
        return designs
    
    def load_character_design(self, character_id: str) -> Optional[CharacterDesign]:
        """
        加载角色设计
        
        Args:
            character_id: 角色ID
            
        Returns:
            角色设计对象
        """
        design_path = os.path.join(self.designs_dir, f"{character_id}_design.json")
        return CharacterDesign.load(design_path)
    
    def list_character_designs(self) -> List[Dict[str, Any]]:
        """
        列出所有角色设计
        
        Returns:
            角色设计列表
        """
        designs = []
        
        for file in os.listdir(self.designs_dir):
            if file.endswith('_design.json'):
                design_path = os.path.join(self.designs_dir, file)
                design = CharacterDesign.load(design_path)
                if design:
                    designs.append({
                        "character_id": design.character_id,
                        "name": design.name,
                        "created_at": design.metadata.get("created_at", "未知"),
                        "design_type": design.metadata.get("design_type", "未知")
                    })
        
        return designs
    
    def update_character_design(
        self,
        character_id: str,
        updates: Dict[str, Any]
    ) -> Optional[CharacterDesign]:
        """
        更新角色设计
        
        Args:
            character_id: 角色ID
            updates: 更新内容
            
        Returns:
            更新后的角色设计对象
        """
        design = self.load_character_design(character_id)
        if not design:
            return None
        
        try:
            # 更新设计
            for key, value in updates.items():
                if hasattr(design, key):
                    setattr(design, key, value)
            
            # 增加版本号
            design.design_version += 1
            design.metadata["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            
            # 保存更新
            design_path = os.path.join(self.designs_dir, f"{character_id}_design.json")
            design.save(design_path)
            
            logger.info(f"角色设计已更新: {character_id}")
            return design
            
        except Exception as e:
            logger.error(f"更新角色设计失败: {e}")
            return None
    
    def delete_character_design(self, character_id: str) -> bool:
        """
        删除角色设计
        
        Args:
            character_id: 角色ID
            
        Returns:
            是否删除成功
        """
        try:
            # 删除设计文件
            design_path = os.path.join(self.designs_dir, f"{character_id}_design.json")
            if os.path.exists(design_path):
                os.remove(design_path)
            
            # 删除相关图片文件
            for file in os.listdir(self.designs_dir):
                if file.startswith(character_id):
                    file_path = os.path.join(self.designs_dir, file)
                    if os.path.exists(file_path):
                        os.remove(file_path)
            
            logger.info(f"角色设计已删除: {character_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除角色设计失败: {e}")
            return False
    
    # 测试兼容方法
    def load_design(self, character_id: str) -> Optional[CharacterDesign]:
        """加载角色设计（测试兼容）"""
        return self.load_character_design(character_id)
    
    def list_designs(self) -> List[CharacterDesign]:
        """列出所有角色设计（测试兼容）"""
        designs = []
        for file in os.listdir(self.designs_dir):
            if file.endswith('_design.json'):
                design_path = os.path.join(self.designs_dir, file)
                design = CharacterDesign.load(design_path)
                if design:
                    designs.append(design)
        return designs
    
    def update_design(self, design: CharacterDesign) -> bool:
        """更新角色设计（测试兼容）"""
        design_file = os.path.join(self.designs_dir, f"{design.character_id}_design.json")
        return design.save(design_file)
    
    def delete_design(self, character_id: str) -> bool:
        """删除角色设计（测试兼容）"""
        return self.delete_character_design(character_id)
    
    def load_design(self, character_id: str) -> Optional[CharacterDesign]:
        """加载角色设计"""
        design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
        
        if os.path.exists(design_file):
            return CharacterDesign.load(design_file)
        
        return None
    
    def list_designs(self) -> List[CharacterDesign]:
        """列出所有角色设计"""
        designs = []
        
        for file in os.listdir(self.designs_dir):
            if file.endswith("_design.json"):
                design_path = os.path.join(self.designs_dir, file)
                design = CharacterDesign.load(design_path)
                if design:
                    designs.append(design)
        
        return designs
    
    def update_design_by_id(
        self,
        character_id: str,
        updates: Dict[str, Any]
    ) -> Optional[CharacterDesign]:
        """通过ID更新角色设计"""
        design = self.load_design(character_id)
        if not design:
            return None
        
        # 更新设计版本
        design.design_version += 1
        
        # 应用更新
        for key, value in updates.items():
            if hasattr(design, key):
                setattr(design, key, value)
        
        # 更新元数据
        if "metadata" not in design.metadata:
            design.metadata = {}
        
        design.metadata["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        design.metadata["update_count"] = design.metadata.get("update_count", 0) + 1
        
        # 保存更新
        design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
        if design.save(design_file):
            return design
        
        return None
    
    def export_design_package(self, character_id: str, output_dir: str) -> bool:
        """导出角色设计包"""
        design = self.load_design(character_id)
        if not design:
            return False
        
        try:
            # 创建输出目录
            package_dir = os.path.join(output_dir, f"{character_id}_design_package")
            os.makedirs(package_dir, exist_ok=True)
            
            # 复制设计文件
            import shutil
            
            design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
            shutil.copy2(design_file, os.path.join(package_dir, "design.json"))
            
            # 复制所有图片
            image_files = []
            image_files.append(design.front_view_path)
            image_files.append(design.side_view_path)
            image_files.append(design.back_view_path)
            image_files.append(design.expression_sheet_path)
            image_files.append(design.action_sheet_path)
            image_files.append(design.design_sheet_path)
            
            for img_path in image_files:
                if img_path and os.path.exists(img_path):
                    filename = os.path.basename(img_path)
                    shutil.copy2(img_path, os.path.join(package_dir, filename))
            
            # 创建说明文件
            readme_content = f"""# 角色设计包 - {design.name}

## 基本信息
- 角色ID: {design.character_id}
- 角色名称: {design.name}
- 设计类型: {design.design_type}
- 创建时间: {design.metadata.get('created_at', '未知')}

## 文件说明
1. design.json - 设计元数据文件
2. front_view_*.png - 角色正面视图
3. side_view_*.png - 角色侧面视图
4. back_view_*.png - 角色背面视图
5. expression_sheet_*.png - 角色表情表
6. action_sheet_*.png - 角色动作表
7. design_sheet_*.png - 角色设计总表

## 角色描述
{design.description}

## 使用说明
此设计包由AI漫剧生成系统自动生成，可用于后续的视频制作和动画生成。
"""
            
            readme_path = os.path.join(package_dir, "README.md")
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)
            
            # 创建ZIP压缩包
            import zipfile
            zip_path = os.path.join(output_dir, f"{character_id}_design_package.zip")
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(package_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, package_dir)
                        zipf.write(file_path, arcname)
            
            # 清理临时目录
            shutil.rmtree(package_dir)
            
            logger.info(f"角色设计包已导出: {zip_path}")
            return True
            
        except Exception as e:
            logger.error(f"导出角色设计包失败: {e}")
            return False
    
    def get_design_statistics(self) -> Dict[str, Any]:
        """获取设计统计"""
        designs = self.list_designs()
        
        if not designs:
            return {"total_designs": 0, "designs_by_type": {}}
        
        # 统计设计类型
        designs_by_type = {}
        for design in designs:
            design_type = design.metadata.get("design_type", "unknown")
            designs_by_type[design_type] = designs_by_type.get(design_type, 0) + 1
        
        return {
            "total_designs": len(designs),
            "designs_by_type": designs_by_type,
            "latest_designs": [
                {
                    "name": d.name,
                    "type": d.metadata.get("design_type", "unknown"),
                    "created_at": d.metadata.get("created_at", "unknown")
                }
                for d in designs[-5:]
            ]
        }