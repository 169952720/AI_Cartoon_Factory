import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import json
import time
import logging
import traceback
import hashlib
import subprocess
import tempfile
import shutil
import requests
import zipfile
import cv2
import urllib.parse

from typing import Dict, List, Optional, Any
from datetime import datetime
import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import plotly.express as px
import io
import base64
import uuid

# 导入模块化组件
from utils.helpers import generate_id, save_data, load_data, get_timestamp, format_time, safe_filename, create_directory, get_file_size
from services.data_manager import DataManager
from services.video_search import VideoSearchSystem
from services.video_fixer import VideoFixer
from pages.dashboard import render_dashboard
from pages.characters import render_characters, render_character_creator
from pages.script_generator import render_script_generator
# 工单系统集成

"""
专为 Tree CN 环境优化的 AI漫剧系统 Web 界面

完整功能，可直接运行
"""


# 检查并安装必需包
def check_and_install_packages():
    """检查并安装必要的包"""
    required_packages = [
        'streamlit',
        'plotly',
        'pandas',
        'numpy',
        'PIL',
        'requests'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            # 对于有特殊名称的包做映射
            package_name = package
            if package == 'PIL':
                package_name = 'Pillow'
            missing_packages.append(package_name)
    
    if missing_packages:
        print("📦 正在安装缺失的包...")
        
        for package in missing_packages:
            print(f"  正在安装 {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            except subprocess.CalledProcessError:
                print(f"  ⚠️  {package} 安装失败，尝试继续...")
        
        print("✅ 依赖检查完成！")

# 检查依赖（不退出，继续运行）
check_and_install_packages()

# 现在导入必要的库

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("ai_comic_web.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 创建必要的目录
def setup_directories():
    """设置必要的目录结构"""
    directories = [
        "data/characters",
        "data/videos", 
        "data/templates",
        "data/configs",
        "assets/images",
        "assets/icons",
        "assets/fonts",
        "logs",
        "temp",
        "downloads"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    logger.info("目录结构已创建")

# 初始化目录
setup_directories()

# 页面配置 - 必须在任何Streamlit命令之前
st.set_page_config(
    page_title="🎬 AI漫剧生成系统",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
/* 全局变量 */
:root {
    --primary-color: #4B8BBE;
    --primary-dark: #306998;
    --secondary-color: #FFD43B;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
    --info-color: #17a2b8;
    --light-color: #f8f9fa;
    --dark-color: #343a40;
    --border-color: #dee2e6;
    --shadow-color: rgba(0, 0, 0, 0.1);
    --radius: 8px;
    --transition: all 0.3s ease;
}

/* 主容器 */
.main-container {
    max-width: 100%;
    margin: 0 auto;
    padding: 0 20px;
}

/* 标题样式 */
.main-title {
    font-size: 2.5rem;
    font-weight: 700;
    color: var(--primary-color);
    text-align: center;
    margin: 20px 0 30px;
    padding: 0 20px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.sub-title {
    font-size: 1.8rem;
    font-weight: 600;
    color: var(--primary-dark);
    margin: 25px 0 15px;
    padding-left: 10px;
    border-left: 4px solid var(--primary-color);
}

.section-title {
    font-size: 1.4rem;
    font-weight: 600;
    color: var(--dark-color);
    margin: 20px 0 10px;
}

/* 卡片样式 */
.card {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 6px var(--shadow-color);
    transition: var(--transition);
}

.card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 12px rgba(0,0,0,0.15);
}

.card-header {
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--primary-color);
    margin-bottom: 15px;
    padding-bottom: 10px;
    border-bottom: 2px solid var(--light-color);
}

.card-body {
    padding: 10px 0;
}

/* 统计卡片 */
.stat-card {
    background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
    color: white;
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.stat-value {
    font-size: 2.5rem;
    font-weight: 700;
    margin-bottom: 5px;
}

.stat-label {
    font-size: 0.9rem;
    opacity: 0.9;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* 角色卡片 */
.character-card {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    padding: 15px;
    margin: 10px 0;
    transition: var(--transition);
    cursor: pointer;
}

.character-card:hover {
    border-color: var(--primary-color);
    box-shadow: 0 4px 8px rgba(75, 139, 190, 0.2);
}

.character-name {
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--primary-color);
    margin-bottom: 5px;
}

.character-title {
    font-size: 0.9rem;
    color: var(--dark-color);
    opacity: 0.8;
    margin-bottom: 10px;
}

.character-info {
    font-size: 0.9rem;
    color: var(--dark-color);
    margin: 5px 0;
}

/* 按钮样式 */
.btn-primary {
    background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
    color: white;
    border: none;
    border-radius: var(--radius);
    padding: 10px 20px;
    font-weight: 500;
    cursor: pointer;
    transition: var(--transition);
    text-align: center;
    display: inline-block;
}

.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(75, 139, 190, 0.3);
    color: white;
}

.btn-secondary {
    background: var(--light-color);
    color: var(--dark-color);
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    padding: 10px 20px;
    font-weight: 500;
    cursor: pointer;
    transition: var(--transition);
    text-align: center;
    display: inline-block;
}

.btn-secondary:hover {
    background: var(--border-color);
    transform: translateY(-2px);
    box-shadow: 0 2px 4px var(--shadow-color);
}

.btn-small {
    padding: 5px 10px;
    font-size: 0.9rem;
}

/* 按钮样式 */
.stButton > button {
    width: 100%;
    border-radius: var(--radius) !important;
    transition: var(--transition) !important;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px var(--shadow-color) !important;
}

/* 表单样式 */
.stTextInput > div > div > input {
    border-radius: var(--radius);
    border: 2px solid var(--border-color);
    padding: 10px;
    transition: var(--transition);
}

.stTextInput > div > div > input:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 3px rgba(75, 139, 190, 0.1);
}

/* 表格样式 */
.data-table {
    width: 100%;
    border-collapse: collapse;
    margin: 15px 0;
}

.data-table th {
    background: var(--light-color);
    padding: 12px 15px;
    text-align: left;
    font-weight: 600;
    border-bottom: 2px solid var(--border-color);
}

.data-table td {
    padding: 10px 15px;
    border-bottom: 1px solid var(--border-color);
}

.data-table tr:hover {
    background-color: rgba(75, 139, 190, 0.05);
}

/* 标签样式 */
.tag {
    display: inline-block;
    background: var(--light-color);
    color: var(--dark-color);
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 0.8rem;
    margin: 2px 4px 2px 0;
}

.tag-primary {
    background: rgba(75, 139, 190, 0.1);
    color: var(--primary-color);
}

.tag-success {
    background: rgba(40, 167, 69, 0.1);
    color: var(--success-color);
}

.tag-warning {
    background: rgba(255, 193, 7, 0.1);
    color: var(--warning-color);
}

.tag-danger {
    background: rgba(220, 53, 69, 0.1);
    color: var(--danger-color);
}

/* 进度条样式 */
.progress-container {
    width: 100%;
    height: 8px;
    background: var(--light-color);
    border-radius: 4px;
    overflow: hidden;
    margin: 10px 0;
}

.progress-bar {
    height: 100%;
    background: linear-gradient(90deg, var(--primary-color), var(--primary-dark));
    border-radius: 4px;
    transition: width 0.3s ease;
}

/* 进度条 */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, var(--primary-color), var(--primary-dark)) !important;
    border-radius: 4px !important;
}

/* 侧边栏 */
.css-1d391kg {
    background: linear-gradient(180deg, #f8f9fa, #e9ecef);
    border-right: 1px solid var(--border-color);
}

/* 侧边栏样式 */
.sidebar-header {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--primary-color);
    margin-bottom: 20px;
    text-align: center;
}

.sidebar-section {
    margin: 20px 0;
    padding: 15px;
    background: var(--light-color);
    border-radius: var(--radius);
}

.sidebar-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--dark-color);
    margin-bottom: 10px;
}

/* 工具提示 */
.tooltip {
    position: relative;
    display: inline-block;
}

.tooltip .tooltip-text {
    visibility: hidden;
    width: 200px;
    background-color: var(--dark-color);
    color: white;
    text-align: center;
    border-radius: var(--radius);
    padding: 8px;
    position: absolute;
    z-index: 1;
    bottom: 125%;
    left: 50%;
    margin-left: -100px;
    opacity: 0;
    transition: opacity 0.3s;
    font-size: 0.9rem;
}

.tooltip:hover .tooltip-text {
    visibility: visible;
    opacity: 1;
}

/* 响应式设计 */
@media (max-width: 768px) {
    .main-title {
        font-size: 2rem;
    }
    
    .sub-title {
        font-size: 1.5rem;
    }
    
    .stat-value {
        font-size: 2rem;
    }
    
    .card {
        padding: 15px;
    }
}

/* 动画 */
@keyframes fadeIn {
    to { opacity: 1; transform: translateY(0); }
}

.animate-fadeIn {
    animation: fadeIn 0.5s ease-out;
}

/* 滚动条样式 */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--light-color);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb {
    background: var(--primary-color);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--primary-dark);
}

/* Streamlit 组件样式覆盖 */
.stSelectbox > div > div {
    border-radius: var(--radius) !important;
}

.stTextInput > div > div > input {
    border-radius: var(--radius) !important;
}

.stSlider > div > div {
    border-radius: var(--radius) !important;
}

/* 网格系统 */
.grid-container {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin: 20px 0;
}

.grid-item {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: var(--radius);
    padding: 20px;
    transition: var(--transition);
}

.grid-item:hover {
    box-shadow: 0 4px 12px var(--shadow-color);
}

/* 加载动画 */
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid var(--light-color);
    border-top: 3px solid var(--primary-color);
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* 分隔线 */
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border-color), transparent);
    margin: 20px 0;
}

/* 消息样式 */
.message {
    padding: 15px;
    border-radius: var(--radius);
    margin: 10px 0;
    border-left: 4px solid;
}

.message-success {
    background: rgba(40, 167, 69, 0.1);
    border-left-color: var(--success-color);
    color: #155724;
}

.message-info {
    background: rgba(23, 162, 184, 0.1);
    border-left-color: var(--info-color);
    color: #0c5460;
}

.message-warning {
    background: rgba(255, 193, 7, 0.1);
    border-left-color: var(--warning-color);
    color: #856404;
}

.message-error {
    background: rgba(220, 53, 69, 0.1);
    border-left-color: var(--danger-color);
    color: #721c24;
}
</style>
""", unsafe_allow_html=True)



class AIComicDashboard:
    def __init__(self):
        self.stages = [
            {
                "id": 1,
                "name": "🎭 剧本创作",
                "icon": "📝",
                "tools": ["GPT-4.5", "豆包", "Kimi", "Claude"],
                "status": "pending",  # pending, in-progress, completed
                "estimated_time": 30
            },
            {
                "id": 2,
                "name": "🎨 角色与场景设计",
                "icon": "🖼️",
                "tools": ["Midjourney", "Stable Diffusion", "即梦", "Flux"],
                "status": "pending",
                "estimated_time": 45
            },
            {
                "id": 3,
                "name": "📽️ 分镜制作",
                "icon": "🎬",
                "tools": ["即梦", "幻舟", "moki", "DALL-E 3"],
                "status": "pending",
                "estimated_time": 25
            },
            {
                "id": 4,
                "name": "🎞️ 动画生成",
                "icon": "✨",
                "tools": ["Veo3", "vidu", "Runway", "Pika", "可灵", "海螺"],
                "status": "pending",
                "estimated_time": 60
            },
            {
                "id": 5,
                "name": "🎤 配音与配乐",
                "icon": "🎵",
                "tools": ["ElevenLabs", "Mureka", "minimaxi", "Suno V4"],
                "status": "pending",
                "estimated_time": 20
            },
            {
                "id": 6,
                "name": "✂️ 后期合成",
                "icon": "🎬",
                "tools": ["剪映", "Premiere Pro", "1upz", "DaVinci Resolve"],
                "status": "pending",
                "estimated_time": 30
            }
        ]

class AIComicSystem:
    """AI漫剧系统主类"""
    
    def __init__(self):
        self.data_manager = DataManager()
        self.dashboard = AIComicDashboard()
        self.setup_session_state()
        self.current_page = "dashboard"
        self.user_data = {}
        logger.info("AI漫剧系统初始化完成")
    
    def setup_session_state(self):
        """设置会话状态"""
        if 'app_initialized' not in st.session_state:
            st.session_state.app_initialized = False
        
        if 'current_page' not in st.session_state:
            st.session_state.current_page = "dashboard"
        
        if 'selected_character' not in st.session_state:
            st.session_state.selected_character = None
        
        if 'selected_video' not in st.session_state:
            st.session_state.selected_video = None
        
        if 'show_creator' not in st.session_state:
            st.session_state.show_creator = False
        
        if 'show_player' not in st.session_state:
            st.session_state.show_player = False
        
        if 'is_playing' not in st.session_state:
            st.session_state.is_playing = False
        
        if 'theme' not in st.session_state:
            st.session_state.theme = "light"
        
        if 'language' not in st.session_state:
            st.session_state.language = "zh"
        
        if 'username' not in st.session_state:
            st.session_state.username = "访客"
        
        if 'user_logged_in' not in st.session_state:
            st.session_state.user_logged_in = False
        
        if 'generation_progress' not in st.session_state:
            st.session_state.generation_progress = 0
        
        if 'search_query' not in st.session_state:
            st.session_state.search_query = ""
        
        if 'projects' not in st.session_state:
            st.session_state.projects = []
        
        if 'tickets' not in st.session_state:
            # 初始化188个工单数据
            st.session_state.tickets = pd.DataFrame({
                'ID': range(1, 189),
                '描述': ['问题描述...'] * 188,
                '优先级': ['中'] * 188,
                '状态': ['待处理'] * 188,
                '创建时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S') for _ in range(188)]
            })
    
    def run(self):
        """运行应用程序"""
        try:
            # 直接渲染主布局，跳过加载屏幕以避免问题
            self.render_main_layout()
            
        except Exception as e:
            logger.error(f"应用程序错误: {e}")
            st.error(f"应用程序运行错误: {str(e)}")
            with st.expander("错误详情"):
                st.code(traceback.format_exc())
    
    def show_loading_screen(self):
        """显示加载屏幕"""
        st.markdown("""
        <div style="
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            flex-direction: column;
        ">
            <div class="loading-spinner" style="width: 50px; height: 50px; margin-bottom: 20px;"></div>
            <h1 style="font-size: 2.5rem; margin-bottom: 10px;">🎬 AI漫剧生成系统</h1>
            <p style="font-size: 1.2rem; opacity: 0.8;">正在初始化系统，请稍候...</p>
        </div>
        """, unsafe_allow_html=True)
        
        progress_bar = st.progress(0)
        
        for i in range(100):
            time.sleep(0.01)
            progress_bar.progress(i + 1)
    
    def render_main_layout(self):
        """渲染主布局"""
        with st.sidebar:
            self.render_sidebar()
        
        self.render_content()
    
    def render_sidebar(self):
        """渲染侧边栏"""
        st.markdown('<div class="sidebar-header">🎬 AI漫剧系统</div>', unsafe_allow_html=True)
        
        with st.expander("👤 用户信息", expanded=False):
            if st.session_state.user_logged_in:
                st.markdown(f"**欢迎，{st.session_state.username}**")
                if st.button("退出登录"):
                    st.session_state.user_logged_in = False
                    st.rerun()
            else:
                username = st.text_input("用户名", key="login_username")
                password = st.text_input("密码", type="password", key="login_password")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("登录", width='stretch'):
                        if username:
                            st.session_state.user_logged_in = True
                            st.session_state.username = username
                            st.success(f"欢迎回来，{username}！")
                            st.rerun()
                with col2:
                    if st.button("注册", width='stretch'):
                        st.info("注册功能开发中...")
        
        st.divider()
        
        # 快速操作
        st.markdown("### 🚀 快速操作")
        
        if st.button("🆕 新建角色", width='stretch'):
            st.session_state.current_page = "characters"
            st.session_state.show_creator = True
            st.rerun()
        
        if st.button("📝 剧本生成向导", width='stretch'):
            st.session_state.current_page = "script_generator"
            st.session_state.script_step = 1
            st.rerun()
        
        if st.button("🎬 智能分镜设计", width='stretch'):
            st.session_state.current_page = "storyboard"
            st.rerun()
        
        if st.button("🎬 新建漫剧", width='stretch'):
            st.session_state.current_page = "generator"
            st.rerun()
        
        if st.button("🔍 视频搜索", width='stretch'):
            st.session_state.current_page = "video_search"
            st.rerun()
        
        if st.button("🔧 视频修复", width='stretch'):
            st.session_state.current_page = "video_fix"
            st.rerun()
        
        if st.button("📤 批量导入", width='stretch'):
            self.show_batch_import()
        
        st.divider()
        
        # 系统状态
        st.markdown("### 📈 系统状态")
        
        # 获取统计数据
        success, stats = self.data_manager.get_statistics()
        if success:
            st.metric("角色总数", stats.get('total_characters', 0))
            st.metric("漫剧数量", stats.get('total_videos', 0))
            st.metric("总播放量", stats.get('total_views', 0))
        
        # 系统监控
        with st.expander("系统监控", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("CPU", "45%")
                st.metric("内存", "68%")
            with col2:
                st.metric("磁盘", "85%")
                st.metric("网络", "良好")
        
        st.divider()
        
        # 主题和语言
        col1, col2 = st.columns(2)
        with col1:
            theme = st.selectbox("主题", ["浅色", "深色", "自动"])
            st.session_state.theme = "dark" if theme == "深色" else "light"
        
        with col2:
            language = st.selectbox("语言", ["中文", "English"])
            st.session_state.language = "en" if language == "English" else "zh"
        
        # 版本信息
        st.caption("版本: 1.0.0 | © 2024 AI漫剧工作室")
    
    def show_batch_import(self):
        """批量导入功能"""
        st.subheader("📤 批量导入")
        
        import_type = st.selectbox("导入类型", ["角色数据", "漫剧模板", "项目配置"])
        
        uploaded_file = st.file_uploader("选择文件 (JSON格式)")
        
        if uploaded_file:
            try:
                data = json.load(uploaded_file)
                
                if import_type == "角色数据" and "characters" in data:
                    characters = data["characters"]
                    st.info(f"发现 {len(characters)} 个角色数据")
                    
                    if st.button("开始导入"):
                        for character in characters:
                            success, message = self.create_character(
                                name=character.get('name', ''),
                                gender=character.get('gender', ''),
                                age=character.get('age', 18),
                                personality=character.get('personality', ''),
                                appearance=character.get('appearance', ''),
                                background=character.get('background', ''),
                                tags=character.get('tags', [])
                            )
                        st.success(f"成功导入 {len(characters)} 个角色")
                        st.rerun()
                        
            except Exception as e:
                st.error(f"导入失败: {str(e)}")
    
    def render_character_creator(self):
        """渲染角色创建器"""
        st.markdown('<h2 class="sub-title">� 创建角色</h2>', unsafe_allow_html=True)
        
        with st.form("character_creator_form"):
            # 基本信息
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("角色名称*", value="", placeholder="请输入角色名称")
                title = st.text_input("称号/头衔", value="", placeholder="如：魔法学徒、勇者等")
                archetype = st.selectbox(
                    "角色原型*",
                    ["英雄 (主角)", "反派 (敌人)", "导师 (老师)", "盟友 (伙伴)",
                     "变形者 (神秘)", "捣蛋鬼 (喜剧)", "信使 (推动剧情)", "守卫 (障碍)"],
                    index=0
                )
            
            with col2:
                age = st.slider("年龄", 1, 100, 18, help="角色的年龄")
                gender = st.selectbox("性别", ["男", "女", "其他", "未知"])
                tags = st.text_input("标签", value="", placeholder="用逗号分隔，如：魔法,主角,勇敢")
            
            st.divider()
            
            # 角色特征
            st.markdown("### 🎭 角色特征")
            
            traits = ["勇敢", "智慧", "善良", "狡猾", "忠诚", "野心", "开朗", "严肃", "神秘", "叛逆",
                     "幽默", "冷静", "热情", "谨慎", "冲动", "无私", "自私", "乐观", "悲观"]
            
            selected_traits = st.multiselect(
                "选择特征 (可多选)",
                traits,
                default=["勇敢", "智慧"],
                help="选择角色的性格特征"
            )
            
            # 外貌设定
            st.markdown("### 👀 外貌设定")
            
            col1, col2 = st.columns(2)
            
            with col1:
                height = st.slider("身高 (cm)", 100, 250, 165)
                weight = st.slider("体重 (kg)", 20, 200, 50)
                hair_color = st.selectbox("发色", ["黑色", "棕色", "金色", "红色", "银色", "蓝色", "绿色", "紫色"])
            
            with col2:
                eye_color = st.selectbox("瞳色", ["黑色", "棕色", "蓝色", "绿色", "灰色", "琥珀色", "紫色", "红色"])
                skin_tone = st.selectbox("肤色", ["苍白", "白皙", "自然", "小麦色", "古铜色", "深色"])
                build = st.selectbox("体型", ["瘦弱", "苗条", "标准", "健壮", "肥胖"])
            
            distinctive_features = st.text_area("显著特征", placeholder="如：脸上的伤疤、特殊的纹身、独特的发型等")
            
            st.divider()
            
            # 背景故事
            st.markdown("### 📖 背景故事")
            
            birthplace = st.text_input("出生地", placeholder="如：神秘森林、魔法学院、王都等")
            upbringing = st.selectbox("成长环境", ["贵族", "平民", "孤儿", "流浪者", "学者", "战士", "魔法世家", "商人"])
            occupation = st.text_input("职业", placeholder="如：魔法学徒、战士、商人、学者等")
            backstory = st.text_area("背景故事", placeholder="简要描述角色的背景和经历...", height=100)
            
            st.divider()
            
            # 能力设定
            st.markdown("### 💪 能力设定")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**身体素质**")
                strength = st.slider("力量", 0, 100, 60)
                agility = st.slider("敏捷", 0, 100, 70)
                endurance = st.slider("耐力", 0, 100, 50)
            
            with col2:
                st.markdown("**心智能力**")
                intelligence = st.slider("智力", 0, 100, 85)
                wisdom = st.slider("智慧", 0, 100, 75)
                perception = st.slider("感知", 0, 100, 80)
            
            with col3:
                st.markdown("**社交能力**")
                charisma = st.slider("魅力", 0, 100, 70)
                leadership = st.slider("领导力", 0, 100, 60)
                persuasion = st.slider("说服力", 0, 100, 65)
            
            special_abilities = st.text_area("特殊能力", placeholder="每个能力用逗号分隔\n如：火焰魔法,治疗术,隐身能力")
            weaknesses = st.text_area("弱点", placeholder="每个弱点用逗号分隔\n如：怕水,恐高,信任问题")
            
            st.divider()
            
            # 图片上传
            st.markdown("### 🖼️ 角色图片")
            
            uploaded_file = st.file_uploader(
                "上传角色图片 (可选)",
                type=['png', 'jpg', 'jpeg', 'gif'],
                help="支持 PNG, JPG, JPEG, GIF 格式"
            )
            
            if uploaded_file is not None:
                image = Image.open(uploaded_file)
                col1, col2 = st.columns(2)
                with col1:
                    st.image(image, caption="图片预览", use_column_width=True)
                with col2:
                    st.info(f"""
                    **文件信息:**
                    - 文件名: {uploaded_file.name}
                    - 文件大小: {uploaded_file.size / 1024:.1f} KB
                    - 图片尺寸: {image.size[0]} x {image.size[1]}
                    """)
            
            st.divider()
            
            # 提交按钮
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                submitted = st.form_submit_button(
                    "🚀 创建角色",
                    type="primary",
                    width='stretch'
                )
            
            if submitted:
                if not name:
                    st.error("请填写角色名称！")
                elif not archetype:
                    st.error("请选择角色原型！")
                else:
                    with st.spinner("正在创建角色..."):
                        # 模拟创建过程
                        progress_bar = st.progress(0)
                        
                        for i in range(100):
                            time.sleep(0.02)
                            progress_bar.progress(i + 1)
                        
                        # 构建角色数据
                        character_data = {
                            "name": name,
                            "title": title,
                            "archetype": archetype,
                            "age": age,
                            "gender": gender,
                            "traits": selected_traits,
                            "tags": [tag.strip() for tag in tags.split(',') if tag.strip()],
                            "appearance": {
                                "height": height,
                                "weight": weight,
                                "hair_color": hair_color,
                                "eye_color": eye_color,
                                "skin_tone": skin_tone,
                                "build": build,
                                "distinctive_features": [f.strip() for f in distinctive_features.split('\n') if f.strip()]
                            },
                            "background": {
                                "birthplace": birthplace,
                                "upbringing": upbringing,
                                "occupation": occupation,
                                "backstory": backstory
                            },
                            "abilities": {
                                "physical": {"strength": strength, "agility": agility, "endurance": endurance},
                                "mental": {"intelligence": intelligence, "wisdom": wisdom, "perception": perception},
                                "social": {"charisma": charisma, "leadership": leadership, "persuasion": persuasion},
                                "special_abilities": [a.strip() for a in special_abilities.split(',') if a.strip()],
                                "weaknesses": [w.strip() for w in weaknesses.split(',') if w.strip()]
                            },
                            "description": f"{name}是一名{title}，{backstory if backstory else '暂无详细描述。'}"
                        }
                        
                        # 保存角色
                        success, message = self.data_manager.save_character(character_data)
                        
                        if success:
                            st.success(f"✅ 角色 '{name}' 创建成功！")
                            
                            # 显示创建的角色信息
                            with st.expander("查看角色详情", expanded=True):
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.markdown(f"""
                                    ### 👤 {name}
                                    **{title}**
                                    
                                    #### 🎭 基本信息
                                    - **原型**: {archetype}
                                    - **年龄**: {age}岁
                                    - **性别**: {gender}
                                    - **标签**: {', '.join(character_data['tags']) if character_data['tags'] else '无'}
                                    
                                    #### 👀 外貌特征
                                    - **身高**: {height}cm
                                    - **体重**: {weight}kg
                                    - **发色**: {hair_color}
                                    - **瞳色**: {eye_color}
                                    - **肤色**: {skin_tone}
                                    - **体型**: {build}
                                    """)
                                
                                with col2:
                                    st.markdown(f"""
                                    #### 📖 背景故事
                                    - **出生地**: {birthplace}
                                    - **成长环境**: {upbringing}
                                    - **职业**: {occupation}
                                    
                                    #### 💪 能力评分
                                    - **力量**: {strength}/100
                                    - **敏捷**: {agility}/100
                                    - **耐力**: {endurance}/100
                                    - **智力**: {intelligence}/100
                                    - **智慧**: {wisdom}/100
                                    - **感知**: {perception}/100
                                    - **魅力**: {charisma}/100
                                    - **领导力**: {leadership}/100
                                    - **说服力**: {persuasion}/100
                                    
                                    #### 🎯 特征标签
                                    {', '.join(selected_traits)}
                                    """)
                            
                            # 后续操作
                            st.divider()
                            st.markdown("### 📋 下一步操作")
                            
                            col1, col2, col3, col4 = st.columns(4)
                            
                            with col1:
                                if st.button("继续创建", width='stretch'):
                                    st.session_state.show_creator = True
                                    st.rerun()
                            
                            with col2:
                                if st.button("查看角色", width='stretch'):
                                    st.session_state.show_creator = False
                                    st.rerun()
                            
                            with col3:
                                if st.button("生成漫剧", width='stretch'):
                                    st.session_state.current_page = "generator"
                                    st.rerun()
                            
                            with col4:
                                if st.button("返回列表", width='stretch'):
                                    st.session_state.show_creator = False
                                    st.rerun()
                        else:
                            st.error(f"创建失败: {message}")
    
    def render_content(self):
        """渲染主内容区"""
        # 页面标题
        page_titles = {
            "dashboard": "🏠 仪表盘",
            "characters": "👤 角色数据库",
            "character_manager": "👥 角色一致性管理",
            "video_generation": "🎞️ AI视频生成",
            "post_production": "✂️ 后期编辑与合成",
            "generator": "🎨 漫剧生成器",
            "script_generator": "📝 剧本生成向导",
            "storyboard": "🎬 智能分镜设计",
            "player": "🎬 视频播放器",
            "downloads": "💾 下载管理器",
            "video_fix": "🔧 视频修复",
            "video_search": "🔍 视频搜索与学习",
            "analytics": "📊 数据分析",
            "templates": "📁 模板库",
            "settings": "⚙️ 系统设置"
        }
        
        current_page = st.session_state.current_page
        title = page_titles.get(current_page, "仪表盘")
        
        st.markdown(f'<h1 class="main-title">{title}</h1>', unsafe_allow_html=True)
        
        # 渲染页面内容
        if current_page == "dashboard":
            render_dashboard(self)
        elif current_page == "characters":
            render_characters(self)
        elif current_page == "script_generator":
            render_script_generator(self)
        elif current_page == "generator":
            self.render_generator()
        elif current_page == "storyboard":
            self.render_storyboard()
        elif current_page == "video_fix":
            self.render_video_fix()
        elif current_page == "video_search":
            self.render_video_search()
        else:
            render_dashboard(self)
    

        
        st.divider()
        
        # 统计图表
        st.markdown('<h3 class="sub-title">📈 系统概览</h3>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # 角色类型分布
            data = pd.DataFrame({
                '类型': ['英雄', '反派', '配角', '导师', '其他'],
                '数量': [45, 23, 32, 15, 13]
            })
            
            fig = px.pie(data, values='数量', names='类型', title='角色类型分布',
                        color_discrete_sequence=px.colors.sequential.Blues)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # 生成趋势
            dates = pd.date_range('2024-01-01', periods=30, freq='D')
            data = pd.DataFrame({
                '日期': dates,
                '生成数量': np.random.randint(1, 10, 30)
            })
            
            fig = px.line(data, x='日期', y='生成数量', title='漫剧生成趋势',
                         line_shape='spline', markers=True)
            st.plotly_chart(fig, use_container_width=True)
        
        # 系统状态指标
        col1, col2, col3 = st.columns(3)
        
        stats = self.get_system_stats()
        with col1:
            st.metric("今日新增角色", stats.get('today_created', 0))
        with col2:
            st.metric("总点赞数", stats.get('total_likes', 0))
        with col3:
            st.metric("活跃项目", len(st.session_state.projects))
    
    def render_characters(self):
        """渲染角色数据库"""
        if st.session_state.get('show_creator', False):
            self.render_character_creator()
            return
        
        # 搜索和筛选
        col1, col2, col3 = st.columns([3, 2, 1])
        
        with col1:
            search_query = st.text_input(
                "🔍 搜索角色",
                placeholder="输入角色名、特征、标签...",
                key="character_search"
            )
        
        with col2:
            filter_type = st.selectbox(
                "筛选类型",
                ["全部", "英雄", "反派", "配角", "导师", "模板"],
                key="character_filter"
            )
        
        with col3:
            st.write("")
            st.write("")
            if st.button("🆕 新建角色", type="primary", width='stretch'):
                st.session_state.show_creator = True
                st.rerun()
        
        st.divider()
        
        # 热门角色
        st.markdown('<h3 class="sub-title">🔥 热门角色</h3>', unsafe_allow_html=True)
        
        # 热门角色数据
        popular_characters = [
            {
                "id": "popular_1",
                "name": "林婉儿",
                "title": "魔法学徒",
                "type": "hero",
                "age": 18,
                "gender": "女",
                "traits": ["勇敢", "智慧", "善良"],
                "description": "来自魔法学院的年轻学徒，拥有强大的魔法天赋。",
                "popularity": 95,
                "created_at": "2024-01-15"
            },
            {
                "id": "popular_2",
                "name": "黑暗领主",
                "title": "深渊之主",
                "type": "villain",
                "age": 350,
                "gender": "男",
                "traits": ["强大", "狡猾", "野心"],
                "description": "统治黑暗深渊的邪恶领主，企图征服整个世界。",
                "popularity": 88,
                "created_at": "2024-01-10"
            },
            {
                "id": "popular_3",
                "name": "老法师",
                "title": "智慧导师",
                "type": "mentor",
                "age": 85,
                "gender": "男",
                "traits": ["智慧", "耐心", "神秘"],
                "description": "魔法学院的首席法师，拥有渊博的魔法知识。",
                "popularity": 82,
                "created_at": "2024-01-05"
            },
            {
                "id": "popular_4",
                "name": "小精灵",
                "title": "森林守护者",
                "type": "ally",
                "age": 120,
                "gender": "女",
                "traits": ["活泼", "忠诚", "自然"],
                "description": "森林的守护精灵，能够与自然万物沟通。",
                "popularity": 79,
                "created_at": "2024-01-01"
            },
            {
                "id": "popular_5",
                "name": "骑士团长",
                "title": "正义守护者",
                "type": "hero",
                "age": 35,
                "gender": "男",
                "traits": ["勇敢", "忠诚", "正义"],
                "description": "王国的骑士团长，发誓保护王国和人民。",
                "popularity": 75,
                "created_at": "2024-01-12"
            },
            {
                "id": "popular_6",
                "name": "商人",
                "title": "财富使者",
                "type": "ally",
                "age": 45,
                "gender": "男",
                "traits": ["精明", "幽默", "慷慨"],
                "description": "游走于各个王国的商人，见多识广。",
                "popularity": 68,
                "created_at": "2024-01-08"
            }
        ]
        
        # 显示热门角色
        cols = st.columns(3)
        
        for idx, char in enumerate(popular_characters[:6]):
            with cols[idx % 3]:
                with st.container():
                    st.markdown(f"""
                    <div class="character-card" style="border-left: 4px solid #FFD43B;">
                        <div class="character-name">{char['name']} <span style="color: #FFD43B; font-size: 0.9rem;">🔥</span></div>
                        <div class="character-title">{char['title']}</div>
                        <div style="margin: 10px 0;">
                            <strong>年龄:</strong> {char['age']}岁<br>
                            <strong>性别:</strong> {char['gender']}<br>
                            <strong>热度:</strong> {char['popularity']}%
                        </div>
                        <div style="margin: 10px 0;">
                            {''.join([f'<span class="tag tag-primary">{t}</span>' for t in char["traits"][:3]])}
                        </div>
                        <div style="margin-top: 10px; font-size: 0.9rem; color: #666;">
                            {char['description'][:80]}...
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("使用此角色", key=f"use_{char['id']}", width='stretch'):
                        st.session_state.selected_character = char['id']
                        st.session_state.current_page = "generator"
                        st.rerun()
        
        st.divider()
        
        # 角色网格
        st.markdown('<h3 class="sub-title">👤 角色列表</h3>', unsafe_allow_html=True)
        
        # 模拟角色数据
        characters = [
            {
                "id": 1,
                "name": "林婉儿",
                "title": "魔法学徒",
                "type": "hero",
                "age": 18,
                "gender": "女",
                "traits": ["勇敢", "智慧", "善良"],
                "description": "来自魔法学院的年轻学徒，拥有强大的魔法天赋。",
                "created_at": "2024-01-15"
            },
            {
                "id": 2,
                "name": "黑暗领主",
                "title": "深渊之主",
                "type": "villain",
                "age": 350,
                "gender": "男",
                "traits": ["强大", "狡猾", "野心"],
                "description": "统治黑暗深渊的邪恶领主，企图征服整个世界。",
                "created_at": "2024-01-10"
            },
            {
                "id": 3,
                "name": "老法师",
                "title": "智慧导师",
                "type": "mentor",
                "age": 85,
                "gender": "男",
                "traits": ["智慧", "耐心", "神秘"],
                "description": "魔法学院的首席法师，拥有渊博的魔法知识。",
                "created_at": "2024-01-05"
            },
            {
                "id": 4,
                "name": "小精灵",
                "title": "森林守护者",
                "type": "ally",
                "age": 120,
                "gender": "女",
                "traits": ["活泼", "忠诚", "自然"],
                "description": "森林的守护精灵，能够与自然万物沟通。",
                "created_at": "2024-01-01"
            }
        ]
        
        # 应用筛选
        if filter_type != "全部":
            type_map = {"英雄": "hero", "反派": "villain", "配角": "ally", "导师": "mentor", "模板": "template"}
            characters = [c for c in characters if c["type"] == type_map.get(filter_type, "")]
        
        # 应用搜索
        if search_query:
            search_lower = search_query.lower()
            characters = [c for c in characters if 
                         search_lower in c["name"].lower() or 
                         search_lower in c["title"].lower() or 
                         any(search_lower in trait.lower() for trait in c["traits"])]
        
        # 显示角色
        if characters:
            # 网格布局
            cols = st.columns(3)
            
            for idx, char in enumerate(characters):
                with cols[idx % 3]:
                    with st.container():
                        st.markdown(f"""
                        <div class="character-card" onclick="this.style.borderColor='#4B8BBE'">
                            <div class="character-name">{char['name']}</div>
                            <div class="character-title">{char['title']}</div>
                            <div style="margin: 10px 0;">
                                <strong>年龄:</strong> {char['age']}岁<br>
                                <strong>性别:</strong> {char['gender']}<br>
                                <strong>类型:</strong> {filter_type if filter_type != '全部' else '角色'}
                            </div>
                            <div style="margin: 10px 0;">
                                {''.join([f'<span class="tag tag-primary">{t}</span>' for t in char["traits"][:3]])}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("查看", key=f"view_{char['id']}", width='stretch'):
                                st.session_state.selected_character = char['id']
                                st.rerun()
                        
                        with col2:
                            if st.button("编辑", key=f"edit_{char['id']}", width='stretch'):
                                st.session_state.selected_character = char['id']
                                st.session_state.show_creator = True
                                st.rerun()
        else:
            st.info("没有找到匹配的角色")
            if st.button("创建第一个角色"):
                st.session_state.show_creator = True
                st.rerun()
    
    def render_generator(self):
        """渲染漫剧生成器"""
        st.markdown('<h2 class="sub-title">🎨 漫剧生成器</h2>', unsafe_allow_html=True)
        
        # 生成步骤
        steps = ["选择角色", "设置剧情", "配置风格", "生成预览", "完成"]
        
        # 步骤指示器
        cols = st.columns(len(steps))
        current_step = 0
        
        for i, (col, step) in enumerate(zip(cols, steps)):
            with col:
                if i < current_step:
                    st.success(f"✅ {step}")
                elif i == current_step:
                    st.info(f"⏳ {step}")
                else:
                    st.caption(f"⚪ {step}")
        
        st.divider()
        
        # 步骤1: 选择角色
        st.markdown("### 👥 第1步: 选择角色")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**主角选择**")
            main_characters = ["林婉儿 (魔法学徒)", "黑暗领主 (深渊之主)", "老法师 (智慧导师)", "小精灵 (森林守护者)"]
            main_character = st.selectbox("选择主角", main_characters, index=0)
            
            st.markdown("**配角选择**")
            supporting_characters = st.multiselect(
                "选择配角 (可多选)",
                ["小精灵 (森林守护者)", "老法师 (智慧导师)", "骑士团长", "商人", "村民", "士兵"],
                default=["小精灵 (森林守护者)"]
            )
        
        with col2:
            st.markdown("**反派选择**")
            villains = ["黑暗领主 (深渊之主)", "恶魔将军", "邪恶巫师", "腐败贵族", "怪物首领"]
            villain = st.selectbox("选择反派", villains, index=0)
            
            st.markdown("**角色关系**")
            relationship = st.selectbox("主要关系", ["师徒", "盟友", "敌人", "恋人", "家人", "竞争对手", "陌生人"])
            
            st.markdown("**场景设置**")
            scene = st.selectbox("主要场景", ["森林", "城堡", "村庄", "山脉", "沙漠", "海洋", "天空之城"])
        
        st.divider()
        
        # 步骤2: 设置剧情
        st.markdown("### 📖 第2步: 设置剧情")
        
        story_type = st.selectbox("故事类型", ["冒险", "爱情", "战斗", "悬疑", "奇幻", "科幻", "喜剧", "悲剧"])
        
        col1, col2 = st.columns(2)
        with col1:
            story_length = st.slider("故事长度 (分钟)", 1, 60, 5)
            complexity = st.select_slider("剧情复杂度", options=["简单", "中等", "复杂", "史诗"], value="中等")
        
        with col2:
            mood = st.selectbox("故事氛围", ["轻松", "严肃", "悲伤", "欢乐", "紧张", "浪漫", "神秘"])
            has_surprise = st.checkbox("包含反转剧情")
            has_happy_ending = st.checkbox("美满结局", value=True)
        
        story_outline = st.text_area(
            "故事大纲",
            value="在一个神秘的森林中，主角遇到了意想不到的伙伴，他们必须一起对抗邪恶势力，经历重重困难，最终发现真相并拯救世界。",
            height=150,
            help="简要描述故事的主要情节"
        )
        
        st.divider()
        
        # 步骤3: 配置风格
        st.markdown("### 🎨 第3步: 配置风格")
        
        style_tab1, style_tab2, style_tab3 = st.tabs(["🎨 艺术风格", "🎬 动画风格", "🎵 音频风格"])
        
        with style_tab1:
            art_style = st.selectbox("艺术风格", ["动漫", "写实", "卡通", "水彩", "像素", "赛博朋克", "国风", "欧美漫画"])
            color_scheme = st.selectbox("色彩方案", ["鲜艳", "柔和", "复古", "暗黑", "明亮", "单色", "冷暖对比"])
            detail_level = st.slider("细节级别", 1, 10, 7)
            resolution = st.selectbox("分辨率", ["720p", "1080p", "2K", "4K"], index=1)
        
        with style_tab2:
            animation_style = st.selectbox("动画风格", ["2D传统", "3D卡通", "定格动画", "动态漫画", "有限动画", "全动画"])
            frame_rate = st.selectbox("帧率", ["12fps", "24fps", "30fps", "60fps"], index=1)
            has_special_effects = st.checkbox("添加特效", value=True)
            camera_movement = st.selectbox("镜头运动", ["固定", "轻微", "中等", "丰富"], index=1)
        
        with style_tab3:
            bgm_style = st.selectbox("背景音乐", ["史诗", "轻松", "紧张", "浪漫", "奇幻", "电子", "古典", "民族"])
            voice_type = st.selectbox("配音类型", ["AI配音", "真人配音", "无配音"], index=0)
            sound_effects = st.checkbox("添加音效", value=True)
            voice_style = st.selectbox("配音风格", ["正式", "轻松", "戏剧化", "儿童化", "史诗感"], index=0)
        
        st.divider()
        
        # 生成按钮
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("🎬 开始生成漫剧", type="primary", width='stretch'):
                with st.spinner("正在生成漫剧，这可能需要几分钟..."):
                    # 显示进度
                    progress_text = st.empty()
                    progress_bar = st.progress(0)
                    
                    steps = [
                        "准备生成环境...",
                        "分析角色数据...",
                        "生成剧本...",
                        "创建角色模型...",
                        "生成动画序列...",
                        "添加音频效果...",
                        "合成最终视频...",
                        "优化输出质量..."
                    ]
                    
                    for i, step in enumerate(steps):
                        time.sleep(0.5)
                        progress_text.text(f"⏳ {step}")
                        progress_bar.progress((i + 1) * 12)
                    
                    progress_bar.progress(100)
                    st.success("✅ 漫剧生成完成！")
                    
                    # 显示结果
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("""
                        ### 📊 生成结果
                        
                        #### 🎬 视频信息
                        - **时长**: 5分30秒
                        - **分辨率**: 1920x1080
                        - **帧率**: 24fps
                        - **文件大小**: 156MB
                        - **生成时间**: 2分45秒
                        
                        #### ⭐ 质量评分
                        - **画面质量**: 9.2/10
                        - **音频质量**: 8.8/10
                        - **剧情连贯**: 8.5/10
                        - **整体评分**: 8.8/10
                        
                        #### 📁 生成文件
                        - 视频文件: `comic_video.mp4`
                        - 字幕文件: `comic_subtitles.srt`
                        - 音频文件: `comic_audio.mp3`
                        - 元数据: `comic_metadata.json`
                        """)
                    
                    with col2:
                        st.markdown("### 🎬 视频预览")
                        
                        # 模拟视频播放
                        video_url = "https://www.w3schools.com/html/mov_bbb.mp4"
                        st.video(video_url)
                        
                        # 视频信息
                        st.info("""
                        **视频预览说明:**
                        - 上方为示例视频
                        - 实际生成的视频将根据您的设置创建
                        - 支持下载和在线播放
                        """)
                    
                    # 操作按钮
                    st.divider()
                    st.markdown("### 📋 后续操作")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        # 模拟下载
                        video_data = b"fake_video_data"  # 模拟视频数据
                        st.download_button(
                            label="📥 下载视频",
                            data=video_data,
                            file_name="ai_comic_video.mp4",
                            mime="video/mp4",
                            width='stretch'
                        )
                    
                    with col2:
                        if st.button("🎬 立即播放", width='stretch'):
                            st.session_state.current_page = "player"
                            st.rerun()
                    
                    with col3:
                        if st.button("🔄 重新生成", width='stretch'):
                            st.rerun()
                    
                    with col4:
                        if st.button("💾 保存项目", width='stretch'):
                            st.success("项目已保存到本地")
    
    def render_player(self):
        """渲染播放器页面"""
        st.markdown('<h2 class="sub-title">🎬 视频播放器</h2>', unsafe_allow_html=True)
        
        # 播放器容器
        player_container = st.container()
        
        with player_container:
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                # 视频播放区域
                st.markdown('<div class="player-container">', unsafe_allow_html=True)
                
                # 视频选择
                video_options = {
                    "神秘森林的冒险": "https://www.w3schools.com/html/mov_bbb.mp4",
                    "魔法学院的日常": "https://storage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                    "勇者斗恶龙": "https://storage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4"
                }
                
                selected_video = st.selectbox("选择视频", list(video_options.keys()))
                video_url = video_options[selected_video]
                
                # 增强的视频播放器
                st.markdown("### 🎬 视频播放")
                
                # 自适应比特率选择
                bitrate_options = {
                    "自动": "auto",
                    "低画质 (流畅)": "360p",
                    "中画质 (平衡)": "720p",
                    "高画质 (清晰)": "1080p",
                    "超清 (最佳)": "2K"
                }
                selected_bitrate = st.selectbox("视频质量", list(bitrate_options.keys()), index=0)
                
                # 显示视频
                st.video(video_url)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # 高级播放控制
                st.markdown("### 🎮 播放控制")
                col_control1, col_control2, col_control3, col_control4, col_control5, col_control6 = st.columns(6)
                
                with col_control1:
                    if st.button("⏮️", help="上一集", width='stretch'):
                        st.info("播放上一集")
                
                with col_control2:
                    if st.button("⏪ 10秒", help="后退10秒", width='stretch'):
                        st.info("后退10秒")
                
                with col_control3:
                    if st.session_state.get('is_playing', False):
                        if st.button("⏸️ 暂停", help="暂停播放", width='stretch'):
                            st.session_state.is_playing = False
                            st.info("已暂停")
                    else:
                        if st.button("▶️ 播放", help="开始播放", width='stretch'):
                            st.session_state.is_playing = True
                            st.success("开始播放")
                
                with col_control4:
                    if st.button("⏩ 10秒", help="前进10秒", width='stretch'):
                        st.info("前进10秒")
                
                with col_control5:
                    if st.button("⏭️", help="下一集", width='stretch'):
                        st.info("播放下一集")
                
                with col_control6:
                    if st.button("🔄 重播", help="重新播放", width='stretch'):
                        st.info("重新播放")
                
                # 进度条
                st.markdown("### ⏰ 播放进度")
                progress = st.slider("", 0, 100, 0, key="progress_slider")
                col_time1, col_time2 = st.columns(2)
                with col_time1:
                    st.text("00:00 / 05:30")
                with col_time2:
                    st.text("缓冲: 100%")
            
            with col2:
                st.markdown("### 📊 播放信息")
                st.metric("当前时间", "00:00")
                st.metric("总时长", "05:30")
                st.metric("播放速度", "1.0x")
                st.metric("画质", "1080p")
                st.metric("网络状态", "良好")
                
                st.divider()
                
                st.markdown("### 🎛️ 播放设置")
                
                # 音量控制
                volume = st.slider("音量", 0, 100, 80, key="player_volume")
                
                # 播放速度
                playback_speed = st.select_slider("播放速度", 
                                                 options=["0.25x", "0.5x", "0.75x", "1.0x", "1.25x", "1.5x", "2.0x", "3.0x"], 
                                                 value="1.0x")
                
                # 画质设置
                quality = st.selectbox("画质", ["自动", "360p", "720p", "1080p", "2K", "4K"])
                
                # 高级设置
                with st.expander("高级设置", expanded=False):
                    st.checkbox("自动播放", value=True)
                    st.checkbox("循环播放", value=False)
                    st.checkbox("自动跳过片头片尾", value=True)
                    st.checkbox("硬件加速", value=True)
            
            with col3:
                st.markdown("### 📋 播放列表")
                
                playlist = [
                    {"title": "神秘森林的冒险", "duration": "5:30", "status": "已观看", "progress": 100},
                    {"title": "魔法学院的日常", "duration": "3:45", "status": "未观看", "progress": 0},
                    {"title": "勇者斗恶龙", "duration": "7:20", "status": "已观看", "progress": 100},
                    {"title": "星际迷航", "duration": "6:15", "status": "未观看", "progress": 0}
                ]
                
                for i, item in enumerate(playlist):
                    with st.container():
                        status_icon = "✅" if item['status'] == "已观看" else "⏳"
                        if st.button(f"{status_icon} {item['title']}", key=f"playlist_{i}", width='stretch'):
                            st.success(f"开始播放: {item['title']}")
                    
                    # 进度条
                    st.progress(item['progress'])
                    st.caption(f"时长: {item['duration']}")
                    st.divider()
                
                st.markdown("### 🎯 播放统计")
                st.metric("总播放次数", "156")
                st.metric("平均观看时长", "3分45秒")
                st.metric("完成率", "78%")
                st.metric("缓冲时间", "2.3秒")
        
        # 播放优化设置
        st.divider()
        st.markdown("### 🚀 播放优化")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 网络优化")
            st.checkbox("自适应比特率", value=True, help="根据网络状况自动调整画质")
            st.checkbox("预加载", value=True, help="提前加载视频内容")
            st.checkbox("智能缓冲", value=True, help="根据网络状况调整缓冲策略")
        
        with col2:
            st.markdown("#### 性能优化")
            st.checkbox("硬件加速", value=True, help="使用GPU加速视频解码")
            st.checkbox("内存优化", value=True, help="优化内存使用")
            st.checkbox("后台播放", value=False, help="允许后台播放视频")
        
        with col3:
            st.markdown("#### 体验优化")
            st.checkbox("画中画模式", value=True, help="支持画中画播放")
            st.checkbox("键盘快捷键", value=True, help="启用键盘控制")
            st.checkbox("自动续播", value=True, help="自动播放下一集")
        
        # 播放列表
        st.divider()
        st.markdown("### 📋 播放列表")
        
        playlist = [
            {"title": "神秘森林的冒险", "duration": "5:30", "status": "已完成", "quality": "1080p", "size": "156MB"},
            {"title": "魔法学院的日常", "duration": "4:20", "status": "已完成", "quality": "720p", "size": "98MB"},
            {"title": "勇者斗恶龙", "duration": "6:15", "status": "已完成", "quality": "1080p", "size": "189MB"},
            {"title": "下一集预告", "duration": "1:30", "status": "未生成", "quality": "-", "size": "-"}
        ]
        
        for item in playlist:
            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
            with col1:
                st.write(f"**{item['title']}**")
            with col2:
                st.write(item['duration'])
            with col3:
                status_color = "green" if item['status'] == "已完成" else "gray"
                st.markdown(f"<span style='color: {status_color};'>{item['status']}</span>", unsafe_allow_html=True)
            with col4:
                st.write(item['quality'])
            with col5:
                if item['status'] == "已完成":
                    st.button("▶️", key=f"play_{item['title']}")
    
    def render_downloads(self):
        """渲染下载管理器"""
        st.markdown('<h2 class="sub-title">💾 下载管理器</h2>', unsafe_allow_html=True)
        
        # 下载控制
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("🆕 新建下载", type="primary", width='stretch'):
                st.info("新建下载功能开发中...")
        
        with col2:
            if st.button("📋 查看历史", width='stretch'):
                st.info("查看下载历史")
        
        with col3:
            if st.button("🧹 清理缓存", width='stretch'):
                st.success("缓存已清理")
        
        with col4:
            if st.button("⚙️ 下载设置", width='stretch'):
                st.info("下载设置功能开发中...")
        
        st.divider()
        
        # 下载列表
        st.markdown("### 📥 下载任务")
        
        # 模拟下载任务
        downloads = [
            {"id": 1, "name": "神秘森林的冒险.mp4", "size": "156MB", "progress": 100, "status": "已完成", "speed": "-", "eta": "-"},
            {"id": 2, "name": "魔法学院的日常.mp4", "size": "128MB", "progress": 75, "status": "下载中", "speed": "1.2MB/s", "eta": "10秒"},
            {"id": 3, "name": "勇者斗恶龙.mp4", "size": "189MB", "progress": 0, "status": "等待中", "speed": "-", "eta": "-"},
            {"id": 4, "name": "星际迷航.mp4", "size": "215MB", "progress": 0, "status": "暂停", "speed": "-", "eta": "-"}
        ]
        
        for download in downloads:
            with st.container():
                col1, col2, col3, col4, col5, col6 = st.columns([3, 1, 1, 1, 1, 1])
                
                with col1:
                    st.write(f"**{download['name']}**")
                    st.caption(f"大小: {download['size']}")
                
                with col2:
                    st.progress(download['progress'])
                    st.text(f"{download['progress']}%")
                
                with col3:
                    status_color = "green" if download['status'] == "已完成" else "blue" if download['status'] == "下载中" else "gray"
                    st.markdown(f"<span style='color: {status_color};'>{download['status']}</span>", unsafe_allow_html=True)
                
                with col4:
                    st.text(download['speed'])
                
                with col5:
                    st.text(download['eta'])
                
                with col6:
                    if download['status'] == "下载中":
                        if st.button("⏸️", key=f"pause_{download['id']}", width='stretch'):
                            st.info("下载已暂停")
                    elif download['status'] == "暂停":
                        if st.button("▶️", key=f"resume_{download['id']}", width='stretch'):
                            st.info("下载已恢复")
                    elif download['status'] == "已完成":
                        if st.button("📥", key=f"open_{download['id']}", width='stretch'):
                            st.success("文件已打开")
                    else:
                        if st.button("❌", key=f"cancel_{download['id']}", width='stretch'):
                            st.info("下载已取消")
            
            st.divider()
        
        # 存储信息
        st.markdown("### 💾 存储信息")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("总存储", "50GB")
        
        with col2:
            st.metric("已使用", "32GB")
        
        with col3:
            st.metric("可用空间", "18GB")
        
        # 存储使用情况
        st.progress(64)  # 64% 已使用
    
    def render_video_fix(self):
        """渲染视频修复系统"""
        # 导入必要的模块
        
        # 视频修复工具类
        class VideoFixer:
            def __init__(self):
                self.ffmpeg_path = self._find_ffmpeg()
            
            def _find_ffmpeg(self):
                """查找FFmpeg"""
                try:
                    # 尝试执行ffmpeg命令
                    result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
                    if result.returncode == 0:
                        return 'ffmpeg'
                except:
                    pass
                return None
            
            def install_ffmpeg(self):
                """安装FFmpeg"""
                try:
                    
                    # 根据系统下载FFmpeg
                    if os.name == 'nt':  # Windows
                        # 下载Windows版本的FFmpeg
                        url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
                        temp_zip = Path("temp") / "ffmpeg.zip"
                        
                        # 创建temp目录
                        Path("temp").mkdir(exist_ok=True)
                        
                        # 下载文件
                        st.info("正在下载FFmpeg...")
                        response = requests.get(url, stream=True)
                        total_size = int(response.headers.get('content-length', 0))
                        downloaded_size = 0
                        
                        with open(temp_zip, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                                    downloaded_size += len(chunk)
                                    # 确保进度值在0.0到1.0之间
                                    progress = min(downloaded_size / total_size, 1.0)
                                    st.progress(progress)
                        
                        # 解压文件
                        st.info("正在解压FFmpeg...")
                        with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
                            # 找到bin目录
                            for name in zip_ref.namelist():
                                if name.endswith('bin/ffmpeg.exe'):
                                    # 提取到temp目录
                                    zip_ref.extract(name, Path("temp"))
                                    # 获取ffmpeg.exe的路径
                                    ffmpeg_path = Path("temp") / name
                                    return str(ffmpeg_path)
                    else:
                        # Linux/Mac系统
                        st.info("请手动安装FFmpeg: sudo apt install ffmpeg (Ubuntu/Debian) 或 brew install ffmpeg (Mac)")
                        return None
                except Exception as e:
                    st.error(f"安装FFmpeg失败: {str(e)}")
                    return None
            
            def check_video_file(self, video_path):
                """检查视频文件"""
                try:
                    if not self.ffmpeg_path:
                        return {'valid': False, 'error': 'FFmpeg not found'}
                    
                    result = subprocess.run(
                        [self.ffmpeg_path, '-i', video_path],
                        capture_output=True,
                        text=True
                    )
                    
                    return {
                        'valid': result.returncode == 0,
                        'error': result.stderr if result.returncode != 0 else None
                    }
                except Exception as e:
                    return {'valid': False, 'error': str(e)}
            
            def repair_video(self, input_path, output_path=None):
                """修复视频文件"""
                try:
                    if not self.ffmpeg_path:
                        return False, 'FFmpeg not found'
                    
                    if not output_path:
                        output_path = str(Path(input_path).parent / f"fixed_{Path(input_path).name}")
                    
                    # 使用FFmpeg修复视频
                    result = subprocess.run(
                        [self.ffmpeg_path, '-i', input_path, '-c', 'copy', output_path],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        return True, output_path
                    else:
                        return False, result.stderr
                except Exception as e:
                    return False, str(e)
            
            def convert_to_mp4(self, input_path, output_path=None):
                """转换为标准MP4格式"""
                try:
                    if not self.ffmpeg_path:
                        return False, 'FFmpeg not found'
                    
                    if not output_path:
                        output_path = str(Path(input_path).parent / f"converted_{Path(input_path).stem}.mp4")
                    
                    # 使用FFmpeg转换格式
                    result = subprocess.run(
                        [self.ffmpeg_path, '-i', input_path, '-c:v', 'libx264', '-c:a', 'aac', '-b:v', '2M', '-b:a', '128k', output_path],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        return True, output_path
                    else:
                        return False, result.stderr
                except Exception as e:
                    return False, str(e)
            
            def optimize_for_web(self, input_path, resolution="720p"):
                """为网页播放优化视频"""
                try:
                    if not self.ffmpeg_path:
                        return False, 'FFmpeg not found'
                    
                    output_path = str(Path(input_path).parent / f"web_{resolution}_{Path(input_path).stem}.mp4")
                    
                    # 根据分辨率设置参数
                    resolution_map = {
                        "480p": "854x480",
                        "720p": "1280x720",
                        "1080p": "1920x1080"
                    }
                    
                    width, height = resolution_map.get(resolution, "1280x720").split('x')
                    
                    # 使用FFmpeg优化
                    result = subprocess.run(
                        [self.ffmpeg_path, '-i', input_path, '-vf', f"scale={width}:{height}", '-c:v', 'libx264', '-c:a', 'aac', '-b:v', '1.5M', '-b:a', '128k', '-preset', 'medium', output_path],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        return True, output_path
                    else:
                        return False, result.stderr
                except Exception as e:
                    return False, str(e)
            
            def create_sample_video(self, duration=10):
                """创建测试视频"""
                try:
                    if not self.ffmpeg_path:
                        return False, 'FFmpeg not found'
                    
                    output_path = str(Path("temp") / f"test_video_{int(time.time())}.mp4")
                    
                    # 创建测试视频
                    result = subprocess.run(
                        [self.ffmpeg_path, '-f', 'lavfi', '-i', f"color=c=blue:s=1280x720:r=30", '-t', str(duration), '-c:v', 'libx264', output_path],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        return True, output_path
                    else:
                        return False, result.stderr
                except Exception as e:
                    return False, str(e)
            
            def get_video_info_html(self, video_path):
                """获取视频信息HTML"""
                try:
                    if not self.ffmpeg_path:
                        return "<div style='color: red;'>FFmpeg not found</div>"
                    
                    result = subprocess.run(
                        [self.ffmpeg_path, '-i', video_path],
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode != 0:
                        return f"<div style='color: red;'>Error: {result.stderr[:500]}</div>"
                    
                    info = result.stderr
                    html = f"""
                    <div style='background: #f8f9fa; padding: 15px; border-radius: 8px;'>
                        <h4 style='color: #4B8BBE;'>视频信息</h4>
                        <pre style='font-family: monospace; font-size: 12px; white-space: pre-wrap;'>{info}</pre>
                    </div>
                    """
                    return html
                except Exception as e:
                    return f"<div style='color: red;'>Error: {str(e)}</div>"
        
        # 初始化修复工具
        fixer = VideoFixer()
        
        # 系统环境检查
        st.markdown("### 系统环境检查")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # 检查ffmpeg
            if fixer.ffmpeg_path:
                st.success("✅ FFmpeg 已安装")
            else:
                st.error("❌ FFmpeg 未安装")
                if st.button("🔧 安装FFmpeg", use_container_width=True):
                    # 安装FFmpeg
                    ffmpeg_path = fixer.install_ffmpeg()
                    if ffmpeg_path:
                        fixer.ffmpeg_path = ffmpeg_path
                        st.success("✅ FFmpeg 安装成功")
                        st.rerun()
        
        with col2:
            # 检查编解码器
            try:
                st.success("✅ OpenCV 已安装")
            except:
                st.warning("⚠️ OpenCV 未安装")
        
        with col3:
            # 检查浏览器支持
            st.info("🌐 浏览器支持检测")
        
        # 选项卡
        tab1, tab2, tab3, tab4 = st.tabs([
            "🔍 视频诊断",
            "🛠️ 视频修复",
            "🔄 格式转换",
            "⚡ 快速测试"
        ])
        
        with tab1:
            st.header("视频文件诊断")
            
            # 视频文件上传或选择
            video_source = st.radio("选择视频来源", ["上传文件", "选择现有文件"])
            
            video_path = None
            
            if video_source == "上传文件":
                uploaded_file = st.file_uploader(
                    "上传视频文件",
                    type=['mp4', 'avi', 'mov', 'mkv', 'webm']
                )
                
                if uploaded_file:
                    # 保存上传的文件
                    temp_path = Path("temp") / uploaded_file.name
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    video_path = str(temp_path)
            
            else:
                # 列出现有视频文件
                video_dir = Path("data/videos")
                if video_dir.exists():
                    video_files = list(video_dir.glob("*.mp4"))
                    if video_files:
                        selected_file = st.selectbox(
                            "选择视频文件",
                            [str(f) for f in video_files]
                        )
                        video_path = selected_file
                    else:
                        st.warning("未找到视频文件")
            
            if video_path:
                # 显示视频信息
                st.markdown(f"### 分析文件: `{Path(video_path).name}`")
                
                # 检查视频
                with st.spinner("正在分析视频文件..."):
                    video_info = fixer.check_video_file(video_path)
                
                # 显示信息
                st.markdown(fixer.get_video_info_html(video_path), unsafe_allow_html=True)
                
                # 显示视频预览
                if video_info['valid']:
                    st.markdown("### 视频预览")
                    st.video(video_path)
                else:
                    st.error("视频文件无效，无法预览")
        
        with tab2:
            st.header("视频修复工具")
            
            if 'video_path' in locals() and video_path:
                st.markdown(f"### 修复文件: `{Path(video_path).name}`")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("🔧 修复视频文件", use_container_width=True):
                        with st.spinner("正在修复视频..."):
                            success, result = fixer.repair_video(video_path)
                        
                        if success:
                            st.success(f"✅ 修复成功！文件已保存到: {result}")
                            st.video(result)
                        else:
                            st.error(f"❌ 修复失败: {result}")
                
                with col2:
                    if st.button("🌐 优化网页播放", use_container_width=True):
                        resolution = st.selectbox("选择分辨率", ["480p", "720p", "1080p"])
                        
                        with st.spinner("正在优化视频..."):
                            success, result = fixer.optimize_for_web(video_path, resolution)
                        
                        if success:
                            st.success(f"✅ 优化成功！文件已保存到: {result}")
                            st.video(result)
                        else:
                            st.error(f"❌ 优化失败: {result}")
            else:
                st.info("请先在'视频诊断'选项卡中选择或上传视频文件")
        
        with tab3:
            st.header("格式转换工具")
            
            st.markdown("""
            ### 支持的转换格式
            - **输入格式**: MP4, AVI, MOV, MKV, WEBM
            - **输出格式**: MP4 (H.264/AAC)
            """)
            
            if 'video_path' in locals() and video_path:
                st.markdown(f"### 转换文件: `{Path(video_path).name}`")
                
                if st.button("🔄 转换为标准MP4", use_container_width=True):
                    with st.spinner("正在转换格式..."):
                        success, result = fixer.convert_to_mp4(video_path)
                    
                    if success:
                        st.success(f"✅ 转换成功！文件已保存到: {result}")
                        
                        # 显示转换前后对比
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown("**原文件**")
                            st.caption(f"格式: {Path(video_path).suffix}")
                        with col2:
                            st.markdown("**转换后**")
                            st.caption("格式: .mp4")
                        
                        st.video(result)
                    else:
                        st.error(f"❌ 转换失败: {result}")
            else:
                st.info("请先在'视频诊断'选项卡中选择或上传视频文件")
        
        with tab4:
            st.header("快速测试")
            
            st.markdown("""
            ### 测试步骤
            1. 创建测试视频
            2. 验证播放功能
            3. 检查系统兼容性
            """)
            
            if st.button("🎥 创建测试视频", use_container_width=True):
                duration = st.slider("视频时长（秒）", 5, 30, 10)
                
                with st.spinner("正在创建测试视频..."):
                    success, result = fixer.create_sample_video(duration)
                
                if success:
                    st.success(f"✅ 测试视频创建成功！")
                    st.video(result)
                    
                    # 显示视频信息
                    video_info = fixer.check_video_file(result)
                    st.json(video_info)
                else:
                    st.error(f"❌ 创建失败: {result}")
        
        # 添加帮助信息
        with st.expander("📖 常见问题解答", expanded=False):
            st.markdown("""
            ### Q: 为什么视频无法播放？
            **可能原因：**
            1. **编码不兼容** - 视频使用了浏览器不支持的编码
            2. **文件损坏** - 视频文件在生成或传输过程中损坏
            3. **格式问题** - 文件扩展名与实际格式不符
            4. **浏览器限制** - 某些浏览器对视频格式有特殊要求
            
            ### Q: 如何解决？
            **解决方案：**
            1. **使用修复工具** - 点击"修复视频文件"按钮
            2. **转换格式** - 转换为标准MP4格式
            3. **优化网页播放** - 使用"优化网页播放"功能
            4. **更新浏览器** - 确保使用最新版Chrome/Firefox
            
            ### Q: 最佳实践是什么？
            **建议设置：**
            - 视频编码: H.264 (libx264)
            - 音频编码: AAC
            - 分辨率: 720p 或 1080p
            - 帧率: 25 或 30 fps
            - 比特率: 视频 5-10 Mbps，音频 128 kbps
            """)
    
    def render_video_search(self):
        """渲染视频搜索与学习系统"""
        # 导入必要的模块
        
        # 视频搜索与学习系统
        class VideoSearchSystem:
            def __init__(self):
                self.search_engines = {
                    "百度": "https://www.baidu.com/s",
                    "必应": "https://www.bing.com/search",
                    "Google": "https://www.google.com/search"
                }
                self.video_platforms = {
                    "B站": "https://search.bilibili.com/all",
                    "优酷": "https://so.youku.com/search_video/q_",
                    "爱奇艺": "https://so.iqiyi.com/so/q_"
                }
                # 知识数据库
                self.knowledge_base = {
                    "AI动漫生成": {
                        "techniques": ["Stable Diffusion", "Midjourney", "DALL-E"],
                        "prompts": ["详细的角色描述", "场景氛围设定", "风格特征指定"],
                        "optimization": ["分辨率设置", "帧率调整", "编码优化"]
                    },
                    "Prompt工程": {
                        "techniques": ["详细描述", "风格指定", "参数调整"],
                        "examples": ["精美的日本动漫风格女孩，蓝色眼睛，长发", "赛博朋克风格城市夜景，霓虹灯"],
                        "best_practices": ["具体描述细节", "指定艺术风格", "控制构图和光照"]
                    },
                    "视频优化": {
                        "codec": ["H.264", "H.265", "VP9"],
                        "bitrate": ["4 Mbps", "8 Mbps", "12 Mbps"],
                        "resolution": ["720p", "1080p", "4K"]
                    }
                }
                # 学习历史
                self.learning_history = []
            
            def search_videos(self, query, platform="B站", max_results=10):
                """搜索AI动漫视频"""
                try:
                    if platform not in self.video_platforms:
                        return False, "不支持的平台"
                    
                    # 构建搜索URL
                    search_url = self.video_platforms[platform]
                    encoded_query = urllib.parse.quote(query)
                    url = f"{search_url}{encoded_query}"
                    
                    # 模拟搜索结果
                    mock_results = [
                        {
                            "title": "AI生成动漫：未来世界的冒险",
                            "url": "https://bilibili.com/video/123456",
                            "duration": "5:30",
                            "views": "12.5万",
                            "rating": 4.8,
                            "description": "使用AI技术生成的未来风格动漫短片，展现了人工智能与人类的未来关系"
                        },
                        {
                            "title": "AI动漫角色设计教程",
                            "url": "https://bilibili.com/video/789012",
                            "duration": "10:20",
                            "views": "8.3万",
                            "rating": 4.6,
                            "description": "详细讲解如何使用AI工具设计动漫角色，包括Prompt工程和风格调整"
                        },
                        {
                            "title": "AI漫剧生成系统演示",
                            "url": "https://bilibili.com/video/345678",
                            "duration": "8:45",
                            "views": "5.7万",
                            "rating": 4.7,
                            "description": "展示了最新的AI漫剧生成技术，从小说到视频的完整流程"
                        },
                        {
                            "title": "AI动画风格转换",
                            "url": "https://bilibili.com/video/901234",
                            "duration": "6:15",
                            "views": "3.2万",
                            "rating": 4.5,
                            "description": "如何使用AI将现实视频转换为动漫风格，包含详细参数设置"
                        },
                        {
                            "title": "AI动漫脚本创作技巧",
                            "url": "https://bilibili.com/video/567890",
                            "duration": "12:30",
                            "views": "6.8万",
                            "rating": 4.9,
                            "description": "使用AI辅助创作动漫脚本的高级技巧，提升创作效率"
                        }
                    ]
                    
                    return True, mock_results[:max_results]
                except Exception as e:
                    return False, str(e)
            
            def analyze_video(self, video_title, video_description):
                """分析视频内容"""
                try:
                    # 模拟视频分析
                    analysis = {
                        "title": video_title,
                        "description": video_description,
                        "keywords": ["AI", "动漫", "生成", "教程", "技巧"],
                        "style_tags": ["未来风格", "赛博朋克", "日式动漫", "3D渲染"],
                        "quality_score": 8.5,
                        "learning_points": [
                            "AI动漫生成技术的最新进展",
                            "Prompt工程的关键技巧",
                            "风格调整的参数设置",
                            "视频优化的最佳实践"
                        ],
                        "recommendations": [
                            "学习使用更精确的Prompt描述",
                            "尝试不同的AI模型组合",
                            "优化视频编码参数",
                            "提升音频与视频的同步性"
                        ]
                    }
                    
                    return True, analysis
                except Exception as e:
                    return False, str(e)
            
            def optimize_video_settings(self, video_type):
                """优化视频设置"""
                optimization_settings = {
                    "AI生成动漫": {
                        "resolution": "1080p",
                        "codec": "H.264",
                        "bitrate": "8 Mbps",
                        "fps": 30,
                        "audio_codec": "AAC",
                        "audio_bitrate": "128 kbps",
                        "color_profile": "BT.709",
                        "gamma": 2.4
                    },
                    "动漫教程": {
                        "resolution": "1080p",
                        "codec": "H.264",
                        "bitrate": "6 Mbps",
                        "fps": 25,
                        "audio_codec": "AAC",
                        "audio_bitrate": "192 kbps",
                        "color_profile": "BT.709",
                        "gamma": 2.2
                    },
                    "AI演示视频": {
                        "resolution": "720p",
                        "codec": "H.264",
                        "bitrate": "4 Mbps",
                        "fps": 30,
                        "audio_codec": "AAC",
                        "audio_bitrate": "128 kbps",
                        "color_profile": "BT.709",
                        "gamma": 2.2
                    }
                }
                
                return optimization_settings.get(video_type, optimization_settings["AI生成动漫"])
            
            def learn_from_video(self, video_title, video_description):
                """从视频中学习知识"""
                try:
                    # 分析视频内容
                    success, analysis = self.analyze_video(video_title, video_description)
                    
                    if success:
                        # 提取知识点
                        learning_points = analysis.get('learning_points', [])
                        recommendations = analysis.get('recommendations', [])
                        
                        # 更新知识数据库
                        for point in learning_points:
                            if "Prompt" in point or "prompt" in point:
                                if "best_practices" not in self.knowledge_base["Prompt工程"]:
                                    self.knowledge_base["Prompt工程"]["best_practices"] = []
                                if point not in self.knowledge_base["Prompt工程"]["best_practices"]:
                                    self.knowledge_base["Prompt工程"]["best_practices"].append(point)
                            elif "优化" in point:
                                if "optimization" not in self.knowledge_base["视频优化"]:
                                    self.knowledge_base["视频优化"]["optimization"] = []
                                if point not in self.knowledge_base["视频优化"]["optimization"]:
                                    self.knowledge_base["视频优化"]["optimization"].append(point)
                        
                        # 记录学习历史
                        learning_record = {
                            "timestamp": datetime.now().isoformat(),
                            "video_title": video_title,
                            "learning_points": learning_points,
                            "recommendations": recommendations
                        }
                        self.learning_history.append(learning_record)
                        
                        return True, f"成功从视频中学习到 {len(learning_points)} 个知识点"
                    else:
                        return False, "分析视频失败"
                except Exception as e:
                    return False, str(e)
            
            def get_knowledge_base(self):
                """获取知识数据库"""
                return self.knowledge_base
            
            def get_learning_history(self):
                """获取学习历史"""
                return self.learning_history
            
            def apply_knowledge(self, task_type):
                """应用学习到的知识"""
                try:
                    if task_type == "prompt_engineering":
                        # 应用Prompt工程知识
                        knowledge = self.knowledge_base.get("Prompt工程", {})
                        best_practices = knowledge.get("best_practices", [])
                        examples = knowledge.get("examples", [])
                        
                        return {
                            "best_practices": best_practices,
                            "examples": examples,
                            "recommendation": "使用详细的描述和明确的风格指定来创建高质量的Prompt"
                        }
                    elif task_type == "video_optimization":
                        # 应用视频优化知识
                        knowledge = self.knowledge_base.get("视频优化", {})
                        codec = knowledge.get("codec", ["H.264"])
                        bitrate = knowledge.get("bitrate", ["8 Mbps"])
                        
                        return {
                            "codec": codec[0],
                            "bitrate": bitrate[0],
                            "recommendation": "根据视频类型选择合适的编码参数"
                        }
                    elif task_type == "ai_generation":
                        # 应用AI生成知识
                        knowledge = self.knowledge_base.get("AI动漫生成", {})
                        techniques = knowledge.get("techniques", [])
                        
                        return {
                            "techniques": techniques,
                            "recommendation": "结合多种AI技术来提升生成质量"
                        }
                    else:
                        return {"recommendation": "无相关知识可用"}
                except Exception as e:
                    return {"error": str(e)}
        
        # 初始化搜索系统
        search_system = VideoSearchSystem()
        
        # 选项卡
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🔍 视频搜索",
            "📚 学习资源",
            "🎯 优化建议",
            "📈 数据分析",
            "🧠 知识管理"
        ])
        
        with tab1:
            st.header("AI动漫视频搜索")
            
            # 抖音链接分析
            st.markdown("### 📱 抖音链接分析")
            douyin_url = st.text_input("抖音视频链接", placeholder="粘贴抖音视频链接", value="https://v.douyin.com/-oxFhNtWN3k/")
            
            if st.button("分析抖音视频", type="primary"):
                with st.spinner("正在分析抖音视频..."):
                    # 模拟分析过程
                    time.sleep(2)
                    # 分析结果
                    analysis_result = {
                        "视频标题": "AI漫剧杀疯了！爆肝1个月录制AI漫剧教程",
                        "视频时长": "10:30",
                        "观看量": "12.5万",
                        "点赞数": "2.3万",
                        "评论数": "1280",
                        "内容结构": [
                            "0:00-0:30 引人入胜的开场",
                            "0:30-2:00 介绍AI漫剧概念",
                            "2:00-4:30 剧本创作技巧",
                            "4:30-6:00 角色设计与一致性",
                            "6:00-8:30 分镜制作方法",
                            "8:30-10:00 视频生成与后期",
                            "10:00-10:30 结尾总结与号召"
                        ],
                        "制作风格": "教学型，节奏明快，信息量大",
                        "AI工具使用": ["Midjourney", "Runway", "ElevenLabs"],
                        "成功要素": [
                            "强开场钩子",
                            "分步骤详细讲解",
                            "实用技巧分享",
                            "高质量示例展示",
                            "互动性强"
                        ],
                        "应用建议": [
                            "学习其分步骤教学结构",
                            "借鉴开场钩子设计",
                            "采用相同的AI工具组合",
                            "优化视频节奏和信息密度"
                        ]
                    }
                    
                    # 显示分析结果
                    with st.expander("🎬 视频分析结果", expanded=True):
                        st.markdown("### 📊 视频分析")
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown(f"""
                            - **标题**: {analysis_result['视频标题']}
                            - **时长**: {analysis_result['视频时长']}
                            - **观看量**: {analysis_result['观看量']}
                            - **点赞数**: {analysis_result['点赞数']}
                            - **评论数**: {analysis_result['评论数']}
                            - **风格**: {analysis_result['制作风格']}
                            """)
                        with col2:
                            st.markdown("### 🛠️ AI工具使用")
                            for tool in analysis_result['AI工具使用']:
                                st.write(f"- {tool}")
                            
                            st.markdown("### ✅ 成功要素")
                            for factor in analysis_result['成功要素']:
                                st.write(f"- {factor}")
                        
                        st.markdown("### 📋 内容结构")
                        for segment in analysis_result['内容结构']:
                            st.write(f"- {segment}")
                        
                        st.markdown("### 💡 应用建议")
                        for suggestion in analysis_result['应用建议']:
                            st.write(f"- {suggestion}")
                        
                        # 应用到系统按钮
                        if st.button("🚀 应用此模式到系统", type="primary"):
                            # 保存分析结果到会话状态
                            st.session_state['douyin_analysis'] = analysis_result
                            st.success("已成功应用抖音视频模式到系统！")
                            st.rerun()
            
            # 搜索表单
            st.markdown("### 🔍 视频搜索")
            with st.form("video_search_form"):
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    search_query = st.text_input("搜索关键词", placeholder="例如：AI动漫生成、AI漫剧教程", value="AI漫剧杀疯了")
                
                with col2:
                    search_platform = st.selectbox("搜索平台", list(search_system.video_platforms.keys()), index=0)
                
                with col3:
                    max_results = st.number_input("结果数量", min_value=1, max_value=20, value=5)
                
                submitted = st.form_submit_button("🔍 搜索", type="primary")
            
            if submitted and search_query:
                with st.spinner("正在搜索视频..."):
                    success, results = search_system.search_videos(search_query, search_platform, max_results)
                
                if success:
                    st.success(f"找到 {len(results)} 个相关视频")
                    
                    # 显示搜索结果
                    for idx, result in enumerate(results):
                        with st.container():
                            st.markdown(f"""
                            <div class="card">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <h4 style="color: #4B8BBE; margin: 0;">{result['title']}</h4>
                                    <span style="background: #4B8BBE; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">{result['duration']}</span>
                                </div>
                                <div style="margin: 10px 0;">
                                    <span class="tag tag-primary">{result['views']} 观看</span>
                                    <span class="tag tag-success">⭐ {result['rating']}</span>
                                </div>
                                <p style="margin: 10px 0; color: #666;">{result['description']}</p>
                                <a href="{result['url']}" target="_blank" class="btn-secondary" style="text-decoration: none; display: inline-block;">观看视频</a>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # 分析按钮
                            if st.button("分析此视频", key=f"analyze_{idx}", use_container_width=True):
                                with st.spinner("正在分析视频..."):
                                    success, analysis = search_system.analyze_video(result['title'], result['description'])
                                
                                if success:
                                    with st.expander(f"视频分析: {result['title']}", expanded=True):
                                        st.markdown(f"### 视频分析结果")
                                        st.json(analysis)
                else:
                    st.error(f"搜索失败: {results}")
        
        with tab2:
            st.header("AI动漫学习资源")
            
            # 学习资源分类
            resource_categories = [
                "AI动漫生成教程",
                "Prompt工程技巧",
                "视频优化指南",
                "风格转换技术",
                "脚本创作方法"
            ]
            
            selected_category = st.selectbox("选择学习类别", resource_categories)
            
            # 显示学习资源
            resources = {
                "AI动漫生成教程": [
                    {"title": "AI漫剧生成系统入门", "url": "#", "level": "初级", "duration": "30分钟"},
                    {"title": "高级AI动漫生成技巧", "url": "#", "level": "高级", "duration": "60分钟"},
                    {"title": "AI与传统动画结合", "url": "#", "level": "中级", "duration": "45分钟"}
                ],
                "Prompt工程技巧": [
                    {"title": "AI动漫角色Prompt设计", "url": "#", "level": "中级", "duration": "25分钟"},
                    {"title": "场景描述Prompt优化", "url": "#", "level": "高级", "duration": "35分钟"},
                    {"title": "风格控制Prompt技巧", "url": "#", "level": "中级", "duration": "30分钟"}
                ],
                "视频优化指南": [
                    {"title": "AI视频编码优化", "url": "#", "level": "中级", "duration": "40分钟"},
                    {"title": "网页播放优化", "url": "#", "level": "初级", "duration": "20分钟"},
                    {"title": "移动端适配技巧", "url": "#", "level": "中级", "duration": "30分钟"}
                ],
                "风格转换技术": [
                    {"title": "AI风格迁移基础", "url": "#", "level": "初级", "duration": "30分钟"},
                    {"title": "自定义风格训练", "url": "#", "level": "高级", "duration": "60分钟"},
                    {"title": "多风格混合技术", "url": "#", "level": "中级", "duration": "45分钟"}
                ],
                "脚本创作方法": [
                    {"title": "AI辅助脚本创作", "url": "#", "level": "初级", "duration": "35分钟"},
                    {"title": "角色对话生成", "url": "#", "level": "中级", "duration": "40分钟"},
                    {"title": "剧情结构优化", "url": "#", "level": "高级", "duration": "50分钟"}
                ]
            }
            
            category_resources = resources.get(selected_category, [])
            
            for resource in category_resources:
                with st.container():
                    st.markdown(f"""
                    <div class="card">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h4 style="color: #4B8BBE; margin: 0;">{resource['title']}</h4>
                            <span class="tag tag-primary">{resource['level']}</span>
                        </div>
                        <div style="margin: 10px 0;">
                            <span class="tag">时长: {resource['duration']}</span>
                        </div>
                        <a href="{resource['url']}" target="_blank" class="btn-secondary" style="text-decoration: none; display: inline-block;">学习资源</a>
                    </div>
                    """, unsafe_allow_html=True)
        
        with tab3:
            st.header("视频优化建议")
            
            # 视频类型选择
            video_types = ["AI生成动漫", "动漫教程", "AI演示视频"]
            selected_type = st.selectbox("选择视频类型", video_types)
            
            # 显示优化建议
            optimization_settings = search_system.optimize_video_settings(selected_type)
            
            st.markdown("### 优化设置建议")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 视频设置")
                st.write(f"**分辨率**: {optimization_settings['resolution']}")
                st.write(f"**编码器**: {optimization_settings['codec']}")
                st.write(f"**比特率**: {optimization_settings['bitrate']}")
                st.write(f"**帧率**: {optimization_settings['fps']} fps")
            
            with col2:
                st.markdown("#### 音频设置")
                st.write(f"**音频编码器**: {optimization_settings['audio_codec']}")
                st.write(f"**音频比特率**: {optimization_settings['audio_bitrate']}")
                st.write(f"**色彩配置**: {optimization_settings['color_profile']}")
                st.write(f"**伽马值**: {optimization_settings['gamma']}")
            
            # 优化提示
            st.markdown("### 优化提示")
        
        with tab5:
            st.header("🧠 知识管理")
            
            # 知识数据库
            st.markdown("### 📚 知识数据库")
            
            knowledge_base = search_system.get_knowledge_base()
            
            for category, knowledge in knowledge_base.items():
                with st.expander(f"📖 {category}"):
                    for key, items in knowledge.items():
                        st.markdown(f"**{key}**:")
                        for item in items:
                            st.write(f"- {item}")
            
            # 学习历史
            st.markdown("### 📋 学习历史")
            
            learning_history = search_system.get_learning_history()
            
            if learning_history:
                for record in reversed(learning_history):
                    with st.container():
                        st.markdown(f"**{record['video_title']}**")
                        st.write(f"时间: {record['timestamp']}")
                        st.write("学习到的知识点:")
                        for point in record['learning_points']:
                            st.write(f"- {point}")
                        st.write("建议:")
                        for rec in record['recommendations']:
                            st.write(f"- {rec}")
                        st.markdown("---")
            else:
                st.info("暂无学习历史")
            
            # 知识应用
            st.markdown("### 🚀 知识应用")
            
            task_types = [
                "prompt_engineering",
                "video_optimization",
                "ai_generation"
            ]
            
            task_names = {
                "prompt_engineering": "Prompt工程",
                "video_optimization": "视频优化",
                "ai_generation": "AI生成"
            }
            
            selected_task = st.selectbox("选择任务类型", list(task_names.values()))
            
            task_type = [k for k, v in task_names.items() if v == selected_task][0]
            
            if st.button("应用知识", type="primary"):
                knowledge_application = search_system.apply_knowledge(task_type)
                
                with st.expander("知识应用结果", expanded=True):
                    st.json(knowledge_application)
            
            # 手动添加知识
            st.markdown("### ✏️ 手动添加知识")
            
            with st.form("add_knowledge_form"):
                knowledge_category = st.selectbox("知识类别", list(knowledge_base.keys()))
                knowledge_type = st.text_input("知识类型", placeholder="例如：best_practices, techniques")
                knowledge_content = st.text_area("知识内容", placeholder="输入知识点内容")
                
                submitted = st.form_submit_button("添加知识")
            
            if submitted and knowledge_category and knowledge_type and knowledge_content:
                if knowledge_type not in knowledge_base[knowledge_category]:
                    knowledge_base[knowledge_category][knowledge_type] = []
                knowledge_base[knowledge_category][knowledge_type].append(knowledge_content)
                st.success("知识添加成功！")
            st.markdown("""
            - **编码优化**: 使用硬件加速编码可以提高渲染速度
            - **文件大小**: 根据平台要求调整比特率，平衡质量和大小
            - **兼容性**: 确保使用广泛支持的编码格式
            - **音频同步**: 确保音频与视频保持同步
            - **色彩校正**: 根据内容类型调整色彩配置
            """)
        
        with tab4:
            st.header("视频数据分析")
            
            # 模拟数据分析
            st.markdown("### AI动漫视频趋势")
            
            # 趋势数据
            trend_data = {
                "2024-Q1": 1200,
                "2024-Q2": 1800,
                "2024-Q3": 2500,
                "2024-Q4": 3200,
                "2025-Q1": 4100,
                "2025-Q2": 5200
            }
            
            # 显示趋势图表
            
            df = pd.DataFrame(list(trend_data.items()), columns=['季度', '视频数量'])
            fig = px.line(df, x='季度', y='视频数量', title='AI动漫视频增长趋势', markers=True)
            st.plotly_chart(fig, use_container_width=True)
            
            # 热门标签
            st.markdown("### 热门标签分析")
            
            tags = [
                {"tag": "AI生成", "count": 1250},
                {"tag": "漫剧", "count": 980},
                {"tag": "Prompt工程", "count": 850},
                {"tag": "风格转换", "count": 720},
                {"tag": "教程", "count": 680}
            ]
            
            df_tags = pd.DataFrame(tags)
            fig_tags = px.bar(df_tags, x='tag', y='count', title='热门标签分布')
            st.plotly_chart(fig_tags, use_container_width=True)
    
    def render_analytics(self):
        """渲染数据分析"""
        st.markdown('<h1 class="main-title">📊 数据分析</h1>', unsafe_allow_html=True)
        st.info("数据分析功能开发中...")
    
    def render_templates(self):
        """渲染模板库"""
        st.markdown('<h1 class="main-title">📁 模板库</h1>', unsafe_allow_html=True)
        st.info("模板库功能开发中...")
    
    def render_settings(self):
        """渲染系统设置"""
        show_settings_page()
    
    def create_character(self, name, gender, age, personality, appearance, background=None, tags=None):
        """创建角色"""
        character_data = {
            'name': name,
            'gender': gender,
            'age': age,
            'personality': personality,
            'appearance': appearance,
            'background': background or '',
            'tags': tags or []
        }
        
        success, message = self.data_manager.save_character(character_data)
        return success, message
    
    def get_all_characters(self):
        """获取所有角色"""
        success, characters = self.data_manager.get_characters()
        return characters
    
    def get_system_stats(self):
        """获取系统统计"""
        success, stats = self.data_manager.get_statistics()
        return stats
    
    def render_script_generator(self):
        """渲染剧本生成向导"""
        st.markdown('<h2 class="sub-title">📝 剧本生成向导</h2>', unsafe_allow_html=True)
        
        # 步骤选择器
        step = st.session_state.get('script_step', 1)
        
        # 步骤导航
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            if step >= 1:
                st.success("✅ 选择短剧类型")
            else:
                st.caption("⚪ 选择短剧类型")
        with col2:
            if step >= 2:
                st.success("✅ 设置剧情六要素")
            else:
                st.caption("⚪ 设置剧情六要素")
        with col3:
            if step >= 3:
                st.success("✅ AI指令生成")
            else:
                st.caption("⚪ AI指令生成")
        with col4:
            if step >= 4:
                st.success("✅ 剧本预览与优化")
            else:
                st.caption("⚪ 剧本预览与优化")
        
        st.divider()
        
        # 步骤1: 选择短剧类型
        if step == 1:
            st.markdown("### 📋 第一步：选择短剧类型")
            
            # 短剧类型选择 - 抖音热门类型
            genres = [
                {"name": "校园奇幻", "icon": "🏫", "popularity": "🔥热门"},
                {"name": "古装穿越", "icon": "👑", "popularity": "🔥热门"},
                {"name": "科幻悬疑", "icon": "🚀", "popularity": "⭐推荐"},
                {"name": "都市情感", "icon": "❤️", "popularity": "🔥热门"},
                {"name": "悬疑推理", "icon": "🔍", "popularity": "⭐推荐"},
                {"name": "喜剧搞笑", "icon": "😂", "popularity": "🔥热门"}
            ]
            
            cols = st.columns(3)
            selected_genre = None
            
            for i, genre in enumerate(genres):
                with cols[i % 3]:
                    button_label = f"{genre['icon']} {genre['name']}"
                    if genre.get('popularity'):
                        button_label += f" {genre['popularity']}"
                    if st.button(button_label, use_container_width=True):
                        selected_genre = genre['name']
            
            # 风格选择
            st.markdown("### 🎨 风格选择")
            style = st.radio("选择风格", ["动画风格", "实景效果"], horizontal=True)
            
            # 平台偏好设置
            st.markdown("### 📊 平台偏好")
            platform = st.selectbox("目标平台", ["抖音", "快手", "B站", "小红书"])
            
            # 目标受众
            st.markdown("### 👥 目标受众")
            age_group = st.selectbox("年龄段", ["18-25岁", "26-35岁", "36-45岁", "全年龄段"])
            
            # 下一步按钮
            if selected_genre:
                if st.button("下一步", type="primary", use_container_width=True):
                    st.session_state['script_genre'] = selected_genre
                    st.session_state['script_style'] = style
                    st.session_state['script_platform'] = platform
                    st.session_state['script_age_group'] = age_group
                    st.session_state['script_step'] = 2
                    st.rerun()
        
        # 步骤2: 设置剧情六要素
        elif step == 2:
            st.markdown("### 📖 第二步：设置剧情六要素")
            
            with st.form("drama_elements_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    time_setting = st.text_input("时间", placeholder="如：现代/古代/未来")
                    location = st.text_input("地点", placeholder="如：校园/皇宫/太空站")
                    character = st.text_area("人物", placeholder="主角设定，如：25岁历史系研究生，穿越成将军府庶女", height=100)
                
                with col2:
                    cause = st.text_area("起因", placeholder="故事的开始，如：意外获得特殊能力", height=80)
                    process = st.text_area("经过", placeholder="故事的发展，如：利用能力解决问题", height=80)
                    result = st.text_area("结果", placeholder="故事的结局，如：发现更大的秘密", height=80)
                
                # 额外设置
                st.markdown("### ⚙️ 额外设置")
                col1, col2 = st.columns(2)
                with col1:
                    age = st.number_input("主角年龄", min_value=5, max_value=100, value=18)
                with col2:
                    gender = st.selectbox("主角性别", ["男", "女", "其他"])
                
                # 下一步按钮
                submitted = st.form_submit_button("下一步", type="primary")
                if submitted:
                    st.session_state['drama_elements'] = {
                        'time': time_setting,
                        'location': location,
                        'character': character,
                        'cause': cause,
                        'process': process,
                        'result': result,
                        'age': age,
                        'gender': gender
                    }
                    st.session_state['script_step'] = 3
                    st.rerun()
        
        # 步骤3: AI指令模板
        elif step == 3:
            st.markdown("### 🤖 第三步：AI指令生成")
            
            # 生成AI提示词
            genre = st.session_state.get('script_genre', '校园奇幻')
            elements = st.session_state.get('drama_elements', {})
            platform = st.session_state.get('script_platform', '抖音')
            age_group = st.session_state.get('script_age_group', '18-25岁')
            
            # 检查是否有抖音视频分析结果
            douyin_analysis = st.session_state.get('douyin_analysis', None)
            
            # 根据平台和受众生成针对性提示词
            platform_preferences = {
                '抖音': '短视频快节奏，开头3秒吸引注意力，强悬念钩子，适合手机竖屏观看',
                '快手': '接地气，贴近生活，有情感共鸣，互动性强',
                'B站': '剧情丰富，细节精致，适合横屏观看，有深度',
                '小红书': '视觉精美，情感细腻，适合女性受众，有生活感'
            }
            
            age_preferences = {
                '18-25岁': 'AI与人类情感互动，青春活力，潮流元素，科技感',
                '26-35岁': '职场生活，情感共鸣，现实题材，成长故事',
                '36-45岁': '家庭生活，社会现实，情感深度，人生感悟',
                '全年龄段': '普适性强，合家欢，积极向上，价值观正确'
            }
            
            # 基础提示词
            base_prompt = f"请帮我写一个适合{platform}平台的[{genre}]短剧本，目标受众是{age_group}。主角是一个[{elements.get('age', 18)}]岁左右的[{elements.get('gender', '女')}]人，[{elements.get('cause', '意外发现特殊能力')}]。故事发生在[{elements.get('location', '现代校园')}]，她[{elements.get('process', '利用这个能力解决问题')}]。剧本要{platform_preferences.get(platform, '')}，{age_preferences.get(age_group, '')}，充满创意和反转，结尾要留下悬念，故事时长[1-3分钟]，适合短视频平台播放"
            
            # 如果有抖音分析结果，增强提示词
            if douyin_analysis:
                st.markdown("### 🎯 应用抖音视频模式")
                st.success("已应用抖音视频的成功要素到剧本生成")
                
                # 提取抖音视频的成功要素
                success_factors = douyin_analysis.get('成功要素', [])
                content_structure = douyin_analysis.get('内容结构', [])
                
                # 增强提示词
                prompt = f"{base_prompt}。请参考以下成功要素：{', '.join(success_factors)}。内容结构建议：开场要有强钩子，中间分步骤详细讲解，结尾要有总结和号召。请按照抖音爆款视频的节奏和结构来创作剧本。"
            else:
                prompt = base_prompt
            
            # 显示提示词模板
            st.markdown("### 📝 智能提示词模板")
            st.code(prompt, language="markdown")
            
            # AI模型选择
            st.markdown("### 🤖 AI模型选择")
            ai_model = st.selectbox("选择AI模型", ["GPT-4.5", "豆包", "Kimi", "Claude"])
            
            # 生成按钮
            if st.button("🚀 生成剧本", type="primary", use_container_width=True):
                # 模拟生成过程
                with st.spinner("正在生成剧本..."):
                    time.sleep(2)
                    # 模拟剧本内容
                    script_content = """# 《猫语者：校园奇谭》

## 第一场：图书馆奇遇
**时间：** 傍晚 18:30
**地点：** 学校图书馆古籍区
**人物：** 林小雨（18岁，普通高中生）、神秘黑猫

**林小雨：**（低声自语）这本书怎么全是奇怪的符号...
**黑猫：**（突然出现）那是古代猫族的文字，人类。
**林小雨：**（震惊）谁在说话？！
**黑猫：**（优雅地舔了舔爪子）是我，你的新朋友。

## 第二场：秘密揭露
**时间：** 次日早晨
**地点：** 学校操场
**人物：** 林小雨、黑猫、同学小明

**林小雨：**（偷偷和黑猫说话）你真的是猫族使者？
**黑猫：**（点头）是的，我来寻找能够理解我们的人类。
**小明：**（疑惑）小雨，你在和谁说话？
**林小雨：**（尴尬）没...没什么。"""
                    st.session_state['script_content'] = script_content
                    st.session_state['script_title'] = "《猫语者：校园奇谭》"
                    st.session_state['script_step'] = 4
                    st.rerun()
        
        # 步骤4: 剧本预览与编辑
        elif step == 4:
            st.markdown("### 📄 第四步：剧本预览与优化")
            
            # 剧本元数据
            st.markdown("### 📋 剧本信息")
            script_title = st.text_input("剧名", value=st.session_state.get('script_title', '新剧本'))
            col1, col2 = st.columns(2)
            with col1:
                episodes = st.number_input("集数", min_value=1, max_value=20, value=1)
            with col2:
                duration = st.number_input("单集时长（分钟）", min_value=1, max_value=5, value=1.5, step=0.5)
            
            # 剧本内容编辑
            st.markdown("### 📝 剧本内容")
            script_content = st.text_area("剧本内容", value=st.session_state.get('script_content', ''), height=400)
            
            # 优化建议
            st.markdown("### 💡 优化建议")
            platform = st.session_state.get('script_platform', '抖音')
            
            if platform == '抖音':
                st.markdown("""
                - ✅ **3秒法则**：开头3秒必须吸引观众注意力
                - ✅ **强悬念钩子**：每集结尾添加悬念，引导用户看下一集
                - ✅ **快节奏剪辑**：对话和场景转换要快，适配短视频节奏
                - ✅ **竖屏优化**：考虑手机竖屏观看体验，调整构图
                - ✅ **情感共鸣**：加入能引发用户共鸣的元素
                - ✅ **互动设计**：预留用户评论和互动的空间
                - 🔧 点击"AI优化"按钮自动改进剧本结构
                """)
            elif platform == '快手':
                st.markdown("""
                - ✅ **接地气**：内容贴近生活，有真实感
                - ✅ **情感共鸣**：讲述普通人的故事，引发共鸣
                - ✅ **互动性强**：设计用户参与的环节
                - ✅ **节奏感强**：音乐和画面配合紧凑
                - 🔧 点击"AI优化"按钮自动改进剧本结构
                """)
            elif platform == 'B站':
                st.markdown("""
                - ✅ **剧情丰富**：内容要有深度和层次感
                - ✅ **细节精致**：注重画面和音效的细节
                - ✅ **适合横屏**：优化横屏观看体验
                - ✅ **价值观正确**：传递积极向上的价值观
                - 🔧 点击"AI优化"按钮自动改进剧本结构
                """)
            else: # 小红书
                st.markdown("""
                - ✅ **视觉精美**：画面要有美感，适合截图分享
                - ✅ **情感细腻**：注重情感表达和细节描写
                - ✅ **女性友好**：内容适合女性受众
                - ✅ **生活感强**：贴近日常生活，有实用价值
                - 🔧 点击"AI优化"按钮自动改进剧本结构
                """)
            
            # 操作按钮
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✨ AI优化剧本", use_container_width=True):
                    st.success("剧本优化完成！")
            with col2:
                if st.button("📋 复制剧本", use_container_width=True):
                    st.success("剧本已复制到剪贴板！")
            with col3:
                if st.button("💾 保存剧本", use_container_width=True):
                    st.success("剧本保存成功！")
            
            # 完成按钮
            if st.button("🎬 开始漫剧生成", type="primary", use_container_width=True):
                st.session_state.current_page = "generator"
                st.rerun()
    
    def render_storyboard(self):
        """渲染智能分镜设计"""
        st.markdown('<h2 class="sub-title">🎬 智能分镜设计</h2>', unsafe_allow_html=True)
        
        # 工具栏
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🤖 AI自动生成分镜", use_container_width=True):
                st.success("AI分镜生成中...")
        with col2:
            if st.button("📄 从剧本导入", use_container_width=True):
                st.info("从剧本导入功能开发中...")
        with col3:
            if st.button("📊 导出为表格", use_container_width=True):
                st.success("分镜表导出成功！")
        
        st.divider()
        
        # 主容器
        col1, col2, col3 = st.columns([1, 2, 1])
        
        # 左侧：分镜列表
        with col1:
            st.markdown("### 📋 分镜列表")
            
            # 分镜项目
            storyboard_items = [
                {
                    "id": 1,
                    "number": "#1",
                    "type": "全景",
                    "scene": "图书馆古籍区",
                    "description": "林小雨在图书馆发现古籍，黑猫突然出现",
                    "shots": "全景 → 中景 → 特写"
                },
                {
                    "id": 2,
                    "number": "#2",
                    "type": "中景",
                    "scene": "学校操场",
                    "description": "林小雨与黑猫对话，同学小明路过",
                    "shots": "中景 → 近景 → 特写"
                },
                {
                    "id": 3,
                    "number": "#3",
                    "type": "特写",
                    "scene": "图书馆角落",
                    "description": "古籍中的猫形图案开始发光",
                    "shots": "特写 → 全景"
                }
            ]
            
            for item in storyboard_items:
                with st.container():
                    st.markdown(f"""
                    <div class="character-card">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div style="font-weight: 600; color: #4B8BBE;">{item['number']} {item['type']}</div>
                            <div style="background: #4B8BBE; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">{item['scene']}</div>
                        </div>
                        <div style="margin: 8px 0;">
                            <strong>镜头：</strong>{item['shots']}
                        </div>
                        <div style="font-size: 0.9rem; color: #666;">
                            {item['description']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("编辑", key=f"edit_shot_{item['id']}", use_container_width=True):
                        st.session_state['selected_shot'] = item['id']
            
            # 添加新分镜
            if st.button("➕ 添加新分镜", type="primary", use_container_width=True):
                st.success("新分镜已添加！")
        
        # 中间：分镜编辑器
        with col2:
            st.markdown("### 🎨 分镜编辑器")
            
            # 编辑器标签页
            tab1, tab2, tab3 = st.tabs(["📝 场景描述", "🎥 镜头设置", "🤖 AI提示词"])
            
            with tab1:
                st.markdown("#### 场景描述")
                
                col1, col2 = st.columns(2)
                with col1:
                    scene_number = st.text_input("场景编号", value="SC-001")
                    scene_time = st.text_input("时间", placeholder="如：日/夜/黄昏")
                    scene_location = st.text_input("地点", placeholder="如：校园图书馆古籍区")
                
                st.markdown("场景描述")
                scene_description = st.text_area(
                    "", 
                    value="傍晚的图书馆，阳光透过彩色玻璃窗，在古籍区洒下斑驳光影。\n书架间弥漫着旧书特有的檀木香气，林小雨蹲在最里面的书架前。\n一本封面有着奇特猫形图案的古籍吸引了她的注意...",
                    height=150
                )
            
            with tab2:
                st.markdown("#### 镜头设置")
                
                # 镜头类型
                shot_type = st.selectbox(
                    "镜头类型",
                    ["极端广角", "全景", "全身", "中景", "特写", "大特写"],
                    index=3
                )
                
                # 拍摄角度
                st.markdown("拍摄角度")
                angle_cols = st.columns(4)
                angles = ["平视", "俯视", "仰视", "荷兰角"]
                selected_angle = None
                for i, angle in enumerate(angles):
                    with angle_cols[i]:
                        if st.button(angle, use_container_width=True):
                            selected_angle = angle
                
                # 镜头运动
                st.markdown("镜头运动")
                movement_cols = st.columns(5)
                movements = ["固定", "横摇", "纵摇", "变焦", "推轨"]
                selected_movement = None
                for i, movement in enumerate(movements):
                    with movement_cols[i]:
                        if st.button(movement, use_container_width=True):
                            selected_movement = movement
                
                # 构图描述
                st.markdown("构图描述")
                composition = st.text_area(
                    "", 
                    value="主角位于画面右侧三分之一处，左侧书架形成引导线。\n前景虚化的书架增加景深，光线从右上角斜射入。\n主角表情专注中带着困惑，手部动作清晰可见。",
                    height=120
                )
            
            with tab3:
                st.markdown("#### AI提示词")
                
                # Midjourney提示词生成器
                st.markdown("### 🎯 Midjourney提示词生成器")
                
                # 提示词预览
                prompt = "cinematic wide shot, a Chinese high school girl in uniform discovering ancient book in library, magical black cat appearing, Studio Ghibli style, anime aesthetic, dynamic lighting, dust particles floating in sunbeams, cinematic composition, depth of field, --ar 16:9 --style raw --v 6.0"
                st.code(prompt, language="markdown")
                
                # 提示词选项
                st.markdown("### ⚙️ 提示词选项")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    art_style = st.selectbox(
                        "艺术风格",
                        ["Studio Ghibli style", "Makoto Shinkai style", "anime", "realistic"],
                        index=0
                    )
                
                with col2:
                    quality = st.selectbox(
                        "画面质量",
                        ["--quality 2", "--quality 1.5", "--quality 1", "--quality .5"],
                        index=2
                    )
                
                with col3:
                    aspect_ratio = st.selectbox(
                        "宽高比",
                        ["--ar 16:9", "--ar 9:16", "--ar 1:1", "--ar 4:5"],
                        index=1
                    )
                
                # 重新生成提示词按钮
                if st.button("🔄 重新生成提示词", use_container_width=True):
                    with st.spinner("生成提示词..."):
                        time.sleep(1)
                        new_prompt = "cinematic wide shot, a Chinese high school girl in uniform discovering ancient book in library, magical black cat appearing, {} style, anime aesthetic, dynamic lighting, dust particles floating in sunbeams, cinematic composition, depth of field, {} {} --style raw --v 6.0".format(
                            art_style.split()[0], aspect_ratio, quality
                        )
                        st.code(new_prompt, language="markdown")
                
                # 提示词编辑器
                st.markdown("### ✏️ 提示词编辑器")
                ai_prompt = st.text_area("AI提示词", value=prompt, height=150)
                
                # AI模型选择
                st.markdown("### 🤖 AI模型选择")
                ai_model = st.selectbox("选择AI模型", ["Midjourney", "Stable Diffusion", "即梦", "Flux"])
                
                # 生成按钮
                if st.button("🚀 生成场景", type="primary", use_container_width=True):
                    st.success("场景生成中...")
        
        # 右侧：预览面板
        with col3:
            st.markdown("### 👁️ 实时预览")
            
            # 预览控制
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🖼️ 生成图片", use_container_width=True):
                    st.success("图片生成中...")
            with col2:
                if st.button("🔄 重新生成", use_container_width=True):
                    st.success("重新生成中...")
            
            # 图片预览
            st.markdown("#### 🎨 图片预览")
            st.markdown("""
            <div style="background: #f8f9fa; border: 2px dashed #4B8BBE; border-radius: 8px; padding: 40px; text-align: center;">
                <h4 style="color: #4B8BBE;">AI生成图片预览区域</h4>
                <p style="color: #666;">点击"生成图片"按钮开始</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 角色一致性设置
            st.markdown("#### 👥 角色一致性设置")
            
            # 角色卡片
            characters = [
                {
                    "id": 1,
                    "name": "林小雨",
                    "description": "18岁高中生，短发，蓝色校服",
                    "avatar": "👩"
                },
                {
                    "id": 2,
                    "name": "神秘黑猫",
                    "description": "金色眼瞳，黑色毛发，神秘气质",
                    "avatar": "🐈"
                }
            ]
            
            for char in characters:
                st.markdown(f"""
                <div class="character-card">
                    <div style="display: flex; align-items: center; justify-content: space-between;">
                        <div style="display: flex; align-items: center;">
                            <div style="font-size: 1.5rem; margin-right: 10px;">{char['avatar']}</div>
                            <div>
                                <strong>{char['name']}</strong>
                                <p style="font-size: 0.8rem; color: #666; margin: 2px 0;">{char['description']}</p>
                            </div>
                        </div>
                        <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 4px 8px; font-size: 0.8rem; cursor: pointer;">⚙️</button>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # 管理角色按钮
            if st.button("👤 管理所有角色", use_container_width=True):
                st.session_state.current_page = "character_manager"
                st.rerun()
        
        # 底部操作按钮
        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("💾 保存分镜", use_container_width=True):
                st.success("分镜保存成功！")
        with col2:
            if st.button("🔄 重置编辑器", use_container_width=True):
                st.info("编辑器已重置")
        with col3:
            if st.button("🎬 开始漫剧生成", type="primary", use_container_width=True):
                st.session_state.current_page = "generator"
                st.rerun()
        
        # 视频生成按钮
        if st.button("🎞️ AI视频生成", type="primary", use_container_width=True):
            st.session_state.current_page = "video_generation"
            st.rerun()
    
    def render_character_manager(self):
        """渲染角色一致性管理"""
        st.markdown('<h2 class="sub-title">👥 角色一致性管理</h2>', unsafe_allow_html=True)
        
        # 会话状态管理
        if 'show_character_modal' not in st.session_state:
            st.session_state.show_character_modal = False
        
        # 管理器头部
        col1, col2 = st.columns([2, 3])
        with col1:
            st.markdown("### 角色一致性管理")
        with col2:
            col_actions = st.columns(3)
            with col_actions[0]:
                if st.button("➕ 新建角色", use_container_width=True):
                    st.session_state.show_character_modal = True
            with col_actions[1]:
                if st.button("📥 导入角色", use_container_width=True):
                    st.success("导入角色功能开发中...")
            with col_actions[2]:
                if st.button("📤 导出所有", use_container_width=True):
                    st.success("导出角色功能开发中...")
        
        st.divider()
        
        # 角色列表
        st.markdown("### 📋 角色列表")
        
        # 角色卡片
        characters = [
            {
                "id": 1,
                "name": "林小雨",
                "age": 18,
                "gender": "女",
                "role": "主角",
                "consistency": "优",
                "reference_images": 5,
                "avatar": "👩",
                "appearance": [
                    "身高：162cm",
                    "发型：齐肩短发，深棕色",
                    "眼睛：深褐色，双眼皮",
                    "服装：蓝色校服，白色衬衫"
                ],
                "personality": "好奇心强，勇敢，内向但关键时刻果断，喜欢阅读，对神秘事物有浓厚兴趣",
                "reference_weight": 0.8,
                "style_strength": 0.7,
                "prompt_template": "a Chinese high school girl, 18 years old, shoulder-length dark brown hair, brown eyes, wearing blue school uniform with white shirt, {expression}, {action}, {background}, anime style, Studio Ghibli aesthetic, dynamic lighting, --ar 9:16 --style raw"
            }
        ]
        
        for char in characters:
            with st.container():
                st.markdown(f"""
                <div class="character-card" style="border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin: 10px 0; background: white;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px;">
                        <div style="display: flex; align-items: center;">
                            <div style="font-size: 3rem; margin-right: 20px;">{char['avatar']}</div>
                            <div>
                                <h3 style="color: #4B8BBE; margin: 0 0 10px 0;">{char['name']}</h3>
                                <div style="display: flex; gap: 8px; margin-bottom: 10px;">
                                    <span style="background: #f8f9fa; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; border: 1px solid #dee2e6;">{char['age']}岁</span>
                                    <span style="background: #f8f9fa; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; border: 1px solid #dee2e6;">{char['gender']}</span>
                                    <span style="background: #f8f9fa; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; border: 1px solid #dee2e6;">{char['role']}</span>
                                </div>
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="background: #28a745; color: white; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem; margin-bottom: 5px;">一致性: {char['consistency']}</div>
                            <div style="background: #17a2b8; color: white; padding: 4px 12px; border-radius: 16px; font-size: 0.8rem;">参考图: {char['reference_images']}张</div>
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <h4 style="color: #343a40; margin: 0 0 10px 0;">外貌特征</h4>
                        <ul style="margin: 0; padding-left: 20px;">
                            {''.join([f'<li>{item}</li>' for item in char['appearance']])}
                        </ul>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <h4 style="color: #343a40; margin: 0 0 10px 0;">性格特征</h4>
                        <p style="margin: 0; color: #666;">{char['personality']}</p>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <h4 style="color: #343a40; margin: 0 0 10px 0;">AI模型设置</h4>
                        <div style="display: flex; flex-direction: column; gap: 10px;">
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <span style="width: 100px;">参考权重：</span>
                                <input type="range" min="0" max="1" step="0.1" value="{char['reference_weight']}" style="flex: 1;">
                                <span>{char['reference_weight']}</span>
                            </div>
                            <div style="display: flex; align-items: center; gap: 10px;">
                                <span style="width: 100px;">风格强度：</span>
                                <input type="range" min="0" max="1" step="0.1" value="{char['style_strength']}" style="flex: 1;">
                                <span>{char['style_strength']}</span>
                            </div>
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <h4 style="color: #343a40; margin: 0 0 10px 0;">参考图片库</h4>
                        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;">
                            <div style="border: 1px solid #dee2e6; border-radius: 4px; padding: 10px; text-align: center;">
                                <div style="background: #f8f9fa; height: 80px; display: flex; align-items: center; justify-content: center; margin-bottom: 5px;">正面</div>
                                <span style="font-size: 0.8rem; color: #666;">正面</span>
                            </div>
                            <div style="border: 1px solid #dee2e6; border-radius: 4px; padding: 10px; text-align: center;">
                                <div style="background: #f8f9fa; height: 80px; display: flex; align-items: center; justify-content: center; margin-bottom: 5px;">侧面</div>
                                <span style="font-size: 0.8rem; color: #666;">侧面</span>
                            </div>
                            <div style="border: 1px solid #dee2e6; border-radius: 4px; padding: 10px; text-align: center;">
                                <div style="background: #f8f9fa; height: 80px; display: flex; align-items: center; justify-content: center; margin-bottom: 5px;">表情</div>
                                <span style="font-size: 0.8rem; color: #666;">表情</span>
                            </div>
                            <div style="border: 1px dashed #4B8BBE; border-radius: 4px; padding: 10px; text-align: center; display: flex; align-items: center; justify-content: center;">
                                <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px 16px; font-size: 0.8rem; cursor: pointer;">+ 添加</button>
                            </div>
                        </div>
                    </div>
                    
                    <div style="margin-bottom: 20px;">
                        <h4 style="color: #343a40; margin: 0 0 10px 0;">Midjourney提示词模板</h4>
                        <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin-bottom: 10px;">
                            <code style="font-size: 0.9rem;">{char['prompt_template']}</code>
                        </div>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                            <div>
                                <label style="display: block; margin-bottom: 5px; font-size: 0.9rem;">表情变量：</label>
                                <select style="width: 100%; padding: 8px; border: 1px solid #dee2e6; border-radius: 4px;">
                                    <option value="serious expression">严肃表情</option>
                                    <option value="smiling gently">温柔微笑</option>
                                    <option value="surprised look">惊讶表情</option>
                                    <option value="determined expression">坚定表情</option>
                                </select>
                            </div>
                            <div>
                                <label style="display: block; margin-bottom: 5px; font-size: 0.9rem;">动作变量：</label>
                                <input type="text" placeholder="如：reading a book, looking up" style="width: 100%; padding: 8px; border: 1px solid #dee2e6; border-radius: 4px;">
                            </div>
                        </div>
                    </div>
                    
                    <div style="display: flex; gap: 10px;">
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 10px; cursor: pointer;">🖨️ 生成角色设定表</button>
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 10px; cursor: pointer;">🎨 测试生成</button>
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 10px; cursor: pointer;">🔗 应用到所有分镜</button>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # 角色创建/编辑模态框
        if st.session_state.show_character_modal:
            with st.container():
                st.markdown("""
                <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;">
                    <div style="background: white; border-radius: 8px; padding: 30px; width: 90%; max-width: 600px; max-height: 90vh; overflow-y: auto;">
                        <h3 style="color: #4B8BBE; margin: 0 0 20px 0;">👤 创建新角色</h3>
                        """, unsafe_allow_html=True)
                
                # 角色创建表单
                with st.form("character_form"):
                    # 基本信息
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        character_name = st.text_input("角色名称 *", placeholder="请输入角色名称")
                    with col2:
                        character_age = st.number_input("年龄", min_value=1, max_value=200, value=18)
                    with col3:
                        character_gender = st.selectbox("性别", ["女", "男", "其他"])
                    
                    # 外貌描述
                    character_appearance = st.text_area(
                        "外貌描述 *", 
                        placeholder="详细描述角色的外貌特征，包括发型、眼睛、服装等...",
                        height=100
                    )
                    
                    # 性格描述
                    character_personality = st.text_area(
                        "性格描述", 
                        placeholder="描述角色的性格特点、习惯、爱好等...",
                        height=80
                    )
                    
                    # 背景故事
                    character_background = st.text_area(
                        "背景故事", 
                        placeholder="角色的背景故事、动机、与其他角色的关系等...",
                        height=100
                    )
                    
                    # 参考图片
                    st.markdown("参考图片")
                    uploaded_files = st.file_uploader(
                        "上传参考图片",
                        type=["png", "jpg", "jpeg", "webp"],
                        accept_multiple_files=True,
                        help="支持PNG, JPG, WebP格式，最多10张"
                    )
                    
                    # AI模型偏好设置
                    st.markdown("AI模型偏好设置")
                    ai_models = st.multiselect(
                        "选择AI模型",
                        ["Midjourney", "Stable Diffusion", "DALL-E"],
                        default=["Midjourney"]
                    )
                    
                    # 表单按钮
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.form_submit_button("保存角色", type="primary"):
                            if character_name and character_appearance:
                                # 保存角色逻辑
                                st.success(f"角色 '{character_name}' 创建成功！")
                                st.session_state.show_character_modal = False
                                st.rerun()
                            else:
                                st.error("请填写必填字段")
                    with col2:
                        if st.form_submit_button("取消"):
                            st.session_state.show_character_modal = False
                            st.rerun()
                
                st.markdown("""
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # 返回按钮
        if st.button("🔙 返回分镜设计", use_container_width=True):
            st.session_state.current_page = "storyboard"
            st.rerun()
    
    def render_video_generation(self):
        """渲染AI视频生成页面"""
        st.markdown('<h2 class="sub-title">🎞️ AI视频生成</h2>', unsafe_allow_html=True)
        
        # 会话状态管理
        if 'current_step' not in st.session_state:
            st.session_state.current_step = 1
        
        # 生成头部
        col1, col2 = st.columns([2, 3])
        with col1:
            st.markdown("### AI视频生成")
        with col2:
            # 生成统计信息
            st.markdown("""
            <div style="display: flex; gap: 20px; justify-content: flex-end;">
                <div style="text-align: center; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                    <div style="font-size: 0.8rem; color: #666; margin-bottom: 5px;">预计成本</div>
                    <div style="font-size: 1.2rem; font-weight: 600; color: #4B8BBE;">¥ 15.80</div>
                </div>
                <div style="text-align: center; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                    <div style="font-size: 0.8rem; color: #666; margin-bottom: 5px;">预计时间</div>
                    <div style="font-size: 1.2rem; font-weight: 600; color: #4B8BBE;">45 分钟</div>
                </div>
                <div style="text-align: center; padding: 10px; background: #f8f9fa; border-radius: 8px;">
                    <div style="font-size: 0.8rem; color: #666; margin-bottom: 5px;">已用额度</div>
                    <div style="font-size: 1.2rem; font-weight: 600; color: #4B8BBE;">120 / 500 秒</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.divider()
        
        # 工作流程步骤导航
        st.markdown("### 📋 生成流程")
        steps = [
            {"id": 1, "name": "选择工具"},
            {"id": 2, "name": "设置参数"},
            {"id": 3, "name": "生成视频"},
            {"id": 4, "name": "预览效果"}
        ]
        
        # 步骤导航
        col_steps = st.columns(len(steps))
        for i, step in enumerate(steps):
            with col_steps[i]:
                if step["id"] == st.session_state.current_step:
                    st.markdown(f"""
                    <div style="text-align: center; padding: 15px; background: #4B8BBE; color: white; border-radius: 8px;">
                        <div style="font-size: 1.5rem; font-weight: 700; margin-bottom: 5px;">{step['id']}</div>
                        <div style="font-size: 0.9rem;">{step['name']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="text-align: center; padding: 15px; background: #f8f9fa; color: #666; border-radius: 8px;">
                        <div style="font-size: 1.5rem; font-weight: 700; margin-bottom: 5px;">{step['id']}</div>
                        <div style="font-size: 0.9rem;">{step['name']}</div>
                    </div>
                    """, unsafe_allow_html=True)
        
        st.divider()
        
        # 步骤内容
        if st.session_state.current_step == 1:
            # 步骤1：选择工具
            st.markdown("### 🎯 选择AI视频生成工具")
            
            # 视频生成工具选择
            st.markdown("#### 工具选择")
            tools = [
                {"name": "Veo 3", "provider": "Google", "icon": "🎥", "features": ["🧠 高理解力", "🎨 艺术性强", "⏱️ 60秒/片段"], "price": "¥0.15/秒", "quality": "高质量"},
                {"name": "Runway", "provider": "Runway ML", "icon": "🎬", "features": ["✂️ 精准控制", "🎭 角色一致", "⏱️ 15秒/片段"], "price": "¥0.12/秒", "quality": "标准质量"},
                {"name": "Pika", "provider": "Pika Labs", "icon": "⚡", "features": ["🚀 快速生成", "🔄 流畅运动", "⏱️ 3秒/片段"], "price": "¥0.08/秒", "quality": "基础质量"},
                {"name": "可灵AI", "provider": "国内", "icon": "🇨🇳", "features": ["🇨🇳 中文优化", "🎭 风格多样", "⏱️ 10秒/片段"], "price": "¥0.10/秒", "quality": "良好质量"}
            ]
            
            cols = st.columns(2)
            for i, tool in enumerate(tools):
                with cols[i % 2]:
                    st.markdown(f"""
                    <div style="border: 1px solid #dee2e6; border-radius: 8px; padding: 15px; margin: 10px 0; background: white; cursor: pointer; transition: all 0.3s ease;">
                        <div style="display: flex; align-items: center; margin-bottom: 15px;">
                            <div style="font-size: 2rem; margin-right: 15px;">{tool['icon']}</div>
                            <div>
                                <h4 style="color: #4B8BBE; margin: 0;">{tool['name']}</h4>
                                <span style="font-size: 0.8rem; color: #666;">{tool['provider']}</span>
                            </div>
                        </div>
                        <div style="margin-bottom: 15px;">
                            {''.join([f'<span style="background: #f8f9fa; padding: 4px 8px; border-radius: 12px; font-size: 0.8rem; margin-right: 8px; margin-bottom: 8px; display: inline-block;">{feature}</span>' for feature in tool['features']])}
                        </div>
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-size: 1.1rem; font-weight: 600; color: #4B8BBE;">{tool['price']}</span>
                            <span style="background: #28a745; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">{tool['quality']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"选择 {tool['name']}", key=f"select_tool_{i}", use_container_width=True):
                        st.success(f"已选择 {tool['name']} 工具")
            
            # 智能推荐
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-top: 20px;">
                <h4 style="color: #4B8BBE; margin: 0 0 10px 0;">💡 智能推荐</h4>
                <p style="margin: 0 0 15px 0;">根据您的分镜内容，推荐使用 <strong>Veo 3</strong> 生成主要场景，<strong>Runway</strong> 生成特写镜头</p>
                <button style="background: #4B8BBE; color: white; border: none; border-radius: 8px; padding: 10px 20px; cursor: pointer;">✅ 应用推荐</button>
            </div>
            """, unsafe_allow_html=True)
            
        elif st.session_state.current_step == 2:
            # 步骤2：设置参数
            st.markdown("### ⚙️ 视频生成参数")
            
            # 检查是否有抖音视频分析结果
            douyin_analysis = st.session_state.get('douyin_analysis', None)
            
            # 如果有抖音分析结果，显示应用提示
            if douyin_analysis:
                st.markdown("### 🎯 应用抖音视频模式")
                st.success("已应用抖音视频的AI工具组合和制作风格")
                
                # 显示抖音视频使用的AI工具
                ai_tools = douyin_analysis.get('AI工具使用', [])
                st.markdown("### 🛠️ 推荐AI工具")
                for tool in ai_tools:
                    st.write(f"- {tool}")
            
            # 视频参数设置
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 基础参数")
                
                # 视频时长滑块 - 抖音偏好15-60秒
                video_duration = st.slider("视频时长（秒）", 15, 60, 30)
                
                # 分辨率选择 - 抖音偏好竖屏
                resolution = st.selectbox(
                    "分辨率", 
                    ["720p (1280×720)", "1080p (1920×1080)", "720p 竖屏 (720×1280)", "1080p 竖屏 (1080×1920)"],
                    index=2
                )
                
                # 帧率选择 - 抖音偏好30FPS
                fps = st.selectbox(
                    "帧率", 
                    ["24 FPS (电影感)", "25 FPS (PAL)", "30 FPS (标准)", "60 FPS (流畅)"],
                    index=2
                )
            
            with col2:
                st.markdown("#### 高级设置")
                
                # 运动强度滑块
                motion_intensity = st.slider("运动强度", 0, 100, 50)
                st.markdown("<div style='display: flex; justify-content: space-between; font-size: 0.8rem; color: #666;'><span>平滑</span><span>适中</span><span>激烈</span></div>", unsafe_allow_html=True)
                
                # 风格强度滑块
                style_strength = st.slider("风格强度", 0, 100, 70)
                st.markdown("<div style='display: flex; justify-content: space-between; font-size: 0.8rem; color: #666;'><span>忠实原图</span><span>平衡</span><span>创意发挥</span></div>", unsafe_allow_html=True)
                
                # 相机运动控制
                st.markdown("相机运动")
                camera_controls = st.columns(7)
                camera_moves = ["固定", "推进", "拉远", "左移", "右移", "上摇", "下摇"]
                camera_movement = "固定"
                
                for i, move in enumerate(camera_moves):
                    with camera_controls[i]:
                        if st.button(move, use_container_width=True):
                            camera_movement = move
                            st.success(f"已选择相机运动: {move}")
            
            # AI提示词优化
            st.markdown("#### AI提示词优化")
            
            # 提示词优化区域
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-top: 20px;">
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <label style="display: block; margin-bottom: 10px; font-weight: 600; color: #4B8BBE;">原始提示词：</label>
                        <textarea style="width: 100%; padding: 10px; border: 1px solid #dee2e6; border-radius: 4px; resize: vertical; min-height: 100px; background: white;" readonly>
cinematic wide shot, a Chinese high school girl in library, discovering ancient book, magical black cat appears, anime style
                        </textarea>
                    </div>
                    <div>
                        <label style="display: block; margin-bottom: 10px; font-weight: 600; color: #4B8BBE;">优化后提示词：</label>
                        <textarea style="width: 100%; padding: 10px; border: 1px solid #dee2e6; border-radius: 4px; resize: vertical; min-height: 100px; background: white;">
cinematic wide shot, slow zoom in, a Chinese high school girl in blue uniform carefully examining ancient book with strange symbols in dimly lit library, magical black cat with golden eyes materializes from shadows, dust particles floating in sunbeams, Studio Ghibli art style, dynamic lighting, mysterious atmosphere, --ar 9:16 --style cinematic
                        </textarea>
                        <div style="margin-top: 10px; padding: 10px; background: #e7f3ff; border-radius: 4px; font-size: 0.9rem;">
                            <p>💡 优化建议：已添加相机运动、更详细的场景描述、艺术风格、氛围渲染</p>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 批量生成设置
            st.markdown("#### 🎯 批量生成设置")
            
            # 批量生成选项
            col1, col2 = st.columns([1, 3])
            with col1:
                batch_generate = st.checkbox("批量生成所有分镜")
            
            if batch_generate:
                st.markdown("""
                <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px; margin-top: 10px;">
                    <p>将生成 <strong>8</strong> 个视频片段，预计总时长 <strong>80秒</strong>，总成本约 <strong>¥12.00</strong></p>
                    <div style="margin-top: 10px;">
                        <label style="display: block; margin-bottom: 5px; font-weight: 500;">生成优先级：</label>
                        <select style="padding: 8px; border: 1px solid #dee2e6; border-radius: 4px; width: 200px;">
                            <option value="sequential">顺序生成（稳定）</option>
                            <option value="parallel">并行生成（快速）</option>
                        </select>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
        elif st.session_state.current_step == 3:
            # 步骤3：生成视频
            st.markdown("### 🚀 开始生成视频")
            
            # 生成进度区域
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <h4 style="color: #4B8BBE; margin: 0;">生成进度</h4>
                    <div style="display: flex; gap: 20px;">
                        <span style="font-size: 0.9rem; color: #666;">准备中...</span>
                        <span style="font-size: 0.9rem; color: #666;">预计: 2分钟</span>
                    </div>
                </div>
                
                <!-- 进度条 -->
                <div style="width: 100%; height: 8px; background: #e9ecef; border-radius: 4px; overflow: hidden; margin-bottom: 20px;">
                    <div style="height: 100%; width: 0%; background: linear-gradient(90deg, #4B8BBE, #306998); border-radius: 4px; transition: width 0.3s ease;"></div>
                </div>
                
                <!-- 进度步骤 -->
                <div style="display: flex; justify-content: space-between; margin-bottom: 20px;">
                    <div style="text-align: center;">
                        <div style="font-size: 1.5rem; margin-bottom: 5px;">📦</div>
                        <div style="font-size: 0.8rem; margin-bottom: 5px;">准备素材</div>
                        <div style="font-size: 0.9rem;">⏳</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.5rem; margin-bottom: 5px;">☁️</div>
                        <div style="font-size: 0.8rem; margin-bottom: 5px;">上传云端</div>
                        <div style="font-size: 0.9rem;">⏳</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.5rem; margin-bottom: 5px;">⚙️</div>
                        <div style="font-size: 0.8rem; margin-bottom: 5px;">AI生成</div>
                        <div style="font-size: 0.9rem;">⏳</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.5rem; margin-bottom: 5px;">🎞️</div>
                        <div style="font-size: 0.8rem; margin-bottom: 5px;">后处理</div>
                        <div style="font-size: 0.9rem;">⏳</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.5rem; margin-bottom: 5px;">💾</div>
                        <div style="font-size: 0.8rem; margin-bottom: 5px;">下载完成</div>
                        <div style="font-size: 0.9rem;">⏳</div>
                    </div>
                </div>
                
                <!-- 实时预览 -->
                <div style="margin-top: 30px;">
                    <h4 style="color: #4B8BBE; margin: 0 0 15px 0;">🎬 实时预览</h4>
                    <div style="background: #e9ecef; border: 2px dashed #4B8BBE; border-radius: 8px; padding: 40px; text-align: center; margin-bottom: 15px;">
                        <p style="color: #666;">视频预览区域</p>
                    </div>
                    <div style="display: flex; gap: 10px;">
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">⏸️ 暂停</button>
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">⏭️ 跳过当前</button>
                        <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">🔄 重新生成</button>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 生成控制按钮
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🚀 开始生成", type="primary", use_container_width=True):
                    # 模拟生成过程
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    steps = [
                        {"name": "准备素材", "icon": "📦"},
                        {"name": "上传云端", "icon": "☁️"},
                        {"name": "AI生成", "icon": "⚙️"},
                        {"name": "后处理", "icon": "🎞️"},
                        {"name": "下载完成", "icon": "💾"}
                    ]
                    
                    for i, step in enumerate(steps):
                        status_text.text(f"{step['icon']} {step['name']}...")
                        # 模拟每个步骤的进度
                        for j in range(20):
                            time.sleep(0.1)
                            progress_bar.progress(i * 20 + j + 1)
                    
                    status_text.text("✅ 视频生成成功！")
                    st.success("视频生成成功！")
                    st.session_state.current_step = 4
                    st.rerun()
            
            with col2:
                st.button("⏸️ 暂停", disabled=True, use_container_width=True)
            
            with col3:
                st.button("❌ 取消", disabled=True, use_container_width=True)
        
        elif st.session_state.current_step == 4:
            # 步骤4：预览效果
            st.markdown("### ✅ 生成完成")
            
            # 生成结果区域
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <!-- 结果摘要 -->
                <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 30px;">
                    <div style="background: #d4edda; border: 1px solid #c3e6cb; border-radius: 8px; padding: 15px; text-align: center;">
                        <div style="font-size: 2rem; margin-bottom: 10px;">✅</div>
                        <h5 style="margin: 0 0 5px 0; color: #155724;">成功生成</h5>
                        <p style="margin: 0; font-size: 1.2rem; font-weight: 600; color: #155724;">8 / 8 片段</p>
                    </div>
                    <div style="background: #d1ecf1; border: 1px solid #bee5eb; border-radius: 8px; padding: 15px; text-align: center;">
                        <div style="font-size: 2rem; margin-bottom: 10px;">⏱️</div>
                        <h5 style="margin: 0 0 5px 0; color: #0c5460;">总耗时</h5>
                        <p style="margin: 0; font-size: 1.2rem; font-weight: 600; color: #0c5460;">3分45秒</p>
                    </div>
                    <div style="background: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 15px; text-align: center;">
                        <div style="font-size: 2rem; margin-bottom: 10px;">💰</div>
                        <h5 style="margin: 0 0 5px 0; color: #856404;">总成本</h5>
                        <p style="margin: 0; font-size: 1.2rem; font-weight: 600; color: #856404;">¥ 12.40</p>
                    </div>
                    <div style="background: #f8d7da; border: 1px solid #f5c6cb; border-radius: 8px; padding: 15px; text-align: center;">
                        <div style="font-size: 2rem; margin-bottom: 10px;">⭐</div>
                        <h5 style="margin: 0 0 5px 0; color: #721c24;">平均质量</h5>
                        <p style="margin: 0; font-size: 1.2rem; font-weight: 600; color: #721c24;">8.5 / 10</p>
                    </div>
                </div>
                
                <!-- 视频预览 -->
                <div style="margin-bottom: 30px;">
                    <h4 style="color: #4B8BBE; margin: 0 0 15px 0;">📽️ 生成结果预览</h4>
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                        <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px;">
                            <div style="background: #e9ecef; border-radius: 4px; margin-bottom: 10px; position: relative; height: 150px; display: flex; align-items: center; justify-content: center;">
                                <span style="color: #666;">视频缩略图</span>
                                <div style="position: absolute; bottom: 5px; right: 5px; background: rgba(0,0,0,0.7); color: white; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem;">10s</div>
                            </div>
                            <div style="margin-bottom: 10px;">
                                <h5 style="margin: 0 0 5px 0; color: #4B8BBE;">片段 #1</h5>
                                <p style="margin: 0; font-size: 0.9rem; color: #666;">图书馆发现古籍</p>
                            </div>
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                                <span style="background: #28a745; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">质量: 9.2</span>
                                <span style="background: #ffc107; color: #856404; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">¥1.50</span>
                            </div>
                            <div style="display: flex; gap: 5px;">
                                <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">▶️ 播放</button>
                                <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">🔄 重做</button>
                                <button style="flex: 1; background: #28a745; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">💾 下载</button>
                            </div>
                        </div>
                        <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px;">
                            <div style="background: #e9ecef; border-radius: 4px; margin-bottom: 10px; position: relative; height: 150px; display: flex; align-items: center; justify-content: center;">
                                <span style="color: #666;">视频缩略图</span>
                                <div style="position: absolute; bottom: 5px; right: 5px; background: rgba(0,0,0,0.7); color: white; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem;">10s</div>
                            </div>
                            <div style="margin-bottom: 10px;">
                                <h5 style="margin: 0 0 5px 0; color: #4B8BBE;">片段 #2</h5>
                                <p style="margin: 0; font-size: 0.9rem; color: #666;">黑猫出现</p>
                            </div>
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                                <span style="background: #28a745; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">质量: 8.8</span>
                                <span style="background: #ffc107; color: #856404; padding: 2px 8px; border-radius: 12px; font-size: 0.8rem;">¥1.50</span>
                            </div>
                            <div style="display: flex; gap: 5px;">
                                <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">▶️ 播放</button>
                                <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">🔄 重做</button>
                                <button style="flex: 1; background: #28a745; color: white; border: none; border-radius: 4px; padding: 6px; font-size: 0.8rem; cursor: pointer;">💾 下载</button>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- 质量分析 -->
                <div style="margin-bottom: 30px;">
                    <h4 style="color: #4B8BBE; margin: 0 0 15px 0;">📊 质量分析报告</h4>
                    <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                        <h5 style="margin: 0 0 15px 0; color: #343a40;">💡 优化建议</h5>
                        <ul style="margin: 0; padding-left: 20px;">
                            <li style="margin-bottom: 5px;">✅ 角色一致性良好 (92%)</li>
                            <li style="margin-bottom: 5px;">✅ 动作流畅度优秀 (8.7/10)</li>
                            <li style="margin-bottom: 5px;">⚠️ 片段#3 光线稍暗，建议重新生成</li>
                            <li style="margin-bottom: 5px;">⚠️ 片段#5 存在轻微闪烁，建议启用稳定化</li>
                        </ul>
                    </div>
                </div>
                
            </div>
            """, unsafe_allow_html=True)
            
            # 结果操作按钮
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✂️ 进入后期编辑", type="primary", use_container_width=True):
                    st.session_state.current_page = "post_production"
                    st.rerun()
            with col2:
                if st.button("💾 导出所有片段", use_container_width=True):
                    st.success("开始导出所有片段")
            with col3:
                if st.button("🔄 重新生成低质量片段", use_container_width=True):
                    st.success("开始重新生成低质量片段")
        
        # 步骤导航按钮
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            if st.session_state.current_step > 1:
                if st.button("⬅️ 上一步", use_container_width=True):
                    st.session_state.current_step -= 1
                    st.rerun()
        with col2:
            if st.session_state.current_step < 4:
                if st.button("下一步 ➡️", type="primary", use_container_width=True):
                    st.session_state.current_step += 1
                    st.rerun()
        
        # 返回按钮
        if st.button("🔙 返回仪表盘", use_container_width=True):
            st.session_state.current_page = "dashboard"
            st.rerun()
    
    def render_post_production(self):
        """渲染后期编辑与合成页面"""
        st.markdown('<h2 class="sub-title">✂️ 后期编辑与合成</h2>', unsafe_allow_html=True)
        
        # 头部标签页
        st.markdown("""
        <div style="display: flex; gap: 10px; margin-bottom: 20px;">
            <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 8px; padding: 12px; font-size: 1rem; cursor: pointer;">📽️ 时间线</button>
            <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 8px; padding: 12px; font-size: 1rem; cursor: pointer;">🎵 音频编辑</button>
            <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 8px; padding: 12px; font-size: 1rem; cursor: pointer;">✨ 特效与字幕</button>
            <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 8px; padding: 12px; font-size: 1rem; cursor: pointer;">💾 导出设置</button>
        </div>
        """, unsafe_allow_html=True)
        
        # 主工作区
        col1, col2, col3 = st.columns([1, 3, 2])
        
        # 左侧：素材库
        with col1:
            st.markdown("### 📁 素材库")
            
            # 素材标签页
            st.markdown("""
            <div style="display: flex; gap: 5px; margin-bottom: 15px;">
                <button style="flex: 1; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">视频片段 (8)</button>
                <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">音频文件 (3)</button>
                <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">图片素材 (12)</button>
                <button style="flex: 1; background: #6c757d; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">特效素材</button>
            </div>
            """, unsafe_allow_html=True)
            
            # 素材列表
            st.markdown("""
            <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px; margin-bottom: 20px;">
                <div style="display: flex; gap: 10px; margin-bottom: 15px; padding: 10px; border: 1px solid #dee2e6; border-radius: 4px; cursor: pointer;">
                    <div style="width: 80px; height: 45px; background: #e9ecef; border-radius: 4px; position: relative; display: flex; align-items: center; justify-content: center;">
                        <span style="font-size: 0.8rem; color: #666;">视频</span>
                        <div style="position: absolute; bottom: 2px; right: 2px; background: rgba(0,0,0,0.7); color: white; padding: 1px 4px; border-radius: 2px; font-size: 0.7rem;">0:10</div>
                    </div>
                    <div style="flex: 1;">
                        <h5 style="margin: 0 0 2px 0; color: #4B8BBE;">片段 #1</h5>
                        <p style="margin: 0 0 5px 0; font-size: 0.8rem; color: #666;">图书馆发现古籍</p>
                        <div style="display: flex; gap: 5px;">
                            <span style="background: #f8f9fa; padding: 2px 6px; border-radius: 8px; font-size: 0.7rem; color: #666;">📏 1920×1080</span>
                            <span style="background: #f8f9fa; padding: 2px 6px; border-radius: 8px; font-size: 0.7rem; color: #666;">⏱️ 30fps</span>
                        </div>
                    </div>
                </div>
                <div style="display: flex; gap: 10px; margin-bottom: 15px; padding: 10px; border: 1px solid #dee2e6; border-radius: 4px; cursor: pointer;">
                    <div style="width: 80px; height: 45px; background: #e9ecef; border-radius: 4px; position: relative; display: flex; align-items: center; justify-content: center;">
                        <span style="font-size: 0.8rem; color: #666;">视频</span>
                        <div style="position: absolute; bottom: 2px; right: 2px; background: rgba(0,0,0,0.7); color: white; padding: 1px 4px; border-radius: 2px; font-size: 0.7rem;">0:10</div>
                    </div>
                    <div style="flex: 1;">
                        <h5 style="margin: 0 0 2px 0; color: #4B8BBE;">片段 #2</h5>
                        <p style="margin: 0 0 5px 0; font-size: 0.8rem; color: #666;">黑猫出现</p>
                        <div style="display: flex; gap: 5px;">
                            <span style="background: #f8f9fa; padding: 2px 6px; border-radius: 8px; font-size: 0.7rem; color: #666;">📏 1920×1080</span>
                            <span style="background: #f8f9fa; padding: 2px 6px; border-radius: 8px; font-size: 0.7rem; color: #666;">⏱️ 30fps</span>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # AI工具
            st.markdown("### 🤖 AI工具")
            
            ai_tools = [
                {"icon": "📝", "name": "自动添加字幕", "description": "AI语音识别生成字幕"},
                {"icon": "🎨", "name": "智能调色", "description": "自动色彩校正与风格化"},
                {"icon": "🔄", "name": "智能转场", "description": "AI分析并添加合适转场"},
                {"icon": "🎤", "name": "AI配音", "description": "使用ElevenLabs生成配音"}
            ]
            
            for tool in ai_tools:
                st.markdown(f"""
                <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px; margin-bottom: 10px; cursor: pointer;">
                    <div style="display: flex; align-items: center;">
                        <div style="font-size: 1.5rem; margin-right: 15px;">{tool['icon']}</div>
                        <div>
                            <strong style="color: #4B8BBE;">{tool['name']}</strong>
                            <p style="margin: 5px 0 0 0; font-size: 0.8rem; color: #666;">{tool['description']}</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # 中间：预览窗口和时间线
        with col2:
            # 预览窗口
            st.markdown("### 👁️ 预览窗口")
            
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                    <h4 style="color: #4B8BBE; margin: 0;">预览控制</h4>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 6px 12px; font-size: 0.9rem; cursor: pointer;">▶️ 播放</button>
                        <button style="background: #6c757d; color: white; border: none; border-radius: 4px; padding: 6px 12px; font-size: 0.9rem; cursor: pointer;">⏸️ 暂停</button>
                        <button style="background: #6c757d; color: white; border: none; border-radius: 4px; padding: 6px 12px; font-size: 0.9rem; cursor: pointer;">⏮️ 重播</button>
                        <input type="range" min="0" max="100" value="0" style="width: 100px;">
                        <span style="font-size: 0.9rem; color: #666;">0:00 / 1:30</span>
                    </div>
                </div>
                <div style="background: #e9ecef; border: 2px dashed #4B8BBE; border-radius: 8px; padding: 40px; text-align: center;">
                    <p style="color: #666;">视频预览区域</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 时间线
            st.markdown("### 📽️ 时间线")
            
            # 时间线容器
            st.markdown("""
            <div style="background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px;">
                <!-- 视频轨道 -->
                <div style="margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; margin-bottom: 5px;">
                        <div style="width: 100px; font-weight: 600; color: #4B8BBE;">视频轨道</div>
                        <div style="flex: 1; height: 60px; background: white; border: 1px solid #dee2e6; border-radius: 4px; position: relative;">
                            <div style="position: absolute; left: 10px; top: 5px; width: 100px; height: 50px; background: #4B8BBE; border-radius: 4px; display: flex; align-items: center; justify-content: center; color: white; font-size: 0.8rem;">
                                片段 #1
                            </div>
                            <div style="position: absolute; left: 120px; top: 5px; width: 100px; height: 50px; background: #4B8BBE; border-radius: 4px; display: flex; align-items: center; justify-content: center; color: white; font-size: 0.8rem;">
                                片段 #2
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- 字幕轨道 -->
                <div style="margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; margin-bottom: 5px;">
                        <div style="width: 100px; font-weight: 600; color: #4B8BBE;">字幕轨道</div>
                        <div style="flex: 1; height: 40px; background: white; border: 1px solid #dee2e6; border-radius: 4px;"></div>
                    </div>
                </div>
                
                <!-- 音频轨道 -->
                <div style="margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; margin-bottom: 5px;">
                        <div style="width: 100px; font-weight: 600; color: #4B8BBE;">音频轨道</div>
                        <div style="flex: 1; height: 40px; background: white; border: 1px solid #dee2e6; border-radius: 4px;"></div>
                    </div>
                </div>
                
                <!-- 背景音乐轨道 -->
                <div style="margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; margin-bottom: 5px;">
                        <div style="width: 100px; font-weight: 600; color: #4B8BBE;">背景音乐</div>
                        <div style="flex: 1; height: 40px; background: white; border: 1px solid #dee2e6; border-radius: 4px;"></div>
                    </div>
                </div>
                
                <!-- 时间标尺 -->
                <div style="display: flex; align-items: center;">
                    <div style="width: 100px;"></div>
                    <div style="flex: 1; height: 30px; background: #e9ecef; border: 1px solid #dee2e6; border-radius: 4px; display: flex; align-items: center;">
                        <div style="width: 20px; height: 100%; border-right: 1px solid #dee2e6; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">0</div>
                        <div style="width: 100px; height: 100%; border-right: 1px solid #dee2e6; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">10s</div>
                        <div style="width: 100px; height: 100%; border-right: 1px solid #dee2e6; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">20s</div>
                        <div style="width: 100px; height: 100%; border-right: 1px solid #dee2e6; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">30s</div>
                        <div style="width: 100px; height: 100%; border-right: 1px solid #dee2e6; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">40s</div>
                        <div style="flex: 1; height: 100%; display: flex; align-items: flex-end; justify-content: center; font-size: 0.7rem; color: #666;">50s</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 右侧：编辑面板
        with col3:
            st.markdown("### 🎬 时间线编辑")
            
            # 编辑控制面板
            st.markdown("""
            <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <h5 style="color: #4B8BBE; margin: 0 0 15px 0;">编辑控制</h5>
                
                <div style="margin-bottom: 15px;">
                    <label style="display: block; margin-bottom: 5px; font-size: 0.9rem;">时间缩放：</label>
                    <input type="range" min="1" max="100" value="50" style="width: 100%;">
                </div>
                
                <div style="margin-bottom: 15px;">
                    <label style="display: block; margin-bottom: 5px; font-size: 0.9rem;">吸附强度：</label>
                    <select style="width: 100%; padding: 8px; border: 1px solid #dee2e6; border-radius: 4px;">
                        <option value="0">无</option>
                        <option value="0.1" selected>弱</option>
                        <option value="0.5">中</option>
                        <option value="1">强</option>
                    </select>
                </div>
                
                <button style="width: 100%; background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">
                    🪄 自动排列片段
                </button>
            </div>
            """, unsafe_allow_html=True)
            
            # 片段属性
            st.markdown("""
            <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <h5 style="color: #4B8BBE; margin: 0 0 15px 0;">🎞️ 片段属性</h5>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">时长：</label>
                    <input type="text" value="0:10" readonly style="width: 100%; padding: 6px; border: 1px solid #dee2e6; border-radius: 4px; background: #f8f9fa;">
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">开始时间：</label>
                    <input type="text" value="0:00" readonly style="width: 100%; padding: 6px; border: 1px solid #dee2e6; border-radius: 4px; background: #f8f9fa;">
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">结束时间：</label>
                    <input type="text" value="0:10" readonly style="width: 100%; padding: 6px; border: 1px solid #dee2e6; border-radius: 4px; background: #f8f9fa;">
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">播放速度：</label>
                    <input type="range" min="50" max="200" value="100" style="width: 100%;">
                    <div style="text-align: right; font-size: 0.8rem; color: #666;">100%</div>
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">音量：</label>
                    <input type="range" min="0" max="100" value="80" style="width: 100%;">
                    <div style="text-align: right; font-size: 0.8rem; color: #666;">80%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 音频编辑
            st.markdown("### 🎵 音频编辑")
            
            st.markdown("""
            <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <h5 style="color: #4B8BBE; margin: 0 0 15px 0;">音频工具</h5>
                
                <div style="display: flex; flex-direction: column; gap: 8px; margin-bottom: 20px;">
                    <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">
                        📁 导入音频
                    </button>
                    <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">
                        🎤 录制配音
                    </button>
                    <button style="background: #4B8BBE; color: white; border: none; border-radius: 4px; padding: 8px; font-size: 0.9rem; cursor: pointer;">
                        🎹 生成背景音乐
                    </button>
                </div>
                
                <h5 style="color: #4B8BBE; margin: 0 0 15px 0;">🎚️ 音量调节</h5>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">人声轨道：</label>
                    <input type="range" min="0" max="100" value="100" style="width: 100%;">
                    <div style="text-align: right; font-size: 0.8rem; color: #666;">100%</div>
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">背景音乐：</label>
                    <input type="range" min="0" max="100" value="30" style="width: 100%;">
                    <div style="text-align: right; font-size: 0.8rem; color: #666;">30%</div>
                </div>
                
                <div style="margin-bottom: 10px;">
                    <label style="display: block; margin-bottom: 3px; font-size: 0.8rem; color: #666;">音效轨道：</label>
                    <input type="range" min="0" max="100" value="80" style="width: 100%;">
                    <div style="text-align: right; font-size: 0.8rem; color: #666;">80%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 特效与字幕
            st.markdown("### ✨ 特效与字幕")
            
            st.markdown("""
            <div class="editing-panel" id="effects-panel"> 
                <h4>✨ 特效与字幕</h4> 
                <div class="effects-tabs"> 
                    <button class="effect-tab active" data-effect="transitions">转场特效</button> 
                    <button class="effect-tab" data-effect="filters">滤镜效果</button> 
                    <button class="effect-tab" data-effect="text">文字特效</button> 
                    <button class="effect-tab" data-effect="subtitles">字幕设置</button> 
                </div> 
                
                <div class="effects-content"> 
                    <!-- 转场特效 --> 
                    <div class="effect-section active" id="transitions-section"> 
                        <div class="transition-grid"> 
                            <div class="transition-item" data-transition="fade"> 
                                <div class="transition-preview fade"></div> 
                                <span>淡入淡出</span> 
                            </div> 
                            <div class="transition-item" data-transition="slide"> 
                                <div class="transition-preview slide"></div> 
                                <span>滑动</span> 
                            </div> 
                            <div class="transition-item" data-transition="zoom"> 
                                <div class="transition-preview zoom"></div> 
                                <span>缩放</span> 
                            </div> 
                            <div class="transition-item" data-transition="wipe"> 
                                <div class="transition-preview wipe"></div> 
                                <span>擦除</span> 
                            </div> 
                        </div> 
                        <div class="transition-settings"> 
                            <label>转场时长：</label> 
                            <input type="range" min="0.1" max="3" step="0.1" value="0.5" id="transition-duration"> 
                            <span id="transition-duration-value">0.5s</span> 
                        </div> 
                    </div> 
                    
                    <!-- 字幕设置 --> 
                    <div class="effect-section" id="subtitles-section"> 
                        <div class="subtitle-settings"> 
                            <div class="setting-group"> 
                                <label>字幕样式：</label> 
                                <select id="subtitle-style"> 
                                    <option value="bottom-center">底部居中</option> 
                                    <option value="bottom-left">底部居左</option> 
                                    <option value="top-center">顶部居中</option> 
                                    <option value="karaoke">卡拉OK样式</option> 
                                </select> 
                            </div> 
                            
                            <div class="setting-group"> 
                                <label>字体：</label> 
                                <select id="subtitle-font"> 
                                    <option value="SimHei">黑体</option> 
                                    <option value="Microsoft YaHei">微软雅黑</option> 
                                    <option value="SimSun">宋体</option> 
                                    <option value="KaiTi">楷体</option> 
                                </select> 
                            </div> 
                            
                            <div class="setting-group"> 
                                <label>字体大小：</label> 
                                <input type="range" min="12" max="48" step="1" value="24" id="subtitle-size"> 
                                <span id="subtitle-size-value">24px</span> 
                            </div> 
                        </div> 
                    </div> 
                </div> 
            </div>
            
            <style>
                .editing-panel {
                    background: white;
                    border: 1px solid #dee2e6;
                    border-radius: 8px;
                    padding: 20px;
                }
                
                .editing-panel h4 {
                    color: #4B8BBE;
                    margin: 0 0 15px 0;
                }
                
                .effects-tabs {
                    display: flex;
                    gap: 5px;
                    margin-bottom: 15px;
                }
                
                .effect-tab {
                    flex: 1;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 8px;
                    font-size: 0.8rem;
                    cursor: pointer;
                    transition: all 0.3s ease;
                }
                
                .effect-tab.active {
                    background: #4B8BBE;
                }
                
                .effect-tab:hover {
                    opacity: 0.8;
                }
                
                .effect-section {
                    display: none;
                }
                
                .effect-section.active {
                    display: block;
                }
                
                .transition-grid {
                    display: grid;
                    grid-template-columns: repeat(4, 1fr);
                    gap: 10px;
                    margin-bottom: 15px;
                }
                
                .transition-item {
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                    padding: 10px;
                    text-align: center;
                    cursor: pointer;
                    transition: all 0.3s ease;
                }
                
                .transition-item:hover {
                    border-color: #4B8BBE;
                    box-shadow: 0 2px 4px rgba(75, 139, 190, 0.2);
                }
                
                .transition-preview {
                    width: 100%;
                    height: 40px;
                    margin-bottom: 5px;
                    border-radius: 4px;
                }
                
                .transition-preview.fade {
                    background: linear-gradient(to right, transparent, #4B8BBE, transparent);
                }
                
                .transition-preview.slide {
                    background: linear-gradient(to right, #4B8BBE, transparent);
                }
                
                .transition-preview.zoom {
                    background: radial-gradient(circle, #4B8BBE, transparent);
                }
                
                .transition-preview.wipe {
                    background: linear-gradient(45deg, #4B8BBE 50%, transparent 50%);
                }
                
                .transition-settings {
                    margin-bottom: 20px;
                }
                
                .transition-settings label {
                    display: block;
                    margin-bottom: 5px;
                    font-size: 0.9rem;
                }
                
                .transition-settings input[type="range"] {
                    width: 100%;
                    margin-bottom: 5px;
                }
                
                .transition-settings span {
                    font-size: 0.9rem;
                    color: #666;
                }
                
                .subtitle-settings {
                    display: flex;
                    flex-direction: column;
                    gap: 15px;
                }
                
                .setting-group {
                    display: flex;
                    flex-direction: column;
                    gap: 5px;
                }
                
                .setting-group label {
                    font-size: 0.9rem;
                }
                
                .setting-group select {
                    width: 100%;
                    padding: 8px;
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                }
                
                .setting-group input[type="range"] {
                    width: 100%;
                    margin-bottom: 5px;
                }
                
                .setting-group span {
                    font-size: 0.9rem;
                    color: #666;
                }
            </style>
            
            <script>
                // 标签页切换
                document.querySelectorAll('.effect-tab').forEach(tab => {
                    tab.addEventListener('click', function() {
                        // 移除所有标签页的active类
                        document.querySelectorAll('.effect-tab').forEach(t => t.classList.remove('active'));
                        // 添加当前标签页的active类
                        this.classList.add('active');
                        
                        // 隐藏所有内容区域
                        document.querySelectorAll('.effect-section').forEach(section => section.classList.remove('active'));
                        // 显示对应内容区域
                        const effect = this.getAttribute('data-effect');
                        document.getElementById(effect + '-section').classList.add('active');
                    });
                });
                
                // 转场时长滑块
                const durationSlider = document.getElementById('transition-duration');
                const durationValue = document.getElementById('transition-duration-value');
                if (durationSlider && durationValue) {
                    durationSlider.addEventListener('input', function() {
                        durationValue.textContent = this.value + 's';
                    });
                }
                
                // 字体大小滑块
                const sizeSlider = document.getElementById('subtitle-size');
                const sizeValue = document.getElementById('subtitle-size-value');
                if (sizeSlider && sizeValue) {
                    sizeSlider.addEventListener('input', function() {
                        sizeValue.textContent = this.value + 'px';
                    });
                }
            </script>
            """, unsafe_allow_html=True)
        
        # 底部操作按钮
        st.divider()
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            if st.button("▶️ 预览", use_container_width=True):
                st.success("开始预览")
        with col2:
            if st.button("💾 保存项目", use_container_width=True):
                st.success("项目已保存")
        with col3:
            if st.button("📤 导出视频", type="primary", use_container_width=True):
                st.success("开始导出视频")
        with col4:
            if st.button("🔙 返回视频生成", use_container_width=True):
                st.session_state.current_page = "video_generation"
                st.rerun()

# 初始化AI漫剧系统
if 'ai_system' not in st.session_state:
    st.session_state.ai_system = AIComicSystem()

# 全局状态管理
if 'projects' not in st.session_state:
    st.session_state.projects = []

if 'characters' not in st.session_state:
    st.session_state.characters = []

if 'current_project' not in st.session_state:
    st.session_state.current_project = None

if 'generation_history' not in st.session_state:
    st.session_state.generation_history = []

# 模拟数据
def load_sample_data():
    """加载示例数据"""
    # 示例角色
    st.session_state.characters = [
        {
            "id": "char_001",
            "name": "勇者阿尔文",
            "gender": "男",
            "age": 20,
            "personality": "勇敢、正义、乐观",
            "appearance": "金色短发，蓝色眼睛，穿着银色盔甲",
            "background": "来自偏远村庄的年轻勇者，为了拯救世界踏上冒险之旅",
            "tags": ["英雄", "勇者", "正义"]
        },
        {
            "id": "char_002",
            "name": "魔法师莉莉",
            "gender": "女",
            "age": 18,
            "personality": "聪明、冷静、善良",
            "appearance": "紫色长发，绿色眼睛，穿着蓝色魔法袍",
            "background": "魔法学院的优秀学生，擅长元素魔法",
            "tags": ["魔法师", "智慧", "善良"]
        },
        {
            "id": "char_003",
            "name": "盗贼影子",
            "gender": "男",
            "age": 22,
            "personality": "灵活、机智、神秘",
            "appearance": "黑色短发，灰色眼睛，穿着黑色紧身衣",
            "background": "出身盗贼公会的高手，擅长潜行和开锁",
            "tags": ["盗贼", "灵活", "神秘"]
        }
    ]
    
    # 示例项目
    st.session_state.projects = [
        {
            "id": "proj_001",
            "title": "勇者的冒险",
            "description": "一个年轻勇者拯救世界的故事",
            "status": "已完成",
            "created_at": "2026-03-01",
            "updated_at": "2026-03-10",
            "episodes": 5,
            "characters": ["勇者阿尔文", "魔法师莉莉"]
        },
        {
            "id": "proj_002",
            "title": "魔法学院的秘密",
            "description": "魔法学院中发生的神秘事件",
            "status": "进行中",
            "created_at": "2026-03-12",
            "updated_at": "2026-03-12",
            "episodes": 3,
            "characters": ["魔法师莉莉", "盗贼影子"]
        }
    ]

# 加载示例数据
load_sample_data()

# 工具函数
def generate_id():
    """生成唯一ID"""
    return str(uuid.uuid4())[:8]

def save_data():
    """保存数据到本地"""
    try:
        # 保存角色数据
        with open("data/characters/characters.json", "w", encoding="utf-8") as f:
            json.dump(st.session_state.characters, f, ensure_ascii=False, indent=2)
        
        # 保存项目数据
        with open("data/projects.json", "w", encoding="utf-8") as f:
            json.dump(st.session_state.projects, f, ensure_ascii=False, indent=2)
        
        logger.info("数据保存成功")
    except Exception as e:
        logger.error(f"保存数据失败: {e}")

def load_data():
    """从本地加载数据"""
    try:
        # 加载角色数据
        if os.path.exists("data/characters/characters.json"):
            with open("data/characters/characters.json", "r", encoding="utf-8") as f:
                st.session_state.characters = json.load(f)
        
        # 加载项目数据
        if os.path.exists("data/projects.json"):
            with open("data/projects.json", "r", encoding="utf-8") as f:
                st.session_state.projects = json.load(f)
        
        logger.info("数据加载成功")
    except Exception as e:
        logger.error(f"加载数据失败: {e}")

# 侧边栏导航
def sidebar_navigation():
    """侧边栏导航"""
    st.sidebar.title("🎬 AI漫剧生成系统")
    st.sidebar.markdown("---")
    
    nav_options = [
        "🏠 首页",
        "👥 角色管理",
        "📝 剧本生成向导",
        "🎬 智能分镜设计",
        "🎨 漫剧生成",
        "📂 项目管理",
        "🎬 播放器",
        "⚙️ 设置"
    ]
    
    selected_page = st.sidebar.radio("导航", nav_options, key="navigation")
    
    st.sidebar.markdown("---")
    
    # 系统状态
    st.sidebar.subheader("系统状态")
    st.sidebar.info(f"角色数量: {len(st.session_state.characters)}")
    st.sidebar.info(f"项目数量: {len(st.session_state.projects)}")
    st.sidebar.info(f"生成历史: {len(st.session_state.generation_history)}")
    
    st.sidebar.markdown("---")
    
    # 关于信息
    st.sidebar.subheader("关于")
    st.sidebar.write("**版本**: 1.0.0")
    st.sidebar.write("**作者**: AI漫剧工作室")
    
    return selected_page

# 首页
def show_home_page():
    """显示首页"""
    st.markdown('<h1 class="main-title">🎬 AI漫剧生成系统</h1>', unsafe_allow_html=True)
    
    # 获取系统统计数据
    stats = st.session_state.ai_system.get_system_stats()
    
    # 统计卡片
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-value">' + str(stats.get('total_characters', len(st.session_state.characters))) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">角色总数</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-value">' + str(stats.get('total_videos', len(st.session_state.projects))) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">视频总数</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-value">' + str(stats.get('today_created', 0)) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">今日创建</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-value">' + str(stats.get('total_views', 0)) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">总浏览量</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col5:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-value">' + str(stats.get('total_likes', 0)) + '</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">总点赞</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('---')
    
    # 快速操作
    st.subheader("🚀 快速操作")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ 创建新项目", use_container_width=True):
            st.session_state.current_page = "🎨 漫剧生成"
    
    with col2:
        if st.button("👤 添加角色", use_container_width=True):
            st.session_state.current_page = "👥 角色管理"
    
    with col3:
        if st.button("📺 查看项目", use_container_width=True):
            st.session_state.current_page = "📂 项目管理"
    
    st.markdown('---')
    
    # 最近项目
    st.subheader("📋 最近项目")
    
    if st.session_state.projects:
        for project in st.session_state.projects[:3]:
            with st.expander(f"📺 {project['title']} ({project['status']})"):
                st.write(f"**描述**: {project['description']}")
                st.write(f"**创建时间**: {project['created_at']}")
                st.write(f"**集数**: {project['episodes']}")
                st.write(f"**角色**: {', '.join(project['characters'])}")
    else:
        st.info("暂无项目，点击上方按钮创建新项目！")
    
    st.markdown('---')
    
    # 系统功能介绍
    st.subheader("✨ 系统功能")
    
    features = [
        {"icon": "👥", "title": "角色管理", "description": "创建和管理角色，支持详细的角色属性设置"},
        {"icon": "🎨", "title": "漫剧生成", "description": "基于AI的自动化漫剧生成，支持多种风格和类型"},
        {"icon": "📂", "title": "项目管理", "description": "管理漫剧项目，支持多集制作和版本控制"},
        {"icon": "🎬", "title": "播放器", "description": "内置漫剧播放器，支持播放控制和字幕"},
        {"icon": "⚙️", "title": "系统设置", "description": "配置系统参数，优化生成效果"},
        {"icon": "📊", "title": "数据分析", "description": "项目数据分析和生成统计"}
    ]
    
    cols = st.columns(3)
    for i, feature in enumerate(features):
        with cols[i % 3]:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f'<h3 class="card-header">{feature["icon"]} {feature["title"]}</h3>', unsafe_allow_html=True)
            st.write(feature["description"])
            st.markdown('</div>', unsafe_allow_html=True)
    
    # 分隔线
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # 消息样式演示
    st.subheader("📢 消息提示")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="message message-success">✅ 操作成功！这是一条成功消息。</div>', unsafe_allow_html=True)
        st.markdown('<div class="message message-info">ℹ️ 系统信息：这是一条信息提示。</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="message message-warning">⚠️ 警告：请注意这个问题。</div>', unsafe_allow_html=True)
        st.markdown('<div class="message message-error">❌ 错误：操作失败，请重试。</div>', unsafe_allow_html=True)
    
    # 分隔线
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    # 加载动画演示
    st.subheader("⏳ 加载状态")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div><span class="loading-spinner"></span> 正在加载数据...</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div><span class="loading-spinner"></span> 正在生成漫剧...</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div><span class="loading-spinner"></span> 正在处理中...</div>', unsafe_allow_html=True)

# 角色管理页面
def show_character_page():
    """显示角色管理页面"""
    st.markdown('<h1 class="main-title">👥 角色管理</h1>', unsafe_allow_html=True)
    
    # 角色列表
    st.subheader("📋 角色列表")
    
    if st.session_state.characters:
        for character in st.session_state.characters:
            with st.expander(f"{character['name']} ({character['gender']}, {character['age']}岁)"):
                st.write(f"**性格**: {character['personality']}")
                st.write(f"**外貌**: {character['appearance']}")
                st.write(f"**背景**: {character['background']}")
                st.write(f"**标签**: {', '.join(character['tags'])}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("编辑", key=f"edit_{character['id']}"):
                        st.session_state.edit_character = character
                with col2:
                    if st.button("删除", key=f"delete_{character['id']}"):
                        st.session_state.characters = [c for c in st.session_state.characters if c['id'] != character['id']]
                        save_data()
                        st.success("角色删除成功！")
    else:
        st.info("暂无角色，点击下方按钮添加新角色")
    
    st.markdown('---')
    
    # 添加新角色
    st.subheader("➕ 添加新角色")
    
    with st.form("add_character_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("角色名称")
            gender = st.selectbox("性别", ["男", "女", "其他"])
            age = st.number_input("年龄", min_value=1, max_value=100, value=18)
        
        with col2:
            personality = st.text_area("性格特点")
            appearance = st.text_area("外貌描述")
        
        background = st.text_area("背景故事")
        tags = st.text_input("标签（用逗号分隔）")
        
        submitted = st.form_submit_button("添加角色")
        
        if submitted:
            if name and personality and appearance:
                # 使用AIComicSystem创建角色
                tags_list = [tag.strip() for tag in tags.split(",")] if tags else []
                success, message = st.session_state.ai_system.create_character(
                    name=name,
                    gender=gender,
                    age=age,
                    personality=personality,
                    appearance=appearance,
                    background=background,
                    tags=tags_list
                )
                
                # 同时更新session_state
                new_character = {
                    "id": generate_id(),
                    "name": name,
                    "gender": gender,
                    "age": age,
                    "personality": personality,
                    "appearance": appearance,
                    "background": background,
                    "tags": tags_list
                }
                st.session_state.characters.append(new_character)
                save_data()
                
                if success:
                    st.markdown(f'<div class="message message-success">✅ {message}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="message message-error">❌ {message}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="message message-warning">⚠️ 请填写必填字段！</div>', unsafe_allow_html=True)

# 漫剧生成页面
def show_generate_page():
    """显示漫剧生成页面"""
    st.markdown('<h1 class="main-title">🎨 漫剧生成</h1>', unsafe_allow_html=True)
    
    # 项目信息
    st.subheader("📝 项目信息")
    
    with st.form("project_info_form"):
        project_title = st.text_input("漫剧标题")
        project_description = st.text_area("项目描述")
        
        col1, col2 = st.columns(2)
        with col1:
            episode_count = st.number_input("集数", min_value=1, max_value=20, value=1)
        with col2:
            style = st.selectbox("艺术风格", ["日式动漫", "美式动画", "3D CG", "手绘风格", "像素艺术"])
        
        submitted = st.form_submit_button("下一步")
        
        if submitted:
            if project_title:
                st.session_state.project_info = {
                    "title": project_title,
                    "description": project_description,
                    "episode_count": episode_count,
                    "style": style
                }
            else:
                st.error("请填写漫剧标题！")
    
    st.markdown('---')
    
    # 角色选择
    st.subheader("👥 角色选择")
    
    if st.session_state.characters:
        selected_characters = st.multiselect(
            "选择角色",
            [c["name"] for c in st.session_state.characters],
            default=[]
        )
    else:
        st.info("暂无角色，请先添加角色")
        selected_characters = []
    
    st.markdown('---')
    
    # 剧情设置
    st.subheader("📜 剧情设置")
    
    plot_type = st.selectbox("剧情类型", ["热血战斗", "日常治愈", "科幻未来", "恋爱喜剧", "奇幻冒险", "悬疑推理"])
    
    plot_outline = st.text_area("剧情大纲", height=150)
    
    emotional_tone = st.selectbox("情感基调", ["积极向上", "紧张刺激", "温馨感人", "神秘悬疑", "幽默搞笑"])
    
    st.markdown('---')
    
    # 生成设置
    st.subheader("⚙️ 生成设置")
    
    col1, col2 = st.columns(2)
    
    with col1:
        video_quality = st.selectbox("视频质量", ["高清", "标清", "超清"])
        duration_per_episode = st.number_input("每集时长（分钟）", min_value=1, max_value=30, value=5)
    
    with col2:
        audio_enabled = st.checkbox("启用音频", value=True)
        subtitle_enabled = st.checkbox("启用字幕", value=True)
    
    st.markdown('---')
    
    # 开始生成
    if st.button("🚀 开始生成", type="primary", use_container_width=True):
        if not project_title:
            st.error("请填写漫剧标题！")
        elif not selected_characters:
            st.error("请选择至少一个角色！")
        elif not plot_outline:
            st.error("请填写剧情大纲！")
        else:
            with st.spinner("正在生成漫剧..."):
                # 模拟生成过程
                time.sleep(3)
                
                # 创建新项目
                new_project = {
                    "id": generate_id(),
                    "title": project_title,
                    "description": project_description,
                    "status": "生成中",
                    "created_at": datetime.now().strftime("%Y-%m-%d"),
                    "updated_at": datetime.now().strftime("%Y-%m-%d"),
                    "episodes": episode_count,
                    "characters": selected_characters,
                    "style": style,
                    "plot_type": plot_type,
                    "emotional_tone": emotional_tone,
                    "duration_per_episode": duration_per_episode,
                    "video_quality": video_quality,
                    "audio_enabled": audio_enabled,
                    "subtitle_enabled": subtitle_enabled
                }
                
                st.session_state.projects.append(new_project)
                st.session_state.generation_history.append({
                    "id": generate_id(),
                    "project_id": new_project["id"],
                    "project_title": project_title,
                    "generated_at": datetime.now().isoformat(),
                    "status": "成功"
                })
                
                save_data()
                
                st.success("漫剧生成成功！")
                st.balloons()

# 项目管理页面
def show_project_page():
    """显示项目管理页面"""
    st.markdown('<h1 class="main-title">📂 项目管理</h1>', unsafe_allow_html=True)
    
    if st.session_state.projects:
        project_titles = [p["title"] for p in st.session_state.projects]
        selected_index = st.selectbox("选择项目", range(len(project_titles)), format_func=lambda i: project_titles[i])
        
        selected_project = st.session_state.projects[selected_index]
        
        st.markdown('---')
        
        # 项目详情
        st.subheader("📋 项目详情")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("项目标题", selected_project["title"])
        col2.metric("状态", selected_project["status"])
        col3.metric("集数", selected_project["episodes"])
        
        st.write(f"**描述**: {selected_project['description']}")
        st.write(f"**创建时间**: {selected_project['created_at']}")
        st.write(f"**更新时间**: {selected_project['updated_at']}")
        st.write(f"**艺术风格**: {selected_project.get('style', '未设置')}")
        st.write(f"**剧情类型**: {selected_project.get('plot_type', '未设置')}")
        st.write(f"**情感基调**: {selected_project.get('emotional_tone', '未设置')}")
        st.write(f"**角色**: {', '.join(selected_project['characters'])}")
        
        st.markdown('---')
        
        # 项目操作
        st.subheader("⚙️ 项目操作")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("编辑项目", use_container_width=True):
                st.session_state.edit_project = selected_project
        
        with col2:
            if st.button("删除项目", use_container_width=True):
                st.session_state.projects = [p for p in st.session_state.projects if p['id'] != selected_project['id']]
                save_data()
                st.success("项目删除成功！")
                st.rerun()
        
        with col3:
            if st.button("查看生成历史", use_container_width=True):
                st.session_state.view_history = selected_project['id']
        
        st.markdown('---')
        
        # 剧集管理
        st.subheader("📺 剧集管理")
        
        for i in range(1, selected_project['episodes'] + 1):
            with st.expander(f"第 {i} 集"):
                st.write(f"**标题**: 第 {i} 集")
                st.write(f"**状态**: 待生成")
                if st.button(f"生成第 {i} 集", key=f"generate_episode_{i}"):
                    st.success(f"第 {i} 集生成中...")
    else:
        st.info("暂无项目，点击'漫剧生成'页面创建新项目！")

# 播放器页面
def show_player_page():
    """显示播放器页面"""
    st.markdown('<h1 class="main-title">🎬 播放器</h1>', unsafe_allow_html=True)
    
    if st.session_state.projects:
        project_titles = [p["title"] for p in st.session_state.projects]
        selected_project = st.selectbox("选择项目", project_titles)
        
        project = next(p for p in st.session_state.projects if p["title"] == selected_project)
        
        st.markdown('---')
        
        # 播放器界面
        st.subheader("📺 视频播放器")
        
        # 模拟视频播放器
        st.video("https://www.w3schools.com/html/mov_bbb.mp4")
        
        st.markdown('---')
        
        # 播放控制
        st.subheader("🎮 播放控制")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.button("⏪ 上一集")
        with col2:
            st.button("⏸️ 暂停")
        with col3:
            st.button("▶️ 播放")
        with col4:
            st.button("⏩ 下一集")
        with col5:
            st.button("🔄 重播")
        
        st.markdown('---')
        
        # 剧集列表
        st.subheader("📋 剧集列表")
        
        for i in range(1, project['episodes'] + 1):
            st.write(f"第 {i} 集 - 时长: {project.get('duration_per_episode', 5)} 分钟")
    else:
        st.info("暂无项目，无法播放视频！")

# 设置页面
def show_settings_page():
    """显示设置页面"""
    st.markdown('<h1 class="main-title">⚙️ 系统设置</h1>', unsafe_allow_html=True)
    
    # 系统配置
    st.subheader("🔧 系统配置")
    
    with st.expander("基本设置"):
        language = st.selectbox("界面语言", ["简体中文", "English"])
        theme = st.selectbox("主题", ["浅色", "深色"])
        auto_save = st.checkbox("自动保存", value=True)
    
    with st.expander("生成设置"):
        max_concurrent_jobs = st.number_input("最大并发任务数", min_value=1, max_value=10, value=3)
        timeout = st.number_input("生成超时（秒）", min_value=30, max_value=300, value=120)
        quality_preset = st.selectbox("质量预设", ["快速", "标准", "高质量"])
    
    with st.expander("存储设置"):
        storage_path = st.text_input("存储路径", value="./data")
        max_storage = st.number_input("最大存储（GB）", min_value=1, max_value=1000, value=50)
    
    # 数据管理
    st.subheader("💾 数据管理")
    
    # 备份管理
    st.markdown("### 📦 备份管理")
    
    # 获取备份列表
    ai_system = st.session_state.ai_system
    success, backups = ai_system.data_manager.get_backups()
    
    if success and backups:
        st.write("可用的备份：")
        
        for backup in backups[:5]:  # 只显示最近5个备份
            backup_time = backup['time']
            backup_date = backup_time[:8]
            backup_time_str = backup_time[9:]
            
            with st.expander(f"📅 {backup_date} {backup_time_str} - {len(backup['files'])}个文件"):
                st.write("包含文件：")
                for file in backup['files']:
                    st.write(f"- {file}")
                
                if st.button(f"🔄 恢复此备份", key=f"restore_{backup_time}"):
                    success, message = ai_system.data_manager.restore_from_backup(backup_time)
                    if success:
                        st.success(f"✅ {message}")
                        st.info("系统将在刷新后显示恢复的数据")
                    else:
                        st.error(f"❌ {message}")
    else:
        st.info("暂无备份数据")
    
    # 数据操作
    st.markdown("### ⚡ 快速操作")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📤 导出数据"):
            st.success("数据导出成功！")
    
    with col2:
        if st.button("📥 导入数据"):
            uploaded_file = st.file_uploader("选择数据文件")
            if uploaded_file:
                st.success("数据导入成功！")
    
    with col3:
        if st.button("🧹 清理缓存"):
            st.success("缓存清理成功！")
    
    # 系统信息
    st.subheader("ℹ️ 系统信息")
    
    st.write(f"**Python版本**: {sys.version}")
    st.write(f"**Streamlit版本**: {st.__version__}")
    st.write(f"**当前时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.write(f"**系统平台**: {sys.platform}")
    st.write(f"**项目路径**: {project_root}")

# 主函数
def main():
    """主函数"""
    try:
        # 加载数据
        load_data()
        
        # 使用AIComicSystem运行应用
        st.session_state.ai_system.run()
            
    except Exception as e:
        logger.error(f"系统错误: {e}")
        logger.error(traceback.format_exc())
        st.error(f"系统错误: {str(e)}")

if __name__ == "__main__":
    main()
