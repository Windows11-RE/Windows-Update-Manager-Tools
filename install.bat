@echo off
chcp 65001 >nul
echo ========================================
echo Windows Update管理工具 - 安装脚本
echo ========================================
echo.

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到Python环境
    echo 请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python环境检查通过
echo.

echo 正在安装依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ 依赖包安装失败
    echo 请检查网络连接或尝试使用国内镜像源
    echo 命令: pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
    pause
    exit /b 1
)

echo ✅ 依赖包安装完成
echo.

echo 正在创建配置文件...
if not exist config.ini (
    copy config.ini.example config.ini >nul
    echo ✅ 配置文件创建完成
) else (
    echo ℹ️ 配置文件已存在，跳过创建
)

echo.
echo ========================================
echo 🎉 安装完成！
echo ========================================
echo.
echo 使用方法：
echo 1. 双击 run.bat 启动程序
echo 2. 或在命令行中运行: python main.py
echo.
echo 注意事项：
echo - 某些功能需要管理员权限
echo - 首次运行会进行初始化设置
echo - 配置文件位置: config.ini
echo.
pause