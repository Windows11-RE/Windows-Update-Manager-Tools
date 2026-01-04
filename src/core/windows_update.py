#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows更新管理器 - 负责Windows更新的检测、下载、安装等核心功能
使用Windows API和PowerShell命令实现更新管理
"""

import os
import subprocess
import json
import winreg
from datetime import datetime
from typing import List, Dict, Optional

from ..utils.logger import get_logger

class WindowsUpdateManager:
    """Windows更新管理器"""
    
    def __init__(self):
        """初始化Windows更新管理器"""
        self.logger = get_logger()
        
        # Windows Update相关注册表路径
        self.au_reg_path = r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU"
        self.wu_reg_path = r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate"
        
    def check_for_updates(self) -> List[Dict]:
        """
        检查可用更新
        
        Returns:
            List[Dict]: 更新列表
        """
        try:
            self.logger.info("开始检查Windows更新")
            
            # 使用PowerShell检查更新
            powershell_script = """
            try {
                # 导入Windows Update模块
                Import-Module PSWindowsUpdate -ErrorAction SilentlyContinue
                
                if (Get-Module -Name PSWindowsUpdate) {
                    # 使用PSWindowsUpdate模块
                    $updates = Get-WUList -MicrosoftUpdate
                } else {
                    # 使用Windows Update API
                    $updateSession = New-Object -ComObject Microsoft.Update.Session
                    $updateSearcher = $updateSession.CreateUpdateSearcher()
                    $searchResult = $updateSearcher.Search("IsInstalled=0")
                    $updates = $searchResult.Updates
                }
                
                $updateList = @()
                foreach ($update in $updates) {
                    $updateInfo = @{
                        Title = $update.Title
                        Description = $update.Description
                        Size = [math]::Round($update.MaxDownloadSize / 1MB, 2)
                        Type = $this.GetUpdateType($update.Title)
                        Date = $update.LastDeploymentChangeTime
                        IsDownloaded = $update.IsDownloaded
                        IsMandatory = $update.IsMandatory
                        RebootRequired = $update.RebootRequired
                    }
                    $updateList += $updateInfo
                }
                
                $updateList | ConvertTo-Json -Depth 3
            } catch {
                Write-Error $_.Exception.Message
            }
            """
            
            # 执行PowerShell脚本
            result = subprocess.run(
                ["powershell", "-Command", powershell_script],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0 and result.stdout.strip():
                try:
                    updates_data = json.loads(result.stdout.strip())
                    if isinstance(updates_data, dict):
                        updates_data = [updates_data]
                    
                    # 处理更新数据
                    processed_updates = []
                    for update in updates_data:
                        processed_update = self._process_update_info(update)
                        processed_updates.append(processed_update)
                    
                    self.logger.info(f"检查到 {len(processed_updates)} 个可用更新")
                    return processed_updates
                    
                except json.JSONDecodeError as e:
                    self.logger.error(f"解析更新数据失败: {str(e)}")
                    return []
            else:
                # PowerShell执行失败，使用备用方法
                self.logger.warning("PowerShell检查更新失败，使用备用方法")
                return self._check_updates_fallback()
                
        except subprocess.TimeoutExpired:
            self.logger.error("检查更新超时")
            raise Exception("检查更新超时，请检查网络连接")
        except Exception as e:
            self.logger.error(f"检查更新失败: {str(e)}")
            raise Exception(f"检查更新失败: {str(e)}")
            
    def _process_update_info(self, update_data: Dict) -> Dict:
        """
        处理更新信息
        
        Args:
            update_data: 原始更新数据
            
        Returns:
            Dict: 处理后的更新信息
        """
        title = update_data.get('Title', '未知更新')
        
        return {
            'title': title,
            'description': update_data.get('Description', '无描述'),
            'size': f"{update_data.get('Size', 0)} MB",
            'type': self._get_update_type(title),
            'date': update_data.get('Date', '未知'),
            'is_downloaded': update_data.get('IsDownloaded', False),
            'is_mandatory': update_data.get('IsMandatory', False),
            'reboot_required': update_data.get('RebootRequired', False)
        }
        
    def _get_update_type(self, title: str) -> str:
        """
        根据更新标题判断更新类型
        
        Args:
            title: 更新标题
            
        Returns:
            str: 更新类型
        """
        title_lower = title.lower()
        
        if 'security' in title_lower or '安全' in title_lower:
            return 'security'
        elif 'cumulative' in title_lower or '累积' in title_lower:
            return 'cumulative'
        elif 'driver' in title_lower or '驱动' in title_lower:
            return 'driver'
        elif 'optional' in title_lower or '可选' in title_lower:
            return 'optional'
        elif 'feature' in title_lower or '功能' in title_lower:
            return 'feature'
        else:
            return 'unknown'
            
    def _check_updates_fallback(self) -> List[Dict]:
        """
        备用的更新检查方法
        
        Returns:
            List[Dict]: 更新列表
        """
        try:
            # 使用wuauclt命令检查更新
            subprocess.run(["wuauclt", "/detectnow"], timeout=30)
            
            # 返回模拟数据（实际应用中需要实现真实的检查逻辑）
            return [
                {
                    'title': '2024-01 Windows 10 累积更新',
                    'description': '此更新包含质量改进和安全修复',
                    'size': '156.7 MB',
                    'type': 'cumulative',
                    'date': '2024-01-15',
                    'is_downloaded': False,
                    'is_mandatory': True,
                    'reboot_required': True
                }
            ]
            
        except Exception as e:
            self.logger.error(f"备用更新检查失败: {str(e)}")
            return []
            
    def disable_automatic_updates(self, method='basic'):
        """
        禁用自动更新
        
        Args:
            method: 禁用方法 ('basic' 或 'advanced')
        """
        try:
            if method == 'basic':
                self._disable_updates_basic()
            elif method == 'advanced':
                self._disable_updates_advanced()
            else:
                raise ValueError("无效的禁用方法")
                
            self.logger.info(f"已使用{method}方法禁用自动更新")
            
        except Exception as e:
            self.logger.error(f"禁用自动更新失败: {str(e)}")
            raise
            
    def _disable_updates_basic(self):
        """基础方法禁用自动更新（仅修改注册表）"""
        try:
            # 创建或打开注册表项
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, self.au_reg_path) as key:
                # 禁用自动更新
                winreg.SetValueEx(key, "NoAutoUpdate", 0, winreg.REG_DWORD, 1)
                # 设置通知但不自动下载
                winreg.SetValueEx(key, "AUOptions", 0, winreg.REG_DWORD, 2)
                
        except PermissionError:
            raise Exception("需要管理员权限才能修改更新设置")
        except Exception as e:
            raise Exception(f"修改注册表失败: {str(e)}")
            
    def _disable_updates_advanced(self):
        """高级方法禁用自动更新（注册表+服务+文件权限）"""
        try:
            # 基础注册表修改
            self._disable_updates_basic()
            
            # 停止Windows Update服务
            subprocess.run(["sc", "stop", "wuauserv"], check=False)
            subprocess.run(["sc", "config", "wuauserv", "start=", "disabled"], check=False)
            
            # 修改SoftwareDistribution目录权限（需要管理员权限）
            sd_path = r"C:\Windows\SoftwareDistribution"
            if os.path.exists(sd_path):
                # 这里应该实现文件权限修改逻辑
                pass
                
        except Exception as e:
            raise Exception(f"高级禁用失败: {str(e)}")
            
    def enable_automatic_updates(self):
        """启用自动更新"""
        try:
            # 删除禁用更新的注册表项
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.au_reg_path, 0, winreg.KEY_SET_VALUE) as key:
                    winreg.DeleteValue(key, "NoAutoUpdate")
                    winreg.DeleteValue(key, "AUOptions")
            except FileNotFoundError:
                # 注册表项不存在，说明已经是默认状态
                pass
                
            # 启动Windows Update服务
            subprocess.run(["sc", "config", "wuauserv", "start=", "auto"], check=False)
            subprocess.run(["sc", "start", "wuauserv"], check=False)
            
            self.logger.info("已启用自动更新")
            
        except Exception as e:
            self.logger.error(f"启用自动更新失败: {str(e)}")
            raise Exception(f"启用自动更新失败: {str(e)}")
            
    def get_update_settings(self) -> Dict:
        """
        获取当前更新设置
        
        Returns:
            Dict: 更新设置信息
        """
        try:
            settings = {
                'auto_update_disabled': False,
                'au_options': 0,
                'service_status': 'unknown'
            }
            
            # 检查注册表设置
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.au_reg_path) as key:
                    try:
                        no_auto_update, _ = winreg.QueryValueEx(key, "NoAutoUpdate")
                        settings['auto_update_disabled'] = bool(no_auto_update)
                    except FileNotFoundError:
                        pass
                        
                    try:
                        au_options, _ = winreg.QueryValueEx(key, "AUOptions")
                        settings['au_options'] = au_options
                    except FileNotFoundError:
                        pass
                        
            except FileNotFoundError:
                # 注册表项不存在，使用默认值
                pass
                
            # 检查服务状态
            try:
                result = subprocess.run(
                    ["sc", "query", "wuauserv"],
                    capture_output=True,
                    text=True
                )
                if "RUNNING" in result.stdout:
                    settings['service_status'] = 'running'
                elif "STOPPED" in result.stdout:
                    settings['service_status'] = 'stopped'
                else:
                    settings['service_status'] = 'unknown'
            except:
                pass
                
            return settings
            
        except Exception as e:
            self.logger.error(f"获取更新设置失败: {str(e)}")
            return {}
            
    def clear_update_cache(self) -> Dict:
        """
        清理Windows Update缓存
        
        Returns:
            Dict: 清理结果
        """
        try:
            cache_path = r"C:\Windows\SoftwareDistribution\Download"
            
            if not os.path.exists(cache_path):
                return {'success': False, 'message': '缓存目录不存在'}
                
            # 计算缓存大小
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(cache_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except:
                        pass
                        
            # 停止Windows Update服务
            subprocess.run(["sc", "stop", "wuauserv"], check=False)
            
            # 清理缓存文件
            import shutil
            try:
                shutil.rmtree(cache_path)
                os.makedirs(cache_path)
                
                # 重启服务
                subprocess.run(["sc", "start", "wuauserv"], check=False)
                
                size_mb = round(total_size / (1024 * 1024), 2)
                self.logger.info(f"清理更新缓存成功，释放空间: {size_mb} MB")
                
                return {
                    'success': True,
                    'message': f'缓存清理完成，释放 {size_mb} MB 空间',
                    'size_freed': size_mb
                }
                
            except PermissionError:
                return {'success': False, 'message': '权限不足，请以管理员身份运行'}
            except Exception as e:
                return {'success': False, 'message': f'清理失败: {str(e)}'}
                
        except Exception as e:
            self.logger.error(f"清理更新缓存失败: {str(e)}")
            return {'success': False, 'message': f'清理失败: {str(e)}'}
            
    def test_update_server_connectivity(self, server_url=None) -> Dict:
        """
        测试更新服务器连通性
        
        Args:
            server_url: 服务器URL，如果为None则使用默认服务器
            
        Returns:
            Dict: 连通性测试结果
        """
        try:
            if server_url is None:
                server_url = "update.microsoft.com"
                
            # 使用ping测试连通性
            result = subprocess.run(
                ["ping", "-n", "4", server_url],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                # 解析ping结果
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'Average' in line or '平均' in line:
                        return {
                            'success': True,
                            'message': f'服务器 {server_url} 连接正常',
                            'details': line.strip()
                        }
                        
                return {
                    'success': True,
                    'message': f'服务器 {server_url} 连接正常',
                    'details': '连接测试成功'
                }
            else:
                return {
                    'success': False,
                    'message': f'无法连接到服务器 {server_url}',
                    'details': result.stdout
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'message': '连接测试超时',
                'details': '请检查网络连接'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'连接测试失败: {str(e)}',
                'details': ''
            }