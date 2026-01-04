#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口 - 应用程序的主界面
包含所有功能模块的入口和主题切换
"""

import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QTabWidget, QLabel, QPushButton, QFrame, QMessageBox,
                            QSystemTrayIcon, QApplication)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon, QFont

from .tabs.update_tab import UpdateTab
from .tabs.settings_tab import SettingsTab
from .tabs.knowledge_tab import KnowledgeTab
from .tabs.system_info_tab import SystemInfoTab
from .tabs.logs_tab import LogsTab

class MainWindow(QMainWindow):
    """主窗口类"""
    
    # 信号定义
    window_closing = pyqtSignal()
    
    def __init__(self, theme_manager, background_manager, config_manager):
        """
        初始化主窗口
        
        Args:
            theme_manager: 主题管理器
            background_manager: 后台管理器
            config_manager: 配置管理器
        """
        super().__init__()
        
        self.theme_manager = theme_manager
        self.background_manager = background_manager
        self.config_manager = config_manager
        
        # 设置后台管理器的主窗口引用
        self.background_manager.set_main_window(self)
        
        # 初始化UI
        self.setup_ui()
        
        # 连接信号
        self.connect_signals()
        
        # 应用初始主题
        self.apply_theme()
        
    def setup_ui(self):
        """设置用户界面"""
        # 设置窗口基本属性
        self.setWindowTitle("Windows Update管理工具")
        self.setMinimumSize(900, 700)
        self.resize(1000, 750)
        
        # 设置窗口图标
        icon_path = os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icons", "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建标题栏
        self.create_title_bar(main_layout)
        
        # 创建选项卡
        self.create_tab_widget(main_layout)
        
    def create_title_bar(self, parent_layout):
        """
        创建自定义标题栏
        
        Args:
            parent_layout: 父布局
        """
        title_frame = QFrame()
        title_frame.setFixedHeight(60)
        title_frame.setProperty("class", "title_bar")
        
        title_layout = QHBoxLayout(title_frame)
        title_layout.setContentsMargins(20, 10, 20, 10)
        
        # 应用标题和图标
        title_container = QHBoxLayout()
        
        # 应用图标（如果有的话）
        icon_label = QLabel()
        icon_label.setFixedSize(32, 32)
        # TODO: 设置应用图标
        title_container.addWidget(icon_label)
        
        # 应用标题
        title_label = QLabel("Windows Update管理工具")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_container.addWidget(title_label)
        
        title_container.addStretch()
        title_layout.addLayout(title_container)
        
        # 主题切换按钮
        self.theme_toggle_btn = QPushButton("🌙")
        self.theme_toggle_btn.setFixedSize(40, 40)
        self.theme_toggle_btn.setToolTip("切换主题")
        self.theme_toggle_btn.clicked.connect(self.toggle_theme)
        title_layout.addWidget(self.theme_toggle_btn)
        
        parent_layout.addWidget(title_frame)
        
    def create_tab_widget(self, parent_layout):
        """
        创建选项卡部件
        
        Args:
            parent_layout: 父布局
        """
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.TabPosition.North)
        
        # 创建各个选项卡
        self.update_tab = UpdateTab(self.config_manager, self.theme_manager)
        self.settings_tab = SettingsTab(self.config_manager, self.theme_manager, self.background_manager)
        self.knowledge_tab = KnowledgeTab(self.config_manager, self.theme_manager)
        self.system_info_tab = SystemInfoTab(self.config_manager, self.theme_manager)
        self.logs_tab = LogsTab(self.config_manager, self.theme_manager)
        
        # 添加选项卡
        self.tab_widget.addTab(self.update_tab, "🔄 更新管理")
        self.tab_widget.addTab(self.settings_tab, "⚙️ 设置")
        self.tab_widget.addTab(self.knowledge_tab, "📚 科普助手")
        self.tab_widget.addTab(self.system_info_tab, "💻 系统信息")
        self.tab_widget.addTab(self.logs_tab, "📋 日志中心")
        
        parent_layout.addWidget(self.tab_widget)
        
    def connect_signals(self):
        """连接信号和槽"""
        # 连接主题管理器信号
        self.theme_manager.theme_changed.connect(self.apply_theme)
        
        # 连接后台管理器信号
        self.background_manager.show_window_requested.connect(self.show_from_tray)
        
    def toggle_theme(self):
        """切换主题"""
        self.theme_manager.toggle_theme()
        
    def apply_theme(self):
        """应用主题"""
        # 获取当前主题
        current_theme = self.theme_manager.get_current_theme()
        
        # 更新主题切换按钮图标
        if current_theme == 'light':
            self.theme_toggle_btn.setText("🌙")
            self.theme_toggle_btn.setToolTip("切换到深色主题")
        else:
            self.theme_toggle_btn.setText("🌞")
            self.theme_toggle_btn.setToolTip("切换到浅色主题")
        
        # 应用样式表
        self.setStyleSheet(self.theme_manager.get_stylesheet())
        
        # 通知各个选项卡应用主题
        if hasattr(self, 'update_tab'):
            self.update_tab.apply_theme()
        if hasattr(self, 'settings_tab'):
            self.settings_tab.apply_theme()
        if hasattr(self, 'knowledge_tab'):
            self.knowledge_tab.apply_theme()
        if hasattr(self, 'system_info_tab'):
            self.system_info_tab.apply_theme()
        if hasattr(self, 'logs_tab'):
            self.logs_tab.apply_theme()
            
    def show_from_tray(self):
        """从托盘显示窗口"""
        self.show()
        self.raise_()
        self.activateWindow()
        
        # 如果窗口被最小化，恢复正常状态
        if self.isMinimized():
            self.showNormal()
            
    def closeEvent(self, event):
        """窗口关闭事件处理"""
        if self.background_manager.is_background_run_enabled():
            # 如果启用后台运行，最小化到托盘而不是退出
            event.ignore()
            self.background_manager.minimize_to_tray()
            
            # 首次最小化时显示提示
            if self.config_manager.get_setting('first_minimize_tip', True):
                self.background_manager.tray_icon.showMessage(
                    "Windows Update管理工具",
                    "程序已最小化到系统托盘，双击托盘图标可重新打开",
                    QSystemTrayIcon.MessageIcon.Information,
                    3000
                )
                self.config_manager.set_setting('first_minimize_tip', False)
        else:
            # 如果未启用后台运行，显示确认对话框
            reply = QMessageBox.question(
                self,
                "确认退出",
                "确定要退出程序吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # 发出窗口关闭信号
                self.window_closing.emit()
                event.accept()
            else:
                event.ignore()
                
    def switch_to_tab(self, tab_index):
        """
        切换到指定选项卡
        
        Args:
            tab_index (int): 选项卡索引
        """
        if 0 <= tab_index < self.tab_widget.count():
            self.tab_widget.setCurrentIndex(tab_index)
            
    def switch_to_settings(self):
        """切换到设置选项卡"""
        self.switch_to_tab(1)  # 设置选项卡的索引是1
        
    def get_current_tab_index(self):
        """
        获取当前选项卡索引
        
        Returns:
            int: 当前选项卡索引
        """
        return self.tab_widget.currentIndex()
        
    def set_status_message(self, message, timeout=3000):
        """
        设置状态消息（在状态栏显示）
        
        Args:
            message (str): 状态消息
            timeout (int): 显示时间（毫秒）
        """
        if hasattr(self, 'statusBar'):
            self.statusBar().showMessage(message, timeout)
            
    def show_notification(self, title, message, icon=None):
        """
        显示通知消息
        
        Args:
            title (str): 通知标题
            message (str): 通知内容
            icon: 通知图标
        """
        if self.background_manager.tray_icon and self.background_manager.tray_icon.isVisible():
            # 如果托盘图标可见，使用托盘通知
            icon_type = QSystemTrayIcon.MessageIcon.Information
            if icon == 'warning':
                icon_type = QSystemTrayIcon.MessageIcon.Warning
            elif icon == 'error':
                icon_type = QSystemTrayIcon.MessageIcon.Critical
                
            self.background_manager.tray_icon.showMessage(title, message, icon_type, 5000)
        else:
            # 否则使用消息框
            if icon == 'warning':
                QMessageBox.warning(self, title, message)
            elif icon == 'error':
                QMessageBox.critical(self, title, message)
            else:
                QMessageBox.information(self, title, message)