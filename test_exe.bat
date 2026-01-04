@echo off
chcp 65001 >nul
echo ========================================
echo Windows Update管理工具 - EXE测试脚本
echo ========================================
echo.

echo 正在检查EXE文件...
if not exist "dist\WindowsUpdateManager\WindowsUpdateManager.exe" (
    echo ❌ EXE文件不存在
    echo 请先运行 build_exe.bat 或 build_all.bat
    pause
    exit /b 1
)

echo ✅ EXE文件存在
echo.

echo 📊 文件信息：
for %%A in ("dist\WindowsUpdateManager\WindowsUpdateManager.exe") do (
    echo    文件大小：%%~zA 字节
    echo    修改时间：%%~tA
)

echo.
echo 📁 程序目录内容：
dir "dist\WindowsUpdateManager" /b

echo.
echo 🧪 启动测试...
echo 正在启动EXE程序进行测试...
echo 请在程序中测试各项功能：
echo.
echo ✅ 基本功能测试：
echo   - 程序是否正常启动
echo   - 界面是否正常显示
echo   - 主题切换是否工作
echo.
echo ✅ 核心功能测试：
echo   - 更新检测功能
echo   - 设置修改功能
echo   - 系统信息显示
echo   - 日志查看功能
echo.
echo ✅ 高级功能测试：
echo   - 后台运行功能
echo   - 托盘图标显示
echo   - 智能决策助手
echo.
echo 按任意键启动程序...
pause >nul

echo.
echo 正在启动程序...
start "" "dist\WindowsUpdateManager\WindowsUpdateManager.exe"

echo.
echo 程序已启动！
echo.
echo 测试完成后，请检查：
echo 1. 程序是否正常运行
echo 2. 所有功能是否可用
echo 3. 是否有错误提示
echo 4. 退出是否正常
echo.
echo 如果测试通过，可以继续创建安装程序。
echo.
pause