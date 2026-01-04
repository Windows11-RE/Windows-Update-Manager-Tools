#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统信息选项卡 - 显示系统信息和Windows版本信息
包含Win10 LTSC/ESU检测和更新支持建议
"""

import platform
import subprocess
import winreg
from datetime import datetime

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QFrame, QGroupBox, QTextEdit,
                            QScrollArea, QMessageBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QClipboard

from ...utils.logger import get_logger

class SystemInfoThread(QThread):
    """系统信息获取线程"""
    
    info_ready = pyqtSignal(dict)
    
    def run(self):
        """获取系统信息"""
        try:
            info = self.collect_system_info()
            self.info_ready.emit(info)
        except Exception as e:
            self.info_ready.emit({'error': str(e)})
            
    def collect_system_info(self):
        """收集系统信息"""
        info = {}
        
        # 基本系统信息
        info['os_name'] = platform.system()
        info['os_version'] = platform.version()
        info['os_release'] = platform.release()
        info['architecture'] = platform.architecture()[0]
        info['machine'] = platform.machine()
        info['processor'] = platform.processor()
        
        # Windows特定信息
        if platform.system() == 'Windows':
            info.update(self.get_windows_info())
            
        # 硬件信息
        info.update(self.get_hardware_info())
        
        return info
        
    def get_windows_info(self):
        """获取Windows特定信息"""
        info = {}
        
        try:
            # 获取Windows版本详细信息
            result = subprocess.run(
                ['wmic', 'os', 'get', 'Caption,Version,BuildNumber,InstallDate', '/format:list'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        if key.strip() and value.strip():
                            info[f'win_{key.strip().lower()}'] = value.strip()
                            
            # 检测是否为LTSC版本
            info['is_ltsc'] = self.detect_ltsc()
            
            # 检测ESU状态
            info['esu_enabled'] = self.detect_esu()
            
            # 获取Windows Update设置
            info['update_settings'] = self.get_update_settings()
            
        except Exception as e:
            info['windows_info_error'] = str(e)
            
        return info
        
    def get_hardware_info(self):
        """获取硬件信息"""
        info = {}
        
        try:
            # CPU信息
            result = subprocess.run(
                ['wmic', 'cpu', 'get', 'Name,NumberOfCores,NumberOfLogicalProcessors', '/format:list'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        if key.strip() and value.strip():
                            info[f'cpu_{key.strip().lower()}'] = value.strip()
                            
            # 内存信息
            result = subprocess.run(
                ['wmic', 'computersystem', 'get', 'TotalPhysicalMemory', '/format:list'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if 'TotalPhysicalMemory=' in line:
                        memory_bytes = line.split('=')[1].strip()
                        if memory_bytes:
                            memory_gb = round(int(memory_bytes) / (1024**3), 2)
                            info['total_memory_gb'] = memory_gb
                            
            # 主板信息
            result = subprocess.run(
                ['wmic', 'baseboard', 'get', 'Manufacturer,Product', '/format:list'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        if key.strip() and value.strip():
                            info[f'board_{key.strip().lower()}'] = value.strip()
                            
        except Exception as e:
            info['hardware_info_error'] = str(e)
            
        return info
        
    def detect_ltsc(self):
        """检测是否为LTSC版本"""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                               r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                product_name, _ = winreg.QueryValueEx(key, "ProductName")
                return "LTSC" in product_name.upper()
        except:
            return False
            
    def detect_esu(self):
        """检测ESU扩展安全更新状态"""
        try:
            # 检查ESU相关注册表项
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"SOFTWARE\Microsoft\Windows\CurrentVersion\ESU") as key:
                return True
        except:
            return False
            
    def get_update_settings(self):
        """获取Windows Update设置"""
        settings = {}
        
        try:
            # 检查自动更新设置
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU") as key:
                try:
                    no_auto_update, _ = winreg.QueryValueEx(key, "NoAutoUpdate")
                    settings['auto_update_disabled'] = bool(no_auto_update)
                except:
                    settings['auto_update_disabled'] = False
                    
        except:
            settings['auto_update_disabled'] = False
            
        return settings

class SystemInfoTab(QWidget):
    """系统信息选项卡"""
    
    def __init__(self, config_manager, theme_manager):
        """
        初始化系统信息选项卡
        
        Args:
            config_manager: 配置管理器
            theme_manager: 主题管理器
        """
        super().__init__()
        
        self.config_manager = config_manager
        self.theme_manager = theme_manager
        self.logger = get_logger()
        
        # 系统信息
        self.system_info = {}
        
        # 信息获取线程
        self.info_thread = None
        
        self.setup_ui()
        self.load_system_info()
        
    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 创建刷新按钮
        refresh_layout = QHBoxLayout()
        refresh_layout.addStretch()
        
        self.refresh_button = QPushButton("🔄 刷新系统信息")
        self.refresh_button.clicked.connect(self.load_system_info)
        refresh_layout.addWidget(self.refresh_button)
        
        layout.addLayout(refresh_layout)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 创建内容部件
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(20)
        
        # 创建各个信息组
        self.create_system_info_group(content_layout)
        self.create_hardware_info_group(content_layout)
        self.create_windows_info_group(content_layout)
        self.create_update_support_group(content_layout)
        
        # 设置滚动区域
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
        
    def create_system_info_group(self, parent_layout):
        """创建系统信息组"""
        self.system_group = QGroupBox("💻 系统信息")
        layout = QVBoxLayout(self.system_group)
        
        # 创建信息卡片
        self.system_info_frame = QFrame()
        self.system_info_frame.setProperty("class", "card")
        info_layout = QVBoxLayout(self.system_info_frame)
        
        self.system_info_label = QLabel("正在加载系统信息...")
        self.system_info_label.setWordWrap(True)
        info_layout.addWidget(self.system_info_label)
        
        layout.addWidget(self.system_info_frame)
        
        # 复制按钮
        copy_layout = QHBoxLayout()
        copy_layout.addStretch()
        
        self.copy_system_btn = QPushButton("📋 复制系统信息")
        self.copy_system_btn.clicked.connect(self.copy_system_info)
        copy_layout.addWidget(self.copy_system_btn)
        
        layout.addLayout(copy_layout)
        
        parent_layout.addWidget(self.system_group)
        
    def create_hardware_info_group(self, parent_layout):
        """创建硬件信息组"""
        self.hardware_group = QGroupBox("🔧 硬件配置")
        layout = QVBoxLayout(self.hardware_group)
        
        # 创建信息卡片
        self.hardware_info_frame = QFrame()
        self.hardware_info_frame.setProperty("class", "card")
        info_layout = QVBoxLayout(self.hardware_info_frame)
        
        self.hardware_info_label = QLabel("正在加载硬件信息...")
        self.hardware_info_label.setWordWrap(True)
        info_layout.addWidget(self.hardware_info_label)
        
        layout.addWidget(self.hardware_info_frame)
        
        # 复制按钮
        copy_layout = QHBoxLayout()
        copy_layout.addStretch()
        
        self.copy_hardware_btn = QPushButton("📋 复制硬件信息")
        self.copy_hardware_btn.clicked.connect(self.copy_hardware_info)
        copy_layout.addWidget(self.copy_hardware_btn)
        
        layout.addLayout(copy_layout)
        
        parent_layout.addWidget(self.hardware_group)
        
    def create_windows_info_group(self, parent_layout):
        """创建Windows信息组"""
        self.windows_group = QGroupBox("🪟 Windows详情")
        layout = QVBoxLayout(self.windows_group)
        
        # 创建信息卡片
        self.windows_info_frame = QFrame()
        self.windows_info_frame.setProperty("class", "card")
        info_layout = QVBoxLayout(self.windows_info_frame)
        
        self.windows_info_label = QLabel("正在加载Windows信息...")
        self.windows_info_label.setWordWrap(True)
        info_layout.addWidget(self.windows_info_label)
        
        layout.addWidget(self.windows_info_frame)
        
        parent_layout.addWidget(self.windows_group)
        
    def create_update_support_group(self, parent_layout):
        """创建更新支持建议组"""
        self.support_group = QGroupBox("🛡️ 更新支持建议")
        layout = QVBoxLayout(self.support_group)
        
        # 创建建议卡片
        self.support_frame = QFrame()
        self.support_frame.setProperty("class", "card")
        support_layout = QVBoxLayout(self.support_frame)
        
        self.support_label = QLabel("正在分析更新支持状态...")
        self.support_label.setWordWrap(True)
        support_layout.addWidget(self.support_label)
        
        layout.addWidget(self.support_frame)
        
        parent_layout.addWidget(self.support_group)
        
    def load_system_info(self):
        """加载系统信息"""
        if self.info_thread and self.info_thread.isRunning():
            return
            
        # 更新UI状态
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("🔄 加载中...")
        
        # 创建并启动信息获取线程
        self.info_thread = SystemInfoThread()
        self.info_thread.info_ready.connect(self.on_info_ready)
        self.info_thread.finished.connect(self.on_info_finished)
        self.info_thread.start()
        
    def on_info_ready(self, info):
        """系统信息获取完成"""
        self.system_info = info
        
        if 'error' in info:
            self.show_error_info(info['error'])
        else:
            self.display_system_info()
            self.display_hardware_info()
            self.display_windows_info()
            self.display_update_support()
            
    def on_info_finished(self):
        """信息获取线程结束"""
        self.refresh_button.setEnabled(True)
        self.refresh_button.setText("🔄 刷新系统信息")
        
    def show_error_info(self, error):
        """显示错误信息"""
        error_text = f"获取系统信息时出现错误：\n{error}"
        
        self.system_info_label.setText(error_text)
        self.hardware_info_label.setText(error_text)
        self.windows_info_label.setText(error_text)
        self.support_label.setText(error_text)
        
    def display_system_info(self):
        """显示系统信息"""
        info_text = []
        
        # 操作系统信息
        if 'os_name' in self.system_info:
            info_text.append(f"操作系统：{self.system_info['os_name']}")
            
        if 'win_caption' in self.system_info:
            info_text.append(f"系统版本：{self.system_info['win_caption']}")
            
        if 'win_version' in self.system_info:
            info_text.append(f"版本号：{self.system_info['win_version']}")
            
        if 'win_buildnumber' in self.system_info:
            info_text.append(f"内部版本：{self.system_info['win_buildnumber']}")
            
        if 'architecture' in self.system_info:
            info_text.append(f"系统架构：{self.system_info['architecture']}")
            
        # 安装日期
        if 'win_installdate' in self.system_info:
            try:
                install_date = self.system_info['win_installdate']
                # 转换Windows时间格式
                if len(install_date) >= 8:
                    year = install_date[:4]
                    month = install_date[4:6]
                    day = install_date[6:8]
                    info_text.append(f"安装日期：{year}-{month}-{day}")
            except:
                pass
                
        self.system_info_label.setText('\n'.join(info_text) if info_text else "无法获取系统信息")
        
    def display_hardware_info(self):
        """显示硬件信息"""
        info_text = []
        
        # CPU信息
        if 'cpu_name' in self.system_info:
            info_text.append(f"处理器：{self.system_info['cpu_name']}")
            
        if 'cpu_numberofcores' in self.system_info:
            cores = self.system_info['cpu_numberofcores']
            logical = self.system_info.get('cpu_numberoflogicalprocessors', cores)
            info_text.append(f"CPU核心：{cores}核心 {logical}线程")
            
        # 内存信息
        if 'total_memory_gb' in self.system_info:
            info_text.append(f"内存容量：{self.system_info['total_memory_gb']} GB")
            
        # 主板信息
        if 'board_manufacturer' in self.system_info:
            manufacturer = self.system_info['board_manufacturer']
            product = self.system_info.get('board_product', '')
            info_text.append(f"主板：{manufacturer} {product}".strip())
            
        self.hardware_info_label.setText('\n'.join(info_text) if info_text else "无法获取硬件信息")
        
    def display_windows_info(self):
        """显示Windows详细信息"""
        info_text = []
        
        # LTSC检测
        if self.system_info.get('is_ltsc', False):
            info_text.append("✅ 检测到LTSC版本")
            info_text.append("   • 长期服务版本，更新周期较长")
            info_text.append("   • 适合企业和专业用户")
        else:
            info_text.append("ℹ️ 非LTSC版本")
            info_text.append("   • 标准版本，定期接收功能更新")
            
        # ESU检测
        if self.system_info.get('esu_enabled', False):
            info_text.append("✅ ESU扩展安全更新已启用")
            info_text.append("   • 可继续接收安全更新")
        else:
            # 检查是否为Windows 10且需要ESU
            if 'win_caption' in self.system_info:
                caption = self.system_info['win_caption']
                if 'Windows 10' in caption and not self.system_info.get('is_ltsc', False):
                    info_text.append("⚠️ ESU扩展安全更新未启用")
                    info_text.append("   • Windows 10主流支持已结束")
                    info_text.append("   • 建议考虑升级到Windows 11")
                    
        # 更新设置状态
        update_settings = self.system_info.get('update_settings', {})
        if update_settings.get('auto_update_disabled', False):
            info_text.append("🔒 自动更新已禁用")
        else:
            info_text.append("🔄 自动更新已启用")
            
        self.windows_info_label.setText('\n'.join(info_text) if info_text else "无法获取Windows详细信息")
        
    def display_update_support(self):
        """显示更新支持建议"""
        suggestions = []
        
        # 根据系统信息生成建议
        if 'win_caption' in self.system_info:
            caption = self.system_info['win_caption']
            is_ltsc = self.system_info.get('is_ltsc', False)
            esu_enabled = self.system_info.get('esu_enabled', False)
            
            if 'Windows 10' in caption:
                if is_ltsc:
                    suggestions.append("✅ LTSC版本建议：")
                    suggestions.append("   • 当前版本支持到2029年")
                    suggestions.append("   • 可以继续使用，无需立即升级")
                    suggestions.append("   • 建议启用安全更新")
                elif esu_enabled:
                    suggestions.append("✅ ESU用户建议：")
                    suggestions.append("   • 可继续接收安全更新到2025年10月")
                    suggestions.append("   • 建议规划升级到Windows 11")
                else:
                    suggestions.append("⚠️ Windows 10用户建议：")
                    suggestions.append("   • 主流支持已于2025年10月结束")
                    suggestions.append("   • 强烈建议升级到Windows 11")
                    suggestions.append("   • 或启用ESU扩展安全更新")
                    
            elif 'Windows 11' in caption:
                suggestions.append("✅ Windows 11用户建议：")
                suggestions.append("   • 当前版本支持良好")
                suggestions.append("   • 建议保持自动更新开启")
                suggestions.append("   • 定期检查功能更新")
                
            else:
                suggestions.append("ℹ️ 系统版本建议：")
                suggestions.append("   • 建议升级到受支持的Windows版本")
                suggestions.append("   • 确保接收安全更新")
                
        # 硬件兼容性建议
        if 'total_memory_gb' in self.system_info:
            memory = self.system_info['total_memory_gb']
            if memory < 4:
                suggestions.append("")
                suggestions.append("💾 内存建议：")
                suggestions.append(f"   • 当前内存：{memory} GB")
                suggestions.append("   • 建议升级到8GB以上以获得更好体验")
                
        self.support_label.setText('\n'.join(suggestions) if suggestions else "无特殊建议")
        
    def copy_system_info(self):
        """复制系统信息到剪贴板"""
        try:
            info_text = self.system_info_label.text()
            clipboard = QApplication.clipboard()
            clipboard.setText(info_text)
            
            # 显示提示
            self.show_copy_success("系统信息已复制到剪贴板")
            
        except Exception as e:
            QMessageBox.warning(self, "复制失败", f"复制系统信息失败：{str(e)}")
            
    def copy_hardware_info(self):
        """复制硬件信息到剪贴板"""
        try:
            info_text = self.hardware_info_label.text()
            clipboard = QApplication.clipboard()
            clipboard.setText(info_text)
            
            # 显示提示
            self.show_copy_success("硬件信息已复制到剪贴板")
            
        except Exception as e:
            QMessageBox.warning(self, "复制失败", f"复制硬件信息失败：{str(e)}")
            
    def show_copy_success(self, message):
        """显示复制成功提示"""
        # 可以通过主窗口显示通知
        if hasattr(self.parent(), 'show_notification'):
            self.parent().show_notification("复制成功", message, "information")
        else:
            QMessageBox.information(self, "复制成功", message)
            
    def apply_theme(self):
        """应用主题"""
        # 这里可以添加特定于此选项卡的主题应用逻辑
        pass