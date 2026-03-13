"""
工具函数模块
"""

import os
import sys
import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import hashlib

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    设置日志配置
    
    Args:
        log_level: 日志级别
        
    Returns:
        日志记录器
    """
    # 创建日志格式
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # 配置根日志记录器
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("ai_cartoon_generator.log", encoding="utf-8")
        ]
    )
    
    return logging.getLogger(__name__)

def create_directories(dirs: List[str]) -> None:
    """
    创建目录
    
    Args:
        dirs: 目录列表
    """
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)

def get_timestamp() -> str:
    """
    获取时间戳
    
    Returns:
        时间戳字符串
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化后的文件大小
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def calculate_md5(file_path: str) -> str:
    """
    计算文件的MD5值
    
    Args:
        file_path: 文件路径
        
    Returns:
        MD5哈希值
    """
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def safe_json_dump(data: Any, file_path: str, indent: int = 2) -> bool:
    """
    安全保存JSON数据
    
    Args:
        data: 要保存的数据
        file_path: 文件路径
        indent: 缩进空格数
        
    Returns:
        是否保存成功
    """
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
        return True
    except Exception as e:
        logging.error(f"保存JSON失败: {e}")
        return False

def safe_json_load(file_path: str) -> Optional[Any]:
    """
    安全加载JSON数据
    
    Args:
        file_path: 文件路径
        
    Returns:
        加载的数据，失败返回None
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.error(f"加载JSON失败: {e}")
        return None

def time_execution(func):
    """
    函数执行时间装饰器
    
    Args:
        func: 要装饰的函数
        
    Returns:
        装饰后的函数
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        
        # 记录执行时间
        func_name = func.__name__
        logging.info(f"函数 {func_name} 执行时间: {execution_time:.2f}秒")
        
        return result
    return wrapper

def validate_file_path(file_path: str) -> bool:
    """
    验证文件路径
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否有效
    """
    try:
        path = Path(file_path)
        return path.exists() and path.is_file()
    except Exception:
        return False

def get_file_extension(file_path: str) -> str:
    """
    获取文件扩展名
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件扩展名（小写）
    """
    return Path(file_path).suffix.lower()

def cleanup_temp_files(temp_dir: str, max_age_hours: int = 24) -> int:
    """
    清理临时文件
    
    Args:
        temp_dir: 临时目录
        max_age_hours: 最大保留小时数
        
    Returns:
        清理的文件数量
    """
    cleaned_count = 0
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    try:
        temp_path = Path(temp_dir)
        if not temp_path.exists():
            return 0
        
        for file_path in temp_path.iterdir():
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        file_path.unlink()
                        cleaned_count += 1
                    except Exception as e:
                        logging.warning(f"删除文件失败 {file_path}: {e}")
    except Exception as e:
        logging.error(f"清理临时文件失败: {e}")
    
    return cleaned_count
