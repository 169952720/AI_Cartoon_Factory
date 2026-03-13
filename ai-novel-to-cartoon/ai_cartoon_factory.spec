# -*- mode: python ; coding: utf-8 -*-
"""
AI漫剧生成系统 - PyInstaller配置文件
"""

import os
import sys
from pathlib import Path

block_cipher = None

# 获取项目根目录
project_root = Path(__file__).parent

# 数据文件和目录
datas = [
    (str(project_root / 'assets'), 'assets'),
    (str(project_root / 'config'), 'config'),
    (str(project_root / 'output'), 'output'),
]

# 隐藏导入
hiddenimports = [
    'streamlit',
    'streamlit.runtime',
    'streamlit.web',
    'streamlit.elements',
    'pandas',
    'numpy',
    'PIL',
    'cv2',
    'moviepy',
    'requests',
    'beautifulsoup4',
    'lxml',
    'dotenv',
    'volcengine',
    'pydub',
    'tqdm',
    'colorama',
]

a = Analysis(
    ['app_enhanced.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AI_Cartoon_Factory',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
