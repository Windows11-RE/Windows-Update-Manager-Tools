#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设置选项卡 - 应用程序设置和Windows更新设置管理
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QFrame, QGroupBox, QCheckBox,
                            QComboBox, QSpinBox, QLineEdit, QMessageBox,
                            QSlider, QButtonGroup, QRadioButton)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from ...core.windows_update import WindowsUpdateManager
from ...utils.logger import get_logger

class SettingsTab(QWidget):
    """设置选项卡"""
    
    def __init__(self, config_manager, theme_manager, background_manager):
        """
        初始化设置选项卡
        
        Args:
            config_manager: 配置管理器
            theme_manager: 主题管理器
            background_manager: 后台管理器
        """
        super().__init__()
        
        self.config_manager = config_manager
        self.theme_manager = theme_manager
        self.background_manager = background_manager
        self.logger = get_logger()
        
        # Windows更新管理器
        self.update_manager = WindowsUpdateManager()
        
        self.setup_ui()
        self.load_settings()
        self.connect_signals()
        
    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 创建各个设置组
        self.create_theme_settings(layout)
        self.create_background_settings(layout)
        self.create_update_settings(layout)
        self.create_advanced_settings(layout)
        
        layout.addStretch()
        
    def create_theme_settings(self, parent_layout):
        """创建主题设置组"""
        group = QGroupBox("🎨 主题设置")
        layout = QVBoxLayout(group)
        
        # 自动主题
        auto_theme_layout = QHBoxLayout()
        self.auto_theme_checkbox = QCheckBox("自动适配系统主题")
        self.auto_theme_checkbox.setToolTip("跟随Windows系统的浅色/深色主题设置")
        auto_theme_layout.addWidget(self.auto_theme_checkbox)
        auto_theme_layout.addStretch()
        layout.addLayout(auto_theme_layout)
        
        # 手动主题选择
        manual_theme_layout = QHBoxLayout()
        manual_theme_layout.addWidget(QLabel("手动主题："))
        
        self.theme_button_group = QButtonGroup()
        
        self.light_theme_radio = QRadioButton("浅色主题")
        self.dark_theme_radio = QRadioButton("深色主题")
        
        self.theme_button_group.addButton(self.light_theme_radio, 0)
        self.theme_button_group.addButton(self.dark_theme_radio, 1)
        
        manual_theme_layout.addWidget(self.light_theme_radio)
        manual_theme_layout.addWidget(self.dark_theme_radio)
        manual_theme_layout.addStretch()
        
        layout.addLayout(manual_theme_layout)
        
        parent_layout.addWidget(group)
        
    def create_background_settings(self, parent_layout):
        """创建后台运行设置组"""
        group = QGroupBox("🔄 后台运行设置")
        layout = QVBoxLayout(group)
        
        # 后台运行开关
        bg_run_layout = QHBoxLayout()
        self.background_run_checkbox = QCheckBox("启用后台运行")
        self.background_run_checkbox.setToolTip("最小化时保持程序在后台运行，继续检查更新")
        bg_run_layout.addWidget(self.background_run_checkbox)
        bg_run_layout.addStretch()
        layout.addLayout(bg_run_layout)
        
        # 进程隐藏设置
        process_hide_layout = QHBoxLayout()
        self.process_hiding_checkbox = QCheckBox("启用进程隐藏")
        self.process_hiding_checkbox.setToolTip("在任务管理器中隐藏进程（需要后台运行支持）")
        process_hide_layout.addWidget(self.process_hiding_checkbox)
        
        self.process_hide_info_btn = QPushButton("ℹ️ 风险说明")
        self.process_hide_info_btn.setMaximumWidth(100)
        self.process_hide_info_btn.clicked.connect(self.show_process_hide_info)
        process_hide_layout.addWidget(self.process_hide_info_btn)
        
        process_hide_layout.addStretch()
        layout.addLayout(process_hide_layout)
        
        # 快捷键设置
        hotkey_layout = QHBoxLayout()
        hotkey_layout.addWidget(QLabel("唤醒快捷键："))
        
        self.hotkey_edit = QLineEdit()
        self.hotkey_edit.setPlaceholderText("Ctrl+Alt+U")
        self.hotkey_edit.setMaximumWidth(150)
        hotkey_layout.addWidget(self.hotkey_edit)
        
        hotkey_layout.addStretch()
        layout.addLayout(hotkey_layout)
        
        # 开机自启动
        autostart_layout = QHBoxLayout()
        self.autostart_checkbox = QCheckBox("开机自动启动")
        self.autostart_checkbox.setToolTip("系统启动时自动运行本程序")
        autostart_layout.addWidget(self.autostart_checkbox)
        autostart_layout.addStretch()
        layout.addLayout(autostart_layout)
        
        parent_layout.addWidget(group)
        
    def create_update_settings(self, parent_layout):
        """创建更新设置组"""
        group = QGroupBox("🔧 Windows更新设置")
        layout = QVBoxLayout(group)
        
        # 当前更新状态
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel("当前状态："))
        
        self.update_status_label = QLabel("检查中...")
        self.update_status_label.setStyleSheet("color: #0078D4; font-weight: bold;")
        status_layout.addWidget(self.update_status_label)
        
        status_layout.addStretch()
        
        self.refresh_status_btn = QPushButton("🔄 刷新状态")
        self.refresh_status_btn.clicked.connect(self.refresh_update_status)
        status_layout.addWidget(self.refresh_status_btn)
        
        layout.addLayout(status_layout)
        
        # 更新控制按钮
        control_layout = QHBoxLayout()
        
        self.disable_basic_btn = QPushButton("🛡️ 基础禁用")
        self.disable_basic_btn.setToolTip("禁用自动更新，保留手动更新（推荐）")
        self.disable_basic_btn.clicked.connect(self.disable_updates_basic)
        control_layout.addWidget(self.disable_basic_btn)
        
        self.disable_advanced_btn = QPushButton("🔒 强力禁用")
        self.disable_advanced_btn.setToolTip("完全禁用更新（有风险，请谨慎使用）")
        self.disable_advanced_btn.clicked.connect(self.disable_updates_advanced)
        control_layout.addWidget(self.disable_advanced_btn)
        
        self.enable_updates_btn = QPushButton("✅ 恢复默认")
        self.enable_updates_btn.setToolTip("恢复Windows默认更新设置")
        self.enable_updates_btn.clicked.connect(self.enable_updates)
        control_layout.addWidget(self.enable_updates_btn)
        
        layout.addLayout(control_layout)
        
        # 系统接管设置
        takeover_layout = QHBoxLayout()
        self.system_takeover_checkbox = QCheckBox("接管系统更新")
        self.system_takeover_checkbox.setToolTip("由本工具完全管理Windows更新")
        takeover_layout.addWidget(self.system_takeover_checkbox)
        takeover_layout.addStretch()
        layout.addLayout(takeover_layout)
        
        # 缓存清理
        cache_layout = QHBoxLayout()
        cache_layout.addWidget(QLabel("更新缓存："))
        
        self.clear_cache_btn = QPushButton("🗑️ 清理缓存")
        self.clear_cache_btn.setToolTip("清理Windows Update下载缓存")
        self.clear_cache_btn.clicked.connect(self.clear_update_cache)
        cache_layout.addWidget(self.clear_cache_btn)
        
        cache_layout.addStretch()
        layout.addLayout(cache_layout)
        
        parent_layout.addWidget(group)
        
    def create_advanced_settings(self, parent_layout):
        """创建高级设置组"""
        group = QGroupBox("⚙️ 高级设置")
        layout = QVBoxLayout(group)
        
        # 日志设置
        log_layout = QHBoxLayout()
        log_layout.addWidget(QLabel("日志级别："))
        
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.log_level_combo.setCurrentText("INFO")
        log_layout.addWidget(self.log_level_combo)
        
        log_layout.addWidget(QLabel("保留天数："))
        
        self.log_retention_spin = QSpinBox()
        self.log_retention_spin.setRange(1, 365)
        self.log_retention_spin.setValue(30)
        self.log_retention_spin.setSuffix(" 天")
        log_layout.addWidget(self.log_retention_spin)
        
        log_layout.addStretch()
        layout.addLayout(log_layout)
        
        # 备份设置
        backup_layout = QHBoxLayout()
        self.backup_before_modify_checkbox = QCheckBox("修改前自动备份配置")
        self.backup_before_modify_checkbox.setChecked(True)
        backup_layout.addWidget(self.backup_before_modify_checkbox)
        backup_layout.addStretch()
        layout.addLayout(backup_layout)
        
        # 重置按钮
        reset_layout = QHBoxLayout()
        reset_layout.addStretch()
        
        self.reset_settings_btn = QPushButton("🔄 重置所有设置")
        self.reset_settings_btn.setStyleSheet("color: #D13438;")
        self.reset_settings_btn.clicked.connect(self.reset_all_settings)
        reset_layout.addWidget(self.reset_settings_btn)
        
        layout.addLayout(reset_layout)
        
        parent_layout.addWidget(group)
        
    def connect_signals(self):
        """连接信号和槽"""
        # 主题设置
        self.auto_theme_checkbox.toggled.connect(self.on_auto_theme_changed)
        self.theme_button_group.buttonToggled.connect(self.on_manual_theme_changed)
        
        # 后台设置
        self.background_run_checkbox.toggled.connect(self.on_background_run_changed)
        self.process_hiding_checkbox.toggled.connect(self.on_process_hiding_changed)
        self.hotkey_edit.textChanged.connect(self.on_hotkey_changed)
        self.autostart_checkbox.toggled.connect(self.on_autostart_changed)
        
        # 更新设置
        self.system_takeover_checkbox.toggled.connect(self.on_system_takeover_changed)
        
        # 高级设置
        self.log_level_combo.currentTextChanged.connect(self.on_log_level_changed)
        self.log_retention_spin.valueChanged.connect(self.on_log_retention_changed)
        self.backup_before_modify_checkbox.toggled.connect(self.on_backup_setting_changed)
        
    def load_settings(self):
        """加载设置"""
        # 主题设置
        theme_settings = self.config_manager.get_theme_settings()
        self.auto_theme_checkbox.setChecked(theme_settings['auto_theme'])
        
        if theme_settings['manual_theme'] == 'light':
            self.light_theme_radio.setChecked(True)
        else:
            self.dark_theme_radio.setChecked(True)
            
        # 后台设置
        bg_settings = self.config_manager.get_background_settings()
        self.background_run_checkbox.setChecked(bg_settings['background_run'])
        self.process_hiding_checkbox.setChecked(bg_settings['process_hiding'])
        self.hotkey_edit.setText(bg_settings['hotkey_combination'])
        
        # 更新设置
        update_settings = self.config_manager.get_update_settings()
        self.system_takeover_checkbox.setChecked(update_settings['system_takeover'])
        
        # 高级设置
        self.log_level_combo.setCurrentText(
            self.config_manager.get_setting('log_level', 'INFO', 'advanced')
        )
        self.log_retention_spin.setValue(
            self.config_manager.get_setting('log_retention_days', 30, 'advanced')
        )
        self.backup_before_modify_checkbox.setChecked(
            self.config_manager.get_setting('backup_before_modify', True, 'advanced')
        )
        
        # 刷新更新状态
        self.refresh_update_status()
        
    def on_auto_theme_changed(self, checked):
        """自动主题设置变化"""
        self.theme_manager.set_auto_theme(checked)
        
        # 禁用/启用手动主题选择
        self.light_theme_radio.setEnabled(not checked)
        self.dark_theme_radio.setEnabled(not checked)
        
    def on_manual_theme_changed(self, button, checked):
        """手动主题设置变化"""
        if checked:
            if button == self.light_theme_radio:
                self.theme_manager.set_manual_theme('light')
            elif button == self.dark_theme_radio:
                self.theme_manager.set_manual_theme('dark')
                
    def on_background_run_changed(self, checked):
        """后台运行设置变化"""
        self.background_manager.set_background_run(checked)
        
        # 如果禁用后台运行，同时禁用进程隐藏
        if not checked:
            self.process_hiding_checkbox.setChecked(False)
            
        self.process_hiding_checkbox.setEnabled(checked)
        
    def on_process_hiding_changed(self, checked):
        """进程隐藏设置变化"""
        if checked and not self.background_run_checkbox.isChecked():
            QMessageBox.warning(
                self,
                "无法启用进程隐藏",
                "进程隐藏功能需要先启用后台运行"
            )
            self.process_hiding_checkbox.setChecked(False)
            return
            
        success = self.background_manager.set_process_hiding(checked)
        if not success:
            self.process_hiding_checkbox.setChecked(False)
            
    def on_hotkey_changed(self, text):
        """快捷键设置变化"""
        if text.strip():
            self.background_manager.set_hotkey_combination(text.strip())
            
    def on_autostart_changed(self, checked):
        """开机自启动设置变化"""
        # TODO: 实现开机自启动逻辑
        self.config_manager.set_setting('auto_start', checked)
        
    def on_system_takeover_changed(self, checked):
        """系统接管设置变化"""
        if checked:
            reply = QMessageBox.question(
                self,
                "确认接管系统更新",
                "接管后系统将不再自动更新，所有更新由本工具管理。\n\n"
                "这可能影响系统安全性，确定要继续吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                self.system_takeover_checkbox.setChecked(False)
                return
                
        self.config_manager.set_setting('system_takeover', checked, 'update')
        
    def on_log_level_changed(self, level):
        """日志级别设置变化"""
        self.config_manager.set_setting('log_level', level, 'advanced')
        
    def on_log_retention_changed(self, days):
        """日志保留天数设置变化"""
        self.config_manager.set_setting('log_retention_days', days, 'advanced')
        
    def on_backup_setting_changed(self, checked):
        """备份设置变化"""
        self.config_manager.set_setting('backup_before_modify', checked, 'advanced')
        
    def show_process_hide_info(self):
        """显示进程隐藏风险说明"""
        QMessageBox.information(
            self,
            "进程隐藏风险说明",
            "⚠️ 进程隐藏功能说明：\n\n"
            "1. 开启后程序进程将在任务管理器中隐藏\n"
            "2. 可通过系统托盘图标或快捷键唤醒程序\n"
            "3. 本功能仅为便捷使用，无任何恶意行为\n"
            "4. 如遇问题可通过快捷键或重启系统恢复\n\n"
            "请确保了解风险后再启用此功能。"
        )
        
    def refresh_update_status(self):
        """刷新更新状态"""
        try:
            settings = self.update_manager.get_update_settings()
            
            if settings.get('auto_update_disabled', False):
                if settings.get('service_status') == 'stopped':
                    self.update_status_label.setText("已强力禁用")
                    self.update_status_label.setStyleSheet("color: #D13438; font-weight: bold;")
                else:
                    self.update_status_label.setText("已基础禁用")
                    self.update_status_label.setStyleSheet("color: #FF8C00; font-weight: bold;")
            else:
                self.update_status_label.setText("系统默认（自动更新）")
                self.update_status_label.setStyleSheet("color: #107C10; font-weight: bold;")
                
        except Exception as e:
            self.update_status_label.setText("状态未知")
            self.update_status_label.setStyleSheet("color: #666666; font-weight: bold;")
            self.logger.error(f"刷新更新状态失败: {str(e)}")
            
    def disable_updates_basic(self):
        """基础禁用更新"""
        reply = QMessageBox.question(
            self,
            "确认基础禁用",
            "基础禁用将：\n"
            "• 禁用自动更新\n"
            "• 保留手动更新功能\n"
            "• 可以完全恢复\n\n"
            "确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.update_manager.disable_automatic_updates('basic')
                QMessageBox.information(self, "操作成功", "已成功禁用自动更新（基础方案）")
                self.refresh_update_status()
                self.logger.info("用户执行基础禁用更新操作")
            except Exception as e:
                QMessageBox.critical(self, "操作失败", f"禁用更新失败：{str(e)}")
                
    def disable_updates_advanced(self):
        """强力禁用更新"""
        # 三级风险提示
        reply1 = QMessageBox.warning(
            self,
            "⚠️ 强力禁用风险提示 (1/3)",
            "强力禁用将完全阻止Windows更新，包括：\n"
            "• 停止Windows Update服务\n"
            "• 修改系统文件权限\n"
            "• 可能影响某些软件兼容性\n\n"
            "继续查看详细风险说明？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply1 != QMessageBox.StandardButton.Yes:
            return
            
        reply2 = QMessageBox.warning(
            self,
            "⚠️ 强力禁用风险提示 (2/3)",
            "强力禁用的副作用：\n"
            "• 系统无法接收安全更新\n"
            "• 恢复过程相对复杂\n"
            "• 可能被杀毒软件误报\n"
            "• 不建议普通用户使用\n\n"
            "你确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply2 != QMessageBox.StandardButton.Yes:
            return
            
        # 最终确认对话框
        final_message = "最后确认：\n\n强力禁用是不可逆的高风险操作，仅适合：\n• 专用设备或服务器\n• 有技术能力处理问题的用户\n• 明确不需要系统更新的场景\n\n普通用户建议使用基础禁用。\n\n确定要执行强力禁用吗？"
        
        reply3 = QMessageBox.critical(
            self,
            "最终确认 (3/3)",
            final_message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply3 == QMessageBox.StandardButton.Yes:
            try:
                self.update_manager.disable_automatic_updates('advanced')
                QMessageBox.information(self, "操作成功", "已成功执行强力禁用更新")
                self.refresh_update_status()
                self.logger.info("用户执行强力禁用更新操作")
            except Exception as e:
                QMessageBox.critical(self, "操作失败", f"强力禁用失败：{str(e)}")
                
    def enable_updates(self):
        """恢复默认更新设置"""
        reply = QMessageBox.question(
            self,
            "确认恢复默认",
            "恢复默认将：\n"
            "• 启用Windows自动更新\n"
            "• 恢复系统默认设置\n"
            "• 清除所有禁用配置\n\n"
            "确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.update_manager.enable_automatic_updates()
                QMessageBox.information(self, "操作成功", "已恢复Windows默认更新设置")
                self.refresh_update_status()
                self.logger.info("用户恢复默认更新设置")
            except Exception as e:
                QMessageBox.critical(self, "操作失败", f"恢复默认设置失败：{str(e)}")
                
    def clear_update_cache(self):
        """清理更新缓存"""
        reply = QMessageBox.question(
            self,
            "确认清理缓存",
            "清理更新缓存将：\n"
            "• 删除已下载的更新文件\n"
            "• 释放磁盘空间\n"
            "• 需要重新下载更新\n\n"
            "确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.update_manager.clear_update_cache()
                if result['success']:
                    QMessageBox.information(self, "清理成功", result['message'])
                    self.logger.info(f"用户清理更新缓存，释放空间: {result.get('size_freed', 0)} MB")
                else:
                    QMessageBox.warning(self, "清理失败", result['message'])
            except Exception as e:
                QMessageBox.critical(self, "清理失败", f"清理缓存失败：{str(e)}")
                
    def reset_all_settings(self):
        """重置所有设置"""
        reply = QMessageBox.warning(
            self,
            "⚠️ 重置所有设置",
            "这将重置所有应用程序设置到默认值，包括：\n"
            "• 主题设置\n"
            "• 后台运行设置\n"
            "• 更新设置\n"
            "• 高级设置\n\n"
            "此操作不可撤销，确定要继续吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.config_manager.reset_to_default()
                QMessageBox.information(
                    self,
                    "重置成功",
                    "所有设置已重置为默认值，程序将重新启动以应用更改。"
                )
                self.logger.info("用户重置所有设置")
                
                # 重新加载设置
                self.load_settings()
                
            except Exception as e:
                QMessageBox.critical(self, "重置失败", f"重置设置失败：{str(e)}")
                
    def apply_theme(self):
        """应用主题"""
        # 更新手动主题选择的启用状态
        auto_theme = self.theme_manager.auto_theme
        self.light_theme_radio.setEnabled(not auto_theme)
        self.dark_theme_radio.setEnabled(not auto_theme)