@echo off
chcp 65001 >nul
echo 更新依赖...
call .venv\Scripts\activate.bat
pip install --upgrade yfinance pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
echo 完成
pause
