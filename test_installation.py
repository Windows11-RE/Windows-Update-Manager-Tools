#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装测试脚本 - 验证Windows Update管理工具的安装和基本功能
"""

import sys
import os
import importlib
import platform
from pathlib import Path

def test_python_version():
    """测试Python版本"""
    print("🔍 检查Python版本...")
    version = sys.version_info
    
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro} (符合要求)")
        return True
    else:
        print(f"❌ Python版本: {version.major}.{version.minor}.{version.micro} (需要3.8+)")
        return False

def test_system_compatibility():
    """测试系统兼容性"""
    print("\n🔍 检查系统兼容性...")
    
    system = platform.system()
    release = platform.release()
    
    if system == "Windows":
        if release in ["10", "11"]:
            print(f"✅ 操作系统: Windows {release} (支持)")
            return True
        else:
            print(f"⚠️ 操作系统: Windows {release} (可能不完全支持)")
            return True
    else:
        print(f"❌ 操作系统: {system} (不支持，仅支持Windows)")
        return False

def test_required_modules():
    """测试必需模块"""
    print("\n🔍 检查必需模块...")
    
    required_modules = [
        'PyQt6',
        'PyQt6.QtWidgets',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'win32api',
        'win32con',
        'winreg',
        'psutil',
        'configparser',
        'pathlib',
        'logging'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} (缺失)")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n❌ 缺失模块: {', '.join(missing_modules)}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ 所有必需模块已安装")
        return True

def test_file_structure():
    """测试文件结构"""
    print("\n🔍 检查文件结构...")
    
    required_files = [
        'main.py',
        'requirements.txt',
        'config.ini.example',
        'src/__init__.py',
        'src/core/theme_manager.py',
        'src/core/background_manager.py',
        'src/core/config_manager.py',
        'src/core/windows_update.py',
        'src/ui/main_window.py',
        'src/utils/logger.py'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} (缺失)")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ 缺失文件: {', '.join(missing_files)}")
        return False
    else:
        print("\n✅ 所有必需文件存在")
        return True

def test_import_main_modules():
    """测试主要模块导入"""
    print("\n🔍 测试主要模块导入...")
    
    try:
        # 添加项目根目录到Python路径
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        # 测试导入主要模块
        from src.core.theme_manager import ThemeManager
        print("✅ ThemeManager")
        
        from src.core.config_manager import ConfigManager
        print("✅ ConfigManager")
        
        from src.core.background_manager import BackgroundManager
        print("✅ BackgroundManager")
        
        from src.core.windows_update import WindowsUpdateManager
        print("✅ WindowsUpdateManager")
        
        from src.utils.logger import setup_logger
        print("✅ Logger")
        
        print("\n✅ 所有主要模块导入成功")
        return True
        
    except Exception as e:
        print(f"\n❌ 模块导入失败: {str(e)}")
        return False

def test_basic_functionality():
    """测试基本功能"""
    print("\n🔍 测试基本功能...")
    
    try:
        # 测试配置管理器
        from src.core.config_manager import ConfigManager
        config_manager = ConfigManager()
        print("✅ 配置管理器初始化")
        
        # 测试主题管理器
        from src.core.theme_manager import ThemeManager
        theme_manager = ThemeManager(config_manager)
        current_theme = theme_manager.get_current_theme()
        print(f"✅ 主题管理器初始化 (当前主题: {current_theme})")
        
        # 测试日志系统
        from src.utils.logger import setup_logger
        logger = setup_logger()
        logger.info("测试日志记录")
        print("✅ 日志系统初始化")
        
        print("\n✅ 基本功能测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ 基本功能测试失败: {str(e)}")
        return False

def test_permissions():
    """测试权限"""
    print("\n🔍 检查权限...")
    
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        
        if is_admin:
            print("✅ 当前以管理员身份运行")
        else:
            print("⚠️ 当前未以管理员身份运行")
            print("   某些功能可能无法正常使用")
            
        return True
        
    except Exception as e:
        print(f"❌ 权限检查失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("Windows Update管理工具 - 安装测试")
    print("=" * 50)
    
    tests = [
        ("Python版本", test_python_version),
        ("系统兼容性", test_system_compatibility),
        ("必需模块", test_required_modules),
        ("文件结构", test_file_structure),
        ("模块导入", test_import_main_modules),
        ("基本功能", test_basic_functionality),
        ("权限检查", test_permissions)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"❌ {test_name} 测试出现异常: {str(e)}")
    
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    print(f"通过测试: {passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("🎉 所有测试通过！程序可以正常运行。")
        print("\n启动程序:")
        print("  python main.py")
        print("或双击 run.bat 文件")
        return 0
    else:
        print("⚠️ 部分测试未通过，可能影响程序正常运行。")
        print("\n请检查:")
        print("1. 是否正确安装了所有依赖包")
        print("2. 是否使用了正确的Python版本")
        print("3. 是否在Windows系统上运行")
        print("4. 查看上述错误信息进行修复")
        return 1

if __name__ == "__main__":
    exit_code = main()
    
    print("\n按任意键退出...")
    try:
        input()
    except:
        pass
        
    sys.exit(exit_code)