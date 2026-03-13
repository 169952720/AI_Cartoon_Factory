import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os
from pathlib import Path

# 页面配置
st.set_page_config(
    page_title="🎬 AI漫剧生成系统",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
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

.stButton > button {
    width: 100%;
    border-radius: var(--radius) !important;
    transition: var(--transition) !important;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px var(--shadow-color) !important;
}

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
</style>
""", unsafe_allow_html=True)

# 初始化Session State
def setup_session_state():
    if 'app_initialized' not in st.session_state:
        st.session_state.app_initialized = True
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "dashboard"
    if 'projects' not in st.session_state:
        st.session_state.projects = []
    if 'characters' not in st.session_state:
        st.session_state.characters = []
    if 'tickets' not in st.session_state:
        # 初始化188个工单数据
        st.session_state.tickets = pd.DataFrame({
            'ID': range(1, 189),
            '描述': ['问题描述...'] * 188,
            '优先级': ['中'] * 188,
            '状态': ['待处理'] * 188,
            '创建时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S') for _ in range(188)]
        })

setup_session_state()

# 侧边栏
def render_sidebar():
    st.markdown('<div class="sidebar-header">🎬 AI漫剧系统</div>', unsafe_allow_html=True)
    
    with st.expander("👤 用户信息", expanded=False):
        if st.session_state.get('user_logged_in', False):
            st.markdown(f"**欢迎，{st.session_state.username}**")
            if st.button("退出登录"):
                st.session_state.user_logged_in = False
                st.rerun()
        else:
            username = st.text_input("用户名", key="login_username")
            password = st.text_input("密码", type="password", key="login_password")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("登录"):
                    if username:
                        st.session_state.user_logged_in = True
                        st.session_state.username = username
                        st.success(f"欢迎回来，{username}！")
                        st.rerun()
            with col2:
                if st.button("注册"):
                    st.info("注册功能开发中...")
    
    st.divider()
    
    # 快速操作
    st.markdown("### 🚀 快速操作")
    
    if st.button("🆕 新建角色"):
        st.session_state.current_page = "characters"
        st.rerun()
    
    if st.button("📝 剧本生成向导"):
        st.session_state.current_page = "script_generator"
        st.rerun()
    
    if st.button("🎬 智能分镜设计"):
        st.session_state.current_page = "storyboard"
        st.rerun()
    
    if st.button("🎬 新建漫剧"):
        st.session_state.current_page = "generator"
        st.rerun()
    
    if st.button("📋 工单管理"):
        st.session_state.current_page = "ticket_system"
        st.rerun()
    
    st.divider()
    
    # 系统状态
    st.markdown("### 📈 系统状态")
    
    st.metric("角色总数", len(st.session_state.characters))
    st.metric("漫剧数量", len(st.session_state.projects))
    st.metric("工单数量", len(st.session_state.tickets))
    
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

# 仪表盘页面
def render_dashboard():
    st.markdown('<h1 class="main-title">🏠 仪表盘</h1>', unsafe_allow_html=True)
    
    # 统计卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">188</div>
            <div class="stat-label">总工单</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">42</div>
            <div class="stat-label">角色总数</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">15</div>
            <div class="stat-label">漫剧项目</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">98%</div>
            <div class="stat-label">系统健康</div>
        </div>
        """, unsafe_allow_html=True)
    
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
            '生成数量': [5, 3, 7, 4, 6, 8, 5, 4, 6, 7, 9, 6, 5, 4, 7, 8, 6, 5, 4, 6, 7, 8, 9, 7, 6, 5, 4, 6, 7, 8]
        })
        
        fig = px.line(data, x='日期', y='生成数量', title='漫剧生成趋势',
                     line_shape='spline', markers=True)
        st.plotly_chart(fig, use_container_width=True)
    
    # 最近活动
    st.markdown('<h3 class="sub-title">📋 最近活动</h3>', unsafe_allow_html=True)
    
    activities = [
        "用户创建了新角色 '林婉儿'",
        "系统生成了新漫剧 '魔法学院的故事'",
        "工单 #123 已解决",
        "用户登录系统",
        "系统备份完成"
    ]
    
    for activity in activities:
        st.markdown(f"- {activity}")

# 角色管理页面
def render_characters():
    st.markdown('<h1 class="main-title">👤 角色数据库</h1>', unsafe_allow_html=True)
    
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
        if st.button("🆕 新建角色", type="primary"):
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
        }
    ]
    
    # 显示热门角色
    cols = st.columns(3)
    
    for idx, char in enumerate(popular_characters):
        with cols[idx % 3]:
            with st.container():
                st.markdown(f"""
                <div class="card" style="border-left: 4px solid #FFD43B;">
                    <h4 style="color: var(--primary-color); margin-bottom: 5px;">{char['name']} <span style="color: #FFD43B;">🔥</span></h4>
                    <p style="color: var(--dark-color); opacity: 0.8; margin-bottom: 10px;">{char['title']}</p>
                    <div style="margin: 10px 0;">
                        <strong>年龄:</strong> {char['age']}岁<br>
                        <strong>性别:</strong> {char['gender']}<br>
                        <strong>热度:</strong> {char['popularity']}%
                    </div>
                    <div style="margin: 10px 0;">
                        {''.join([f'<span style="display: inline-block; background: rgba(75, 139, 190, 0.1); color: var(--primary-color); padding: 3px 8px; border-radius: 12px; font-size: 0.8rem; margin: 2px 4px 2px 0;">{t}</span>' for t in char["traits"]])}
                    </div>
                    <div style="margin-top: 10px; font-size: 0.9rem; color: #666;">
                        {char['description'][:80]}...
                    </div>
                </div>
                """, unsafe_allow_html=True)

# 剧本生成页面
def render_script_generator():
    st.markdown('<h1 class="main-title">📝 剧本生成向导</h1>', unsafe_allow_html=True)
    
    # 生成步骤
    steps = ["设置基本信息", "选择角色", "编写剧情", "配置风格", "生成预览"]
    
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
    
    # 步骤1: 设置基本信息
    st.markdown("### 📝 第1步: 设置基本信息")
    
    col1, col2 = st.columns(2)
    
    with col1:
        title = st.text_input("漫剧标题", value="我的AI漫剧")
        genre = st.selectbox(
            "类型",
            ["奇幻", "浪漫", "动作", "科幻", "喜剧", "恐怖"],
            index=0
        )
    
    with col2:
        style = st.selectbox(
            "艺术风格",
            ["动漫", "写实", "卡通"],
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
                "每集时长(分钟)",
                min_value=1,
                max_value=30,
                value=5
            )
        
        with col2:
            target_audience = st.selectbox(
                "目标受众",
                ["儿童", "青少年", "成人"],
                index=1
            )
    
    st.divider()
    
    if st.button("🎬 开始生成", type="primary", use_container_width=True):
        with st.spinner("正在生成剧本..."):
            st.success("✅ 剧本生成成功！（模拟）")
            st.balloons()

# 工单管理页面
def render_ticket_system():
    st.markdown('<h1 class="main-title">🎫 工单管理系统</h1>', unsafe_allow_html=True)
    
    # 左侧区域：现有工单显示
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 现有工单")
        
        # 工单数量
        st.metric("工单数量", len(st.session_state.tickets))
        
        # 可编辑表格
        edited_df = st.data_editor(
            st.session_state.tickets,
            num_rows="dynamic",
            use_container_width=True
        )
        
        # 保存更改
        if st.button("保存更改"):
            st.session_state.tickets = edited_df
            st.success("工单已更新！")
        
        # 统计图表
        st.subheader("📊 工单统计")
        
        # 按优先级统计
        priority_counts = st.session_state.tickets['优先级'].value_counts()
        st.bar_chart(priority_counts, use_container_width=True)
        
        # 按状态统计
        status_counts = st.session_state.tickets['状态'].value_counts()
        st.bar_chart(status_counts, use_container_width=True)
    
    # 右侧区域：添加工单表单
    with col2:
        st.subheader("🆕 添加工单")
        
        with st.form("add_ticket_form"):
            # 问题描述输入框
            description = st.text_area("问题描述", placeholder="请详细描述问题...")
            
            # 优先级下拉选择
            priority = st.selectbox("优先级", ["低", "中", "高"])
            
            # 提交按钮
            submitted = st.form_submit_button("提交工单")
            
            if submitted:
                if description.strip():
                    # 生成新工单ID
                    new_id = len(st.session_state.tickets) + 1
                    
                    # 创建新工单
                    new_ticket = pd.DataFrame({
                        'ID': [new_id],
                        '描述': [description],
                        '优先级': [priority],
                        '状态': ['待处理'],
                        '创建时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
                    })
                    
                    # 添加到工单列表
                    st.session_state.tickets = pd.concat([st.session_state.tickets, new_ticket], ignore_index=True)
                    st.success(f"工单已添加！ID: {new_id}")
                else:
                    st.error("请填写问题描述")

# 主布局
def render_main_layout():
    with st.sidebar:
        render_sidebar()
    
    # 渲染页面内容
    current_page = st.session_state.current_page
    
    if current_page == "dashboard":
        render_dashboard()
    elif current_page == "characters":
        render_characters()
    elif current_page == "script_generator":
        render_script_generator()
    elif current_page == "ticket_system":
        render_ticket_system()
    else:
        render_dashboard()

# 运行应用
if __name__ == "__main__":
    render_main_layout()
