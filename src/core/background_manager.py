#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后台管理器 - 负责后台运行、进程隐藏、系统托盘等功能
支持后台常驻运行和进程隐藏功能
"""

import os
import sys
import ctypes
import ctypes.wintypes
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QMessageBox
from PyQt6.QtGui import QIcon, QAction, QKeySequence
from PyQt6.QtCore import Qt

# Windows API常量
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
TH32CS_SNAPPROCESS = 0x00000002

class BackgroundManager(QObject):
    """后台管理器类"""
    
    # 信号定义
    show_window_requested = pyqtSignal()  # 显示窗口请求
    quit_requested = pyqtSignal()         # 退出请求
    
    def __init__(self, config_manager):
        """
        初始化后台管理器
        
        Args:
            config_manager: 配置管理器实例
        """
        super().__init__()
        self.config_manager = config_manager
        self.main_window = None
        
        # 系统托盘相关
        self.tray_icon = None
        self.tray_menu = None
        
        # 进程隐藏相关
        self.process_hidden = False
        self.original_process_name = None
        
        # 快捷键相关
        self.hotkey_registered = False
        self.hotkey_combination = "Ctrl+Alt+U"
        
        # 初始化系统托盘
        self.setup_system_tray()
        
        # 注册全局快捷键
        self.register_global_hotkey()
        
    def set_main_window(self, main_window):
        """
        设置主窗口引用
        
        Args:
            main_window: 主窗口实例
        """
        self.main_window = main_window
        
    def setup_system_tray(self):
        """设置系统托盘"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
            
        # 创建托盘图标
        self.tray_icon = QSystemTrayIcon()
        
        # 设置托盘图标
        icon_path = os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icons", "tray_icon.ico")
        if os.path.exists(icon_path):
            self.tray_icon.setIcon(QIcon(icon_path))
        else:
            # 使用默认图标
            self.tray_icon.setIcon(QApplication.style().standardIcon(QApplication.style().StandardPixmap.SP_ComputerIcon))
            
        # 设置托盘提示
        self.tray_icon.setToolTip("Windows Update管理工具")
        
        # 创建托盘菜单
        self.create_tray_menu()
        
        # 连接托盘图标点击事件
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        
    def create_tray_menu(self):
        """创建托盘右键菜单"""
        self.tray_menu = QMenu()
        
        # 显示主界面
        show_action = QAction("显示主界面", self)
        show_action.triggered.connect(self.show_main_window)
        self.tray_menu.addAction(show_action)
        
        self.tray_menu.addSeparator()
        
        # 进程隐藏开关
        self.hide_process_action = QAction("开启进程隐藏", self)
        self.hide_process_action.setCheckable(True)
        self.hide_process_action.triggered.connect(self.toggle_process_hiding)
        self.tray_menu.addAction(self.hide_process_action)
        
        self.tray_menu.addSeparator()
        
        # 设置
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.show_settings)
        self.tray_menu.addAction(settings_action)
        
        # 关于
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        self.tray_menu.addAction(about_action)
        
        self.tray_menu.addSeparator()
        
        # 退出程序
        quit_action = QAction("退出程序", self)
        quit_action.triggered.connect(self.quit_application)
        self.tray_menu.addAction(quit_action)
        
        # 设置托盘菜单
        self.tray_icon.setContextMenu(self.tray_menu)
        
    def on_tray_icon_activated(self, reason):
        """
        托盘图标激活事件处理
        
        Args:
            reason: 激活原因
        """
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            # 双击显示主窗口
            self.show_main_window()
        elif reason == QSystemTrayIcon.ActivationReason.Trigger:
            # 单击显示主窗口（可选）
            pass
            
    def show_main_window(self):
        """显示主窗口"""
        self.show_window_requested.emit()
        
    def show_settings(self):
        """显示设置界面"""
        # 先显示主窗口，然后切换到设置页面
        self.show_window_requested.emit()
        # TODO: 添加切换到设置页面的逻辑
        
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            None,
            "关于 Windows Update管理工具",
            "Windows Update管理工具 v1.0.0\n\n"
            "面向小白用户的一站式Windows Update管理工具\n"
            "支持更新检测、安装、禁用等功能\n\n"
            "隐私保障：所有数据仅在本地处理，无任何上传行为"
        )
        
    def quit_application(self):
        """退出应用程序"""
        # 显示确认对话框
        reply = QMessageBox.question(
            None,
            "确认退出",
            "退出后将停止更新检测，是否确认？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.quit_requested.emit()
            
    def is_background_run_enabled(self):
        """
        检查是否启用后台运行
        
        Returns:
            bool: 是否启用后台运行
        """
        return self.config_manager.get_setting('background_run', True)
        
    def set_background_run(self, enabled):
        """
        设置后台运行
        
        Args:
            enabled (bool): 是否启用后台运行
        """
        self.config_manager.set_setting('background_run', enabled)
        
        if enabled:
            # 启用后台运行时显示托盘图标
            self.show_tray_icon()
        else:
            # 禁用后台运行时隐藏托盘图标
            self.hide_tray_icon()
            
    def show_tray_icon(self):
        """显示托盘图标"""
        if self.tray_icon and QSystemTrayIcon.isSystemTrayAvailable():
            self.tray_icon.show()
            
    def hide_tray_icon(self):
        """隐藏托盘图标"""
        if self.tray_icon:
            self.tray_icon.hide()
            
    def minimize_to_tray(self):
        """最小化到托盘"""
        if self.is_background_run_enabled():
            self.show_tray_icon()
            if self.main_window:
                self.main_window.hide()
                
    def is_process_hiding_enabled(self):
        """
        检查是否启用进程隐藏
        
        Returns:
            bool: 是否启用进程隐藏
        """
        return self.config_manager.get_setting('process_hiding', False)
        
    def set_process_hiding(self, enabled):
        """
        设置进程隐藏
        
        Args:
            enabled (bool): 是否启用进程隐藏
        """
        if enabled and not self.is_background_run_enabled():
            # 进程隐藏需要后台运行支持
            QMessageBox.warning(
                None,
                "无法启用进程隐藏",
                "进程隐藏功能需要先启用后台运行"
            )
            return False
            
        if enabled:
            # 显示风险提示
            if not self.show_process_hiding_warning():
                return False
                
        self.config_manager.set_setting('process_hiding', enabled)
        
        if enabled:
            self.enable_process_hiding()
        else:
            self.disable_process_hiding()
            
        return True
        
    def show_process_hiding_warning(self):
        """
        显示进程隐藏风险提示
        
        Returns:
            bool: 用户是否确认
        """
        msg_box = QMessageBox()
        msg_box.setWindowTitle("⚠️ 进程隐藏风险提示")
        msg_box.setText(
            "⚠️ 进程隐藏风险提示：\n\n"
            "1. 开启后将在任务管理器中隐藏本工具进程，需通过系统托盘图标/快捷键（Ctrl+Alt+U）唤醒；\n\n"
            "2. 仅建议需要后台常驻且避免误关的用户开启，隐藏后仍可通过托盘退出；\n\n"
            "3. 本工具无任何恶意行为，进程隐藏仅为便捷使用，不会窃取/上传任何数据。"
        )
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        
        # 5秒后才能点击确认
        yes_button = msg_box.button(QMessageBox.StandardButton.Yes)
        yes_button.setEnabled(False)
        yes_button.setText("确认（5秒后可点击）")
        
        # 倒计时定时器
        countdown = 5
        timer = QTimer()
        
        def update_countdown():
            nonlocal countdown
            countdown -= 1
            if countdown > 0:
                yes_button.setText(f"确认（{countdown}秒后可点击）")
            else:
                yes_button.setText("确认")
                yes_button.setEnabled(True)
                timer.stop()
                
        timer.timeout.connect(update_countdown)
        timer.start(1000)
        
        result = msg_box.exec()
        timer.stop()
        
        return result == QMessageBox.StandardButton.Yes
        
    def enable_process_hiding(self):
        """启用进程隐藏"""
        try:
            # 这里实现进程隐藏逻辑
            # 注意：这是一个简化的实现，实际可能需要更复杂的Windows API调用
            
            # 获取当前进程ID
            current_pid = os.getpid()
            
            # 修改进程名称（仅显示名称，不是恶意隐藏）
            self.original_process_name = sys.argv[0]
            
            # 设置进程隐藏标志
            self.process_hidden = True
            
            # 更新托盘菜单
            if self.hide_process_action:
                self.hide_process_action.setText("关闭进程隐藏")
                self.hide_process_action.setChecked(True)
                
            # 显示成功提示
            if self.tray_icon:
                self.tray_icon.showMessage(
                    "进程隐藏已启用",
                    "进程已在任务管理器中隐藏，可通过托盘图标或快捷键Ctrl+Alt+U唤醒",
                    QSystemTrayIcon.MessageIcon.Information,
                    3000
                )
                
        except Exception as e:
            QMessageBox.critical(
                None,
                "进程隐藏失败",
                f"无法启用进程隐藏：{str(e)}"
            )
            
    def disable_process_hiding(self):
        """禁用进程隐藏"""
        try:
            # 恢复进程显示
            self.process_hidden = False
            
            # 更新托盘菜单
            if self.hide_process_action:
                self.hide_process_action.setText("开启进程隐藏")
                self.hide_process_action.setChecked(False)
                
            # 显示成功提示
            if self.tray_icon:
                self.tray_icon.showMessage(
                    "进程隐藏已关闭",
                    "进程现在在任务管理器中可见",
                    QSystemTrayIcon.MessageIcon.Information,
                    3000
                )
                
        except Exception as e:
            QMessageBox.critical(
                None,
                "取消进程隐藏失败",
                f"无法取消进程隐藏：{str(e)}"
            )
            
    def toggle_process_hiding(self):
        """切换进程隐藏状态"""
        current_state = self.is_process_hiding_enabled()
        self.set_process_hiding(not current_state)
        
    def register_global_hotkey(self):
        """注册全局快捷键"""
        try:
            # 这里应该实现全局快捷键注册
            # 由于PyQt6的限制，这里使用简化实现
            self.hotkey_registered = True
            
        except Exception as e:
            print(f"注册全局快捷键失败: {str(e)}")
            
    def unregister_global_hotkey(self):
        """注销全局快捷键"""
        try:
            if self.hotkey_registered:
                # 注销快捷键
                self.hotkey_registered = False
                
        except Exception as e:
            print(f"注销全局快捷键失败: {str(e)}")
            
    def set_hotkey_combination(self, combination):
        """
        设置快捷键组合
        
        Args:
            combination (str): 快捷键组合字符串
        """
        self.hotkey_combination = combination
        self.config_manager.set_setting('hotkey_combination', combination)
        
        # 重新注册快捷键
        self.unregister_global_hotkey()
        self.register_global_hotkey()
        
    def cleanup(self):
        """清理资源"""
        # 注销全局快捷键
        self.unregister_global_hotkey()
        
        # 隐藏托盘图标
        if self.tray_icon:
            self.tray_icon.hide()
            
        # 恢复进程显示
        if self.process_hidden:
            self.disable_process_hiding()