@echo off
chcp 65001 >nul
echo ========================================
echo Windows Update管理工具 - 简易安装程序制作
echo ========================================
echo.

echo 正在检查便携版文件...
if not exist "WindowsUpdateManager_Portable\WindowsUpdateManager.exe" (
    echo ❌ 便携版文件不存在
    echo 请先运行 create_portable.bat
    pause
    exit /b 1
)

echo ✅ 便携版文件存在
echo.

echo 正在创建安装程序...

REM 创建安装程序目录
if exist "WindowsUpdateManager_Installer" rmdir /s /q "WindowsUpdateManager_Installer"
mkdir "WindowsUpdateManager_Installer"

echo 正在复制安装文件...
xcopy "WindowsUpdateManager_Portable" "WindowsUpdateManager_Installer\WindowsUpdateManager_Portable\" /E /I /H /Y >nul

echo 正在创建安装脚本...
echo @echo off > "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo chcp 65001 ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ======================================== >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo Windows Update管理工具 - 安装程序 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ======================================== >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 检查管理员权限 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo net session ^>nul 2^>^&1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if %%errorLevel%% neq 0 ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo ❌ 此程序需要管理员权限才能安装 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 请右键点击安装程序，选择"以管理员身份运行" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     pause >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     exit /b 1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 检查系统版本 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo for /f "tokens=4-5 delims=. " %%%%i in ^('ver'^) do set VERSION=%%%%i.%%%%j >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if "%%VERSION%%" lss "10.0" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo ❌ 此程序需要Windows 10或更高版本 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 当前系统版本不受支持 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     pause >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     exit /b 1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ✅ 权限和系统检查通过 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 获取系统盘符 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo for /f "tokens=2 delims==" %%%%a in ^('wmic os get SystemDrive /value'^) do set SYSTEMDRIVE=%%%%a >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo set "INSTALL_DIR=%%SYSTEMDRIVE%%\Program Files\WindowsUpdateManager" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 安装目录：%%INSTALL_DIR%% >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 检查是否已安装 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if exist "%%INSTALL_DIR%%\WindowsUpdateManager.exe" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 检测到已安装的版本 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     set /p "CHOICE=是否要覆盖安装？^(Y/N^): " >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     if /i "%%CHOICE%%" neq "Y" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo         echo 安装已取消 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo         pause >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo         exit /b 0 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 正在停止现有程序... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     taskkill /f /im WindowsUpdateManager.exe ^>nul 2^>^&1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 正在创建安装目录... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if not exist "%%INSTALL_DIR%%" mkdir "%%INSTALL_DIR%%" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 正在安装程序文件... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 这可能需要几分钟时间，请耐心等待... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 复制文件到安装目录 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo xcopy "%%~dp0WindowsUpdateManager_Portable\*" "%%INSTALL_DIR%%\" /E /I /H /Y ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if not exist "%%INSTALL_DIR%%\WindowsUpdateManager.exe" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo ❌ 安装失败，程序文件未正确复制 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     pause >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     exit /b 1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ✅ 程序文件安装完成 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 创建桌面快捷方式 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo set /p "CREATE_DESKTOP=是否创建桌面快捷方式？^(Y/N^): " >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if /i "%%CREATE_DESKTOP%%" equ "Y" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 正在创建桌面快捷方式... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut^('%%USERPROFILE%%\Desktop\Windows Update管理工具.lnk'^); $Shortcut.TargetPath = '%%INSTALL_DIR%%\WindowsUpdateManager.exe'; $Shortcut.Save^(^)" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 创建开始菜单快捷方式 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo set /p "CREATE_STARTMENU=是否创建开始菜单快捷方式？^(Y/N^): " >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if /i "%%CREATE_STARTMENU%%" equ "Y" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 正在创建开始菜单快捷方式... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     if not exist "%%APPDATA%%\Microsoft\Windows\Start Menu\Programs\Windows Update管理工具" mkdir "%%APPDATA%%\Microsoft\Windows\Start Menu\Programs\Windows Update管理工具" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut^('%%APPDATA%%\Microsoft\Windows\Start Menu\Programs\Windows Update管理工具\Windows Update管理工具.lnk'^); $Shortcut.TargetPath = '%%INSTALL_DIR%%\WindowsUpdateManager.exe'; $Shortcut.Save^(^)" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut^('%%APPDATA%%\Microsoft\Windows\Start Menu\Programs\Windows Update管理工具\使用说明.lnk'^); $Shortcut.TargetPath = '%%INSTALL_DIR%%\USER_GUIDE.md'; $Shortcut.Save^(^)" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 设置开机自启动 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo set /p "CREATE_AUTOSTART=是否设置开机自启动？^(Y/N^): " >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if /i "%%CREATE_AUTOSTART%%" equ "Y" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     echo 正在设置开机自启动... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     schtasks /create /tn "WindowsUpdateManager" /tr "%%INSTALL_DIR%%\WindowsUpdateManager.exe" /sc onlogon /ru SYSTEM /f ^>nul 2^>^&1 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     if %%errorLevel%% equ 0 ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo         echo ✅ 开机自启动设置成功 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     ^) else ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo         echo ⚠️ 开机自启动设置失败，可在程序中手动设置 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 添加到程序列表 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 正在注册程序信息... >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /v "DisplayName" /t REG_SZ /d "Windows Update管理工具" /f ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /v "Publisher" /t REG_SZ /d "Windows Update Manager Team" /f ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /v "InstallLocation" /t REG_SZ /d "%%INSTALL_DIR%%" /f ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /v "UninstallString" /t REG_SZ /d "%%INSTALL_DIR%%\uninstall.bat" /f ^>nul >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo REM 创建卸载脚本 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo @echo off ^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo chcp 65001 ^^^>nul ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo echo 正在卸载Windows Update管理工具... ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo taskkill /f /im WindowsUpdateManager.exe ^^^>nul 2^^^>^^^&1 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo schtasks /delete /tn "WindowsUpdateManager" /f ^^^>nul 2^^^>^^^&1 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo del "%%%%USERPROFILE%%%%\Desktop\Windows Update管理工具.lnk" ^^^>nul 2^^^>^^^&1 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo rmdir /s /q "%%%%APPDATA%%%%\Microsoft\Windows\Start Menu\Programs\Windows Update管理工具" ^^^>nul 2^^^>^^^&1 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo reg delete "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\WindowsUpdateManager" /f ^^^>nul 2^^^>^^^&1 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo rmdir /s /q "%%INSTALL_DIR%%" ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo echo 卸载完成 ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo pause ^^^> "%%INSTALL_DIR%%\uninstall.bat" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ======================================== >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 🎉 安装完成！ >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo ======================================== >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 安装位置：%%INSTALL_DIR%% >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 🚀 启动程序： >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo   双击桌面快捷方式或从开始菜单启动 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo   或直接运行：%%INSTALL_DIR%%\WindowsUpdateManager.exe >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 📚 使用说明： >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo   查看：%%INSTALL_DIR%%\USER_GUIDE.md >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 🗑️ 卸载程序： >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo   运行：%%INSTALL_DIR%%\uninstall.bat >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo   或通过"程序和功能"卸载 >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo set /p "RUN_NOW=是否立即运行程序？^(Y/N^): " >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo if /i "%%RUN_NOW%%" equ "Y" ^( >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo     start "" "%%INSTALL_DIR%%\WindowsUpdateManager.exe" >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo ^) >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo. >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo echo 感谢使用Windows Update管理工具！ >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"
echo pause >> "WindowsUpdateManager_Installer\WindowsUpdateManager_Installer.bat"

echo 正在创建安装说明...
echo # Windows Update管理工具 - 安装程序 > "WindowsUpdateManager_Installer\README.txt"
echo. >> "WindowsUpdateManager_Installer\README.txt"
echo ## 安装方法 >> "WindowsUpdateManager_Installer\README.txt"
echo 1. 以管理员身份运行 WindowsUpdateManager_Installer.bat >> "WindowsUpdateManager_Installer\README.txt"
echo 2. 按提示完成安装 >> "WindowsUpdateManager_Installer\README.txt"
echo 3. 程序将自动安装到系统盘（C盘） >> "WindowsUpdateManager_Installer\README.txt"
echo. >> "WindowsUpdateManager_Installer\README.txt"
echo ## 系统要求 >> "WindowsUpdateManager_Installer\README.txt"
echo - Windows 10 或更高版本 >> "WindowsUpdateManager_Installer\README.txt"
echo - 管理员权限 >> "WindowsUpdateManager_Installer\README.txt"
echo - 约100MB可用磁盘空间 >> "WindowsUpdateManager_Installer\README.txt"
echo. >> "WindowsUpdateManager_Installer\README.txt"
echo ## 安装特性 >> "WindowsUpdateManager_Installer\README.txt"
echo - 只能安装在系统盘（按需求设计） >> "WindowsUpdateManager_Installer\README.txt"
echo - 支持创建桌面和开始菜单快捷方式 >> "WindowsUpdateManager_Installer\README.txt"
echo - 支持设置开机自启动 >> "WindowsUpdateManager_Installer\README.txt"
echo - 包含完整的卸载程序 >> "WindowsUpdateManager_Installer\README.txt"

echo.
echo ✅ 安装程序制作完成！
echo.
echo 📁 安装程序目录：WindowsUpdateManager_Installer\
echo.
echo 📋 包含文件：
echo ✅ WindowsUpdateManager_Installer.bat - 主安装脚本
echo ✅ WindowsUpdateManager_Portable\ - 程序文件
echo ✅ README.txt - 安装说明
echo.
echo 🚀 使用方法：
echo 1. 将整个WindowsUpdateManager_Installer文件夹复制给用户
echo 2. 用户以管理员身份运行WindowsUpdateManager_Installer.bat
echo 3. 按提示完成安装
echo.
echo 📋 安装特性：
echo ✅ 需要管理员权限
echo ✅ 只能安装在系统盘（C盘）
echo ✅ 支持Windows 10/11系统
echo ✅ 包含完整的卸载程序
echo ✅ 可选择安装组件
echo ✅ 自动创建快捷方式
echo ✅ 支持开机自启动设置
echo.
pause