import streamlit as st

# 最基础的Streamlit测试
st.title("基础Streamlit测试")
st.write("Hello, Streamlit!")

# 测试Session State
if 'count' not in st.session_state:
    st.session_state.count = 0

# 测试按钮
if st.button("点击增加计数"):
    st.session_state.count += 1
    st.write(f"计数: {st.session_state.count}")

st.write(f"当前计数: {st.session_state.count}")