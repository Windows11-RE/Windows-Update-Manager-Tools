#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理器 - 负责应用程序日志的记录和管理
所有日志仅记录操作行为，不记录用户隐私数据
"""

import os
import logging
import logging.handlers
from datetime import datetime, timedelta
from pathlib import Path

class PrivacyLogFilter(logging.Filter):
    """隐私日志过滤器 - 过滤敏感信息"""
    
    def filter(self, record):
        """
        过滤日志记录
        
        Args:
            record: 日志记录
            
        Returns:
            bool: 是否允许记录
        """
        # 过滤包含敏感信息的日志
        sensitive_keywords = [
            'password', '密码', 'token', 'key', 'secret',
            'user_choice', '用户选择', 'personal', '个人'
        ]
        
        message = record.getMessage().lower()
        for keyword in sensitive_keywords:
            if keyword in message:
                return False
                
        return True

class WindowsUpdateLogger:
    """Windows Update管理工具日志管理器"""
    
    def __init__(self, log_dir=None, log_level=logging.INFO):
        """
        初始化日志管理器
        
        Args:
            log_dir: 日志目录路径
            log_level: 日志级别
        """
        self.log_level = log_level
        
        # 设置日志目录
        if log_dir is None:
            self.log_dir = Path.home() / ".windows_update_manager" / "logs"
        else:
            self.log_dir = Path(log_dir)
            
        # 确保日志目录存在
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 设置日志文件名
        self.log_file = self.log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        
        # 创建日志器
        self.logger = logging.getLogger('WindowsUpdateManager')
        self.logger.setLevel(log_level)
        
        # 避免重复添加处理器
        if not self.logger.handlers:
            self.setup_handlers()
            
    def setup_handlers(self):
        """设置日志处理器"""
        # 文件处理器 - 按日期轮转
        file_handler = logging.handlers.TimedRotatingFileHandler(
            filename=self.log_file,
            when='midnight',
            interval=1,
            backupCount=30,  # 保留30天的日志
            encoding='utf-8'
        )
        file_handler.setLevel(self.log_level)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)  # 控制台只显示警告及以上级别
        
        # 设置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加隐私过滤器
        privacy_filter = PrivacyLogFilter()
        file_handler.addFilter(privacy_filter)
        console_handler.addFilter(privacy_filter)
        
        # 添加处理器到日志器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
    def get_logger(self):
        """
        获取日志器实例
        
        Returns:
            logging.Logger: 日志器实例
        """
        return self.logger
        
    def log_operation(self, operation, details=None, level=logging.INFO):
        """
        记录操作日志
        
        Args:
            operation (str): 操作名称
            details (str): 操作详情（可选）
            level: 日志级别
        """
        message = f"操作: {operation}"
        if details:
            message += f" - {details}"
            
        self.logger.log(level, message)
        
    def log_error(self, error_msg, exception=None):
        """
        记录错误日志
        
        Args:
            error_msg (str): 错误消息
            exception (Exception): 异常对象（可选）
        """
        if exception:
            self.logger.error(f"{error_msg}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(error_msg)
            
    def log_user_action(self, action, result=None):
        """
        记录用户操作（不记录具体选择内容）
        
        Args:
            action (str): 操作类型
            result (str): 操作结果（可选）
        """
        message = f"用户操作: {action}"
        if result:
            message += f" - 结果: {result}"
            
        self.logger.info(message)
        
    def get_log_files(self):
        """
        获取所有日志文件列表
        
        Returns:
            List[Path]: 日志文件路径列表
        """
        try:
            log_files = list(self.log_dir.glob("*.log"))
            return sorted(log_files, key=lambda x: x.stat().st_mtime, reverse=True)
        except Exception as e:
            self.logger.error(f"获取日志文件列表失败: {str(e)}")
            return []
            
    def get_log_content(self, log_file=None, lines=None):
        """
        获取日志内容
        
        Args:
            log_file (str): 日志文件路径，如果为None则使用当前日志文件
            lines (int): 读取行数，如果为None则读取全部
            
        Returns:
            str: 日志内容
        """
        try:
            if log_file is None:
                log_file = self.log_file
            else:
                log_file = Path(log_file)
                
            if not log_file.exists():
                return "日志文件不存在"
                
            with open(log_file, 'r', encoding='utf-8') as f:
                if lines is None:
                    content = f.read()
                else:
                    # 读取最后N行
                    all_lines = f.readlines()
                    content = ''.join(all_lines[-lines:])
                    
            return content
            
        except Exception as e:
            self.logger.error(f"读取日志文件失败: {str(e)}")
            return f"读取日志失败: {str(e)}"
            
    def clear_old_logs(self, days=30):
        """
        清理旧日志文件
        
        Args:
            days (int): 保留天数
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            for log_file in self.log_dir.glob("*.log"):
                try:
                    file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
                    if file_time < cutoff_date:
                        log_file.unlink()
                        self.logger.info(f"删除旧日志文件: {log_file.name}")
                except Exception as e:
                    self.logger.warning(f"删除日志文件失败 {log_file.name}: {str(e)}")
                    
        except Exception as e:
            self.logger.error(f"清理旧日志失败: {str(e)}")
            
    def get_log_statistics(self):
        """
        获取日志统计信息
        
        Returns:
            Dict: 日志统计信息
        """
        try:
            log_files = self.get_log_files()
            
            total_size = 0
            total_files = len(log_files)
            
            for log_file in log_files:
                try:
                    total_size += log_file.stat().st_size
                except:
                    pass
                    
            return {
                'total_files': total_files,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'log_directory': str(self.log_dir),
                'current_log_file': str(self.log_file)
            }
            
        except Exception as e:
            self.logger.error(f"获取日志统计失败: {str(e)}")
            return {}

# 全局日志管理器实例
_logger_instance = None

def setup_logger(log_dir=None, log_level=logging.INFO):
    """
    设置全局日志管理器
    
    Args:
        log_dir: 日志目录
        log_level: 日志级别
        
    Returns:
        logging.Logger: 日志器实例
    """
    global _logger_instance
    
    if _logger_instance is None:
        _logger_instance = WindowsUpdateLogger(log_dir, log_level)
        
    return _logger_instance.get_logger()

def get_logger():
    """
    获取全局日志器实例
    
    Returns:
        logging.Logger: 日志器实例
    """
    global _logger_instance
    
    if _logger_instance is None:
        _logger_instance = WindowsUpdateLogger()
        
    return _logger_instance.get_logger()

def get_logger_manager():
    """
    获取日志管理器实例
    
    Returns:
        WindowsUpdateLogger: 日志管理器实例
    """
    global _logger_instance
    
    if _logger_instance is None:
        _logger_instance = WindowsUpdateLogger()
        
    return _logger_instance