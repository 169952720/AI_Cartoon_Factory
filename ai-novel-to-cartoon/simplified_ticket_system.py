import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# 设置页面配置
st.set_page_config(
    page_title="工单管理系统",
    page_icon="🎫",
    layout="wide"
)

# 主标题
st.title("🎫 工单管理系统")

# 初始化Session State
if 'tickets' not in st.session_state:
    # 初始化188个工单数据
    st.session_state.tickets = pd.DataFrame({
        'ID': range(1, 189),
        '描述': ['问题描述...'] * 188,
        '优先级': ['中'] * 188,
        '状态': ['待处理'] * 188,
        '创建时间': [datetime.now().strftime('%Y-%m-%d %H:%M:%S') for _ in range(188)]
    })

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
        width='stretch'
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

# 底部信息
st.markdown("---")
st.caption("© 2026 工单管理系统")