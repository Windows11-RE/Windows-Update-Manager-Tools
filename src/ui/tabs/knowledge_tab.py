#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
科普助手选项卡 - Windows Update科普和智能决策助手
帮助小白用户理解Windows更新并做出合适的决策
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QFrame, QGroupBox, QScrollArea,
                            QDialog, QRadioButton, QButtonGroup, QTextEdit,
                            QMessageBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap

class DecisionAssistantDialog(QDialog):
    """智能决策助手对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔍 Windows更新决策助手")
        self.setFixedSize(450, 400)
        self.setModal(True)
        
        # 用户选择数据（仅在内存中，对话框关闭后销毁）
        self.user_choices = {}
        self.current_step = 1
        self.total_steps = 3
        
        self.setup_ui()
        self.show_step(1)
        
    def setup_ui(self):
        """设置对话框UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 隐私声明
        privacy_frame = QFrame()
        privacy_frame.setStyleSheet("background-color: #FFF8DC; border: 1px solid #FFD700; border-radius: 4px; padding: 10px;")
        privacy_layout = QHBoxLayout(privacy_frame)
        
        privacy_label = QLabel("💡 你的所有选择仅在本机内存临时分析，不会上传至任何服务器，弹窗关闭后数据立即清除，请放心选择！")
        privacy_label.setWordWrap(True)
        privacy_label.setStyleSheet("color: #B8860B; font-weight: bold;")
        privacy_layout.addWidget(privacy_label)
        
        layout.addWidget(privacy_frame)
        
        # 步骤指示器
        self.step_label = QLabel()
        self.step_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont()
        font.setBold(True)
        self.step_label.setFont(font)
        layout.addWidget(self.step_label)
        
        # 问题区域
        self.question_label = QLabel()
        self.question_label.setWordWrap(True)
        self.question_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        question_font = QFont()
        question_font.setPointSize(14)
        self.question_label.setFont(question_font)
        layout.addWidget(self.question_label)
        
        # 选项区域
        self.options_frame = QFrame()
        self.options_layout = QVBoxLayout(self.options_frame)
        layout.addWidget(self.options_frame)
        
        # 按钮组
        self.button_group = QButtonGroup()
        
        # 结果显示区域（初始隐藏）
        self.result_frame = QFrame()
        self.result_layout = QVBoxLayout(self.result_frame)
        self.result_frame.setVisible(False)
        layout.addWidget(self.result_frame)
        
        layout.addStretch()
        
        # 底部按钮
        button_layout = QHBoxLayout()
        
        self.prev_button = QPushButton("上一步")
        self.prev_button.clicked.connect(self.prev_step)
        button_layout.addWidget(self.prev_button)
        
        button_layout.addStretch()
        
        self.next_button = QPushButton("下一步")
        self.next_button.clicked.connect(self.next_step)
        button_layout.addWidget(self.next_button)
        
        self.confirm_button = QPushButton("确认")
        self.confirm_button.clicked.connect(self.accept)
        self.confirm_button.setVisible(False)
        button_layout.addWidget(self.confirm_button)
        
        layout.addLayout(button_layout)
        
    def show_step(self, step):
        """显示指定步骤"""
        self.current_step = step
        self.step_label.setText(f"步骤 {step}/{self.total_steps}")
        
        # 清空选项
        for button in self.button_group.buttons():
            self.button_group.removeButton(button)
            button.deleteLater()
            
        # 清空布局
        while self.options_layout.count():
            child = self.options_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        if step == 1:
            self.show_usage_scenario_step()
        elif step == 2:
            self.show_core_needs_step()
        elif step == 3:
            self.show_user_type_step()
        elif step == 4:
            self.show_result()
            
        # 更新按钮状态
        self.prev_button.setVisible(step > 1)
        self.next_button.setVisible(step < 4)
        self.confirm_button.setVisible(step == 4)
        
    def show_usage_scenario_step(self):
        """显示使用场景选择步骤"""
        self.question_label.setText("请选择你的电脑主要使用场景：")
        
        scenarios = [
            ("personal_daily", "个人日常（上网/看视频/玩游戏）"),
            ("personal_professional", "个人专业（编程/设计）"),
            ("enterprise_office", "企业办公"),
            ("dedicated_device", "专用设备"),
            ("old_computer", "老旧电脑")
        ]
        
        for value, text in scenarios:
            radio = QRadioButton(text)
            radio.setProperty("value", value)
            self.button_group.addButton(radio)
            self.options_layout.addWidget(radio)
            
    def show_core_needs_step(self):
        """显示核心需求选择步骤"""
        self.question_label.setText("你对系统的核心需求是：")
        
        needs = [
            ("stability", "极致稳定"),
            ("latest", "最新体验"),
            ("security", "安全优先")
        ]
        
        for value, text in needs:
            radio = QRadioButton(text)
            radio.setProperty("value", value)
            self.button_group.addButton(radio)
            self.options_layout.addWidget(radio)
            
    def show_user_type_step(self):
        """显示用户类型选择步骤（可选）"""
        self.question_label.setText("你的身份类型是：（可选）")
        
        user_types = [
            ("individual", "普通个人"),
            ("student", "学生"),
            ("teacher", "教师"),
            ("office_worker", "办公人员"),
            ("programmer", "程序员"),
            ("enterprise_admin", "企业运维"),
            ("other", "其他")
        ]
        
        for value, text in user_types:
            radio = QRadioButton(text)
            radio.setProperty("value", value)
            self.button_group.addButton(radio)
            self.options_layout.addWidget(radio)
            
    def show_result(self):
        """显示决策结果"""
        self.question_label.setText("根据你的选择，我们为你推荐：")
        self.options_frame.setVisible(False)
        self.result_frame.setVisible(True)
        
        # 生成推荐结果
        recommendation = self.generate_recommendation()
        
        result_text = QTextEdit()
        result_text.setReadOnly(True)
        result_text.setMaximumHeight(200)
        result_text.setText(recommendation)
        self.result_layout.addWidget(result_text)
        
    def generate_recommendation(self):
        """
        根据用户选择生成推荐
        
        Returns:
            str: 推荐文本
        """
        scenario = self.user_choices.get('scenario', '')
        needs = self.user_choices.get('needs', '')
        user_type = self.user_choices.get('user_type', '')
        
        # 决策逻辑（本地硬编码）
        if scenario == 'personal_daily' and needs == 'stability':
            return """✅ 推荐方案：禁用自动更新，保留手动更新（基础方案）

📋 推荐理由：
• 个人日常使用对稳定性要求较高
• 手动更新可以避免突然中断使用
• 重要安全更新可以手动选择安装

⚠️ 注意事项：
• 建议每月手动检查一次重要更新
• 遇到安全漏洞新闻时及时更新"""

        elif scenario == 'enterprise_office' and needs == 'security':
            return """✅ 推荐方案：开启更新，恢复默认设置

📋 推荐理由：
• 企业办公环境安全性最重要
• 自动更新能及时修复安全漏洞
• 减少管理员手动维护工作量

⚠️ 注意事项：
• 建议在非工作时间安装更新
• 重要更新前做好数据备份"""

        elif scenario == 'old_computer':
            return """✅ 推荐方案：长期基础禁用

📋 推荐理由：
• 老旧电脑性能有限，更新可能影响流畅度
• 基础禁用可以避免不必要的系统负担
• 保留必要的安全更新检查

⚠️ 注意事项：
• 定期检查重要安全更新
• 考虑升级硬件或系统"""

        elif scenario == 'dedicated_device' and needs == 'stability':
            return """✅ 推荐方案：谨慎使用强力禁用

📋 推荐理由：
• 专用设备需要极致稳定性
• 强力禁用可以完全避免意外更新
• 适合长期无人值守的设备

⚠️ 注意事项：
• 使用前请仔细阅读风险提示
• 确保有技术人员可以处理问题
• 定期评估安全风险"""

        else:
            # 兜底建议
            return """✅ 推荐方案：禁用自动更新，保留手动更新

📋 推荐理由：
• 这是大多数用户的平衡选择
• 既能保持系统稳定，又不失去更新能力
• 可以根据需要灵活调整

⚠️ 注意事项：
• 建议定期手动检查更新
• 重要安全更新及时安装"""
        
    def next_step(self):
        """下一步"""
        # 检查当前步骤是否有选择（必选步骤）
        if self.current_step <= 2:  # 前两步是必选的
            selected_button = self.button_group.checkedButton()
            if not selected_button:
                step_name = "电脑使用场景" if self.current_step == 1 else "系统核心需求"
                QMessageBox.warning(self, "请先选择", f"请先选择{step_name}")
                return
                
            # 保存选择
            value = selected_button.property("value")
            if self.current_step == 1:
                self.user_choices['scenario'] = value
            elif self.current_step == 2:
                self.user_choices['needs'] = value
                
        elif self.current_step == 3:
            # 第三步是可选的
            selected_button = self.button_group.checkedButton()
            if selected_button:
                self.user_choices['user_type'] = selected_button.property("value")
                
        # 显示下一步
        self.show_step(self.current_step + 1)
        
    def prev_step(self):
        """上一步"""
        if self.current_step > 1:
            self.show_step(self.current_step - 1)
            
    def closeEvent(self, event):
        """对话框关闭事件 - 清除用户数据"""
        # 清除内存中的用户选择数据
        self.user_choices.clear()
        super().closeEvent(event)

class KnowledgeTab(QWidget):
    """科普助手选项卡"""
    
    def __init__(self, config_manager, theme_manager):
        """
        初始化科普助手选项卡
        
        Args:
            config_manager: 配置管理器
            theme_manager: 主题管理器
        """
        super().__init__()
        
        self.config_manager = config_manager
        self.theme_manager = theme_manager
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 创建内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 创建各个科普模块
        self.create_basic_knowledge_section(layout)
        self.create_update_types_section(layout)
        self.create_pros_cons_section(layout)
        self.create_comparison_section(layout)
        self.create_decision_assistant_section(layout)
        
        # 设置滚动区域
        scroll_area.setWidget(content_widget)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll_area)
        
    def create_basic_knowledge_section(self, parent_layout):
        """创建基础知识模块"""
        group = QGroupBox("📚 什么是Windows Update")
        layout = QVBoxLayout(group)
        
        content = QLabel(
            "Windows Update就像给你的电脑发的补丁包和新功能包，就像手机系统更新一样。\n"
            "微软会定期发布这些更新来修复系统问题、提升安全性和添加新功能。"
        )
        content.setWordWrap(True)
        content.setStyleSheet("font-size: 13px; line-height: 1.5; padding: 10px;")
        layout.addWidget(content)
        
        parent_layout.addWidget(group)
        
    def create_update_types_section(self, parent_layout):
        """创建更新类型解读模块"""
        group = QGroupBox("🔍 更新类型解读")
        layout = QVBoxLayout(group)
        
        types_info = [
            ("🛡️ 安全更新", "每月修复系统安全漏洞，防止黑客攻击"),
            ("📦 累积更新", "包含多个修复和改进的综合更新包"),
            ("🔧 驱动更新", "更新硬件驱动程序，让设备更好地工作"),
            ("⭐ 可选更新", "非必需的功能改进和额外驱动"),
            ("🚀 功能更新", "每年发布的大版本更新，添加新功能")
        ]
        
        for icon_title, description in types_info:
            item_layout = QHBoxLayout()
            
            title_label = QLabel(icon_title)
            title_label.setMinimumWidth(120)
            title_label.setStyleSheet("font-weight: bold; color: #0078D4;")
            item_layout.addWidget(title_label)
            
            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            item_layout.addWidget(desc_label)
            
            layout.addLayout(item_layout)
            
        parent_layout.addWidget(group)
        
    def create_pros_cons_section(self, parent_layout):
        """创建开启/禁用更新的利弊模块"""
        group = QGroupBox("⚖️ 开启vs禁用更新")
        layout = QHBoxLayout(group)
        
        # 开启更新的好处
        enable_frame = QFrame()
        enable_frame.setProperty("class", "card")
        enable_layout = QVBoxLayout(enable_frame)
        
        enable_title = QLabel("✅ 开启更新的好处")
        enable_title.setStyleSheet("font-weight: bold; color: #107C10; font-size: 14px;")
        enable_layout.addWidget(enable_title)
        
        enable_benefits = [
            "• 及时修复安全漏洞，防止黑客攻击",
            "• 修复系统bug，提升稳定性",
            "• 免费获得新功能和改进",
            "• 保持与新软件的兼容性"
        ]
        
        for benefit in enable_benefits:
            label = QLabel(benefit)
            label.setWordWrap(True)
            enable_layout.addWidget(label)
            
        layout.addWidget(enable_frame)
        
        # 禁用更新的原因
        disable_frame = QFrame()
        disable_frame.setProperty("class", "card")
        disable_layout = QVBoxLayout(disable_frame)
        
        disable_title = QLabel("⚠️ 禁用更新的原因")
        disable_title.setStyleSheet("font-weight: bold; color: #FF8C00; font-size: 14px;")
        disable_layout.addWidget(disable_title)
        
        disable_reasons = [
            "• 避免强制更新打断正在进行的工作",
            "• 防止更新后系统变慢或出现问题",
            "• 节省C盘空间和网络流量",
            "• 保持企业软件的兼容性"
        ]
        
        for reason in disable_reasons:
            label = QLabel(reason)
            label.setWordWrap(True)
            disable_layout.addWidget(label)
            
        layout.addWidget(disable_frame)
        
        parent_layout.addWidget(group)
        
    def create_comparison_section(self, parent_layout):
        """创建对比表模块"""
        group = QGroupBox("📊 详细对比")
        layout = QVBoxLayout(group)
        
        # 创建对比表（使用简单的标签布局）
        comparison_data = [
            ("对比项目", "开启更新", "禁用更新"),
            ("系统安全性", "高（及时修复漏洞）", "低（存在安全风险）"),
            ("系统稳定性", "中（可能有新bug）", "高（保持现状）"),
            ("使用体验", "可能被打断", "不会被打断"),
            ("恢复难度", "容易", "较难"),
            ("适合人群", "普通用户", "专业用户")
        ]
        
        for i, (item, enable, disable) in enumerate(comparison_data):
            row_layout = QHBoxLayout()
            
            item_label = QLabel(item)
            item_label.setMinimumWidth(100)
            if i == 0:  # 表头
                item_label.setStyleSheet("font-weight: bold; background-color: #F0F0F0; padding: 8px; border: 1px solid #DDD;")
            else:
                item_label.setStyleSheet("padding: 8px; border: 1px solid #DDD;")
            row_layout.addWidget(item_label)
            
            enable_label = QLabel(enable)
            enable_label.setMinimumWidth(150)
            if i == 0:
                enable_label.setStyleSheet("font-weight: bold; background-color: #E6F3FF; padding: 8px; border: 1px solid #DDD;")
            else:
                enable_label.setStyleSheet("padding: 8px; border: 1px solid #DDD;")
            row_layout.addWidget(enable_label)
            
            disable_label = QLabel(disable)
            disable_label.setMinimumWidth(150)
            if i == 0:
                disable_label.setStyleSheet("font-weight: bold; background-color: #FFF0E6; padding: 8px; border: 1px solid #DDD;")
            else:
                disable_label.setStyleSheet("padding: 8px; border: 1px solid #DDD;")
            row_layout.addWidget(disable_label)
            
            layout.addLayout(row_layout)
            
        parent_layout.addWidget(group)
        
    def create_decision_assistant_section(self, parent_layout):
        """创建智能决策助手模块"""
        group = QGroupBox("🤖 智能决策助手")
        layout = QVBoxLayout(group)
        
        # 说明文字
        description = QLabel(
            "不知道该开启还是禁用Windows更新？我们的智能助手会根据你的使用场景和需求，"
            "为你推荐最合适的方案。整个过程不会收集任何个人信息。"
        )
        description.setWordWrap(True)
        description.setStyleSheet("font-size: 13px; margin-bottom: 15px;")
        layout.addWidget(description)
        
        # 决策助手按钮
        assistant_button = QPushButton("🔍 我无法权衡利弊，需要帮助")
        assistant_button.setMinimumHeight(50)
        assistant_button.setStyleSheet("""
            QPushButton {
                background-color: #0078D4;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border-radius: 8px;
                padding: 15px;
            }
            QPushButton:hover {
                background-color: #106EBE;
            }
        """)
        assistant_button.clicked.connect(self.show_decision_assistant)
        layout.addWidget(assistant_button)
        
        parent_layout.addWidget(group)
        
    def show_decision_assistant(self):
        """显示智能决策助手对话框"""
        dialog = DecisionAssistantDialog(self)
        dialog.exec()
        
    def apply_theme(self):
        """应用主题"""
        # 这里可以添加特定于此选项卡的主题应用逻辑
        pass