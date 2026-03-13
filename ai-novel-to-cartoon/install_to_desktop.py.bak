#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 桌面安装脚本
将应用安装到桌面，创建快捷方式
"""

import os
import sys
import shutil
from pathlib import Path
import ctypes
from ctypes import wintypes


def get_desktop_path():
    """获取桌面路径"""
    try:
        CSIDL_DESKTOP = 0
        SHGFP_TYPE_CURRENT = 0
        buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_DESKTOP, None, SHGFP_TYPE_CURRENT, buf)
        return Path(buf.value)
    except Exception:
        return Path.home() / "Desktop"


def create_shortcut(target_path, shortcut_path, description="AI漫剧生成系统"):
    """创建Windows快捷方式"""
    try:
        import pythoncom
        from win32com.shell import shell, shellcon
        
        shell_link = pythoncom.CoCreateInstance(
            shell.CLSID_ShellLink,
            None,
            pythoncom.CLSCTX_INPROC_SERVER,
            shell.IID_IShellLink
        )
        
        shell_link.SetPath(str(target_path))
        shell_link.SetDescription(description)
        shell_link.SetWorkingDirectory(str(target_path.parent))
        
        persist_file = shell_link.QueryInterface(pythoncom.IID_IPersistFile)
        persist_file.Save(str(shortcut_path), 0)
        return True
    except ImportError:
        print("[提示] 未安装pywin32，跳过快捷方式创建")
        return False


def main():
    """主安装流程"""
    print("=" * 50)
    print("AI漫剧生成系统 - 桌面安装")
    print("=" * 50)
    print()
    
    project_root = Path(__file__).parent
    desktop_path = get_desktop_path()
    
    print(f"[信息] 项目位置: {project_root}")
    print(f"[信息] 桌面位置: {desktop_path}")
    print()
    
    # 1. 复制便携版到桌面
    source_portable = project_root / "AI_Cartoon_Factory_Portable"
    dest_portable = desktop_path / "AI_Cartoon_Factory"
    
    if source_portable.exists():
        print(f"[安装] 复制便携版到桌面...")
        if dest_portable.exists():
            print(f"[清理] 删除旧的安装目录...")
            shutil.rmtree(dest_portable)
        
        shutil.copytree(source_portable, dest_portable)
        print(f"[√] 便携版已复制到: {dest_portable}")
    else:
        print(f"[警告] 未找到便携版发布包，将直接复制项目文件...")
        if dest_portable.exists():
            shutil.rmtree(dest_portable)
        
        # 复制必要文件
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
        
        dest_portable.mkdir(parents=True, exist_ok=True)
        
        for item in items_to_copy:
            src = project_root / item
            dst = dest_portable / item
            if src.exists():
                if src.is_dir():
                    shutil.copytree(src, dst)
                    print(f"  [√] 复制目录: {item}")
                else:
                    shutil.copy2(src, dst)
                    print(f"  [√] 复制文件: {item}")
    
    print()
    
    # 2. 创建启动脚本的快捷方式
    bat_path = dest_portable / "run_desktop.bat"
    shortcut_path = desktop_path / "AI漫剧生成系统.lnk"
    
    if bat_path.exists():
        print(f"[快捷方式] 创建桌面快捷方式...")
        if create_shortcut(bat_path, shortcut_path):
            print(f"[√] 快捷方式已创建: {shortcut_path}")
        else:
            print(f"[提示] 请手动创建快捷方式，或直接打开: {dest_portable}")
    
    print()
    print("=" * 50)
    print("安装完成！")
    print("=" * 50)
    print()
    print("使用方法:")
    print(f"1. 打开桌面文件夹: {desktop_path}")
    print(f"2. 双击 'AI漫剧生成系统' 快捷方式")
    print(f"   或打开文件夹 'AI_Cartoon_Factory' 并双击 'run_desktop.bat'")
    print()
    print("祝您使用愉快！🎉")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
