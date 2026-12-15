@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   高数可视化网页 · 公网访问（临时演示链接）
echo ============================================================
echo.
echo 这个窗口会建立一条 SSH 公网隧道，稍后会出现一个
echo   https://xxxxx.lhr.life
echo 形式的网址；这个网址在手机流量 / 外网也能打开。
echo 注意：每次重新启动，网址都会变化，只适合演示或临时分享。
echo.

where ssh >nul 2>nul
if errorlevel 1 (
  echo [错误] 没有找到 Windows OpenSSH 的 ssh.exe。
  echo 请在“设置 - 应用 - 可选功能”里安装 OpenSSH 客户端后再试。
  pause
  exit /b 1
)

rem 检查本地服务是否已经启动（默认 8765）
powershell -NoProfile -Command "try { $r=Invoke-WebRequest 'http://127.0.0.1:8765/' -UseBasicParsing -TimeoutSec 2; if($r.StatusCode -eq 200){exit 0} } catch {}; exit 1"
if errorlevel 1 (
  echo 本地服务未启动，正在打开“启动局域网访问.bat”...
  start "高数可视化网页-本地服务" cmd /k "%~dp0启动局域网访问.bat"
  timeout /t 4 >nul
)

echo.
echo 正在建立公网隧道，请稍等...
echo 建立成功后，请复制窗口里显示的 https://xxxxx.lhr.life 网址。
echo 保持本窗口打开；按 Ctrl+C 或关闭窗口即断开公网访问。
echo.
ssh -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -R 80:localhost:8765 nokey@localhost.run
echo.
echo 公网隧道已断开。
pause
