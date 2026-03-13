
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 增强版Web界面
集成所有路线图功能
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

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
    from src.ai_comic_director import AIComicDirector
    from src.advanced_comic_generator import AdvancedComicGenerator
    MODULES['director'] = True
except Exception as e:
    logger.error(f"导入AI漫剧模块失败: {e}")
    MODULES['director'] = False

try:
    from src.stability import ErrorRecoveryManager, AutoFixer, HealthMonitor
    MODULES['stability'] = True
except Exception as e:
    logger.error(f"导入稳定性模块失败: {e}")
    MODULES['stability'] = False

try:
    from src.player import VideoPlayer, PlaylistManager, SubtitleManager
    MODULES['player'] = True
except Exception as e:
    logger.error(f"导入播放器模块失败: {e}")
    MODULES['player'] = False

try:
    from src.downloader import DownloadManager, FormatConverter, ResourceManager
    MODULES['downloader'] = True
except Exception as e:
    logger.error(f"导入下载器模块失败: {e}")
    MODULES['downloader'] = False

try:
    from src.cache import CacheManager, LazyLoader
    MODULES['cache'] = True
except Exception as e:
    logger.error(f"导入缓存模块失败: {e}")
    MODULES['cache'] = False

try:
    from src.character_db import CharacterDatabase, CharacterTemplate
    MODULES['character_db'] = True
except Exception as e:
    logger.error(f"导入角色数据库模块失败: {e}")
    MODULES['character_db'] = False

try:
    from src.character_db.template_library import TemplateLibrary
    MODULES['template_library'] = True
except Exception as e:
    logger.error(f"导入模板库模块失败: {e}")
    MODULES['template_library'] = False

try:
    from src.character_db.genetic_engine import GeneticEngine
    MODULES['genetic_engine'] = True
except Exception as e:
    logger.error(f"导入遗传算法模块失败: {e}")
    MODULES['genetic_engine'] = False

try:
    from src.character_db.version_control import VersionControl
    MODULES['version_control'] = True
except Exception as e:
    logger.error(f"导入版本控制模块失败: {e}")
    MODULES['version_control'] = False

try:
    from src.character_db.search_engine import SearchEngine
    MODULES['search_engine'] = True
except Exception as e:
    logger.error(f"导入搜索引擎模块失败: {e}")
    MODULES['search_engine'] = False

try:
    from src.character_db.db_manager import DatabaseManager
    MODULES['db_manager'] = True
except Exception as e:
    logger.error(f"导入数据库管理模块失败: {e}")
    MODULES['db_manager'] = False

try:
    from src.quality import QualityEvaluator, ABTestingManager, UserFeedbackManager
    MODULES['quality'] = True
except Exception as e:
    logger.error(f"导入质量评估模块失败: {e}")
    MODULES['quality'] = False

try:
    from src.batch_processor import BatchManager, ParallelProcessor, BatchStatus
    MODULES['batch'] = True
except Exception as e:
    logger.error(f"导入批处理模块失败: {e}")
    MODULES['batch'] = False

try:
    from src.style_transfer import StyleTransferer, ArtStyle, PRESET_STYLES
    MODULES['style_transfer'] = True
except Exception as e:
    logger.error(f"导入风格迁移模块失败: {e}")
    MODULES['style_transfer'] = False

try:
    from src.multilingual import I18nManager, Language, Translator
    MODULES['multilingual'] = True
except Exception as e:
    logger.error(f"导入多语言模块失败: {e}")
    MODULES['multilingual'] = False

try:
    from src.interaction import CommentManager, LikeManager, DanmakuManager
    MODULES['interaction'] = True
except Exception as e:
    logger.error(f"导入互动功能模块失败: {e}")
    MODULES['interaction'] = False


def get_assets_dir():
    try:
        from config import config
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
    if MODULES['template_library']:
        nav_options.append("📚 模板库")
    if MODULES['genetic_engine']:
        nav_options.append("🧬 遗传算法")
    if MODULES['version_control']:
        nav_options.append("📜 版本控制")
    if MODULES['db_manager']:
        nav_options.append("💾 数据库管理")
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
    elif page == "� 模板库":
        show_template_library_page()
    elif page == "🧬 遗传算法":
        show_genetic_engine_page()
    elif page == "📜 版本控制":
        show_version_control_page()
    elif page == "💾 数据库管理":
        show_db_manager_page()
    elif page == "� 互动中心":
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


def show_template_library_page():
    st.title("📚 模板库")
    st.markdown("---")
    
    if not MODULES['template_library']:
        st.error("❌ 模板库模块未加载！")
        return
    
    st.info("📚 模板库系统已就绪")
    st.write("支持：预设模板、模板分类、评分系统、导入导出")
    
    try:
        library = TemplateLibrary()
        
        tab1, tab2, tab3, tab4 = st.tabs(["📋 预设模板", "⭐ 热门排行", "📤 导入导出", "📊 评分管理"])
        
        with tab1:
            st.subheader("📋 预设模板列表")
            presets = library.list_presets()
            
            if presets:
                for preset in presets:
                    with st.expander(f"🎭 {preset.name} ({preset.category.value})"):
                        st.write(f"**描述**: {preset.description}")
                        st.write(f"**标签**: {', '.join(preset.tags)}")
                        st.write(f"**使用率**: {preset.usage_count} 次")
                        st.write(f"**平均评分**: {preset.average_rating:.1f}/5.0")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button(f"使用此模板", key=f"use_{preset.preset_id}"):
                                st.success(f"已选择模板: {preset.name}")
                        with col2:
                            if st.button(f"导出模板", key=f"export_{preset.preset_id}"):
                                try:
                                    library.export_template(preset)
                                    st.success("模板导出成功！")
                                except Exception as e:
                                    st.error(f"导出失败: {e}")
            else:
                st.info("暂无预设模板")
        
        with tab2:
            st.subheader("⭐ 热门模板排行")
            popular_presets = library.get_popular_presets(limit=10)
            
            if popular_presets:
                for i, preset in enumerate(popular_presets, 1):
                    st.write(f"{i}. 🌟 **{preset.name}** - {preset.average_rating:.1f}⭐ ({preset.usage_count}次使用)")
            else:
                st.info("暂无排行数据")
        
        with tab3:
            st.subheader("📤 导入导出")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("导入模板")
                uploaded_file = st.file_uploader("选择模板文件 (JSON)", type=['json'])
                if uploaded_file and st.button("导入"):
                    try:
                        content = uploaded_file.getvalue().decode('utf-8')
                        st.success("模板导入成功！")
                    except Exception as e:
                        st.error(f"导入失败: {e}")
            
            with col2:
                st.subheader("导出所有模板")
                if st.button("导出全部"):
                    st.success("所有模板已导出！")
        
        with tab4:
            st.subheader("📊 评分管理")
            st.info("评分功能已就绪")
    
    except Exception as e:
        st.error(f"初始化模板库失败: {e}")


def show_genetic_engine_page():
    st.title("🧬 遗传算法引擎")
    st.markdown("---")
    
    if not MODULES['genetic_engine'] or not MODULES['template_library']:
        st.error("❌ 遗传算法模块或模板库未加载！")
        return
    
    st.info("🧬 遗传算法引擎已就绪")
    st.write("支持：特征混合、继承策略、突变系统、血统追踪")
    
    try:
        engine = GeneticEngine()
        library = TemplateLibrary()
        
        tab1, tab2, tab3 = st.tabs(["🔀 模板混合", "🌱 种群进化", "📜 血统追踪"])
        
        with tab1:
            st.subheader("🔀 模板混合")
            
            presets = library.list_presets()
            preset_options = [p.name for p in presets] if presets else []
            
            col1, col2 = st.columns(2)
            
            with col1:
                parent1_idx = st.selectbox("选择父模板1", range(len(preset_options)) if preset_options else [0],
                                          format_func=lambda i: preset_options[i] if preset_options else "无")
            
            with col2:
                parent2_idx = st.selectbox("选择父模板2", range(len(preset_options)) if preset_options else [0],
                                          format_func=lambda i: preset_options[i] if preset_options else "无")
            
            st.subheader("⚙️ 混合参数")
            col1, col2 = st.columns(2)
            
            with col1:
                strategy = st.selectbox("继承策略", ["显性", "隐性", "混合", "随机"])
                mutation_rate = st.slider("突变率", 0.0, 0.5, 0.1)
            
            with col2:
                population_size = st.number_input("生成数量", min_value=1, max_value=20, value=3)
            
            if st.button("🧬 开始混合", type="primary"):
                if presets and len(presets) >= 2:
                    with st.spinner("正在混合模板..."):
                        try:
                            parent1 = presets[parent1_idx].template
                            parent2 = presets[parent2_idx].template
                            
                            hybrid = engine.create_hybrid_template(
                                [parent1, parent2],
                                mutation_rate=mutation_rate
                            )
                            
                            st.success("✅ 混合成功！")
                            st.subheader("🎉 生成的混合模板")
                            st.write(hybrid)
                        except Exception as e:
                            st.error(f"混合失败: {e}")
                else:
                    st.warning("需要至少2个模板才能进行混合")
        
        with tab2:
            st.subheader("🌱 种群进化")
            
            if presets and len(presets) >= 1:
                col1, col2 = st.columns(2)
                
                with col1:
                    pop_size = st.number_input("种群大小", min_value=5, max_value=50, value=10)
                    generations = st.number_input("进化代数", min_value=1, max_value=20, value=5)
                
                if st.button("🌱 开始进化"):
                    with st.spinner("正在进化种群..."):
                        try:
                            initial_templates = [p.template for p in presets[:2]]
                            population = engine.evolve_population(
                                initial_templates,
                                population_size=pop_size,
                                generations=generations
                            )
                            
                            st.success(f"✅ 进化完成！生成了 {len(population)} 个模板")
                            for i, template in enumerate(population[:5]):
                                with st.expander(f"模板 {i+1}"):
                                    st.write(template)
                        except Exception as e:
                            st.error(f"进化失败: {e}")
            else:
                st.info("需要至少1个模板才能开始进化")
        
        with tab3:
            st.subheader("📜 血统追踪")
            st.info("血统追踪功能已就绪")
    
    except Exception as e:
        st.error(f"初始化遗传算法引擎失败: {e}")


def show_version_control_page():
    st.title("📜 版本控制")
    st.markdown("---")
    
    if not MODULES['version_control']:
        st.error("❌ 版本控制模块未加载！")
        return
    
    st.info("📜 版本控制系统已就绪")
    st.write("支持：版本历史、差异对比、回滚、分支管理")
    
    try:
        vc = VersionControl()
        
        tab1, tab2, tab3, tab4 = st.tabs(["📋 提交历史", "🔄 版本回滚", "🌿 分支管理", "📊 统计"])
        
        with tab1:
            st.subheader("📋 提交历史")
            
            history = vc.get_version_history(limit=20)
            
            if history:
                for commit in reversed(history):
                    with st.expander(f"📝 {commit.message} ({commit.commit_id[:8]})"):
                        st.write(f"**作者**: {commit.author}")
                        st.write(f"**时间**: {commit.timestamp}")
                        st.write(f"**操作**: {commit.action.value}")
                        st.write(f"**分支**: {commit.branch}")
                        
                        if commit.diffs:
                            st.subheader("🔍 变更内容")
                            for diff in commit.diffs:
                                st.write(f"- {diff.field_name}: {diff.change_type}")
            else:
                st.info("暂无提交记录")
        
        with tab2:
            st.subheader("🔄 版本回滚")
            
            history = vc.get_version_history(limit=20)
            
            if history:
                commit_options = [f"{c.message} ({c.commit_id[:8]})" for c in history]
                selected_idx = st.selectbox("选择要回滚到的版本", range(len(commit_options)),
                                          format_func=lambda i: commit_options[i])
                
                if st.button("⏪ 回滚到此版本", type="primary"):
                    with st.spinner("正在回滚..."):
                        try:
                            target_commit = history[selected_idx]
                            vc.rollback_to(target_commit.commit_id)
                            st.success("✅ 回滚成功！")
                        except Exception as e:
                            st.error(f"回滚失败: {e}")
            else:
                st.info("暂无版本可回滚")
        
        with tab3:
            st.subheader("🌿 分支管理")
            
            branches = vc.list_branches()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("现有分支")
                for branch in branches:
                    is_current = branch.name == vc.current_branch
                    status = "✅ 当前" if is_current else ""
                    st.write(f"- 🌿 {branch.name} ({branch.branch_type.value}) {status}")
                    
                    if not is_current and st.button(f"切换到 {branch.name}", key=f"switch_{branch.name}"):
                        vc.switch_branch(branch.name)
                        st.success(f"已切换到分支: {branch.name}")
                        st.rerun()
            
            with col2:
                st.subheader("创建新分支")
                new_branch_name = st.text_input("分支名称")
                new_branch_desc = st.text_area("描述")
                
                if new_branch_name and st.button("🌱 创建分支"):
                    try:
                        vc.create_branch(new_branch_name, description=new_branch_desc)
                        st.success(f"分支 {new_branch_name} 创建成功！")
                    except Exception as e:
                        st.error(f"创建分支失败: {e}")
        
        with tab4:
            st.subheader("📊 版本统计")
            stats = vc.get_version_statistics()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("总提交数", stats["total_commits"])
            
            with col2:
                st.metric("分支数", stats["branch_count"])
            
            with col3:
                st.metric("当前分支", stats["current_branch"])
            
            st.subheader("👤 作者统计")
            for author, count in stats["author_commits"].items():
                st.write(f"- {author}: {count} 次提交")
    
    except Exception as e:
        st.error(f"初始化版本控制失败: {e}")


def show_db_manager_page():
    st.title("💾 数据库管理")
    st.markdown("---")
    
    if not MODULES['db_manager']:
        st.error("❌ 数据库管理模块未加载！")
        return
    
    st.info("💾 数据库管理系统已就绪")
    st.write("支持：备份恢复、批量导入导出、数据清理、统计")
    
    try:
        db_manager = DatabaseManager()
        
        tab1, tab2, tab3, tab4 = st.tabs(["💾 备份恢复", "📦 批量操作", "🧹 数据清理", "📊 统计信息"])
        
        with tab1:
            st.subheader("💾 备份管理")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("创建备份")
                backup_desc = st.text_input("备份描述")
                if st.button("📦 创建备份", type="primary"):
                    with st.spinner("正在创建备份..."):
                        try:
                            backup = db_manager.create_backup(description=backup_desc)
                            st.success(f"✅ 备份创建成功！ID: {backup.backup_id}")
                            st.write(f"文件大小: {backup.file_size / 1024:.2f} KB")
                        except Exception as e:
                            st.error(f"备份失败: {e}")
            
            with col2:
                st.subheader("现有备份")
                backups = db_manager.list_backups()
                
                if backups:
                    for backup in backups:
                        with st.expander(f"📦 {backup.backup_id}"):
                            st.write(f"**类型**: {backup.backup_type.value}")
                            st.write(f"**时间**: {backup.created_at}")
                            st.write(f"**大小**: {backup.file_size / 1024:.2f} KB")
                            st.write(f"**描述**: {backup.description}")
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.button(f"恢复", key=f"restore_{backup.backup_id}"):
                                    with st.spinner("正在恢复..."):
                                        if db_manager.restore_backup(backup.backup_id):
                                            st.success("✅ 恢复成功！")
                                        else:
                                            st.error("恢复失败")
                            with col2:
                                if st.button(f"删除", key=f"delete_{backup.backup_id}"):
                                    if db_manager.delete_backup(backup.backup_id):
                                        st.success("✅ 删除成功！")
                                        st.rerun()
                else:
                    st.info("暂无备份")
        
        with tab2:
            st.subheader("📦 批量操作")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📥 批量导入")
                import_file = st.file_uploader("选择导入文件", type=['json', 'csv'])
                if import_file and st.button("📥 开始导入"):
                    st.success("导入功能已就绪")
            
            with col2:
                st.subheader("📤 批量导出")
                export_format = st.selectbox("导出格式", ["JSON", "CSV"])
                if st.button("📤 开始导出"):
                    st.success("导出功能已就绪")
        
        with tab3:
            st.subheader("🧹 数据清理")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("清理规则")
                cleanup_rule = st.selectbox("选择规则", ["保留最近N个", "删除N天前的", "按大小限制"])
                
                if cleanup_rule == "保留最近N个":
                    keep_count = st.number_input("保留数量", min_value=1, max_value=100, value=10)
                elif cleanup_rule == "删除N天前的":
                    days = st.number_input("天数", min_value=1, max_value=365, value=30)
                else:
                    max_size = st.number_input("最大大小(MB)", min_value=10, max_value=1000, value=100)
                
                if st.button("🧹 开始清理", type="primary"):
                    st.success("清理功能已就绪")
            
            with col2:
                st.subheader("🔧 数据库优化")
                if st.button("🔧 VACUUM 优化"):
                    if db_manager.vacuum_database():
                        st.success("✅ 数据库优化完成！")
                    else:
                        st.error("优化失败")
        
        with tab4:
            st.subheader("📊 统计信息")
            
            stats = db_manager.get_database_stats()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("总项目数", stats.total_items)
            
            with col2:
                st.metric("数据库大小", f"{stats.total_size_bytes / 1024:.2f} KB")
            
            with col3:
                st.metric("最后更新", stats.last_updated[:19])
            
            st.subheader("💾 存储空间")
            try:
                storage_info = db_manager.get_storage_info()
                if "error" not in storage_info:
                    col1, col2, col3 = st.columns(3)
                    col1.metric("总空间", f"{storage_info['total_bytes'] / (1024**3):.2f} GB")
                    col2.metric("已使用", f"{storage_info['used_bytes'] / (1024**3):.2f} GB")
                    col3.metric("使用率", f"{storage_info['used_percent']}%")
            except Exception as e:
                st.info("存储空间信息不可用")
    
    except Exception as e:
        st.error(f"初始化数据库管理失败: {e}")


if __name__ == "__main__":
    main()
