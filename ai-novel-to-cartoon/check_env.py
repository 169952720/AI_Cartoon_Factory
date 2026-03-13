import sys
import os

print("=== 环境检查 ===")
print(f"Python版本: {sys.version}")
print(f"当前目录: {os.getcwd()}")

# 检查Streamlit是否安装
try:
    import streamlit
    print(f"Streamlit版本: {streamlit.__version__}")
except ImportError:
    print("错误: Streamlit未安装")

# 检查其他依赖
try:
    import pandas
    print(f"Pandas版本: {pandas.__version__}")
except ImportError:
    print("错误: Pandas未安装")

try:
    import plotly
    print(f"Plotly版本: {plotly.__version__}")
except ImportError:
    print("错误: Plotly未安装")

print("=== 环境检查完成 ===")
