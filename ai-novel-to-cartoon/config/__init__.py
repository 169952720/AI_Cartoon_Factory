"""
配置管理模块
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """配置类"""
    
    def __init__(self):
        # API配置
        self.VOLC_ACCESS_KEY = os.getenv('VOLC_ACCESS_KEY', '')
        self.VOLC_SECRET_KEY = os.getenv('VOLC_SECRET_KEY', '')
        self.VOLC_ENDPOINT_ID = os.getenv('VOLC_ENDPOINT_ID', '')
        
        # 即梦AI配置
        self.JIMENG_BASE_URL = os.getenv('JIMENG_BASE_URL', 'https://visual.volcengineapi.com')
        self.JIMENG_T2I_MODEL = os.getenv('JIMENG_T2I_MODEL', 'doubao-v1.5-t2i')
        self.JIMENG_I2V_MODEL = os.getenv('JIMENG_I2V_MODEL', 'doubao-seedance-1-0-pro-250528')
        
        # 百度搜索配置
        self.BAIDU_APP_ID = os.getenv('BAIDU_APP_ID', '')
        self.BAIDU_API_KEY = os.getenv('BAIDU_API_KEY', '')
        self.BAIDU_SECRET_KEY = os.getenv('BAIDU_SECRET_KEY', '')
        
        # 项目路径
        self.TEMP_DIR = os.getenv('TEMP_DIR', './temp')
        self.OUTPUT_DIR = os.getenv('OUTPUT_DIR', './output')
        self.ASSETS_DIR = './assets'
        
        # 视频参数
        self.VIDEO_WIDTH = int(os.getenv('VIDEO_WIDTH', 1080))
        self.VIDEO_HEIGHT = int(os.getenv('VIDEO_HEIGHT', 1920))
        self.VIDEO_FPS = int(os.getenv('VIDEO_FPS', 30))
        self.VIDEO_BITRATE = os.getenv('VIDEO_BITRATE', '5000k')
        
        # 生成参数
        self.CHAPTER_COUNT = int(os.getenv('CHAPTER_COUNT', 1))
        self.DURATION_PER_CHAPTER = int(os.getenv('DURATION_PER_CHAPTER', 3))
        self.SCENES_PER_CHAPTER = int(os.getenv('SCENES_PER_CHAPTER', 10))
        
        # 调试
        self.DEBUG_MODE = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        
        # 创建目录
        self._create_directories()
        
        # 验证配置
        self.validate()
    
    def _create_directories(self):
        """创建必要的目录"""
        dirs = [self.TEMP_DIR, self.OUTPUT_DIR, self.ASSETS_DIR]
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def validate(self):
        """验证配置"""
        errors = []
        
        # 检查必需配置
        required_configs = [
            ('VOLC_ACCESS_KEY', self.VOLC_ACCESS_KEY),
            ('VOLC_SECRET_KEY', self.VOLC_SECRET_KEY),
            ('VOLC_ENDPOINT_ID', self.VOLC_ENDPOINT_ID)
        ]
        
        for name, value in required_configs:
            if not value:
                errors.append(f"{name} 未设置")
        
        if errors:
            error_msg = "\n".join(errors)
            raise ValueError(f"配置验证失败:\n{error_msg}")
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（隐藏敏感信息）"""
        config_dict = self.__dict__.copy()
        
        # 隐藏敏感信息
        sensitive_keys = ['VOLC_ACCESS_KEY', 'VOLC_SECRET_KEY', 'BAIDU_API_KEY', 'BAIDU_SECRET_KEY']
        for key in sensitive_keys:
            if key in config_dict and config_dict[key]:
                value = config_dict[key]
                if len(value) > 8:
                    config_dict[key] = f"{value[:4]}...{value[-4:]}"
        
        return config_dict
    
    def print_summary(self):
        """打印配置摘要"""
        print("=" * 60)
        print("AI漫剧生成器 - 配置摘要")
        print("=" * 60)
        
        safe_config = self.to_dict()
        
        print("\n[API配置]")
        print(f"  API密钥: {safe_config.get('VOLC_ACCESS_KEY', '未设置')}")
        print(f"  Endpoint ID: {safe_config.get('VOLC_ENDPOINT_ID', '未设置')}")
        
        print("\n[即梦AI配置]")
        print(f"  基础地址: {safe_config.get('JIMENG_BASE_URL')}")
        print(f"  文生图模型: {safe_config.get('JIMENG_T2I_MODEL')}")
        print(f"  图生视频模型: {safe_config.get('JIMENG_I2V_MODEL')}")
        
        print("\n[路径配置]")
        print(f"  临时目录: {safe_config.get('TEMP_DIR')}")
        print(f"  输出目录: {safe_config.get('OUTPUT_DIR')}")
        
        print("\n[视频参数]")
        print(f"  分辨率: {safe_config.get('VIDEO_WIDTH')}x{safe_config.get('VIDEO_HEIGHT')}")
        print(f"  帧率: {safe_config.get('VIDEO_FPS')} FPS")
        
        print("\n[生成参数]")
        print(f"  章节数: {safe_config.get('CHAPTER_COUNT')}")
        print(f"  每章时长: {safe_config.get('DURATION_PER_CHAPTER')} 分钟")
        print(f"  每章分镜数: {safe_config.get('SCENES_PER_CHAPTER')}")
        
        print("\n[调试配置]")
        print(f"  调试模式: {safe_config.get('DEBUG_MODE')}")
        print(f"  日志级别: {safe_config.get('LOG_LEVEL')}")
        
        print("=" * 60)

# 全局配置实例
config = Config()
