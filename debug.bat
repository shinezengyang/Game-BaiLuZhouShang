@echo off
chcp 65001 >nul
echo ========================================
echo    调试模式 - 显示详细错误信息
echo ========================================
echo.

echo [检查] Python 版本:
python --version
echo.

echo [检查] 虚拟环境是否存在:
if exist ".venv" (
    echo   虚拟环境已存在
) else (
    echo   [错误] 虚拟环境不存在，请先运行 setup_windows.bat
    pause
    exit /b 1
)
echo.

echo [激活] 虚拟环境...
call .venv\Scripts\activate.bat
echo.

echo [检查] 已安装的包:
pip list | findstr "yfinance pyinstaller"
echo.

echo [运行] 启动程序（显示错误信息）...
echo ========================================
echo.
python stock_monitor.py
echo.
echo ========================================
echo [程序已退出，错误代码: %ERRORLEVEL%]
pause
