import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


def render_dashboard(ai_system):
    """渲染仪表盘"""
    # 统计卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">156</div>
            <div class="stat-label">角色总数</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">24</div>
            <div class="stat-label">漫剧数量</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">1,284</div>
            <div class="stat-label">总播放量</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-value">8.7</div>
            <div class="stat-label">平均评分</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # AI漫剧制作流程
    st.markdown('<h3 class="sub-title">🎬 AI漫剧制作流程</h3>', unsafe_allow_html=True)
    
    # 流程阶段卡片
    for stage in ai_system.dashboard.stages:
        with st.container():
            # 状态颜色
            status_color = {
                "pending": "#6c757d",  # 灰色
                "in-progress": "#007bff",  # 蓝色
                "completed": "#28a745"  # 绿色
            }[stage["status"]]
            
            # 状态文本
            status_text = {
                "pending": "待开始",
                "in-progress": "进行中",
                "completed": "已完成"
            }[stage["status"]]
            
            # 卡片布局
            col1, col2, col3 = st.columns([1, 3, 2])
            
            with col1:
                st.markdown(f"""
                <div style="text-align: center;">
                    <div style="font-size: 2rem; margin-bottom: 10px;">{stage['icon']}</div>
                    <div style="font-size: 0.9rem; font-weight: 600;">阶段 {stage['id']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div>
                    <h4 style="margin: 0; color: #4B8BBE;">{stage['name']}</h4>
                    <div style="margin: 8px 0;">
                        {''.join([f'<span class="tag tag-primary">{tool}</span>' for tool in stage['tools']])}
                    </div>
                    <div style="font-size: 0.9rem; color: #666;">
                        预计时间: {stage['estimated_time']} 分钟
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%;">
                    <div style="background: {status_color}; color: white; padding: 6px 16px; border-radius: 20px; font-size: 0.9rem; margin-bottom: 10px;">
                        {status_text}
                    </div>
                    <button style="background: linear-gradient(135deg, #4B8BBE, #306998); color: white; border: none; border-radius: 8px; padding: 8px 16px; font-size: 0.8rem; cursor: pointer;">
                        开始
                    </button>
                </div>
                """, unsafe_allow_html=True)
            
        st.divider()
    
    # 快速访问
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3 class="sub-title">🚀 快速开始</h3>', unsafe_allow_html=True)
        
        quick_actions = [
            ("🎭 创建新角色", "characters", "开始设计你的第一个角色"),
            ("📝 剧本生成向导", "script_generator", "使用AI生成剧本"),
            ("🎬 智能分镜设计", "storyboard", "设计漫剧分镜"),
            ("🎬 生成新漫剧", "generator", "使用AI生成漫剧"),
            ("📊 查看统计", "analytics", "分析系统使用情况"),
            ("⚙️ 系统设置", "settings", "调整系统参数")
        ]
        
        for action, page, tooltip in quick_actions:
            if st.button(action, help=tooltip, width='stretch'):
                st.session_state.current_page = page
                st.rerun()
    
    with col2:
        st.markdown('<h3 class="sub-title">📅 最近活动</h3>', unsafe_allow_html=True)
        
        activities = [
            {"time": "刚刚", "user": "管理员", "action": "创建了角色", "target": "林婉儿"},
            {"time": "5分钟前", "user": "用户A", "action": "生成了漫剧", "target": "神秘森林的冒险"},
            {"time": "1小时前", "user": "用户B", "action": "下载了视频", "target": "魔法学院日常"},
            {"time": "3小时前", "user": "用户C", "action": "更新了模板", "target": "英雄角色模板"},
            {"time": "昨天", "user": "管理员", "action": "备份了数据库", "target": "完整备份"}
        ]
        
        for activity in activities:
            with st.container():
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.text(activity['time'])
                with col2:
                    st.markdown(f"**{activity['user']}** {activity['action']} *{activity['target']}*")
            st.divider()
    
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
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        # 生成趋势
        dates = pd.date_range('2024-01-01', periods=30, freq='D')
        data = pd.DataFrame({
            '日期': dates,
            '生成数量': np.random.randint(1, 10, 30)
        })
        
        fig = px.line(data, x='日期', y='生成数量', title='漫剧生成趋势',
                     line_shape='spline', markers=True)
        st.plotly_chart(fig, width='stretch')
    
    # 系统状态指标
    col1, col2, col3 = st.columns(3)
    
    stats = ai_system.get_system_stats()
    with col1:
        st.metric("今日新增角色", stats.get('today_created', 0))
    with col2:
        st.metric("总点赞数", stats.get('total_likes', 0))
    with col3:
        st.metric("活跃项目", len(st.session_state.projects))
