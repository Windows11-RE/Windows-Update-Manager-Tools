@echo off 
chcp 65001 >nul 
setlocal 
 
REM 创建临时目录 
set "TEMP_DIR=%TEMP%\WindowsUpdateManager_Install_%RANDOM%" 
mkdir "%TEMP_DIR%" 
 
REM 解压文件到临时目录 
echo 正在准备安装文件... 
 
REM 这里需要将便携版文件嵌入到批处理中 
REM 由于批处理限制，我们使用外部文件方式 
 
if not exist "WindowsUpdateManager_Portable" ( 
    echo ❌ 安装文件不完整，请重新下载安装程序 
    pause 
    exit /b 1 
) 
 
REM 复制便携版到临时目录 
xcopy "WindowsUpdateManager_Portable" "%TEMP_DIR%\WindowsUpdateManager_Portable\" /E /I /H /Y >nul 
 
REM 复制安装脚本 
copy "installer_temp.bat" "%TEMP_DIR%\installer_temp.bat" >nul 
 
REM 运行安装脚本 
cd /d "%TEMP_DIR%" 
call installer_temp.bat 
 
REM 清理临时文件 
cd /d "%~dp0" 
rmdir /s /q "%TEMP_DIR%" >nul 2>&1 
