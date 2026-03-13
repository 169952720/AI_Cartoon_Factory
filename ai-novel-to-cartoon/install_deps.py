#!/usr/bin/env python3
import subprocess
import sys

# 安装必要的依赖包
deps = [
    'streamlit',
    'plotly',
    'pandas',
    'numpy',
    'Pillow',
    'requests',
    'opencv-python'
]

print("安装必要的依赖包...")
for dep in deps:
    print(f"安装 {dep}...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", dep],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print(f"✓ {dep} 安装成功")
    else:
        print(f"✗ {dep} 安装失败: {result.stderr}")

print("\n检查安装结果...")
try:
    import streamlit
    import plotly
    import pandas
    import numpy
    from PIL import Image
    import requests
    import cv2
    print("✓ 所有依赖包安装成功！")
except ImportError as e:
    print(f"✗ 安装失败: {e}")
