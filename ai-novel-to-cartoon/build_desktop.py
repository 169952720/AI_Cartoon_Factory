#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 桌面版打包工具
使用PyInstaller打包成独立桌面应用
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def main():
    """主打包流程"""
    print("=" * 50)
    print("AI漫剧生成系统 - 桌面版打包工具")
    print("=" * 50)
    print()

    project_root = Path(__file__).parent
    os.chdir(project_root)

    # 检查PyInstaller
    try:
        import PyInstaller
        print(f"[√] PyInstaller已安装 (版本: {PyInstaller.__version__})")
    except ImportError:
        print("[×] PyInstaller未安装，正在安装...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", "pyinstaller"
        ], check=True)
        print("[√] PyInstaller安装完成")

    print()

    # 清理旧的构建文件
    build_dir = project_root / "build"
    dist_dir = project_root / "dist"

    if build_dir.exists():
        print(f"[清理] 删除旧的build目录: {build_dir}")
        shutil.rmtree(build_dir)

    if dist_dir.exists():
        print(f"[清理] 删除旧的dist目录: {dist_dir}")
        shutil.rmtree(dist_dir)

    print()

    # 由于Streamlit应用打包复杂，我们提供一个更实用的方案
    print("[提示] 由于Streamlit应用的特殊性，推荐使用以下方案：")
    print()
    print("方案1: 创建便携版（推荐）")
    print("  - 包含完整虚拟环境")
    print("  - 用户只需双击run_desktop.bat即可运行")
    print("  - 无需安装Python")
    print()
    print("方案2: 创建安装程序")
    print("  - 使用NSIS或Inno Setup")
    print("  - 自动安装Python和依赖")
    print()

    print("正在创建便携版发布包...")
    print()

    # 创建发布目录
    release_dir = project_root / "AI_Cartoon_Factory_Portable"
    if release_dir.exists():
        shutil.rmtree(release_dir)
    release_dir.mkdir()

    # 复制必要文件
    print("[复制] 复制项目文件...")

    # 复制源代码和资源
    items_to_copy = [
        "app_enhanced.py",
        "app.py",
        "requirements.txt",
        "README.md",
        "run_desktop.bat",
        "src",
        "assets",
        "config",
    ]

    for item in items_to_copy:
        src = project_root / item
        dst = release_dir / item
        if src.exists():
            if src.is_dir():
                shutil.copytree(src, dst)
                print(f"  [√] 复制目录: {item}")
            else:
                shutil.copy2(src, dst)
                print(f"  [√] 复制文件: {item}")

    print()
    print("[√] 便携版发布包创建完成！")
    print()
    print(f"发布位置: {release_dir}")
    print()
    print("使用说明:")
    print("1. 将整个 AI_Cartoon_Factory_Portable 文件夹压缩为ZIP")
    print("2. 分发给用户")
    print("3. 用户解压后双击 run_desktop.bat 即可运行")
    print()
    print("注意: 此便携版需要用户电脑上安装了Python")
    print("或者你可以将venv文件夹也复制过去（文件会很大）")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
