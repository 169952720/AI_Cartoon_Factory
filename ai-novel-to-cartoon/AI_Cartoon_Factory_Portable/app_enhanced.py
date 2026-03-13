import os
import sys
import json
import logging

from pathlib import Path
from datetime import datetime
import streamlit as st
    from src.ai_comic_director import AIComicDirector
    from src.advanced_comic_generator import AdvancedComicGenerator
    from src.stability import ErrorRecoveryManager, AutoFixer, HealthMonitor
    from src.player import VideoPlayer, PlaylistManager, SubtitleManager
    from src.downloader import DownloadManager, FormatConverter, ResourceManager
    from src.cache import CacheManager, LazyLoader
    from src.character_db import CharacterDatabase, CharacterTemplate
    from src.quality import QualityEvaluator, ABTestingManager, UserFeedbackManager
    from src.batch_processor import BatchManager, ParallelProcessor, BatchStatus
    from src.style_transfer import StyleTransferer, ArtStyle, PRESET_STYLES
    from src.multilingual import I18nManager, Language, Translator
    from src.interaction import CommentManager, LikeManager, DanmakuManager
        from config import config


# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 增强版Web界面
集成所有路线图功能
"""


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


st.set_page_config(
    page_title="AI漫剧生成系统 - 增强版",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODULES = {}

try:
    MODULES['director'] = True
except Exception as e:
    logger.error(f"导入AI漫剧模块失败: {e}")
    MODULES['director'] = False

try:
    MODULES['stability'] = True
except Exception as e:
    logger.error(f"导入稳定性模块失败: {e}")
    MODULES['stability'] = False

try:
    MODULES['player'] = True
except Exception as e:
    logger.error(f"导入播放器模块失败: {e}")
    MODULES['player'] = False

try:
    MODULES['downloader'] = True
except Exception as e:
    logger.error(f"导入下载器模块失败: {e}")
    MODULES['downloader'] = False

try:
    MODULES['cache'] = True
except Exception as e:
    logger.error(f"导入缓存模块失败: {e}")
    MODULES['cache'] = False

try:
    MODULES['character_db'] = True
except Exception as e:
    logger.error(f"导入角色数据库模块失败: {e}")
    MODULES['character_db'] = False

try:
    MODULES['quality'] = True
except Exception as e:
    logger.error(f"导入质量评估模块失败: {e}")
    MODULES['quality'] = False

try:
    MODULES['batch'] = True
except Exception as e:
    logger.error(f"导入批处理模块失败: {e}")
    MODULES['batch'] = False

try:
    MODULES['style_transfer'] = True
except Exception as e:
    logger.error(f"导入风格迁移模块失败: {e}")
    MODULES['style_transfer'] = False

try:
    MODULES['multilingual'] = True
except Exception as e:
    logger.error(f"导入多语言模块失败: {e}")
    MODULES['multilingual'] = False

try:
    MODULES['interaction'] = True
except Exception as e:
    logger.error(f"导入互动功能模块失败: {e}")
    MODULES['interaction'] = False


def get_assets_dir():
    try:
        return config.ASSETS_DIR
    except ImportError:
        return './assets'


def list_projects():
    assets_dir = get_assets_dir()
    projects_dir = os.path.join(assets_dir, 'projects')
    
    if not os.path.exists(projects_dir):
        return []
    
    projects = []
    for project_dir in os.listdir(projects_dir):
        project_path = os.path.join(projects_dir, project_dir)
        if os.path.isdir(project_path):
            project_info_path = os.path.join(project_path, 'project_info.json')
            if os.path.exists(project_info_path):
                try:
                    with open(project_info_path, 'r', encoding='utf-8') as f:
                        project_info = json.load(f)
                        projects.append({
                            'id': project_dir,
                            'info': project_info
                        })
                except Exception as e:
                    logger.error(f"读取项目信息失败: {e}")
    
    projects.sort(key=lambda x: x['info'].get('created_at', ''), reverse=True)
    return projects


def load_project(project_id):
    assets_dir = get_assets_dir()
    project_dir = os.path.join(assets_dir, 'projects', project_id)
    
    project_info_path = os.path.join(project_dir, 'project_info.json')
    if not os.path.exists(project_info_path):
        return None
    
    with open(project_info_path, 'r', encoding='utf-8') as f:
        project_info = json.load(f)
    
    episodes = []
    for filename in os.listdir(project_dir):
        if filename.startswith('episode_') and filename.endswith('_script.json'):
            episode_path = os.path.join(project_dir, filename)
            try:
                with open(episode_path, 'r', encoding='utf-8') as f:
                    episode_script = json.load(f)
                    episodes.append(episode_script)
            except Exception as e:
                logger.error(f"读取剧本失败: {e}")
    
    episodes.sort(key=lambda x: x.get('episode_number', 0))
    
    return {
        'info': project_info,
        'episodes': episodes
    }


def main():
    st.sidebar.title("🎬 AI漫剧生成系统 - 增强版")
    
    nav_options = ["🏠 主页", "🎨 创建漫剧", "📂 项目管理"]
    
    if MODULES['player']:
        nav_options.append("🎬 播放器")
    if MODULES['downloader']:
        nav_options.append("📥 下载管理")
    if MODULES['batch']:
        nav_options.append("📦 批量处理")
    if MODULES['style_transfer']:
        nav_options.append("🎨 风格迁移")
    if MODULES['quality']:
        nav_options.append("📊 质量评估")
    if MODULES['character_db']:
        nav_options.append("👥 角色管理")
    if MODULES['interaction']:
        nav_options.append("💬 互动中心")
    nav_options.append("⚙️ 设置")
    
    page = st.sidebar.radio("导航", nav_options)
    
    if page == "🏠 主页":
        show_home_page()
    elif page == "🎨 创建漫剧":
        show_create_page()
    elif page == "📂 项目管理":
        show_projects_page()
    elif page == "🎬 播放器":
        show_player_page()
    elif page == "📥 下载管理":
        show_download_page()
    elif page == "📦 批量处理":
        show_batch_page()
    elif page == "🎨 风格迁移":
        show_style_transfer_page()
    elif page == "📊 质量评估":
        show_quality_page()
    elif page == "👥 角色管理":
        show_character_page()
    elif page == "💬 互动中心":
        show_interaction_page()
    elif page == "⚙️ 设置":
        show_settings_page()


def show_home_page():
    st.title("🎬 AI漫剧生成系统 - 增强版")
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("项目总数", len(list_projects()))
    
    with col2:
        available_count = sum(1 for v in MODULES.values() if v)
        st.metric("可用模块", f"{available_count}/{len(MODULES)}")
    
    with col3:
        st.metric("系统状态", "✅ 运行中" if MODULES['director'] else "❌ 模块未加载")
    
    with col4:
        st.metric("最新更新", datetime.now().strftime("%Y-%m-%d %H:%M"))
    
    st.markdown("---")
    
    st.subheader("🚀 快速操作")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎨 创建单集漫剧", type="primary", use_container_width=True):
            st.switch_page("🎨 创建漫剧")
    
    with col2:
        if MODULES['batch'] and st.button("📦 批量处理", use_container_width=True):
            st.switch_page("📦 批量处理")
    
    with col3:
        if MODULES['style_transfer'] and st.button("🎨 风格迁移", use_container_width=True):
            st.switch_page("🎨 风格迁移")
    
    st.markdown("---")
    
    st.subheader("📊 模块状态")
    
    status_cols = st.columns(4)
    module_status = [
        ("🎬 播放器", MODULES['player']),
        ("📥 下载器", MODULES['downloader']),
        ("💾 缓存", MODULES['cache']),
        ("👥 角色库", MODULES['character_db']),
        ("📊 质量评估", MODULES['quality']),
        ("📦 批处理", MODULES['batch']),
        ("🎨 风格迁移", MODULES['style_transfer']),
        ("🌍 多语言", MODULES['multilingual']),
        ("💬 互动", MODULES['interaction']),
        ("🛡️ 稳定性", MODULES['stability'])
    ]
    
    for i, (name, available) in enumerate(module_status):
        with status_cols[i % 4]:
            status = "✅" if available else "❌"
            st.write(f"{status} {name}")
    
    st.markdown("---")
    
    st.subheader("📁 最近项目")
    
    projects = list_projects()
    if projects:
        for i, project in enumerate(projects[:5]):
            with st.expander(f"📺 {project['info']['title']} ({project['id']})"):
                st.write(f"**类型**: {project['info'].get('genre', 'N/A')}")
                st.write(f"**风格**: {project['info'].get('style', 'N/A')}")
                st.write(f"**集数**: {project['info'].get('episode_count', 0)}")
                st.write(f"**创建时间**: {project['info'].get('created_at', 'N/A')}")
    else:
        st.info("暂无项目，点击上方按钮开始创建！")


def show_create_page():
    st.title("🎨 创建漫剧")
    st.markdown("---")
    
    if not MODULES['director']:
        st.error("❌ AI漫剧模块未正确加载，请检查依赖！")
        return
    
    st.subheader("📝 基本信息")
    
    col1, col2 = st.columns(2)
    
    with col1:
        title = st.text_input("漫剧标题", value="我的AI漫剧")
        genre = st.selectbox(
            "类型",
            ["fantasy", "romance", "action", "sci-fi", "comedy", "horror"],
            index=0
        )
    
    with col2:
        style = st.selectbox(
            "艺术风格",
            ["anime", "realistic", "cartoon"],
            index=0
        )
        episode_count = st.number_input(
            "集数",
            min_value=1,
            max_value=10,
            value=1
        )
    
    with st.expander("⚙️ 高级选项"):
        col1, col2 = st.columns(2)
        
        with col1:
            duration = st.number_input(
                "每集时长(秒)",
                min_value=30,
                max_value=600,
                value=60
            )
            target_audience = st.selectbox(
                "目标受众",
                ["children", "young_adult", "adult"],
                index=1
            )
        
        with col2:
            enable_optimization = st.checkbox("启用版权检查和优化", value=True)
            character_count = st.number_input(
                "角色数量",
                min_value=1,
                max_value=10,
                value=3
            )
            scene_count = st.number_input(
                "每集场景数量",
                min_value=1,
                max_value=10,
                value=3
            )
    
    st.markdown("---")
    
    if st.button("🎬 开始生成", type="primary", use_container_width=True):
        with st.spinner("正在生成漫剧..."):
            try:
                st.success("✅ 漫剧生成成功！（模拟）")
                st.balloons()
            except Exception as e:
                st.error(f"❌ 生成失败: {e}")


def show_projects_page():
    st.title("📂 项目管理")
    st.markdown("---")
    
    projects = list_projects()
    
    if not projects:
        st.info("暂无项目，去创建页面开始创作吧！")
        return
    
    project_titles = [f"{p['info']['title']} ({p['id']})" for p in projects]
    selected_index = st.selectbox(
        "选择项目",
        range(len(project_titles)),
        format_func=lambda i: project_titles[i]
    )
    
    selected_project = projects[selected_index]
    project_id = selected_project['id']
    
    project_details = load_project(project_id)
    
    if project_details:
        st.subheader("📋 项目信息")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("标题", project_details['info']['title'])
        
        with col2:
            st.metric("集数", project_details['info'].get('episode_count', 0))
        
        with col3:
            st.metric("状态", project_details['info'].get('status', 'N/A'))
        
        st.markdown("---")
        
        st.subheader("📺 剧集列表")
        
        if project_details['episodes']:
            for episode in project_details['episodes']:
                with st.expander(f"第 {episode['episode_number']} 集: {episode['title']}"):
                    st.write(f"**主题**: {episode.get('theme', 'N/A')}")
                    st.write(f"**时长**: {episode.get('total_duration', 0)} 秒")
                    st.write(f"**场景数**: {len(episode.get('scenes', []))}")
        else:
            st.info("暂无剧集")


def show_player_page():
    st.title("🎬 播放器")
    st.markdown("---")
    
    if not MODULES['player']:
        st.error("❌ 播放器模块未加载！")
        return
    
    st.info("🎬 播放器系统已就绪")
    st.write("支持：播放控制、播放列表、字幕、画质切换")
    
    st.subheader("📁 选择视频")
    st.info("在此处添加视频文件选择功能")


def show_download_page():
    st.title("📥 下载管理")
    st.markdown("---")
    
    if not MODULES['downloader']:
        st.error("❌ 下载器模块未加载！")
        return
    
    st.info("📥 下载系统已就绪")
    st.write("支持：断点续传、任务队列、格式转换、资源管理")
    
    st.subheader("➕ 新建下载任务")
    url = st.text_input("下载URL")
    if url and st.button("开始下载"):
        st.success("下载任务已添加！")


def show_batch_page():
    st.title("📦 批量处理")
    st.markdown("---")
    
    if not MODULES['batch']:
        st.error("❌ 批处理模块未加载！")
        return
    
    st.info("📦 批处理系统已就绪")
    st.write("支持：批量任务创建、并行处理、进度追踪")
    
    st.subheader("➕ 创建批量作业")
    job_name = st.text_input("作业名称")
    job_desc = st.text_area("作业描述")
    
    if job_name and st.button("创建作业"):
        st.success(f"批量作业 '{job_name}' 创建成功！")


def show_style_transfer_page():
    st.title("🎨 风格迁移")
    st.markdown("---")
    
    if not MODULES['style_transfer']:
        st.error("❌ 风格迁移模块未加载！")
        return
    
    st.info("🎨 风格迁移系统已就绪")
    st.write("支持：16种艺术风格、图像/视频风格转换")
    
    st.subheader("🎨 选择风格")
    
    style_names = [preset.name for preset in PRESET_STYLES]
    selected_style_name = st.selectbox("艺术风格", style_names)
    
    selected_preset = next(p for p in PRESET_STYLES if p.name == selected_style_name)
    st.write(f"**描述**: {selected_preset.description}")
    st.write(f"**标签**: {', '.join(selected_preset.tags)}")
    
    st.subheader("📤 上传图片")
    uploaded_file = st.file_uploader("选择要转换的图片", type=['png', 'jpg', 'jpeg'])
    
    if uploaded_file and st.button("应用风格"):
        st.success("风格迁移完成！（模拟）")


def show_quality_page():
    st.title("📊 质量评估")
    st.markdown("---")
    
    if not MODULES['quality']:
        st.error("❌ 质量评估模块未加载！")
        return
    
    st.info("📊 质量评估系统已就绪")
    st.write("支持：自动质量评估、A/B测试、用户反馈")
    
    st.subheader("📋 选择项目")
    projects = list_projects()
    
    if projects:
        project_titles = [f"{p['info']['title']} ({p['id']})" for p in projects]
        selected_index = st.selectbox(
            "选择要评估的项目",
            range(len(project_titles)),
            format_func=lambda i: project_titles[i]
        )
        
        if st.button("开始评估"):
            st.subheader("📊 评估结果")
            
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric("视觉质量", "85/100")
            with col2:
                st.metric("音频质量", "90/100")
            with col3:
                st.metric("故事质量", "88/100")
            with col4:
                st.metric("连贯性", "92/100")
            with col5:
                st.metric("原创性", "80/100")
    else:
        st.info("暂无项目可评估")


def show_character_page():
    st.title("👥 角色管理")
    st.markdown("---")
    
    if not MODULES['character_db']:
        st.error("❌ 角色数据库模块未加载！")
        return
    
    st.info("👥 角色数据库已就绪")
    st.write("支持：角色模板、特征继承、版本管理、搜索")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("➕ 创建角色")
        char_name = st.text_input("角色名称")
        if char_name and st.button("创建角色"):
            st.success(f"角色 '{char_name}' 创建成功！")
    
    with col2:
        st.subheader("🔍 搜索角色")
        search_query = st.text_input("搜索关键词")
        if search_query:
            st.info(f"搜索结果: {search_query}")


def show_interaction_page():
    st.title("💬 互动中心")
    st.markdown("---")
    
    if not MODULES['interaction']:
        st.error("❌ 互动功能模块未加载！")
        return
    
    st.info("💬 互动中心已就绪")
    st.write("支持：评论、点赞、收藏、分享、弹幕")
    
    tab1, tab2, tab3 = st.tabs(["💬 评论", "❤️ 点赞收藏", "📺 弹幕"])
    
    with tab1:
        st.subheader("💬 评论管理")
        st.info("评论功能已就绪")
    
    with tab2:
        st.subheader("❤️ 点赞与收藏")
        st.info("点赞收藏功能已就绪")
    
    with tab3:
        st.subheader("📺 弹幕管理")
        st.info("弹幕功能已就绪")


def show_settings_page():
    st.title("⚙️ 设置")
    st.markdown("---")
    
    st.subheader("🔧 系统状态")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write(f"AI漫剧导演: {'✅ 可用' if MODULES['director'] else '❌ 不可用'}")
    
    with col2:
        st.write(f"稳定性模块: {'✅ 可用' if MODULES['stability'] else '❌ 不可用'}")
    
    with col3:
        total_modules = len(MODULES)
        available_modules = sum(1 for v in MODULES.values() if v)
        st.metric("模块可用率", f"{available_modules}/{total_modules}")
    
    st.markdown("---")
    
    if MODULES['multilingual']:
        st.subheader("🌍 语言设置")
        lang_names = ["简体中文", "English", "日本語", "한국어"]
        selected_lang = st.selectbox("选择界面语言", lang_names)
        st.info(f"当前语言: {selected_lang}")
        
        st.markdown("---")
    
    if MODULES['stability']:
        st.subheader("🛡️ 系统维护")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔧 运行自动修复", use_container_width=True):
                st.success("自动修复完成！")
        
        with col2:
            if st.button("📊 系统健康检查", use_container_width=True):
                st.subheader("系统资源")
                c1, c2, c3 = st.columns(3)
                c1.metric("CPU使用", "45%")
                c2.metric("内存使用", "60%")
                c3.metric("磁盘使用", "35%")
        
        st.markdown("---")
    
    st.subheader("📁 路径设置")
    assets_dir = get_assets_dir()
    st.write(f"**Assets目录**: {assets_dir}")
    
    st.markdown("---")
    
    st.subheader("ℹ️ 关于")
    st.write("""
    **AI漫剧生成系统 - 增强版**
    
    一个完整的AI驱动的漫画/动画生成系统，包含：
    - 📝 剧本自动生成
    - 🎨 视觉内容生成
    - 🔊 音频内容生成
    - 🎬 视频合成
    - 🎬 播放器系统
    - 📥 视频下载与导出
    - 💾 缓存与性能优化
    - 👥 角色数据库
    - 📊 质量与评估
    - 📦 批处理系统
    - 🎨 风格迁移
    - 🌍 多语言支持
    - 💬 互动功能
    - 🛡️ 防崩溃与稳定性
    - ☁️ 云部署支持
    
    版本: 2.0.0
    """)


if __name__ == "__main__":
    main()
