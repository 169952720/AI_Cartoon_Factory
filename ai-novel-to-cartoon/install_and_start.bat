@echo off
chcp 65001 >nul
echo ========================================
echo 🎬 AI漫剧生成系统 - 安装与启动脚本
echo ========================================
echo.

:: 检查Python是否安装
echo [检查] Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Python未安装，请先安装Python 3.8+
    pause
    exit /b 1
)
echo [成功] Python环境正常

:: 安装必要的依赖
echo [安装] 必要的Python包...
pip install --upgrade pip
pip install streamlit pandas plotly pillow requests

if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [成功] 依赖安装完成

:: 启动应用
echo [启动] AI漫剧生成系统...
echo [提示] 浏览器将自动打开，如未打开请手动访问: http://localhost:8501
echo.

python -m streamlit run main_app.py --server.port 8501 --browser.gatherUsageStats=false

if errorlevel 1 (
    echo.
    echo [错误] 程序异常退出！
    pause
)
