import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import json
import os

# 设置页面配置
st.set_page_config(
    page_title="简化工单管理系统",
    page_icon="🎫",
    layout="wide"
)

# 数据管理
class TicketManager:
    def __init__(self, data_file="simple_tickets.json"):
        self.data_file = data_file
        self.tickets = self.load_tickets()
    
    def load_tickets(self):
        """加载工单数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_tickets(self):
        """保存工单数据"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.tickets, f, ensure_ascii=False, indent=2)
    
    def add_ticket(self, description, priority):
        """添加新工单"""
        ticket = {
            "id": len(self.tickets) + 1,
            "description": description,
            "priority": priority,
            "status": "待处理",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.tickets.append(ticket)
        self.save_tickets()
        return ticket
    
    def get_tickets(self):
        """获取所有工单"""
        return self.tickets

# 初始化工单管理器
ticket_manager = TicketManager()

# 主标题
st.title("🎫 简化工单管理系统")

# 布局：左右两列
col1, col2 = st.columns([2, 1])

# 左侧区域：现有工单显示
with col1:
    st.header("现有工单")
    
    # 工单数量
    tickets = ticket_manager.get_tickets()
    st.subheader(f"工单数量: {len(tickets)}")
    
    # 可编辑表格
    if tickets:
        df = pd.DataFrame(tickets)
        edited_df = st.data_editor(df, num_rows="dynamic")
        
        # 实时图表
        fig = px.bar(df, x="priority", title="工单优先级分布")
        st.plotly_chart(fig)
    else:
        st.info("暂无工单")

# 右侧区域：添加工单表单
with col2:
    st.header("添加工单")
    
    with st.form("add_ticket"):
        description = st.text_area("请描述问题")
        priority = st.selectbox("优先级", ["高", "中", "低"])
        submitted = st.form_submit_button("提交")
        
        if submitted:
            if description:
                ticket = ticket_manager.add_ticket(description, priority)
                st.success(f"工单已添加！ID: {ticket['id']}")
                st.rerun()
            else:
                st.error("请填写问题描述")

# 底部信息
st.markdown("---")
st.caption("© 2026 简化工单管理系统")