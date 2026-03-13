#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建桌面快捷方式 - 使用VBScript
"""

import os
from pathlib import Path

def main():
    """主函数"""
    desktop_path = Path.home() / "Desktop"
    
    vbs_content = '''Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

desktopPath = WshShell.SpecialFolders("Desktop")
targetPath = desktopPath & "\\AI_Cartoon_Factory\\run_desktop.bat"
shortcutPath = desktopPath & "\\AI漫剧生成系统.lnk"
workingDir = desktopPath & "\\AI_Cartoon_Factory"

If fso.FileExists(targetPath) Then
    Set shortcut = WshShell.CreateShortcut(shortcutPath)
    shortcut.TargetPath = targetPath
    shortcut.WorkingDirectory = workingDir
    shortcut.Description = "AI漫剧生成系统 - 一键启动"
    shortcut.Save
    WScript.Echo "快捷方式创建成功！"
Else
    WScript.Echo "错误: 未找到启动文件！"
End If
'''
    
    vbs_file = desktop_path / "temp_create_shortcut.vbs"
    with open(vbs_file, 'w', encoding='gbk') as f:
        f.write(vbs_content)
    
    print(f"[信息] 正在创建快捷方式...")
    result = os.system(f'cscript //Nologo "{vbs_file}"')
    
    if vbs_file.exists():
        vbs_file.unlink()
    
    if result == 0:
        print("[√] 快捷方式创建成功！")
        print(f"[位置] {desktop_path / 'AI漫剧生成系统.lnk'}")
    else:
        print("[×] 快捷方式创建失败")
        print("[提示] 您可以手动创建快捷方式，或者使用桌面上的 '启动AI漫剧系统.bat'")
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
