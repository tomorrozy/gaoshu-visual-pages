@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"

set "PY=python"
where python >nul 2>nul
if errorlevel 1 set "PY=py -3"

%PY% -c "import sys" >nul 2>nul
if errorlevel 1 (
  echo.
  echo [错误] 没有找到 Python 3。
  echo 请先安装 Python 3，或把 python.exe 加到系统 PATH 后再运行本文件。
  echo.
  pause
  exit /b 1
)

echo.
echo 正在启动局域网服务，请不要关闭这个窗口...
echo.
%PY% "%~dp0serve_lan.py" --port 8765
echo.
echo 服务已停止。
pause
