import os
import json
import uuid
import time
from datetime import datetime
from pathlib import Path


def generate_id():
    """生成唯一ID"""
    return str(uuid.uuid4())[:8]


def save_data(data, file_path):
    """保存数据到文件"""
    try:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True, "保存成功"
    except Exception as e:
        return False, f"保存失败: {str(e)}"


def load_data(file_path):
    """从文件加载数据"""
    try:
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return True, data
        return False, []
    except Exception as e:
        return False, f"加载失败: {str(e)}"


def get_timestamp():
    """获取当前时间戳"""
    return datetime.now().isoformat()


def format_time(seconds):
    """格式化时间"""
    minutes, seconds = divmod(seconds, 60)
    return f"{int(minutes)}:{int(seconds):02d}"


def safe_filename(filename):
    """安全的文件名"""
    return "".join(c for c in filename if c.isalnum() or c in (' ', '_', '-', '.')).strip()


def create_directory(directory):
    """创建目录"""
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_file_size(file_path):
    """获取文件大小"""
    try:
        size = os.path.getsize(file_path)
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"
    except:
        return "未知"
