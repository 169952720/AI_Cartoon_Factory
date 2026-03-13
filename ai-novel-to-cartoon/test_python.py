import streamlit as st

# 打印 Streamlit 版本
print(st.__version__)

# 尝试初始化页面配置
try:
    st.set_page_config(
        page_title="测试应用",
        page_icon="🎫",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    print("页面配置成功")
except Exception as e:
    print(f"页面配置失败: {e}")