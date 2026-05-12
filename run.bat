@echo off
REM Streamlit WebApp 启动脚本（Windows）
REM 用法: 双击本文件或在cmd中运行

echo.
echo ========================================
echo  脑功能网络诊断系统 - Web应用启动
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查Streamlit
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo [提示] 首次运行，正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

echo [✓] 环境检查完成
echo.
echo [启动中...] 在浏览器中打开 http://localhost:8501
echo.

REM 启动Streamlit应用
streamlit run app.py

pause
