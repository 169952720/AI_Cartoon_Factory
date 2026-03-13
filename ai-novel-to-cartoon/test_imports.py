import os
import sys

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("=== 测试模块导入 ===")

# 测试基本导入
try:
    import streamlit
    print("✓ streamlit 导入成功")
except ImportError as e:
    print(f"✗ streamlit 导入失败: {e}")

try:
    import pandas
    print("✓ pandas 导入成功")
except ImportError as e:
    print(f"✗ pandas 导入失败: {e}")

try:
    import plotly
    print("✓ plotly 导入成功")
except ImportError as e:
    print(f"✗ plotly 导入失败: {e}")

# 测试自定义模块
try:
    from utils.helpers import generate_id
    print("✓ utils.helpers 导入成功")
except ImportError as e:
    print(f"✗ utils.helpers 导入失败: {e}")

try:
    from services.data_manager import DataManager
    print("✓ services.data_manager 导入成功")
except ImportError as e:
    print(f"✗ services.data_manager 导入失败: {e}")

# 测试pages模块
try:
    from pages.dashboard import render_dashboard
    print("✓ pages.dashboard 导入成功")
except ImportError as e:
    print(f"✗ pages.dashboard 导入失败: {e}")

try:
    from pages.characters import render_characters
    print("✓ pages.characters 导入成功")
except ImportError as e:
    print(f"✗ pages.characters 导入失败: {e}")

try:
    from pages.script_generator import render_script_generator
    print("✓ pages.script_generator 导入成功")
except ImportError as e:
    print(f"✗ pages.script_generator 导入失败: {e}")

print("=== 导入测试完成 ===")
