import streamlit as st

# 简单的Streamlit测试
st.title("Streamlit测试")
st.write("如果看到这个消息，Streamlit正常运行！")

# 测试Session State
if 'count' not in st.session_state:
    st.session_state.count = 0

# 测试按钮
if st.button("增加计数"):
    st.session_state.count += 1
    st.success(f"计数: {st.session_state.count}")

st.write(f"当前计数: {st.session_state.count}")