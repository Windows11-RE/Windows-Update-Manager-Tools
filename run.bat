@echo off
chcp 65001 >nul
title Windows Update管理工具

echo ========================================
echo Windows Update管理工具
echo ========================================
echo.

REM 检查是否以管理员身份运行
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ 管理员权限检查通过
) else (
    echo ⚠️ 当前未以管理员身份运行
    echo 某些功能可能无法正常使用
    echo 建议右键选择"以管理员身份运行"
)

echo.
echo 正在启动程序...
echo.

REM 启动Python程序
python main.py

REM 如果程序异常退出，显示错误信息
if errorlevel 1 (
    echo.
    echo ❌ 程序运行出现错误
    echo 请检查：
    echo 1. Python环境是否正确安装
    echo 2. 依赖包是否完整安装
    echo 3. 查看日志文件获取详细错误信息
    echo.
    pause
)