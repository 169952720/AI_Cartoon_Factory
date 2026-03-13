import os

def fix_html_encoding(file_path):
    """修复文件中的HTML编码问题"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        content = content.replace('&gt;', '>')
        content = content.replace('&lt;', '<')
        content = content.replace('&amp;', '&')
        content = content.replace('&quot;', '"')
        content = content.replace('&#39;', "'")
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ 已修复: {file_path}")
            return True
        else:
            print(f"- 无需修复: {file_path}")
            return False
    except Exception as e:
        print(f"✗ 处理失败: {file_path}, 错误: {e}")
        return False

def main():
    """修复所有Python文件"""
    base_dir = r"d:\AI_Cartoon_Factory\ai-novel-to-cartoon"
    
    files_to_fix = [
        os.path.join(base_dir, "src", "character_db", "template_library.py"),
        os.path.join(base_dir, "src", "character_db", "genetic_engine.py"),
        os.path.join(base_dir, "src", "character_db", "version_control.py"),
        os.path.join(base_dir, "src", "character_db", "search_engine.py"),
        os.path.join(base_dir, "src", "character_db", "db_manager.py"),
        os.path.join(base_dir, "src", "interaction", "danmaku_manager.py"),
        os.path.join(base_dir, "src", "interaction", "like_manager.py"),
        os.path.join(base_dir, "app_enhanced.py"),
    ]
    
    print("开始修复HTML编码问题...\n")
    
    fixed_count = 0
    for file_path in files_to_fix:
        if os.path.exists(file_path):
            if fix_html_encoding(file_path):
                fixed_count += 1
        else:
            print(f"? 文件不存在: {file_path}")
    
    print(f"\n完成！共修复 {fixed_count} 个文件。")

if __name__ == "__main__":
    main()
