"""
文件管理工具
"""

import os
import shutil
import json
import hashlib
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime

from config import config

logger = logging.getLogger(__name__)

class FileManager:
    """文件管理器"""
    
    def __init__(self):
        self.temp_dir = config.TEMP_DIR
        self.output_dir = config.OUTPUT_DIR
        self.assets_dir = config.ASSETS_DIR
        
        # 创建目录
        self.create_directories()
    
    def create_directories(self) -> None:
        """创建所有必要的目录"""
        directories = [
            self.temp_dir,
            self.output_dir,
            self.assets_dir,
            os.path.join(self.temp_dir, "images"),
            os.path.join(self.temp_dir, "videos"),
            os.path.join(self.temp_dir, "audios"),
            os.path.join(self.temp_dir, "scripts"),
            os.path.join(self.output_dir, "videos"),
            os.path.join(self.output_dir, "metadata"),
            os.path.join(self.assets_dir, "fonts"),
            os.path.join(self.assets_dir, "music"),
            os.path.join(self.assets_dir, "sound_effects"),
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            logger.debug(f"创建目录: {directory}")
    
    def get_temp_path(self, filename: str, subdir: str = "") -> str:
        """
        获取临时文件路径
        
        Args:
            filename: 文件名
            subdir: 子目录
            
        Returns:
            完整的临时文件路径
        """
        if subdir:
            temp_path = Path(self.temp_dir) / subdir
            temp_path.mkdir(parents=True, exist_ok=True)
            return str(temp_path / filename)
        else:
            return str(Path(self.temp_dir) / filename)
    
    def get_output_path(self, filename: str, subdir: str = "") -> str:
        """
        获取输出文件路径
        
        Args:
            filename: 文件名
            subdir: 子目录
            
        Returns:
            完整的输出文件路径
        """
        if subdir:
            output_path = Path(self.output_dir) / subdir
            output_path.mkdir(parents=True, exist_ok=True)
            return str(output_path / filename)
        else:
            return str(Path(self.output_dir) / filename)
    
    def save_json(self, data: Any, filename: str, subdir: str = "") -> str:
        """
        保存JSON数据
        
        Args:
            data: 要保存的数据
            filename: 文件名
            subdir: 子目录
            
        Returns:
            保存的文件路径
        """
        file_path = self.get_output_path(filename, subdir)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.debug(f"JSON保存成功: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"保存JSON失败 {file_path}: {e}")
            raise
    
    def load_json(self, file_path: str) -> Optional[Any]:
        """
        加载JSON数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            加载的数据，失败返回None
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载JSON失败 {file_path}: {e}")
            return None
    
    def save_text(self, text: str, filename: str, subdir: str = "") -> str:
        """
        保存文本数据
        
        Args:
            text: 文本内容
            filename: 文件名
            subdir: 子目录
            
        Returns:
            保存的文件路径
        """
        file_path = self.get_output_path(filename, subdir)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(text)
            logger.debug(f"文本保存成功: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"保存文本失败 {file_path}: {e}")
            raise
    
    def generate_unique_filename(self, prefix: str, extension: str) -> str:
        """
        生成唯一文件名
        
        Args:
            prefix: 文件名前缀
            extension: 文件扩展名
            
        Returns:
            唯一文件名
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_str = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
        return f"{prefix}_{timestamp}_{random_str}{extension}"
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            path = Path(file_path)
            if not path.exists():
                return {"error": "文件不存在"}
            
            stat = path.stat()
            return {
                "path": str(path.absolute()),
                "name": path.name,
                "size": stat.st_size,
                "size_formatted": self.format_size(stat.st_size),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "extension": path.suffix.lower(),
                "md5": self.calculate_md5(file_path)
            }
        except Exception as e:
            logger.error(f"获取文件信息失败 {file_path}: {e}")
            return {"error": str(e)}
    
    def format_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def calculate_md5(self, file_path: str) -> str:
        """计算文件的MD5值"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def cleanup_old_files(self, directory: str, max_age_hours: int = 24) -> int:
        """
        清理旧文件
        
        Args:
            directory: 目录路径
            max_age_hours: 最大保留小时数
            
        Returns:
            清理的文件数量
        """
        cleaned_count = 0
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        try:
            dir_path = Path(directory)
            if not dir_path.exists():
                return 0
            
            for file_path in dir_path.iterdir():
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        try:
                            file_path.unlink()
                            cleaned_count += 1
                            logger.debug(f"清理文件: {file_path}")
                        except Exception as e:
                            logger.warning(f"删除文件失败 {file_path}: {e}")
        except Exception as e:
            logger.error(f"清理文件失败: {e}")
        
        logger.info(f"清理完成，共删除 {cleaned_count} 个文件")
        return cleaned_count
    
    def copy_file(self, src_path: str, dst_path: str) -> bool:
        """
        复制文件
        
        Args:
            src_path: 源文件路径
            dst_path: 目标文件路径
            
        Returns:
            是否成功
        """
        try:
            shutil.copy2(src_path, dst_path)
            logger.debug(f"复制文件: {src_path} -> {dst_path}")
            return True
        except Exception as e:
            logger.error(f"复制文件失败 {src_path} -> {dst_path}: {e}")
            return False
    
    def move_file(self, src_path: str, dst_path: str) -> bool:
        """
        移动文件
        
        Args:
            src_path: 源文件路径
            dst_path: 目标文件路径
            
        Returns:
            是否成功
        """
        try:
            shutil.move(src_path, dst_path)
            logger.debug(f"移动文件: {src_path} -> {dst_path}")
            return True
        except Exception as e:
            logger.error(f"移动文件失败 {src_path} -> {dst_path}: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """
        删除文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        try:
            Path(file_path).unlink()
            logger.debug(f"文件删除成功: {file_path}")
            return True
        except Exception as e:
            logger.error(f"删除文件失败 {file_path}: {e}")
            return False
    
    def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """
        清理临时文件
        
        Args:
            max_age_hours: 最大保留小时数
            
        Returns:
            清理的文件数量
        """
        cleaned_count = 0
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        try:
            temp_path = Path(self.temp_dir)
            if not temp_path.exists():
                return 0
            
            for file_path in temp_path.rglob("*"):
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        try:
                            file_path.unlink()
                            cleaned_count += 1
                        except Exception as e:
                            logger.warning(f"删除临时文件失败 {file_path}: {e}")
        except Exception as e:
            logger.error(f"清理临时文件失败: {e}")
        
        logger.info(f"清理临时文件完成，删除了 {cleaned_count} 个文件")
        return cleaned_count

# 全局文件管理器实例
file_manager = FileManager()
