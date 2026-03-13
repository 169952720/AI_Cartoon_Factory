@echo off
chcp 65001 >nul
echo ========================================
echo 🎬 AI漫剧生成系统 - 启动脚本
echo ========================================
echo.
echo [信息] 正在启动AI漫剧生成系统...
echo [提示] 浏览器将自动打开，如未打开请手动访问: http://localhost:8501
echo.

python -m streamlit run main_app.py --server.port 8501 --browser.gatherUsageStats=false

if errorlevel 1 (
    echo.
    echo [错误] 程序异常退出！
    pause
)
