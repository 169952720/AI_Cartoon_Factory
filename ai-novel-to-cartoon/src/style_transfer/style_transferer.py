
"""
风格迁移器
支持图像和视频的风格转换
"""

import os
import logging
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import json
import time

from .style_presets import StylePreset, ArtStyle, get_style_preset

logger = logging.getLogger(__name__)


@dataclass
class StyleTransferResult:
    """风格迁移结果"""
    success: bool
    input_path: str
    output_path: str
    style: ArtStyle
    parameters: dict
    error: str = None
    processing_time: float = 0.0


class StyleTransferer:
    """风格迁移器"""

    def __init__(self, output_dir='./assets/style_transfer'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.history_file = self.output_dir / 'transfer_history.json'
        self.history = []
        
        self._load_history()

    def _load_history(self):
        """加载历史记录"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except Exception as e:
                logger.error(f"加载风格迁移历史失败: {e}")

    def _save_history(self):
        """保存历史记录"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history[-100:], f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存风格迁移历史失败: {e}")

    def transfer_image_style(
        self,
        image_path,
        style,
        custom_params=None,
        output_path=None
    ):
        """转换图像风格"""
        start_time = time.time()
        
        try:
            if not os.path.exists(image_path):
                return StyleTransferResult(
                    success=False,
                    input_path=image_path,
                    output_path="",
                    style=style,
                    parameters=custom_params or {},
                    error="输入图像不存在"
                )
            
            preset = get_style_preset(style)
            params = preset.parameters.copy()
            if custom_params:
                params.update(custom_params)
            
            if output_path is None:
                input_name = Path(image_path).stem
                output_name = f"{input_name}_{style.value}{Path(image_path).suffix}"
                output_path = str(self.output_dir / output_name)
            
            result = self._apply_style_transfer(image_path, output_path, params)
            
            processing_time = time.time() - start_time
            
            transfer_result = StyleTransferResult(
                success=True,
                input_path=image_path,
                output_path=output_path,
                style=style,
                parameters=params,
                processing_time=processing_time
            )
            
            self._add_to_history(transfer_result)
            
            logger.info(f"图像风格迁移成功: {image_path} -&gt; {style.value}")
            return transfer_result
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"图像风格迁移失败: {e}")
            return StyleTransferResult(
                success=False,
                input_path=image_path,
                output_path=output_path or "",
                style=style,
                parameters=custom_params or {},
                error=str(e),
                processing_time=processing_time
            )

    def _apply_style_transfer(self, input_path, output_path, params):
        """应用风格迁移（模拟实现）"""
        try:
            import shutil
            shutil.copy2(input_path, output_path)
            logger.info(f"复制图像（模拟风格迁移）: {input_path} -&gt; {output_path}")
            return True
        except Exception as e:
            logger.error(f"风格迁移失败: {e}")
            raise

    def _add_to_history(self, result):
        """添加到历史记录"""
        self.history.append({
            'timestamp': result.input_path,
            'style': result.style.value,
            'success': result.success,
            'processing_time': result.processing_time,
            'error': result.error
        })
        self._save_history()
