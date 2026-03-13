@echo off
chcp 65001 >nul
echo ========================================
echo AI漫剧生成系统 - 桌面版
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 未找到虚拟环境！
    echo 请先运行: python -m venv venv
    echo 然后运行: venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

echo [信息] 启动AI漫剧生成系统...
echo.

REM 激活虚拟环境并运行
call venv\Scripts\activate.bat
cd /d "%~dp0"
set STREAMLIT_SERVER_HEADLESS=false
set STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

echo [信息] 正在启动Web服务器...
echo [提示] 浏览器将自动打开，如未打开请手动访问: http://localhost:8501
echo.

venv\Scripts\python.exe -m streamlit run app_enhanced.py --server.port 8501

if errorlevel 1 (
    echo.
    echo [错误] 程序异常退出！
    pause
)
