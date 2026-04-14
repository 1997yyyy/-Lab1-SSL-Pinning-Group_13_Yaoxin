@echo off
chcp 65001 >nul
title SSL Pinning 服务端
color 0A

echo ========================================
echo   🔐 SSL Pinning 服务端启动器
echo ========================================
echo   A = 合法证书（客户端正常通过）
echo   B = 无效证书（用于测试拦截）
echo ========================================
echo.

set /p choice=请输入 A 或 B 后回车: 
if /i "%choice%"=="A" goto start_A
if /i "%choice%"=="B" goto start_B

echo ❌ 输入无效，退出。
pause
exit

:start_A
echo 🚀 正在启动服务端 [证书 A]...
python server.py A
pause
exit

:start_B
echo 🚀 正在启动服务端 [证书 B]...
python server.py B
pause
exit