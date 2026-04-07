@echo off
chcp 65001 >nul
echo ========================================
echo    股票监测工具 - Windows 环境配置
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Python 已安装
python --version
echo.

:: 创建虚拟环境
echo [2/4] 创建虚拟环境...
if exist ".venv" (
    echo       虚拟环境已存在，跳过
) else (
    python -m venv .venv
    echo       完成
)
echo.

:: 激活并安装依赖
echo [3/4] 安装依赖（使用清华镜像）...
call .venv\Scripts\activate.bat
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
if errorlevel 1 (
    echo [警告] 安装可能失败，尝试默认源...
    pip install -r requirements.txt
)
echo       完成
echo.

:: 测试运行
echo [4/4] 测试运行...
echo       按任意键启动程序测试...
pause >nul
python stock_monitor.py

echo.
echo ========================================
echo    环境配置完成！
echo ========================================
echo.
echo 使用方式:
echo   1. 直接运行: run.bat
echo   2. 打包exe: build_exe.bat
echo.
pause
