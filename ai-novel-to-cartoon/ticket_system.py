import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# 页面配置
st.set_page_config(
    page_title="工单管理系统",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .stDataFrame { font-size: 14px; }
    .priority-high { background-color: #ffcccc; }
    .priority-medium { background-color: #ffffcc; }
    .priority-low { background-color: #ccffcc; }
</style>
""", unsafe_allow_html=True)

# 工单系统应用
st.title("工单管理系统")

# 使用Session State存储工单数据
if 'tickets' not in st.session_state:
    # 初始化默认数据
    st.session_state.tickets = pd.DataFrame({
        'ID': range(1, 189),
        '描述': ['问题描述...'] * 188,
        '优先级': ['中'] * 188,
        '状态': ['待处理'] * 188,
        '负责人': ['未指派'] * 188,
        '创建时间': pd.date_range(start='2024-01-01', periods=188, freq='h'),
        '更新时间': pd.date_range(start='2024-01-01', periods=188, freq='h'),
        '预计解决时间': pd.date_range(start='2024-01-02', periods=188, freq='h')
    })

# 计算工单统计数据
if not st.session_state.tickets.empty:
    # 待处理工单数量
    pending_count = len(st.session_state.tickets[st.session_state.tickets['状态'] == '待处理'])
    
    # 计算平均响应时间（假设响应时间为创建时间到当前时间的差值）
    current_time = pd.Timestamp.now()
    response_times = current_time - pd.to_datetime(st.session_state.tickets['创建时间'])
    avg_response_time = response_times.mean().total_seconds() / 3600  # 转换为小时
    avg_response_time = round(avg_response_time, 2)
else:
    pending_count = 0
    avg_response_time = 0

# 使用列布局适配移动端
col1, col2 = st.columns([1, 1])

with col1:
    st.metric("待处理工单", pending_count)
    
with col2:
    st.metric("平均响应时间", f"{avg_response_time}小时")

# 工单数据 schema
ticket_schema = {
    "ID": "int",           # 工单编号
    "描述": "str",         # 问题描述
    "优先级": "category",  # 高/中/低
    "状态": "category",    # 待处理/处理中/已解决
    "负责人": "str",       # 指派给谁
    "创建时间": "datetime",
    "更新时间": "datetime",
    "预计解决时间": "datetime"
}

# 添加筛选器
st.subheader("工单数据")

# 优先级筛选
priority_filter = st.multiselect(
    "筛选优先级",
    options=["高", "中", "低"],
    default=["高", "中", "低"]
)

# 状态筛选
status_filter = st.multiselect(
    "筛选状态",
    options=["待处理", "处理中", "已解决"],
    default=["待处理", "处理中", "已解决"]
)

# 应用筛选
filtered_df = st.session_state.tickets[
    (st.session_state.tickets['优先级'].isin(priority_filter)) &
    (st.session_state.tickets['状态'].isin(status_filter))
]

# 可编辑表格配置
edited_df = st.data_editor(
    filtered_df,
    num_rows="dynamic",
    width='stretch',
    key="ticket_editor"
)

# 保存编辑
def process_ticket():
    # 如果使用了筛选器，需要更新原始数据集中的对应行
    if len(filtered_df) != len(st.session_state.tickets):
        # 遍历编辑后的行，更新原始数据
        for idx, row in edited_df.iterrows():
            # 找到原始数据中对应的行（根据ID）
            original_idx = st.session_state.tickets[st.session_state.tickets['ID'] == row['ID']].index
            if not original_idx.empty:
                # 更新行数据
                st.session_state.tickets.loc[original_idx[0]] = row
                # 更新更新时间
                st.session_state.tickets.loc[original_idx[0], '更新时间'] = pd.Timestamp.now()
    else:
        # 没有使用筛选器，直接替换整个数据集
        st.session_state.tickets = edited_df
        # 更新所有行的更新时间
        st.session_state.tickets['更新时间'] = pd.Timestamp.now()

if st.button("保存更改"):
    try:
        # 工单操作逻辑
        process_ticket()
        st.success("工单已更新！")
        st.rerun()
    except Exception as e:
        st.error(f"操作失败: {str(e)}")
        st.info("请联系管理员")

# 邮件通知
def send_email_notification():
    # 发送邮件逻辑
    # 这里可以添加实际的邮件发送代码
    pass

if st.button("发送提醒"):
    try:
        # 发送邮件逻辑
        send_email_notification()
        st.success("已发送邮件通知！")
    except Exception as e:
        st.error(f"操作失败: {str(e)}")
        st.info("请检查网络连接或联系管理员")

# 导出功能
st.subheader("数据导出")
col1, col2 = st.columns([1, 1])

with col1:
    if st.button("导出为 CSV"):
        try:
            csv = st.session_state.tickets.to_csv(index=False)
            st.download_button(
                label="下载 CSV 文件",
                data=csv,
                file_name="tickets.csv",
                mime="text/csv"
            )
        except Exception as e:
            st.error(f"导出失败: {str(e)}")

with col2:
    if st.button("导出为 Excel"):
        try:
            # 检查是否安装了 openpyxl
            try:
                import openpyxl
                
                # 创建 BytesIO 对象
                excel_buffer = BytesIO()
                st.session_state.tickets.to_excel(excel_buffer, index=False)
                excel_buffer.seek(0)
                
                st.download_button(
                    label="下载 Excel 文件",
                    data=excel_buffer,
                    file_name="tickets.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except ImportError:
                st.error("请安装 openpyxl 库以导出 Excel 文件: pip install openpyxl")
        except Exception as e:
            st.error(f"导出失败: {str(e)}")

# 工单统计信息
st.subheader("工单统计")
if not st.session_state.tickets.empty:
    # 按状态统计
    status_counts = st.session_state.tickets['状态'].value_counts()
    st.bar_chart(status_counts)
    
    # 按优先级统计
    priority_counts = st.session_state.tickets['优先级'].value_counts()
    st.bar_chart(priority_counts)
    
    # 按负责人统计
    if '负责人' in st.session_state.tickets.columns:
        assignee_counts = st.session_state.tickets['负责人'].value_counts()
        st.bar_chart(assignee_counts)
    
    # 时间趋势分析
    st.subheader("时间趋势分析")
    # 转换创建时间为日期
    st.session_state.tickets['创建日期'] = pd.to_datetime(st.session_state.tickets['创建时间']).dt.date
    # 按日期统计工单数量
    daily_counts = st.session_state.tickets.groupby('创建日期').size()
    st.line_chart(daily_counts)