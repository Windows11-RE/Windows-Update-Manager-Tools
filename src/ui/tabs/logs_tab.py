#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志中心选项卡 - 日志查看、管理和导出功能
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QFrame, QGroupBox, QTextEdit,
                            QComboBox, QSpinBox, QFileDialog, QMessageBox,
                            QCheckBox, QDateEdit, QSplitter, QLineEdit,
                            QApplication)
from PyQt6.QtCore import Qt, QDate, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QTextCursor

from ...utils.logger import get_logger_manager, get_logger
from pathlib import Path

class LogLoadThread(QThread):
    """日志加载线程"""
    
    log_loaded = pyqtSignal(str)
    load_failed = pyqtSignal(str)
    
    def __init__(self, log_file, lines=None):
        super().__init__()
        self.log_file = log_file
        self.lines = lines
        
    def run(self):
        """加载日志内容"""
        try:
            logger_manager = get_logger_manager()
            content = logger_manager.get_log_content(self.log_file, self.lines)
            self.log_loaded.emit(content)
        except Exception as e:
            self.load_failed.emit(str(e))

class LogsTab(QWidget):
    """日志中心选项卡"""
    
    def __init__(self, config_manager, theme_manager):
        """
        初始化日志中心选项卡
        
        Args:
            config_manager: 配置管理器
            theme_manager: 主题管理器
        """
        super().__init__()
        
        self.config_manager = config_manager
        self.theme_manager = theme_manager
        self.logger = get_logger()
        self.logger_manager = get_logger_manager()
        
        # 当前日志文件
        self.current_log_file = None
        
        # 日志加载线程
        self.load_thread = None
        
        # 自动刷新定时器
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.auto_refresh_log)
        
        self.setup_ui()
        self.load_log_files()
        
    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 创建控制面板
        self.create_control_panel(layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 创建日志文件列表和统计信息
        self.create_log_info_panel(splitter)
        
        # 创建日志内容显示区域
        self.create_log_content_panel(splitter)
        
        # 设置分割器比例
        splitter.setSizes([300, 700])
        layout.addWidget(splitter)
        
    def create_control_panel(self, parent_layout):
        """创建控制面板"""
        control_group = QGroupBox("📋 日志控制")
        layout = QHBoxLayout(control_group)
        
        # 日志文件选择
        layout.addWidget(QLabel("日志文件："))
        
        self.log_file_combo = QComboBox()
        self.log_file_combo.setMinimumWidth(200)
        self.log_file_combo.currentTextChanged.connect(self.on_log_file_changed)
        layout.addWidget(self.log_file_combo)
        
        # 显示行数
        layout.addWidget(QLabel("显示行数："))
        
        self.lines_spin = QSpinBox()
        self.lines_spin.setRange(10, 10000)
        self.lines_spin.setValue(500)
        self.lines_spin.setSuffix(" 行")
        self.lines_spin.valueChanged.connect(self.on_lines_changed)
        layout.addWidget(self.lines_spin)
        
        # 自动刷新
        self.auto_refresh_checkbox = QCheckBox("自动刷新")
        self.auto_refresh_checkbox.setToolTip("每5秒自动刷新日志内容")
        self.auto_refresh_checkbox.toggled.connect(self.on_auto_refresh_changed)
        layout.addWidget(self.auto_refresh_checkbox)
        
        layout.addStretch()
        
        # 操作按钮
        self.refresh_button = QPushButton("🔄 刷新")
        self.refresh_button.clicked.connect(self.refresh_log)
        layout.addWidget(self.refresh_button)
        
        self.clear_button = QPushButton("🗑️ 清空显示")
        self.clear_button.clicked.connect(self.clear_log_display)
        layout.addWidget(self.clear_button)
        
        self.export_button = QPushButton("💾 导出日志")
        self.export_button.clicked.connect(self.export_log)
        layout.addWidget(self.export_button)
        
        parent_layout.addWidget(control_group)
        
    def create_log_info_panel(self, parent_splitter):
        """创建日志信息面板"""
        info_widget = QWidget()
        layout = QVBoxLayout(info_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 日志统计信息
        stats_group = QGroupBox("📊 日志统计")
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_label = QLabel("正在加载统计信息...")
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        
        layout.addWidget(stats_group)
        
        # 日志文件列表
        files_group = QGroupBox("📁 日志文件")
        files_layout = QVBoxLayout(files_group)
        
        self.log_files_text = QTextEdit()
        self.log_files_text.setMaximumHeight(200)
        self.log_files_text.setReadOnly(True)
        files_layout.addWidget(self.log_files_text)
        
        # 文件操作按钮
        file_ops_layout = QHBoxLayout()
        
        self.open_log_dir_button = QPushButton("📂 打开日志目录")
        self.open_log_dir_button.clicked.connect(self.open_log_directory)
        file_ops_layout.addWidget(self.open_log_dir_button)
        
        self.cleanup_logs_button = QPushButton("🧹 清理旧日志")
        self.cleanup_logs_button.clicked.connect(self.cleanup_old_logs)
        file_ops_layout.addWidget(self.cleanup_logs_button)
        
        files_layout.addLayout(file_ops_layout)
        
        layout.addWidget(files_group)
        
        parent_splitter.addWidget(info_widget)
        
    def create_log_content_panel(self, parent_splitter):
        """创建日志内容面板"""
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 日志内容显示
        content_group = QGroupBox("📄 日志内容")
        content_layout = QVBoxLayout(content_group)
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("搜索："))
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入关键词搜索日志...")
        self.search_edit.textChanged.connect(self.on_search_text_changed)
        search_layout.addWidget(self.search_edit)
        
        self.search_button = QPushButton("🔍 搜索")
        self.search_button.clicked.connect(self.search_log)
        search_layout.addWidget(self.search_button)
        
        content_layout.addLayout(search_layout)
        
        # 日志文本显示
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        self.log_text.setPlaceholderText("选择日志文件查看内容...")
        content_layout.addWidget(self.log_text)
        
        # 底部状态
        status_layout = QHBoxLayout()
        
        self.status_label = QLabel("就绪")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.copy_button = QPushButton("📋 复制全部")
        self.copy_button.clicked.connect(self.copy_log_content)
        status_layout.addWidget(self.copy_button)
        
        content_layout.addLayout(status_layout)
        
        layout.addWidget(content_group)
        
        parent_splitter.addWidget(content_widget)
        
    def load_log_files(self):
        """加载日志文件列表"""
        try:
            log_files = self.logger_manager.get_log_files()
            
            # 更新下拉框
            self.log_file_combo.clear()
            self.log_file_combo.addItem("选择日志文件...")
            
            for log_file in log_files:
                file_name = log_file.name
                self.log_file_combo.addItem(file_name, str(log_file))
                
            # 更新文件列表显示
            if log_files:
                files_text = []
                for log_file in log_files:
                    try:
                        stat = log_file.stat()
                        size_mb = round(stat.st_size / (1024 * 1024), 2)
                        modified = QDate.fromString(
                            str(stat.st_mtime), Qt.DateFormat.ISODate
                        ).toString("yyyy-MM-dd")
                        files_text.append(f"{log_file.name} ({size_mb} MB, {modified})")
                    except:
                        files_text.append(f"{log_file.name} (无法读取信息)")
                        
                self.log_files_text.setText('\n'.join(files_text))
            else:
                self.log_files_text.setText("未找到日志文件")
                
            # 加载统计信息
            self.load_log_statistics()
            
        except Exception as e:
            self.logger.error(f"加载日志文件列表失败: {str(e)}")
            QMessageBox.warning(self, "加载失败", f"加载日志文件列表失败：{str(e)}")
            
    def load_log_statistics(self):
        """加载日志统计信息"""
        try:
            stats = self.logger_manager.get_log_statistics()
            
            stats_text = []
            stats_text.append(f"日志文件总数：{stats.get('total_files', 0)} 个")
            stats_text.append(f"占用空间：{stats.get('total_size_mb', 0)} MB")
            stats_text.append(f"日志目录：{stats.get('log_directory', '未知')}")
            stats_text.append(f"当前日志：{Path(stats.get('current_log_file', '')).name}")
            
            self.stats_label.setText('\n'.join(stats_text))
            
        except Exception as e:
            self.stats_label.setText(f"统计信息加载失败：{str(e)}")
            
    def on_log_file_changed(self, file_name):
        """日志文件选择变化"""
        if file_name == "选择日志文件...":
            self.current_log_file = None
            self.log_text.clear()
            self.status_label.setText("请选择日志文件")
            return
            
        # 获取文件路径
        index = self.log_file_combo.currentIndex()
        if index > 0:
            self.current_log_file = self.log_file_combo.itemData(index)
            self.load_log_content()
            
    def on_lines_changed(self, lines):
        """显示行数变化"""
        if self.current_log_file:
            self.load_log_content()
            
    def on_auto_refresh_changed(self, enabled):
        """自动刷新设置变化"""
        if enabled:
            self.refresh_timer.start(5000)  # 每5秒刷新
            self.status_label.setText("自动刷新已启用")
        else:
            self.refresh_timer.stop()
            self.status_label.setText("自动刷新已禁用")
            
    def load_log_content(self):
        """加载日志内容"""
        if not self.current_log_file:
            return
            
        if self.load_thread and self.load_thread.isRunning():
            return
            
        # 更新UI状态
        self.refresh_button.setEnabled(False)
        self.status_label.setText("正在加载日志...")
        
        # 创建并启动加载线程
        lines = self.lines_spin.value()
        self.load_thread = LogLoadThread(self.current_log_file, lines)
        self.load_thread.log_loaded.connect(self.on_log_loaded)
        self.load_thread.load_failed.connect(self.on_log_load_failed)
        self.load_thread.finished.connect(self.on_load_finished)
        self.load_thread.start()
        
    def on_log_loaded(self, content):
        """日志加载完成"""
        self.log_text.setText(content)
        
        # 滚动到底部
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_text.setTextCursor(cursor)
        
        # 更新状态
        line_count = content.count('\n')
        self.status_label.setText(f"已加载 {line_count} 行日志")
        
    def on_log_load_failed(self, error):
        """日志加载失败"""
        self.log_text.setText(f"加载日志失败：{error}")
        self.status_label.setText("加载失败")
        
    def on_load_finished(self):
        """加载线程结束"""
        self.refresh_button.setEnabled(True)
        
    def refresh_log(self):
        """刷新日志"""
        if self.current_log_file:
            self.load_log_content()
        else:
            self.load_log_files()
            
    def auto_refresh_log(self):
        """自动刷新日志"""
        if self.current_log_file and not (self.load_thread and self.load_thread.isRunning()):
            self.load_log_content()
            
    def clear_log_display(self):
        """清空日志显示"""
        self.log_text.clear()
        self.status_label.setText("显示已清空")
        
    def on_search_text_changed(self, text):
        """搜索文本变化"""
        if not text:
            # 清除高亮
            cursor = self.log_text.textCursor()
            cursor.clearSelection()
            self.log_text.setTextCursor(cursor)
            
    def search_log(self):
        """搜索日志"""
        search_text = self.search_edit.text().strip()
        if not search_text:
            return
            
        # 在日志内容中搜索
        if self.log_text.find(search_text):
            self.status_label.setText(f"找到: {search_text}")
        else:
            self.status_label.setText(f"未找到: {search_text}")
            QMessageBox.information(self, "搜索结果", f"未找到包含 '{search_text}' 的内容")
            
    def copy_log_content(self):
        """复制日志内容"""
        try:
            content = self.log_text.toPlainText()
            if content:
                clipboard = QApplication.clipboard()
                clipboard.setText(content)
                self.status_label.setText("日志内容已复制到剪贴板")
            else:
                QMessageBox.information(self, "无内容", "没有可复制的日志内容")
                
        except Exception as e:
            QMessageBox.warning(self, "复制失败", f"复制日志内容失败：{str(e)}")
            
    def export_log(self):
        """导出日志"""
        if not self.current_log_file:
            QMessageBox.information(self, "请选择文件", "请先选择要导出的日志文件")
            return
            
        try:
            # 选择保存路径
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "导出日志文件",
                f"log_export_{QDate.currentDate().toString('yyyyMMdd')}.txt",
                "文本文件 (*.txt);;所有文件 (*.*)"
            )
            
            if file_path:
                # 复制日志文件
                import shutil
                shutil.copy2(self.current_log_file, file_path)
                
                QMessageBox.information(self, "导出成功", f"日志已导出到：\n{file_path}")
                self.status_label.setText("日志导出成功")
                
        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"导出日志失败：{str(e)}")
            
    def open_log_directory(self):
        """打开日志目录"""
        try:
            log_dir = self.logger_manager.log_dir
            
            # 使用系统默认程序打开目录
            import os
            import subprocess
            
            if os.name == 'nt':  # Windows
                os.startfile(str(log_dir))
            elif os.name == 'posix':  # macOS and Linux
                subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', str(log_dir)])
                
            self.status_label.setText("已打开日志目录")
            
        except Exception as e:
            QMessageBox.warning(self, "打开失败", f"无法打开日志目录：{str(e)}")
            
    def cleanup_old_logs(self):
        """清理旧日志"""
        # 获取保留天数设置
        retention_days = self.config_manager.get_setting('log_retention_days', 30, 'advanced')
        
        reply = QMessageBox.question(
            self,
            "确认清理",
            f"将删除 {retention_days} 天前的日志文件，确定要继续吗？\n\n"
            "此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.logger_manager.clear_old_logs(retention_days)
                QMessageBox.information(self, "清理完成", "旧日志文件清理完成")
                
                # 重新加载日志文件列表
                self.load_log_files()
                
                self.status_label.setText("旧日志清理完成")
                
            except Exception as e:
                QMessageBox.critical(self, "清理失败", f"清理旧日志失败：{str(e)}")
                
    def apply_theme(self):
        """应用主题"""
        # 这里可以添加特定于此选项卡的主题应用逻辑
        pass