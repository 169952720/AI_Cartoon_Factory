#!/usr/bin/env python3
"""
修复文件缩进问题
"""

import os

# 读取文件
def fix_indentation(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 修复缩进
    fixed_lines = []
    for line in lines:
        # 去除多余的空格，只保留一个空格作为缩进
        fixed_line = line.rstrip()
        # 计算缩进级别
        indent_level = 0
        for char in fixed_line:
            if char == ' ':
                indent_level += 1
            else:
                break
        # 重新计算缩进（4空格为一个缩进级别）
        new_indent = ' ' * (indent_level // 4 * 4)
        # 重建行
        fixed_line = new_indent + fixed_line.lstrip()
        fixed_lines.append(fixed_line + '\n')
    
    # 写入修复后的文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.writelines(fixed_lines)
    
    print(f"已修复缩进并保存到 {output_file}")

if __name__ == "__main__":
    input_file = "ai_comic_auto_optimizer.py"
    output_file = "ai_comic_auto_optimizer_fixed.py"
    fix_indentation(input_file, output_file)
