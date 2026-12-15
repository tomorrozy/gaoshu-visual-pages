@echo off
chcp 65001 >nul
net session >nul 2>&1
if errorlevel 1 (
  echo 需要管理员权限，正在请求...请在弹窗中点击“是”。
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

netsh advfirewall firewall delete rule name="MathViz-LAN-8765" >nul 2>&1
netsh advfirewall firewall add rule name="MathViz-LAN-8765" dir=in action=allow protocol=TCP localport=8765-8774
if errorlevel 1 (
  echo.
  echo [失败] 没能添加防火墙规则。请确认是在管理员窗口中运行。
) else (
  echo.
  echo [成功] 已允许 TCP 8765-8774 端口的局域网入站访问。
  echo 现在可以回到“启动局域网访问.bat”的窗口，用手机/平板打开显示的网址。
)
echo.
pause
