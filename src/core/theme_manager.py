#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主题管理器 - 负责浅色/深色主题切换和配色管理
支持自动适配系统主题和手动切换
"""

import os
import winreg
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor

class ThemeManager(QObject):
    """主题管理器类"""
    
    # 主题变化信号
    theme_changed = pyqtSignal()
    
    # 主题配色定义
    THEME_COLORS = {
        'light': {
            'background': '#F8F9FA',      # 背景色
            'text': '#1A1A1A',           # 文字色
            'widget_bg': '#FFFFFF',       # 控件底色
            'primary': '#0078D4',         # 主按钮色
            'highlight': '#FF8C00',       # 高亮色
            'border': '#EEEEEE',          # 边框色
            'hover': '#F0F0F0',           # 悬停色
            'success': '#107C10',         # 成功色
            'warning': '#FF8C00',         # 警告色
            'error': '#D13438',           # 错误色
            'disabled': '#CCCCCC',        # 禁用色
            'card_bg': '#FFFFFF',         # 卡片背景
            'input_border': '#CCCCCC',    # 输入框边框
            'input_focus': '#0078D4',     # 输入框焦点
        },
        'dark': {
            'background': '#1A1A1A',      # 背景色
            'text': '#F8F9FA',           # 文字色
            'widget_bg': '#2D2D2D',       # 控件底色
            'primary': '#0078D4',         # 主按钮色
            'highlight': '#FFB347',       # 高亮色
            'border': '#444444',          # 边框色
            'hover': '#3D3D3D',           # 悬停色
            'success': '#107C10',         # 成功色
            'warning': '#FFB347',         # 警告色
            'error': '#F85149',           # 错误色
            'disabled': '#6E6E6E',        # 禁用色
            'card_bg': '#2D2D2D',         # 卡片背景
            'input_border': '#444444',    # 输入框边框
            'input_focus': '#0078D4',     # 输入框焦点
        }
    }
    
    def __init__(self, config_manager):
        """
        初始化主题管理器
        
        Args:
            config_manager: 配置管理器实例
        """
        super().__init__()
        self.config_manager = config_manager
        self.current_theme = 'light'
        self.auto_theme = True
        
        # 系统主题监控定时器
        self.system_theme_timer = QTimer()
        self.system_theme_timer.timeout.connect(self.check_system_theme)
        self.system_theme_timer.start(5000)  # 每5秒检查一次系统主题
        
        # 初始化主题
        self.initialize_theme()
        
    def initialize_theme(self):
        """初始化主题设置"""
        # 从配置文件读取主题设置
        self.auto_theme = self.config_manager.get_setting('auto_theme', True)
        saved_theme = self.config_manager.get_setting('manual_theme', 'light')
        
        if self.auto_theme:
            # 自动适配系统主题
            self.current_theme = self.get_system_theme()
        else:
            # 使用手动设置的主题
            self.current_theme = saved_theme
            
    def get_system_theme(self):
        """
        获取Windows系统当前主题
        
        Returns:
            str: 'light' 或 'dark'
        """
        try:
            # 读取Windows注册表中的主题设置
            # HKEY_CURRENT_USER\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize
            key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                # AppsUseLightTheme: 0=深色, 1=浅色
                apps_light_theme, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return 'light' if apps_light_theme == 1 else 'dark'
                
        except (OSError, FileNotFoundError):
            # 如果无法读取注册表，默认返回浅色主题
            return 'light'
            
    def check_system_theme(self):
        """检查系统主题是否发生变化"""
        if not self.auto_theme:
            return
            
        system_theme = self.get_system_theme()
        if system_theme != self.current_theme:
            self.current_theme = system_theme
            self.theme_changed.emit()
            
    def set_auto_theme(self, enabled):
        """
        设置是否自动适配系统主题
        
        Args:
            enabled (bool): 是否启用自动主题
        """
        self.auto_theme = enabled
        self.config_manager.set_setting('auto_theme', enabled)
        
        if enabled:
            # 启用自动主题时，立即同步系统主题
            new_theme = self.get_system_theme()
            if new_theme != self.current_theme:
                self.current_theme = new_theme
                self.theme_changed.emit()
        
    def set_manual_theme(self, theme):
        """
        设置手动主题
        
        Args:
            theme (str): 主题名称 ('light' 或 'dark')
        """
        if theme not in ['light', 'dark']:
            return
            
        self.auto_theme = False
        self.current_theme = theme
        
        # 保存设置
        self.config_manager.set_setting('auto_theme', False)
        self.config_manager.set_setting('manual_theme', theme)
        
        # 发出主题变化信号
        self.theme_changed.emit()
        
    def toggle_theme(self):
        """切换主题（浅色<->深色）"""
        new_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.set_manual_theme(new_theme)
        
    def get_current_theme(self):
        """
        获取当前主题名称
        
        Returns:
            str: 当前主题名称
        """
        return self.current_theme
        
    def get_color(self, color_name):
        """
        获取当前主题的指定颜色
        
        Args:
            color_name (str): 颜色名称
            
        Returns:
            str: 颜色值（十六进制）
        """
        theme_colors = self.THEME_COLORS.get(self.current_theme, self.THEME_COLORS['light'])
        return theme_colors.get(color_name, '#000000')
        
    def get_all_colors(self):
        """
        获取当前主题的所有颜色
        
        Returns:
            dict: 颜色字典
        """
        return self.THEME_COLORS.get(self.current_theme, self.THEME_COLORS['light'])
        
    def get_stylesheet(self):
        """
        获取当前主题的完整样式表
        
        Returns:
            str: Qt样式表字符串
        """
        colors = self.get_all_colors()
        
        return f"""
        /* 主窗口样式 */
        QMainWindow {{
            background-color: {colors['background']};
            color: {colors['text']};
        }}
        
        /* 通用控件样式 */
        QWidget {{
            background-color: {colors['background']};
            color: {colors['text']};
            font-family: "Microsoft YaHei UI", "Segoe UI", Arial, sans-serif;
            font-size: 12px;
        }}
        
        /* 按钮样式 */
        QPushButton {{
            background-color: {colors['primary']};
            color: white;
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-weight: bold;
            min-height: 24px;
        }}
        
        QPushButton:hover {{
            background-color: {colors['highlight']};
        }}
        
        QPushButton:pressed {{
            background-color: {colors['primary']};
            opacity: 0.8;
        }}
        
        QPushButton:disabled {{
            background-color: {colors['disabled']};
            color: {colors['text']};
            opacity: 0.6;
        }}
        
        /* 次要按钮样式 */
        QPushButton[class="secondary"] {{
            background-color: {colors['widget_bg']};
            color: {colors['text']};
            border: 1px solid {colors['border']};
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: {colors['hover']};
        }}
        
        /* 输入框样式 */
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: {colors['widget_bg']};
            color: {colors['text']};
            border: 1px solid {colors['input_border']};
            border-radius: 4px;
            padding: 6px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {colors['input_focus']};
        }}
        
        /* 标签样式 */
        QLabel {{
            color: {colors['text']};
            background-color: transparent;
        }}
        
        /* 分组框样式 */
        QGroupBox {{
            color: {colors['text']};
            border: 1px solid {colors['border']};
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }}
        
        /* 复选框样式 */
        QCheckBox {{
            color: {colors['text']};
            spacing: 8px;
        }}
        
        QCheckBox::indicator {{
            width: 16px;
            height: 16px;
            border: 1px solid {colors['border']};
            border-radius: 2px;
            background-color: {colors['widget_bg']};
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {colors['primary']};
            border-color: {colors['primary']};
        }}
        
        /* 单选框样式 */
        QRadioButton {{
            color: {colors['text']};
            spacing: 8px;
        }}
        
        QRadioButton::indicator {{
            width: 16px;
            height: 16px;
            border: 1px solid {colors['border']};
            border-radius: 8px;
            background-color: {colors['widget_bg']};
        }}
        
        QRadioButton::indicator:checked {{
            background-color: {colors['primary']};
            border-color: {colors['primary']};
        }}
        
        /* 进度条样式 */
        QProgressBar {{
            border: 1px solid {colors['border']};
            border-radius: 4px;
            text-align: center;
            background-color: {colors['widget_bg']};
            color: {colors['text']};
        }}
        
        QProgressBar::chunk {{
            background-color: {colors['primary']};
            border-radius: 3px;
        }}
        
        /* 列表样式 */
        QListWidget {{
            background-color: {colors['widget_bg']};
            color: {colors['text']};
            border: 1px solid {colors['border']};
            border-radius: 4px;
            alternate-background-color: {colors['hover']};
        }}
        
        QListWidget::item {{
            padding: 8px;
            border-bottom: 1px solid {colors['border']};
        }}
        
        QListWidget::item:selected {{
            background-color: {colors['primary']};
            color: white;
        }}
        
        QListWidget::item:hover {{
            background-color: {colors['hover']};
        }}
        
        /* 滚动条样式 */
        QScrollBar:vertical {{
            background-color: {colors['widget_bg']};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {colors['border']};
            border-radius: 6px;
            min-height: 20px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {colors['primary']};
        }}
        
        /* 卡片样式 */
        QFrame[class="card"] {{
            background-color: {colors['card_bg']};
            border: 1px solid {colors['border']};
            border-radius: 8px;
            padding: 16px;
        }}
        
        /* 警告样式 */
        QLabel[class="warning"] {{
            color: {colors['warning']};
            font-weight: bold;
        }}
        
        /* 错误样式 */
        QLabel[class="error"] {{
            color: {colors['error']};
            font-weight: bold;
        }}
        
        /* 成功样式 */
        QLabel[class="success"] {{
            color: {colors['success']};
            font-weight: bold;
        }}
        """
        
    def apply_theme_to_app(self):
        """将主题应用到整个应用程序"""
        app = QApplication.instance()
        if app:
            app.setStyleSheet(self.get_stylesheet())
            
    def cleanup(self):
        """清理资源"""
        if self.system_theme_timer:
            self.system_theme_timer.stop()