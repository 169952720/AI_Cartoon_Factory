#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - Web界面
使用Streamlit构建
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

# 配置页面
st.set_page_config(
    page_title="AI漫剧生成系统",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 导入AI漫剧模块
try:
    from src.ai_comic_director import AIComicDirector
    from src.advanced_comic_generator import AdvancedComicGenerator
    DIRECTOR_AVAILABLE = True
except Exception as e:
    logger.error(f"导入AI漫剧模块失败: {e}")
    DIRECTOR_AVAILABLE = False

# 导入稳定性模块
try:
    from src.stability import ErrorRecoveryManager, AutoFixer, HealthMonitor
    STABILITY_AVAILABLE = True
except Exception as e:
    logger.error(f"导入稳定性模块失败: {e}")
    STABILITY_AVAILABLE = False


def get_assets_dir():
    """获取assets目录路径"""
    try:
        from config import config
        return config.ASSETS_DIR
    except ImportError:
        return './assets'


def list_projects():
    """列出所有项目"""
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
    
    # 按创建时间排序
    projects.sort(key=lambda x: x['info'].get('created_at', ''), reverse=True)
    return projects


def load_project(project_id):
    """加载项目详情"""
    assets_dir = get_assets_dir()
    project_dir = os.path.join(assets_dir, 'projects', project_id)
    
    project_info_path = os.path.join(project_dir, 'project_info.json')
    if not os.path.exists(project_info_path):
        return None
    
    with open(project_info_path, 'r', encoding='utf-8') as f:
        project_info = json.load(f)
    
    # 加载所有剧本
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
    
    # 按集数排序
    episodes.sort(key=lambda x: x.get('episode_number', 0))
    
    return {
        'info': project_info,
        'episodes': episodes
    }


def main():
    """主函数"""
    # 侧边栏
    st.sidebar.title("🎬 AI漫剧生成系统")
    
    # 导航
    page = st.sidebar.radio(
        "导航",
        ["🏠 主页", "🎨 创建漫剧", "📂 项目管理", "⚙️ 设置"]
    )
    
    # 主页
    if page == "🏠 主页":
        show_home_page()
    
    # 创建漫剧
    elif page == "🎨 创建漫剧":
        show_create_page()
    
    # 项目管理
    elif page == "📂 项目管理":
        show_projects_page()
    
    # 设置
    elif page == "⚙️ 设置":
        show_settings_page()


def show_home_page():
    """显示主页"""
    st.title("🎬 AI漫剧生成系统")
    st.markdown("---")
    
    # 系统状态
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("项目总数", len(list_projects()))
    
    with col2:
        st.metric("系统状态", "✅ 运行中" if DIRECTOR_AVAILABLE else "❌ 模块未加载")
    
    with col3:
        st.metric("最新更新", datetime.now().strftime("%Y-%m-%d %H:%M"))
    
    st.markdown("---")
    
    # 快速操作
    st.subheader("🚀 快速操作")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("创建单集漫剧", type="primary", use_container_width=True):
            st.switch_page("🎨 创建漫剧")
    
    with col2:
        if st.button("创建系列漫剧", type="secondary", use_container_width=True):
            st.switch_page("🎨 创建漫剧")
    
    st.markdown("---")
    
    # 最近项目
    st.subheader("📁 最近项目")
    
    projects = list_projects()
    if projects:
        for i, project in enumerate(projects[:5]):
            with st.expander(f"📺 {project['info']['title']} ({project['id']})"):
                st.write(f"**类型**: {project['info'].get('genre', 'N/A')}")
                st.write(f"**风格**: {project['info'].get('style', 'N/A')}")
                st.write(f"**集数**: {project['info'].get('episode_count', 0)}")
                st.write(f"**创建时间**: {project['info'].get('created_at', 'N/A')}")
                st.write(f"**状态**: {project['info'].get('status', 'N/A')}")
    else:
        st.info("暂无项目，点击上方按钮开始创建！")


def show_create_page():
    """显示创建漫剧页面"""
    st.title("🎨 创建漫剧")
    st.markdown("---")
    
    if not DIRECTOR_AVAILABLE:
        st.error("❌ AI漫剧模块未正确加载，请检查依赖！")
        return
    
    # 基本信息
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
    
    # 高级选项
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
    
    # 创建按钮
    if st.button("🎬 开始生成", type="primary", use_container_width=True):
        with st.spinner("正在生成漫剧..."):
            try:
                if episode_count == 1:
                    # 单集生成
                    director = AIComicDirector()
                    
                    project = director.create_comic_project(
                        title=title,
                        genre=genre,
                        style=style,
                        target_audience=target_audience,
                        episode_count=episode_count,
                        episode_duration=duration
                    )
                    
                    script = director.generate_episode_script(
                        episode_number=1,
                        theme="adventure",
                        character_count=character_count,
                        scene_count=scene_count
                    )
                    
                    result = director.generate_episode_content(
                        episode_number=1,
                        generate_visuals=True,
                        generate_audio=True
                    )
                    
                    st.success(f"✅ 漫剧生成成功！项目ID: {project['project_id']}")
                    
                    # 显示结果
                    with st.expander("📜 查看剧本"):
                        st.json(script)
                    
                else:
                    # 系列生成
                    generator = AdvancedComicGenerator()
                    
                    result = generator.generate_series(
                        series_title=title,
                        episode_count=episode_count,
                        enable_optimization=enable_optimization
                    )
                    
                    st.success(f"✅ 系列漫剧生成成功！共 {result['episode_count']} 集")
                    
                    # 显示结果
                    with st.expander("📊 生成结果"):
                        st.json(result)
                
                st.balloons()
                
            except Exception as e:
                st.error(f"❌ 生成失败: {e}")
                logger.error(f"生成漫剧失败: {e}", exc_info=True)


def show_projects_page():
    """显示项目管理页面"""
    st.title("📂 项目管理")
    st.markdown("---")
    
    projects = list_projects()
    
    if not projects:
        st.info("暂无项目，去创建页面开始创作吧！")
        return
    
    # 项目选择器
    project_titles = [f"{p['info']['title']} ({p['id']})" for p in projects]
    selected_index = st.selectbox(
        "选择项目",
        range(len(project_titles)),
        format_func=lambda i: project_titles[i]
    )
    
    selected_project = projects[selected_index]
    project_id = selected_project['id']
    
    # 加载项目详情
    project_details = load_project(project_id)
    
    if project_details:
        # 项目信息
        st.subheader("📋 项目信息")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("标题", project_details['info']['title'])
        
        with col2:
            st.metric("集数", project_details['info'].get('episode_count', 0))
        
        with col3:
            st.metric("状态", project_details['info'].get('status', 'N/A'))
        
        st.markdown("---")
        
        # 剧集列表
        st.subheader("📺 剧集列表")
        
        if project_details['episodes']:
            for episode in project_details['episodes']:
                with st.expander(f"第 {episode['episode_number']} 集: {episode['title']}"):
                    st.write(f"**主题**: {episode.get('theme', 'N/A')}")
                    st.write(f"**时长**: {episode.get('total_duration', 0)} 秒")
                    st.write(f"**场景数**: {len(episode.get('scenes', []))}")
                    st.write(f"**角色数**: {len(episode.get('characters', []))}")
                    st.write(f"**对话数**: {len(episode.get('dialogues', []))}")
                    
                    with st.expander("📜 查看完整剧本"):
                        st.json(episode)
        else:
            st.info("暂无剧集")
        
        st.markdown("---")
        
        # 操作按钮
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📂 打开项目目录", use_container_width=True):
                assets_dir = get_assets_dir()
                project_dir = os.path.join(assets_dir, 'projects', project_id)
                st.info(f"项目目录: {project_dir}")
        
        with col2:
            if st.button("🗑️ 删除项目", type="secondary", use_container_width=True):
                st.warning("删除功能待实现")
    else:
        st.error("加载项目详情失败")


def show_settings_page():
    """显示设置页面"""
    st.title("⚙️ 设置")
    st.markdown("---")
    
    st.subheader("🔧 系统状态")
    
    # 检查系统状态
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write(f"AI漫剧导演: {'✅ 可用' if DIRECTOR_AVAILABLE else '❌ 不可用'}")
    
    with col2:
        st.write(f"高级生成器: {'✅ 可用' if DIRECTOR_AVAILABLE else '❌ 不可用'}")
    
    with col3:
        st.write(f"稳定性模块: {'✅ 可用' if STABILITY_AVAILABLE else '❌ 不可用'}")
    
    st.markdown("---")
    
    if STABILITY_AVAILABLE:
        st.subheader("�️ 系统维护")
        
        # 自动修复
        st.write("**自动修复**:")
        if st.button("🔧 运行自动修复", use_container_width=True):
            with st.spinner("正在运行自动修复..."):
                try:
                    fixer = AutoFixer()
                    result = fixer.run_all_fixes()
                    
                    st.success("自动修复完成！")
                    
                    with st.expander("查看修复详情"):
                        st.json(result)
                except Exception as e:
                    st.error(f"自动修复失败: {e}")
        
        st.markdown("---")
        
        # 系统健康检查
        st.write("**系统健康**:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 查看系统摘要", use_container_width=True):
                try:
                    if HealthMonitor is not None:
                        monitor = HealthMonitor()
                        summary = monitor.get_system_summary()
                        
                        if 'error' in summary:
                            st.error(f"获取系统摘要失败: {summary['error']}")
                        else:
                            st.subheader("系统资源")
                            c1, c2, c3 = st.columns(3)
                            with c1:
                                st.metric("CPU核心", summary['cpu']['count'])
                            with c2:
                                st.metric("内存总量", f"{summary['memory']['total_gb']:.1f} GB")
                            with c3:
                                st.metric("磁盘总量", f"{summary['disk']['total_gb']:.1f} GB")
                            
                            st.subheader("使用情况")
                            c1, c2, c3 = st.columns(3)
                            with c1:
                                st.metric("CPU使用", f"{summary['cpu']['usage_percent']}%")
                            with c2:
                                st.metric("内存使用", f"{summary['memory']['used_percent']}%")
                            with c3:
                                st.metric("磁盘使用", f"{summary['disk']['used_percent']}%")
                    else:
                        st.info("健康监控不可用（缺少psutil依赖）")
                except Exception as e:
                    st.error(f"获取系统摘要失败: {e}")
        
        with col2:
            if st.button("📋 查看修复历史", use_container_width=True):
                try:
                    fixer = AutoFixer()
                    history = fixer.get_fix_history(limit=10)
                    
                    if history:
                        st.subheader("最近修复记录")
                        for record in history:
                            status = "✅" if record['success'] else "❌"
                            st.write(f"{status} {record['timestamp']} - {record['type']}: {record['description']}")
                    else:
                        st.info("暂无修复记录")
                except Exception as e:
                    st.error(f"获取修复历史失败: {e}")
        
        st.markdown("---")
        
        # 错误恢复
        st.write("**错误恢复**:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📂 查看保存的状态", use_container_width=True):
                try:
                    recovery = ErrorRecoveryManager()
                    states = recovery.list_states()
                    
                    if states:
                        st.subheader("保存的状态")
                        for state in states:
                            st.write(f"• {state['state_id']} - {state['timestamp']}")
                    else:
                        st.info("暂无保存的状态")
                except Exception as e:
                    st.error(f"查看状态失败: {e}")
        
        st.markdown("---")
    
    st.subheader("�📁 路径设置")
    
    assets_dir = get_assets_dir()
    st.write(f"**Assets目录**: {assets_dir}")
    
    if st.button("📂 打开Assets目录"):
        st.info(f"Assets目录: {assets_dir}")
    
    st.markdown("---")
    
    st.subheader("ℹ️ 关于")
    
    st.write("""
    **AI漫剧生成系统**
    
    一个完整的AI驱动的漫画/动画生成系统，包含：
    - 📝 剧本自动生成
    - 🎨 视觉内容生成
    - 🔊 音频内容生成
    - 🎬 视频合成
    - 🛡️ 版权检查
    - ✨ 原创性增强
    - 🔍 质量评估
    - 🛡️ 错误恢复
    - 🔧 自动修复
    - 📊 健康监控
    
    版本: 1.1.0
    """)


if __name__ == "__main__":
    main()
