import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# 页面配置
st.set_page_config(
    page_title="🎬 AI漫剧生成系统",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化Session State
def setup_session_state():
    if 'app_initialized' not in st.session_state:
        st.session_state.app_initialized = True
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "dashboard"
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
    st.sidebar.title("🎬 AI漫剧系统")
    
    # 导航
    nav_options = ["🏠 仪表盘", "📋 工单管理"]
    page = st.sidebar.radio("导航", nav_options)
    
    if page == "🏠 仪表盘":
        st.session_state.current_page = "dashboard"
    elif page == "📋 工单管理":
        st.session_state.current_page = "ticket_system"

# 仪表盘页面
def render_dashboard():
    st.title("🏠 仪表盘")
    st.write("欢迎使用AI漫剧生成系统！")

# 工单管理页面
def render_ticket_system():
    st.title("🎫 工单管理系统")
    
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
    render_sidebar()
    
    # 渲染页面内容
    current_page = st.session_state.current_page
    
    if current_page == "dashboard":
        render_dashboard()
    elif current_page == "ticket_system":
        render_ticket_system()

# 运行应用
if __name__ == "__main__":
    render_main_layout()
