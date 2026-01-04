#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理器 - 负责应用程序配置的读取、保存和管理
所有配置数据仅在本地存储，无任何上传行为
"""

import os
import configparser
import json
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSignal

class ConfigManager(QObject):
    """配置管理器类"""
    
    # 配置变化信号
    config_changed = pyqtSignal(str, object)  # 配置项名称, 新值
    
    def __init__(self):
        """初始化配置管理器"""
        super().__init__()
        
        # 配置文件路径
        self.config_dir = Path.home() / ".windows_update_manager"
        self.config_file = self.config_dir / "config.ini"
        self.backup_dir = self.config_dir / "backups"
        
        # 确保配置目录存在
        self.config_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # 配置解析器
        self.config = configparser.ConfigParser()
        
        # 默认配置
        self.default_config = {
            'general': {
                'first_run': 'true',
                'auto_start': 'false',
                'language': 'zh_CN',
            },
            'theme': {
                'auto_theme': 'true',
                'manual_theme': 'light',
            },
            'background': {
                'background_run': 'true',
                'process_hiding': 'false',
                'start_minimized': 'false',
                'hotkey_combination': 'Ctrl+Alt+U',
            },
            'update': {
                'auto_check': 'true',
                'check_interval': '3600',  # 秒
                'notification_enabled': 'true',
                'update_types': 'security,cumulative,driver',  # 逗号分隔
                'system_takeover': 'false',
            },
            'advanced': {
                'log_level': 'INFO',
                'log_retention_days': '30',
                'cache_cleanup_auto': 'false',
                'backup_before_modify': 'true',
            }
        }
        
        # 加载配置
        self.load_config()
        
    def load_config(self):
        """加载配置文件"""
        try:
            if self.config_file.exists():
                self.config.read(self.config_file, encoding='utf-8')
            else:
                # 首次运行，创建默认配置
                self.create_default_config()
                
            # 验证和补充缺失的配置项
            self.validate_and_fix_config()
            
        except Exception as e:
            print(f"加载配置文件失败: {str(e)}")
            # 创建默认配置
            self.create_default_config()
            
    def create_default_config(self):
        """创建默认配置"""
        for section, options in self.default_config.items():
            if not self.config.has_section(section):
                self.config.add_section(section)
            for key, value in options.items():
                self.config.set(section, key, value)
                
        # 保存默认配置
        self.save_config()
        
    def validate_and_fix_config(self):
        """验证并修复配置"""
        config_changed = False
        
        for section, options in self.default_config.items():
            if not self.config.has_section(section):
                self.config.add_section(section)
                config_changed = True
                
            for key, default_value in options.items():
                if not self.config.has_option(section, key):
                    self.config.set(section, key, default_value)
                    config_changed = True
                    
        if config_changed:
            self.save_config()
            
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                self.config.write(f)
        except Exception as e:
            print(f"保存配置文件失败: {str(e)}")
            
    def get_setting(self, key, default_value=None, section='general'):
        """
        获取配置项
        
        Args:
            key (str): 配置项键名
            default_value: 默认值
            section (str): 配置节名
            
        Returns:
            配置项值
        """
        try:
            if not self.config.has_section(section):
                return default_value
                
            if not self.config.has_option(section, key):
                return default_value
                
            value = self.config.get(section, key)
            
            # 类型转换
            if default_value is not None:
                if isinstance(default_value, bool):
                    return value.lower() in ('true', '1', 'yes', 'on')
                elif isinstance(default_value, int):
                    return int(value)
                elif isinstance(default_value, float):
                    return float(value)
                    
            return value
            
        except Exception as e:
            print(f"获取配置项失败 {section}.{key}: {str(e)}")
            return default_value
            
    def set_setting(self, key, value, section='general'):
        """
        设置配置项
        
        Args:
            key (str): 配置项键名
            value: 配置项值
            section (str): 配置节名
        """
        try:
            if not self.config.has_section(section):
                self.config.add_section(section)
                
            # 值转换为字符串
            if isinstance(value, bool):
                str_value = 'true' if value else 'false'
            else:
                str_value = str(value)
                
            self.config.set(section, key, str_value)
            
            # 保存配置
            self.save_config()
            
            # 发出配置变化信号
            self.config_changed.emit(f"{section}.{key}", value)
            
        except Exception as e:
            print(f"设置配置项失败 {section}.{key}: {str(e)}")
            
    def get_theme_settings(self):
        """
        获取主题相关设置
        
        Returns:
            dict: 主题设置字典
        """
        return {
            'auto_theme': self.get_setting('auto_theme', True, 'theme'),
            'manual_theme': self.get_setting('manual_theme', 'light', 'theme'),
        }
        
    def get_background_settings(self):
        """
        获取后台运行相关设置
        
        Returns:
            dict: 后台设置字典
        """
        return {
            'background_run': self.get_setting('background_run', True, 'background'),
            'process_hiding': self.get_setting('process_hiding', False, 'background'),
            'start_minimized': self.get_setting('start_minimized', False, 'background'),
            'hotkey_combination': self.get_setting('hotkey_combination', 'Ctrl+Alt+U', 'background'),
        }
        
    def get_update_settings(self):
        """
        获取更新相关设置
        
        Returns:
            dict: 更新设置字典
        """
        return {
            'auto_check': self.get_setting('auto_check', True, 'update'),
            'check_interval': self.get_setting('check_interval', 3600, 'update'),
            'notification_enabled': self.get_setting('notification_enabled', True, 'update'),
            'update_types': self.get_setting('update_types', 'security,cumulative,driver', 'update').split(','),
            'system_takeover': self.get_setting('system_takeover', False, 'update'),
        }
        
    def backup_current_config(self, backup_name=None):
        """
        备份当前配置
        
        Args:
            backup_name (str): 备份名称，如果为None则使用时间戳
            
        Returns:
            str: 备份文件路径
        """
        try:
            if backup_name is None:
                from datetime import datetime
                backup_name = f"config_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.ini"
                
            backup_path = self.backup_dir / backup_name
            
            # 复制当前配置文件
            import shutil
            shutil.copy2(self.config_file, backup_path)
            
            return str(backup_path)
            
        except Exception as e:
            print(f"备份配置失败: {str(e)}")
            return None
            
    def restore_config_from_backup(self, backup_path):
        """
        从备份恢复配置
        
        Args:
            backup_path (str): 备份文件路径
            
        Returns:
            bool: 是否成功恢复
        """
        try:
            backup_file = Path(backup_path)
            if not backup_file.exists():
                return False
                
            # 备份当前配置
            self.backup_current_config("before_restore")
            
            # 恢复配置
            import shutil
            shutil.copy2(backup_file, self.config_file)
            
            # 重新加载配置
            self.load_config()
            
            return True
            
        except Exception as e:
            print(f"恢复配置失败: {str(e)}")
            return False
            
    def reset_to_default(self):
        """重置为默认配置"""
        try:
            # 备份当前配置
            self.backup_current_config("before_reset")
            
            # 清空当前配置
            self.config.clear()
            
            # 创建默认配置
            self.create_default_config()
            
            return True
            
        except Exception as e:
            print(f"重置配置失败: {str(e)}")
            return False
            
    def export_config(self, export_path):
        """
        导出配置到指定路径
        
        Args:
            export_path (str): 导出路径
            
        Returns:
            bool: 是否成功导出
        """
        try:
            import shutil
            shutil.copy2(self.config_file, export_path)
            return True
        except Exception as e:
            print(f"导出配置失败: {str(e)}")
            return False
            
    def import_config(self, import_path):
        """
        从指定路径导入配置
        
        Args:
            import_path (str): 导入路径
            
        Returns:
            bool: 是否成功导入
        """
        try:
            import_file = Path(import_path)
            if not import_file.exists():
                return False
                
            # 备份当前配置
            self.backup_current_config("before_import")
            
            # 导入配置
            import shutil
            shutil.copy2(import_file, self.config_file)
            
            # 重新加载配置
            self.load_config()
            
            return True
            
        except Exception as e:
            print(f"导入配置失败: {str(e)}")
            return False
            
    def get_config_info(self):
        """
        获取配置文件信息
        
        Returns:
            dict: 配置文件信息
        """
        try:
            stat = self.config_file.stat()
            return {
                'path': str(self.config_file),
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'exists': self.config_file.exists(),
            }
        except Exception as e:
            return {
                'path': str(self.config_file),
                'size': 0,
                'modified': 0,
                'exists': False,
                'error': str(e)
            }
            
    def cleanup_old_backups(self, keep_days=30):
        """
        清理旧的备份文件
        
        Args:
            keep_days (int): 保留天数
        """
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (keep_days * 24 * 3600)
            
            for backup_file in self.backup_dir.glob("*.ini"):
                if backup_file.stat().st_mtime < cutoff_time:
                    backup_file.unlink()
                    
        except Exception as e:
            print(f"清理备份文件失败: {str(e)}")