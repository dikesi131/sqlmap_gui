#!/usr/bin/env python3
# filepath: /Users/yifan/tools/sqlmap-dev/sqlmap_gui.py

import os
import sys
import re
from pathlib import Path
from gui_settings import (THEME, FONTS, STYLE_SHEET,
                          SQLMAP_USAGE, SQLMAP_USAGE_HTML_FORMAT)
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget,
                             QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QComboBox, QCheckBox, QTextEdit,
                             QGroupBox, QFormLayout, QListWidget,
                             QListWidgetItem, QSplitter, QFileDialog,
                             QMessageBox, QStyleFactory, QScrollArea, QDialog,
                             QGridLayout)
from PyQt6.QtCore import Qt, QProcess, pyqtSignal, QThread
from PyQt6.QtGui import (QFont, QColor, QPalette, QSyntaxHighlighter,
                         QTextCharFormat, QTextCursor)


class SqlmapRunner(QThread):
    output_received = pyqtSignal(str)

    def __init__(self, command):
        super().__init__()
        self.command = command

    def run(self):
        process = QProcess()
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)  # noqa

        # 从 QProcess 获取系统环境变量
        from PyQt6.QtCore import QProcessEnvironment
        env = QProcessEnvironment.systemEnvironment()

        # 添加我们的环境变量
        env.insert("PYTHONIOENCODING", "utf-8")
        env.insert("PYTHONUNBUFFERED", "1")
        env.insert("SQLMAP_NOCOLOR", "1")
        env.insert("TERM", "dumb")

        # 设置进程环境
        process.setProcessEnvironment(env)

        process.readyReadStandardOutput.connect(
            lambda: self.output_received.emit(
                bytes(process.readAllStandardOutput().data()).decode("utf-8",
                                                                     errors="replace")  # noqa
            )
        )

        process.start(self.command[0], self.command[1:])
        process.waitForFinished(-1)


class StyledButton(QPushButton):
    """自定义按钮样式"""
    def __init__(self, text, primary=False):
        super().__init__(text)
        self.primary = primary
        self.setup_style()

    def setup_style(self):
        font = FONTS["normal"]
        self.setFont(font)

        if self.primary:
            style = f"""
            QPushButton {{
                background-color: {THEME['primary']};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                min-height: 30px;
            }}
            QPushButton:hover {{
                background-color: {THEME['button_hover']};
            }}
            QPushButton:pressed {{
                background-color: {THEME['secondary']};
            }}
            """
        else:
            style = f"""
            QPushButton {{
                background-color: {THEME['secondary']};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                min-height: 28px;
            }}
            QPushButton:hover {{
                background-color: #34495e;
            }}
            QPushButton:pressed {{
                background-color: #1a252f;
            }}
            """

        self.setStyleSheet(style)


class StyledTextEdit(QTextEdit):
    """自定义文本编辑器样式"""
    def __init__(self, read_only=True, code_style=False):
        super().__init__()
        self.setReadOnly(read_only)

        # 使用等宽字体确保对齐
        if code_style:
            font = QFont("Courier New", 10)
            # 确保使用等宽
            font.setFixedPitch(True)
            font.setStyleHint(QFont.StyleHint.Monospace)
            self.setFont(font)
        else:
            self.setFont(FONTS["normal"])

        style = f"""
        QTextEdit {{
            background-color: {THEME['input_bg']};
            color: {THEME['text']};
            border: 1px solid #bdc3c7;
            border-radius: 4px;
            padding: 4px;
        }}
        """
        self.setStyleSheet(style)

        # 禁用自动换行，保持原始格式
        if code_style:
            self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)


class SqlmapOutputHighlighter(QSyntaxHighlighter):
    """SQLMap输出高亮器"""
    def __init__(self, document):
        super().__init__(document)
        self.highlighting_rules = []

        # 定义不同类型的格式
        warning_format = QTextCharFormat()
        warning_format.setForeground(QColor(THEME["warning"]))
        warning_format.setFontWeight(QFont.Weight.Bold)

        error_format = QTextCharFormat()
        error_format.setForeground(QColor(THEME["accent"]))
        error_format.setFontWeight(QFont.Weight.Bold)

        info_format = QTextCharFormat()
        info_format.setForeground(QColor(THEME["info"]))
        info_format.setFontWeight(QFont.Weight.Bold)

        payload_format = QTextCharFormat()
        payload_format.setForeground(QColor(THEME["payload"]))
        payload_format.setFontWeight(QFont.Weight.Bold)

        db_format = QTextCharFormat()
        db_format.setForeground(QColor(THEME["primary"]))

        # 添加规则
        self.add_highlighting_rule(r"\[!\]|\[warning\]|\[WARNING\]",
                                   warning_format)
        self.add_highlighting_rule(r"\[error\]|\[ERROR\]|\[CRITICAL\]", error_format)  # noqa
        self.add_highlighting_rule(r"\[i\]|\[info\]|\[INFO\]", info_format)
        self.add_highlighting_rule(r"\[payload\]|\[PAYLOAD\]", payload_format)
        self.add_highlighting_rule(r"information_schema|mysql|information_schema\.tables", db_format)  # noqa

    def add_highlighting_rule(self, pattern, format):
        """添加高亮规则"""
        self.highlighting_rules.append((re.compile(pattern), format))

    def highlightBlock(self, text):
        """实现高亮逻辑"""
        for pattern, format in self.highlighting_rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - match.start()
                self.setFormat(start, length, format)


class SqlmapGUI(QMainWindow):
    def __init__(self):
        super().__init__()

        # 应用全局样式
        self.apply_global_style()

        # 设置窗口标题和大小
        self.setWindowTitle("SQLMap GUI")
        self.setMinimumSize(1000, 800)  # 增加默认窗口大小

        # 设置窗口图标
        # self.setWindowIcon(QIcon("icon.png"))  # 如果有图标文件

        # 创建主部件和布局
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)

        # 创建标题
        title_layout = QHBoxLayout()
        title_label = QLabel("SQLMap 图形界面")
        title_label.setFont(FONTS["title"])
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 添加帮助按钮
        help_button = StyledButton("使用说明")
        help_button.setFixedWidth(100)
        help_button.clicked.connect(self.show_usage_guide)

        title_layout.addStretch()
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        title_layout.addWidget(help_button)

        self.main_layout.addLayout(title_layout)

        # 创建选项卡
        self.tabs = QTabWidget()
        self.tabs.setFont(FONTS["normal"])
        self.main_layout.addWidget(self.tabs)

        # 创建基本选项、高级选项和结果选项卡
        self.basic_tab = QWidget()
        self.advanced_tab = QWidget()
        self.tamper_tab = QWidget()
        self.results_tab = QWidget()

        self.tabs.addTab(self.basic_tab, "基本选项")
        self.tabs.addTab(self.advanced_tab, "高级选项")
        self.tabs.addTab(self.tamper_tab, "Tamper 脚本")
        self.tabs.addTab(self.results_tab, "结果")

        # 设置各个选项卡
        self.setup_basic_tab()
        self.setup_advanced_tab()
        self.setup_tamper_tab()
        self.setup_results_tab()

        # 底部按钮布局
        self.button_layout = QHBoxLayout()
        self.main_layout.addLayout(self.button_layout)

        # 添加运行按钮
        self.run_button = StyledButton("运行 SQLMap", primary=True)
        self.run_button.clicked.connect(self.run_sqlmap)
        self.button_layout.addWidget(self.run_button)

        # 添加保存命令按钮
        self.save_command_button = StyledButton("保存命令")
        self.save_command_button.clicked.connect(self.save_command)
        self.button_layout.addWidget(self.save_command_button)

        # 添加清除按钮
        self.clear_button = StyledButton("清除")
        self.clear_button.clicked.connect(self.clear_fields)
        self.button_layout.addWidget(self.clear_button)

        # 状态栏
        self.statusBar().setFont(FONTS["small"])  # type: ignore
        self.statusBar().showMessage("准备就绪")  # type: ignore

        # 初始化tamper脚本列表
        self.load_tamper_scripts()

        self.request_file_input.textChanged.connect(self.update_input_states)

    def apply_global_style(self):
        """应用全局样式设置"""
        # 创建全局调色板
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window,
                         QColor(THEME["background"]))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(THEME["text"]))
        palette.setColor(QPalette.ColorRole.Base, QColor(THEME["input_bg"]))
        palette.setColor(QPalette.ColorRole.Text, QColor(THEME["text"]))
        palette.setColor(QPalette.ColorRole.Button, QColor(THEME["panel_bg"]))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(THEME["text"]))
        palette.setColor(QPalette.ColorRole.Highlight,
                         QColor(THEME["primary"]))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("white"))

        QApplication.setPalette(palette)

        # 全局样式表
        style_sheet = STYLE_SHEET

        self.setStyleSheet(style_sheet)

    def show_usage_guide(self):
        """显示SQLMap使用说明"""
        dialog = QDialog(self)
        dialog.setWindowTitle("SQLMap 使用说明")
        dialog.setMinimumSize(800, 600)

        layout = QVBoxLayout(dialog)

        # 使用滚动区域显示内容
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)

        # 添加标题
        title = QLabel("SQLMap 使用指南")
        title.setFont(FONTS["title"])
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(title)

        # 添加搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:")
        search_label.setFont(FONTS["normal"])
        search_input = QLineEdit()
        search_input.setPlaceholderText("输入关键词搜索...")
        search_button = QPushButton("查找")

        search_layout.addWidget(search_label)
        search_layout.addWidget(search_input)
        search_layout.addWidget(search_button)

        content_layout.insertLayout(1, search_layout)

        # 连接搜索功能
        def search_text():
            keyword = search_input.text()
            if keyword:
                # 使用QTextDocument的find方法在文本中搜索
                found = usage_text.find(keyword)
                if not found:
                    # 如果没找到，尝试从头开始搜索
                    cursor = usage_text.textCursor()
                    cursor.setPosition(0)
                    usage_text.setTextCursor(cursor)
                    found = usage_text.find(keyword)

                    if not found:
                        QMessageBox.information(dialog,
                                                "搜索结果", f"未找到'{keyword}'")

        search_button.clicked.connect(search_text)
        search_input.returnPressed.connect(search_text)

        # 使用HTML格式显示说明文档
        usage_text = QTextEdit()
        usage_text.setReadOnly(True)
        usage_text.setHtml(self.format_usage_html(SQLMAP_USAGE))
        content_layout.addWidget(usage_text)

        scroll.setWidget(content)
        layout.addWidget(scroll)

        # 添加关闭按钮
        close_button = QPushButton("关闭")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)

        dialog.exec()

    def format_usage_html(self, usage_text):
        """将SQLMap使用说明格式化为HTML"""
        # 替换特殊字符
        formatted = usage_text.replace("<", "&lt;").replace(">", "&gt;")

        # 设置基本样式
        styled_html = SQLMAP_USAGE_HTML_FORMAT

        # 处理章节标题
        formatted = re.sub(r'^([A-Z][A-Z\s]+)$', r'<h2>\1</h2>',
                           formatted, flags=re.MULTILINE)

        # 处理子标题
        formatted = re.sub(r'^([A-Z][\w\s]+:)$', r'<h3>\1</h3>',
                           formatted, flags=re.MULTILINE)

        # 高亮选项
        formatted = re.sub(r'(--[\w-]+)', r'<span class="option">\1</span>',
                           formatted)

        # 处理示例命令
        formatted = re.sub(r'(python sqlmap\.py .*)',
                           r'<code class="command">\1</code>', formatted)

        # 处理示例代码块
        formatted = re.sub(r'(Example:.*?)(?=\n\n|\Z)',
                           r'<div class="example">\1</div>',
                           formatted, flags=re.DOTALL)

        # 处理换行符
        formatted = formatted.replace('\n', '<br>')

        styled_html += formatted + "</body></html>"
        return styled_html

    def setup_basic_tab(self):
        """设置基本选项选项卡"""
        # 创建一个滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)

        # 创建内容控件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 目标设置组
        target_group = QGroupBox("目标设置")
        target_group.setFont(FONTS["bold"])
        target_layout = QFormLayout()
        target_layout.setSpacing(10)
        target_layout.setContentsMargins(15, 20, 15, 15)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("目标URL (如 http://example.com/vuln.php?id=1)")  # noqa
        self.url_input.setFont(FONTS["normal"])
        target_layout.addRow(self.create_label("目标URL:"), self.url_input)

        # 请求文件输入
        self.request_file_input = QLineEdit()
        self.request_file_input.setPlaceholderText("选择HTTP请求文件...")
        self.request_file_input.setFont(FONTS["normal"])
        browse_button = StyledButton("浏览")
        browse_button.clicked.connect(self.browse_request_file)
        view_button = StyledButton("查看/编辑")
        view_button.clicked.connect(self.view_edit_request)
        file_layout = QHBoxLayout()
        file_layout.addWidget(self.request_file_input)
        file_layout.addWidget(browse_button)
        file_layout.addWidget(view_button)
        target_layout.addRow(self.create_label("HTTP请求文件:"), file_layout)

        # 添加提示标签
        tip_label = QLabel("提示: POST请求将生成命令供您在终端中执行")
        tip_label.setStyleSheet(f"color: {THEME['warning']}; font-style: italic; font-size: 10pt;")  # noqa
        target_layout.addRow("", tip_label)

        self.data_input = QLineEdit()
        self.data_input.setPlaceholderText("POST数据 (如 id=1&password=admin)")
        self.data_input.setFont(FONTS["normal"])
        target_layout.addRow(self.create_label("POST数据:"), self.data_input)

        self.cookie_input = QLineEdit()
        self.cookie_input.setPlaceholderText("Cookie (如 PHPSESSID=12345; user=admin)")  # noqa
        self.cookie_input.setFont(FONTS["normal"])
        target_layout.addRow(self.create_label("Cookie:"), self.cookie_input)

        self.headers_input = QLineEdit()
        self.headers_input.setPlaceholderText("自定义Headers (如 User-Agent: xxx\\r\\nReferer: xxx)")  # noqa
        self.headers_input.setFont(FONTS["normal"])
        target_layout.addRow(self.create_label("Headers:"), self.headers_input)

        target_group.setLayout(target_layout)
        layout.addWidget(target_group)

        # 注入设置组 - 布局优化
        injection_group = QGroupBox("注入设置")
        injection_group.setFont(FONTS["bold"])
        injection_layout = QFormLayout()
        injection_layout.setSpacing(10)
        injection_layout.setContentsMargins(15, 20, 15, 15)

        # 添加注入技术、DBMS、级别和风险选项 - 不变
        self.injection_tech_combo = self.create_combo_box(
            ["", "B", "E", "U", "S", "T", "Q", "BEU", "BEUSTQ"]
        )
        self.injection_tech_combo.setToolTip("选择注入技术: B=布尔, E=错误, U=UNION, S=堆叠, T=时间, Q=内联查询")  # noqa
        injection_layout.addRow(self.create_label("注入技术:"),
                                self.injection_tech_combo)

        self.dbms_combo = self.create_combo_box(
            ["", "MySQL", "Oracle", "PostgreSQL",
             "Microsoft SQL Server", "SQLite"]
        )
        injection_layout.addRow(self.create_label("DBMS:"), self.dbms_combo)

        self.level_combo = self.create_combo_box(["1", "2", "3", "4", "5"])
        injection_layout.addRow(self.create_label("级别:"), self.level_combo)

        self.risk_combo = self.create_combo_box(["1", "2", "3"])
        injection_layout.addRow(self.create_label("风险:"), self.risk_combo)

        # 将复选框改为两列水平布局
        checks_container = QWidget()
        checks_grid = QGridLayout(checks_container)
        checks_grid.setContentsMargins(0, 0, 0, 0)
        checks_grid.setSpacing(8)

        self.dbs_checkbox = self.create_checkbox("列出数据库 (--dbs)")
        self.tables_checkbox = self.create_checkbox("列出表 (--tables)")
        self.columns_checkbox = self.create_checkbox("列出列 (--columns)")
        self.dump_checkbox = self.create_checkbox("导出数据 (--dump)")
        self.batch_checkbox = self.create_checkbox("自动模式 (--batch)")
        self.batch_checkbox.setChecked(True)  # 默认启用自动模式

        # 使用网格布局排列复选框 - 每行2个
        checks_grid.addWidget(self.dbs_checkbox, 0, 0)
        checks_grid.addWidget(self.tables_checkbox, 0, 1)
        checks_grid.addWidget(self.columns_checkbox, 1, 0)
        checks_grid.addWidget(self.dump_checkbox, 1, 1)
        checks_grid.addWidget(self.batch_checkbox, 2, 0, 1, 2)  # 跨两列

        injection_layout.addRow(self.create_label("选项:"), checks_container)

        # 数据库选项
        self.db_input = QLineEdit()
        self.db_input.setPlaceholderText("数据库名称")
        self.db_input.setFont(FONTS["normal"])
        injection_layout.addRow(self.create_label("数据库 (-D):"), self.db_input)

        self.table_input = QLineEdit()
        self.table_input.setPlaceholderText("表名称")
        self.table_input.setFont(FONTS["normal"])
        injection_layout.addRow(self.create_label("表 (-T):"), self.table_input)

        self.column_input = QLineEdit()
        self.column_input.setPlaceholderText("列名称,逗号分隔")
        self.column_input.setFont(FONTS["normal"])
        injection_layout.addRow(self.create_label("列 (-C):"),
                                self.column_input)

        injection_group.setLayout(injection_layout)
        layout.addWidget(injection_group)

        # 将内容设置到滚动区域
        scroll_area.setWidget(content_widget)

        # 将滚动区域设置为选项卡的布局
        tab_layout = QVBoxLayout(self.basic_tab)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        tab_layout.addWidget(scroll_area)

    def setup_advanced_tab(self):
        """设置高级选项选项卡"""
        layout = QVBoxLayout(self.advanced_tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 高级选项
        advanced_group = QGroupBox("高级选项")
        advanced_group.setFont(FONTS["bold"])
        advanced_layout = QFormLayout()
        advanced_layout.setSpacing(10)
        advanced_layout.setContentsMargins(15, 20, 15, 15)

        self.threads_combo = self.create_combo_box(["", "1", "2",
                                                    "4", "8", "10"])
        advanced_layout.addRow(self.create_label("线程数:"), self.threads_combo)

        self.timeout_input = QLineEdit()
        self.timeout_input.setPlaceholderText("30")
        self.timeout_input.setFont(FONTS["normal"])
        advanced_layout.addRow(self.create_label("超时 (秒):"),
                               self.timeout_input)

        self.delay_input = QLineEdit()
        self.delay_input.setPlaceholderText("0")
        self.delay_input.setFont(FONTS["normal"])
        advanced_layout.addRow(self.create_label("请求延迟 (秒):"),
                               self.delay_input)

        self.retries_input = QLineEdit()
        self.retries_input.setPlaceholderText("3")
        self.retries_input.setFont(FONTS["normal"])
        advanced_layout.addRow(self.create_label("重试次数:"), self.retries_input)

        self.verbose_combo = self.create_combo_box(["", "0", "1", "2",
                                                    "3", "4", "5", "6"])
        advanced_layout.addRow(self.create_label("详细程度:"), self.verbose_combo)

        # 高级检测选项
        detection_group = QGroupBox("检测选项")
        detection_group.setFont(FONTS["bold"])
        detection_layout = QVBoxLayout()
        detection_layout.setSpacing(8)
        detection_layout.setContentsMargins(15, 20, 15, 15)

        self.identify_waf_checkbox = self.create_checkbox("识别WAF (--identify-waf)")  # noqa
        self.skip_waf_checkbox = self.create_checkbox("跳过WAF检测 (--skip-waf)")
        self.tor_checkbox = self.create_checkbox("使用Tor网络 (--tor)")
        self.check_internet_checkbox = self.create_checkbox("检查互联网连接 (--check-internet)")  # noqa
        self.forms_checkbox = self.create_checkbox("解析表单 (--forms)")
        self.crawl_checkbox = self.create_checkbox("爬行网站 (--crawl)")

        detection_layout.addWidget(self.identify_waf_checkbox)
        detection_layout.addWidget(self.skip_waf_checkbox)
        detection_layout.addWidget(self.tor_checkbox)
        detection_layout.addWidget(self.check_internet_checkbox)
        detection_layout.addWidget(self.forms_checkbox)
        detection_layout.addWidget(self.crawl_checkbox)

        detection_group.setLayout(detection_layout)

        # 其他选项
        other_group = QGroupBox("其他选项")
        other_group.setFont(FONTS["bold"])
        other_layout = QFormLayout()
        other_layout.setSpacing(10)
        other_layout.setContentsMargins(15, 20, 15, 15)

        self.os_combo = self.create_combo_box(["", "Linux", "Windows"])
        other_layout.addRow(self.create_label("目标操作系统:"), self.os_combo)

        self.random_agent_checkbox = self.create_checkbox("使用随机User-Agent (--random-agent)")  # noqa
        other_layout.addRow("", self.random_agent_checkbox)

        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("http://127.0.0.1:8080")
        self.proxy_input.setFont(FONTS["normal"])
        other_layout.addRow(self.create_label("代理:"), self.proxy_input)

        # 添加自定义命令行参数输入框
        self.custom_params_input = QLineEdit()
        self.custom_params_input.setPlaceholderText("--param1=value1 --param2=value2")  # noqa
        self.custom_params_input.setFont(FONTS["normal"])
        other_layout.addRow(self.create_label("自定义参数:"),
                            self.custom_params_input)

        other_group.setLayout(other_layout)

        # 将各组添加到布局中
        advanced_group.setLayout(advanced_layout)
        layout.addWidget(advanced_group)
        layout.addWidget(detection_group)
        layout.addWidget(other_group)

    def setup_tamper_tab(self):
        """设置Tamper脚本选项卡"""
        layout = QVBoxLayout(self.tamper_tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 创建一个分割器，左边显示tamper列表，右边显示详情
        splitter = QSplitter(Qt.Orientation.Horizontal)
        # 让分割器直接填充整个布局
        layout.addWidget(splitter, 1)

        # 左侧面板 - Tamper列表
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)

        # 添加搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:")
        # 增大搜索标签字体
        search_label_font = QFont("Arial", 12)
        search_label.setFont(search_label_font)

        self.tamper_search = QLineEdit()
        self.tamper_search.setPlaceholderText("搜索Tamper脚本...")
        # 增大搜索框字体
        search_font = QFont("Arial", 12)
        self.tamper_search.setFont(search_font)
        self.tamper_search.textChanged.connect(self.filter_tampers)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.tamper_search)
        left_layout.addLayout(search_layout)

        # 创建水平布局放置两个列表
        lists_layout = QHBoxLayout()
        lists_layout.setSpacing(15)

        # 左边是用于查看详情的单选列表
        view_group = QGroupBox("单击查看详情")
        # 增大分组标题字体
        group_font = QFont("Arial", 12, QFont.Weight.Bold)
        view_group.setFont(group_font)
        view_layout = QVBoxLayout()
        self.tamper_view_list = QListWidget()
        self.tamper_view_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)  # noqa
        self.tamper_view_list.setAlternatingRowColors(True)
        # 增大列表字体
        list_font = QFont("Arial", 12)
        self.tamper_view_list.setFont(list_font)
        self.tamper_view_list.itemSelectionChanged.connect(self.show_tamper_details)  # noqa
        view_layout.addWidget(self.tamper_view_list)
        view_group.setLayout(view_layout)

        # 右边是用于选择要执行的tamper脚本的多选列表
        select_group = QGroupBox("勾选要使用的脚本")
        select_group.setFont(group_font)  # 使用相同的增大字体
        select_layout = QVBoxLayout()
        self.tamper_list = QListWidget()
        self.tamper_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)  # noqa
        self.tamper_list.setAlternatingRowColors(True)
        self.tamper_list.setFont(list_font)  # 使用相同的增大字体
        self.tamper_list.itemSelectionChanged.connect(self.update_selected_tampers)  # noqa
        select_layout.addWidget(self.tamper_list)
        select_group.setLayout(select_layout)

        # 将两个组添加到布局中
        lists_layout.addWidget(view_group)
        lists_layout.addWidget(select_group)
        left_layout.addLayout(lists_layout, 1)

        # 右侧面板 - Tamper详情
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        # 详情组
        details_group = QGroupBox("Tamper脚本详情")
        details_group.setFont(group_font)  # 使用相同的增大字体
        details_inner_layout = QVBoxLayout()

        # 标题
        self.tamper_title = QLabel("选择一个Tamper脚本查看详情")
        # 增大标题字体
        title_font = QFont("Arial", 14)
        self.tamper_title.setFont(title_font)
        self.tamper_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tamper_title.setStyleSheet(f"color: {THEME['primary']};")
        details_inner_layout.addWidget(self.tamper_title)

        # 详情文本框
        self.tamper_details = StyledTextEdit(read_only=True)
        # 增大详情文本字体
        details_font = QFont("Arial", 12)
        self.tamper_details.setFont(details_font)
        details_inner_layout.addWidget(self.tamper_details)

        details_group.setLayout(details_inner_layout)
        right_layout.addWidget(details_group, 1)

        # 添加左右面板到分割器
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)

        # 设置默认分割比例
        splitter.setSizes([400, 600])

    def setup_results_tab(self):
        """设置结果选项卡"""
        layout = QVBoxLayout(self.results_tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # 创建垂直分割器，用于控制上下两部分的比例
        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        # 命令预览 (上半部分)
        cmd_container = QWidget()
        cmd_layout = QVBoxLayout(cmd_container)
        cmd_layout.setContentsMargins(0, 0, 0, 0)
        cmd_layout.setSpacing(10)

        cmd_group = QGroupBox("命令预览")
        cmd_group.setFont(FONTS["bold"])
        cmd_inner_layout = QVBoxLayout()
        cmd_inner_layout.setContentsMargins(10, 15, 10, 10)  # 减小内边距
        cmd_inner_layout.setSpacing(5)  # 减小间距

        self.command_preview = StyledTextEdit(read_only=True, code_style=True)
        self.command_preview.setPlaceholderText("SQLMap命令将在这里显示")
        # 减小命令预览区域的默认高度
        self.command_preview.setMinimumHeight(80)
        self.command_preview.setMaximumHeight(150)
        cmd_inner_layout.addWidget(self.command_preview)

        # 添加复制命令按钮
        copy_cmd_button = StyledButton("复制命令")
        copy_cmd_button.clicked.connect(self.copy_command_for_terminal)
        cmd_inner_layout.addWidget(copy_cmd_button)

        cmd_group.setLayout(cmd_inner_layout)
        cmd_layout.addWidget(cmd_group)

        # 输出结果 (下半部分)
        output_container = QWidget()
        output_layout = QVBoxLayout(output_container)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(10)

        output_group = QGroupBox("执行结果")
        output_group.setFont(FONTS["bold"])
        output_inner_layout = QVBoxLayout()
        output_inner_layout.setContentsMargins(15, 20, 15, 15)
        output_inner_layout.setSpacing(10)

        self.output_text = StyledTextEdit(read_only=True, code_style=True)
        # 增大输出文本字体
        output_font = QFont("Courier New", 11)  # 增大字体
        output_font.setFixedPitch(True)
        output_font.setStyleHint(QFont.StyleHint.Monospace)
        self.output_text.setFont(output_font)
        self.output_highlighter = SqlmapOutputHighlighter(self.output_text.document())  # noqa
        output_inner_layout.addWidget(self.output_text)

        # 按钮布局
        buttons_layout = QHBoxLayout()

        # 添加保存结果按钮
        save_output_button = StyledButton("保存结果")
        save_output_button.clicked.connect(self.save_output)
        buttons_layout.addWidget(save_output_button)

        # 添加清除结果按钮
        clear_output_button = StyledButton("清除结果")
        clear_output_button.clicked.connect(lambda: self.output_text.clear())
        buttons_layout.addWidget(clear_output_button)

        output_inner_layout.addLayout(buttons_layout)
        output_group.setLayout(output_inner_layout)
        output_layout.addWidget(output_group)

        # 将上下两部分添加到分割器
        splitter.addWidget(cmd_container)
        splitter.addWidget(output_container)

        # 设置初始比例，例如 1:3 (命令预览:执行结果)
        splitter.setSizes([1, 3])

    def create_label(self, text):
        """创建统一样式的标签"""
        label = QLabel(text)
        label.setFont(FONTS["normal"])
        return label

    def create_checkbox(self, text):
        """创建统一样式的复选框"""
        checkbox = QCheckBox(text)
        checkbox.setFont(FONTS["normal"])
        return checkbox

    def create_combo_box(self, items):
        """创建统一样式的下拉框"""
        combo = QComboBox()
        combo.setFont(FONTS["normal"])
        combo.addItems(items)
        return combo

    def load_tamper_scripts(self):
        """加载所有tamper脚本"""
        tamper_path = Path(os.path.dirname(os.path.abspath(__file__))) / "tamper"  # noqa

        if not tamper_path.exists():
            QMessageBox.warning(self, "错误", f"无法找到tamper目录: {tamper_path}")
            return

        self.tamper_scripts = {}

        # 遍历tamper目录下所有.py文件
        for file in tamper_path.glob("*.py"):
            if file.name == "__init__.py":
                continue

            script_name = file.stem
            doc_string = self.extract_docstring(file)
            self.tamper_scripts[script_name] = doc_string

            # 添加到查看详情的列表
            view_item = QListWidgetItem(script_name)
            self.tamper_view_list.addItem(view_item)

            # 添加到选择执行的列表
            select_item = QListWidgetItem(script_name)
            self.tamper_list.addItem(select_item)

        # 按字母顺序排序
        self.tamper_view_list.sortItems()
        self.tamper_list.sortItems()

        # 更新状态栏
        self.statusBar().showMessage(f"已加载 {self.tamper_view_list.count()} 个tamper脚本")

    def extract_docstring(self, file_path):
        """提取tamper脚本的文档字符串"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取tamper函数的文档字符串
            import re
            doc_match = re.search(r'def\s+tamper\s*\([^)]*\)\s*:\s*"""(.*?)"""',  # noqa
                                  content, re.DOTALL)
            if doc_match:
                # 直接返回tamper函数的完整注释
                return doc_match.group(1).strip()
            return "无可用文档"
        except Exception as e:
            return f"读取文档时出错: {str(e)}"

    def filter_tampers(self):
        """根据搜索框筛选tamper脚本"""
        search_text = self.tamper_search.text().lower()

        # 过滤查看详情的列表
        for i in range(self.tamper_view_list.count()):
            item = self.tamper_view_list.item(i)
            if not search_text or (search_text in item.text().lower()):
                item.setHidden(False)
            else:
                item.setHidden(True)

        # 过滤选择执行的列表
        for i in range(self.tamper_list.count()):
            item = self.tamper_list.item(i)
            if not search_text or search_text in item.text().lower():
                item.setHidden(False)
            else:
                item.setHidden(True)

    def show_tamper_details(self):
        """显示所选tamper脚本的详情"""
        selected_items = self.tamper_view_list.selectedItems()

        if selected_items:
            # 获取选中的tamper脚本名称
            script_name = selected_items[0].text()
            self.tamper_title.setText(script_name)

            # 直接使用从脚本中提取的文档字符串
            if script_name in self.tamper_scripts:
                doc = self.tamper_scripts.get(script_name)
                if doc:
                    # 直接使用纯文本显示
                    self.tamper_details.setPlainText(doc)
                else:
                    self.tamper_details.setPlainText("无可用文档")
            else:
                self.tamper_details.setPlainText("找不到对应的脚本文件")

            # 在选择列表中也高亮显示相应的项
            for i in range(self.tamper_list.count()):
                item = self.tamper_list.item(i)
                if item.text() == script_name:
                    self.tamper_list.scrollToItem(item)
                    break
        else:
            # 未选择脚本
            self.tamper_title.setText("选择一个Tamper脚本查看详情")
            self.tamper_details.clear()

    def update_selected_tampers(self):
        """更新已选择的tamper脚本列表"""
        selected_tampers = [item.text() for item in self.tamper_list.selectedItems()]  # noqa
        if selected_tampers:
            self.statusBar().showMessage(f"已选择 {len(selected_tampers)} 个tamper脚本")
        else:
            self.statusBar().showMessage("准备就绪")

    def browse_request_file(self):
        """浏览并选择HTTP请求文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择HTTP请求文件", "", "文本文件 (*.txt);;HTTP请求 (*.http);;所有文件 (*)"
        )
        if file_path:
            self.request_file_input.setText(file_path)

    def view_edit_request(self):
        """查看或编辑HTTP请求内容"""
        file_path = self.request_file_input.text()

        # 如果文件路径不存在，则创建一个新的空文件
        if not file_path or not os.path.isfile(file_path):
            new_file_path, _ = QFileDialog.getSaveFileName(
                self, "创建新的HTTP请求文件", "",
                "文本文件 (*.txt);;HTTP请求 (*.http);;所有文件 (*)"
            )
            if not new_file_path:
                return

            # 创建包含基本HTTP请求模板的新文件 (确保正确的换行符)
            with open(new_file_path, 'w', encoding='utf-8', newline='\n') as f:
                f.write("POST /path/to/vuln.php HTTP/1.1\n")
                f.write("Host: example.com\n")
                f.write("User-Agent: Mozilla/5.0\n")
                f.write("Content-Type: application/x-www-form-urlencoded\n")
                f.write("Content-Length: 19\n")
                f.write("\n")  # 确保这里有一个空行
                f.write("id=1&password=admin")

            self.request_file_input.setText(new_file_path)
            file_path = new_file_path

        # 打开文本编辑对话框
        self.open_request_editor(file_path)

    def validate_request_file(self, file_path):
        """验证HTTP请求文件格式是否正确"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            issues = []

            # 检查是否包含请求行
            if not re.search(r'^(GET|POST|PUT|DELETE|HEAD|OPTIONS|PATCH) .+ HTTP/\d\.\d', content, re.MULTILINE):  # noqa
                issues.append("• 请求文件缺少有效的HTTP请求行 (如 'POST /path HTTP/1.1')")

            # 检查是否包含Host头
            if not re.search(r'^Host: .+', content, re.MULTILINE):
                issues.append("• 请求文件缺少Host头")

            # 检查请求头和请求体之间是否有空行
            if '\n\n' not in content and '\r\n\r\n' not in content:
                issues.append("• 请求头和请求体之间缺少空行")

            # 检查有无BOM标记
            if content.startswith('\ufeff'):
                issues.append("• 文件包含BOM标记, 可能导致解析问题")

            # 如果有问题，显示所有问题并提供修复建议
            if issues:
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Icon.Warning)
                msg.setWindowTitle("HTTP请求格式问题")
                msg.setText("请求文件格式有以下问题：")
                msg.setInformativeText("\n".join(issues))
                msg.setDetailedText(
                    "正确的HTTP请求格式示例:\n\n"
                    "POST /login.php HTTP/1.1\n"
                    "Host: example.com\n"
                    "Content-Type: application/x-www-form-urlencoded\n"
                    "\n"
                    "username=admin&password=123456"
                )
                fix_button = msg.addButton("修复格式",
                                           QMessageBox.ButtonRole.ActionRole)
                msg.addButton(QMessageBox.StandardButton.Cancel)

                result = msg.exec()

                if msg.clickedButton() == fix_button:
                    # 打开编辑器让用户修复
                    self.open_request_editor(file_path)

                return False

            return True
        except Exception as e:
            QMessageBox.critical(self, "验证错误", f"验证请求文件时出错: {str(e)}")
            return False

    def open_request_editor(self, file_path):
        """打开HTTP请求编辑器对话框"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            dialog = QDialog(self)
            dialog.setWindowTitle(f"编辑 HTTP 请求 - {os.path.basename(file_path)}")  # noqa
            dialog.resize(600, 500)

            layout = QVBoxLayout(dialog)

            # 添加说明标签
            info_label = QLabel("编辑 HTTP 请求内容，确保格式正确。请求头和请求体之间需要有一个空行。")
            info_label.setWordWrap(True)
            info_label.setStyleSheet(f"color: {THEME['primary']}; font-weight: bold;")  # noqa
            layout.addWidget(info_label)

            # 添加示例标签
            example_label = QLabel(
                "示例格式:\n"
                "POST /login.php HTTP/1.1\n"
                "Host: example.com\n"
                "Content-Type: application/x-www-form-urlencoded\n"
                "\n"
                "username=admin&password=123456"
            )
            example_label.setFont(FONTS["code"])
            example_label.setStyleSheet(f"background-color: #f5f5f5; padding: 8px; border-radius: 4px;")  # noqa
            layout.addWidget(example_label)

            # 添加编辑器
            editor = QTextEdit()
            editor.setFont(FONTS["code"])
            editor.setPlainText(content)
            layout.addWidget(editor)

            # 添加按钮布局
            button_layout = QHBoxLayout()

            # 保存按钮
            save_button = QPushButton("保存")
            save_button.clicked.connect(lambda: self.save_request_file(file_path, editor.toPlainText(), dialog))  # noqa
            button_layout.addWidget(save_button)

            # 取消按钮
            cancel_button = QPushButton("取消")
            cancel_button.clicked.connect(dialog.reject)
            button_layout.addWidget(cancel_button)

            layout.addLayout(button_layout)

            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"打开请求文件时出错: {str(e)}")

    def save_request_file(self, file_path, content, dialog):
        """保存HTTP请求文件"""
        try:
            # 确保使用LF行尾并删除任何潜在的BOM
            normalized_content = content.replace('\r\n', '\n')

            # 确保请求头和请求体之间有空行
            if '\n\n' not in normalized_content:
                header_part = normalized_content.split('\n')[0]
                body_part = '\n'.join(normalized_content.split('\n')[1:])
                normalized_content = header_part + '\n\n' + body_part

            with open(file_path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(normalized_content)

            QMessageBox.information(dialog, "成功", "HTTP请求已保存")
            dialog.accept()
        except Exception as e:
            QMessageBox.critical(dialog, "错误", f"保存请求文件时出错: {str(e)}")

    def update_input_states(self):
        """根据请求文件输入更新其他输入字段的状态"""
        has_request_file = bool(self.request_file_input.text())

        # 如果有请求文件，禁用不兼容的选项
        self.url_input.setEnabled(not has_request_file)
        self.data_input.setEnabled(not has_request_file)
        self.cookie_input.setEnabled(not has_request_file)
        self.headers_input.setEnabled(not has_request_file)

        if has_request_file:
            # 提示用户正在使用请求文件
            self.statusBar().showMessage("使用HTTP请求文件，某些选项已禁用")
        else:
            self.statusBar().showMessage("准备就绪")

    def copy_command_for_terminal(self):
        """复制命令并提示用户在终端中执行"""
        cmd = " ".join(self.build_command())
        if not cmd:
            return

        clipboard = QApplication.clipboard()
        clipboard.setText(cmd)

        # 显示提示对话框
        QMessageBox.information(
            self,
            "在终端执行",
            "命令已复制到剪贴板。\n\n"
            "请打开终端并粘贴此命令执行。\n\n"
            "这对于处理复杂的POST请求特别有用, 可以避免GUI中可能出现的兼容性问题。"
        )

        self.statusBar().showMessage("命令已复制到剪贴板，可在终端中执行")

    def build_command(self):
        """构建sqlmap命令"""
        # 基础命令, 用户输入为默认选项
        cmd = ["python", "sqlmap.py"]

        # 请求文件 (-r)
        if self.request_file_input.text():
            cmd.append("-r")
            cmd.append(self.request_file_input.text())
        # 目标URL (如果没有使用-r)
        elif self.url_input.text():
            cmd.append("-u")
            cmd.append(self.url_input.text())

            # 只有当没有使用-r并且有POST数据时，才添加--data参数
            if self.data_input.text():
                cmd.append("--data")
                cmd.append(self.data_input.text())
        else:
            # 既没有URL也没有请求文件，这种情况下命令是不完整的
            pass

        # Cookie (只有当没有使用-r时才需要)
        if not self.request_file_input.text() and self.cookie_input.text():
            cmd.append("--cookie")
            cmd.append(self.cookie_input.text())

        # Headers (只有当没有使用-r时才需要)
        if not self.request_file_input.text() and self.headers_input.text():
            cmd.append("--headers")
            cmd.append(self.headers_input.text())

        # 注入技术
        if self.injection_tech_combo.currentText():
            cmd.append("--technique")
            cmd.append(self.injection_tech_combo.currentText())

        # DBMS
        if self.dbms_combo.currentText():
            cmd.append("--dbms")
            cmd.append(self.dbms_combo.currentText())

        # Level
        if self.level_combo.currentText():
            cmd.append("--level")
            cmd.append(self.level_combo.currentText())

        # Risk
        if self.risk_combo.currentText():
            cmd.append("--risk")
            cmd.append(self.risk_combo.currentText())

        # Checkboxes
        if self.dbs_checkbox.isChecked():
            cmd.append("--dbs")

        if self.tables_checkbox.isChecked():
            cmd.append("--tables")

        if self.columns_checkbox.isChecked():
            cmd.append("--columns")

        if self.dump_checkbox.isChecked():
            cmd.append("--dump")

        if self.batch_checkbox.isChecked():
            cmd.append("--batch")

        # 数据库选项
        if self.db_input.text():
            cmd.append("-D")
            cmd.append(self.db_input.text())

        if self.table_input.text():
            cmd.append("-T")
            cmd.append(self.table_input.text())

        if self.column_input.text():
            cmd.append("-C")
            cmd.append(self.column_input.text())

        # 高级选项
        if self.threads_combo.currentText():
            cmd.append("--threads")
            cmd.append(self.threads_combo.currentText())

        if self.timeout_input.text():
            cmd.append("--timeout")
            cmd.append(self.timeout_input.text())

        if self.delay_input.text():
            cmd.append("--delay")
            cmd.append(self.delay_input.text())

        if self.retries_input.text():
            cmd.append("--retries")
            cmd.append(self.retries_input.text())

        if self.verbose_combo.currentText():
            cmd.append("-v")
            cmd.append(self.verbose_combo.currentText())

        # 高级检测选项
        if self.identify_waf_checkbox.isChecked():
            cmd.append("--identify-waf")

        if self.skip_waf_checkbox.isChecked():
            cmd.append("--skip-waf")

        if self.tor_checkbox.isChecked():
            cmd.append("--tor")

        if self.check_internet_checkbox.isChecked():
            cmd.append("--check-internet")

        if self.forms_checkbox.isChecked():
            cmd.append("--forms")

        if self.crawl_checkbox.isChecked():
            cmd.append("--crawl")

        # 其他选项
        if self.os_combo.currentText():
            cmd.append("--os")
            cmd.append(self.os_combo.currentText())

        if self.random_agent_checkbox.isChecked():
            cmd.append("--random-agent")

        if self.proxy_input.text():
            cmd.append("--proxy")
            cmd.append(self.proxy_input.text())

        # tamper脚本
        selected_tampers = [item.text() for item in self.tamper_list.selectedItems()]  # noqa
        if selected_tampers:
            cmd.append("--tamper")
            cmd.append(",".join(selected_tampers))

        # 自定义参数
        if self.custom_params_input.text():
            cmd.extend(self.custom_params_input.text().split())

        return cmd

    def update_command_preview(self):
        """更新命令预览"""
        cmd = self.build_command()
        command_text = " ".join(cmd)

        # 使用HTML格式美化命令显示
        formatted_command = (
            f"<pre style='background-color:#2c3e50; color:white; "
            f"padding:12px; border-radius:4px; white-space:pre-wrap;'>{command_text}</pre>"  # noqa: E501
        )
        self.command_preview.setHtml(formatted_command)

        # 切换到结果选项卡以显示命令
        self.tabs.setCurrentIndex(self.tabs.indexOf(self.results_tab))

    def run_sqlmap(self):
        """执行sqlmap命令或生成命令预览"""
        # 检查必要的参数
        if not self.url_input.text() and not self.request_file_input.text():
            QMessageBox.warning(self, "错误", "请输入目标URL或选择HTTP请求文件")
            return

        # 构建命令
        cmd = self.build_command()
        self.update_command_preview()

        # 如果存在请求文件，验证格式并显示命令
        if self.request_file_input.text():
            if not self.validate_request_file(self.request_file_input.text()):
                return

            # 对于POST请求，只显示命令，不执行
            command_text = " ".join(cmd)
            QMessageBox.information(
                self,
                "POST请求命令生成",
                f"由于GUI中执行POST请求可能存在兼容性问题，请复制以下命令到终端执行：\n\n{command_text}\n\n"
                "命令已复制到剪贴板，您可以直接粘贴到终端中。"
            )

            # 自动复制到剪贴板
            clipboard = QApplication.clipboard()
            clipboard.setText(command_text)

            # 更新状态栏
            self.statusBar().showMessage("POST请求命令已生成并复制到剪贴板")
            return

        # 对于GET请求，继续正常执行
        # 清除之前的输出
        self.output_text.clear()

        # 使用纯文本显示头部信息
        self.output_text.setPlainText("正在执行SQLMap...\n\n")
        self.output_text.append(f"命令: {' '.join(cmd)}\n")
        self.output_text.append("-" * 80 + "\n\n")

        # 更新状态栏
        self.statusBar().showMessage("SQLMap正在运行...")

        # 在新线程中运行sqlmap
        self.sqlmap_thread = SqlmapRunner(cmd)
        self.sqlmap_thread.output_received.connect(self.update_output)
        self.sqlmap_thread.finished.connect(lambda: self.statusBar().showMessage("SQLMap执行完成"))
        self.sqlmap_thread.start()

    def update_output(self, text):
        """使用纯文本更新输出"""
        # 直接添加文本，保持原始格式
        self.output_text.moveCursor(QTextCursor.MoveOperation.End)
        self.output_text.insertPlainText(text)

        # 滚动到底部
        cursor = self.output_text.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.output_text.setTextCursor(cursor)

        # 仍然可以应用颜色高亮，但需要在文本块级别而非行级别
        # 这需要更复杂的实现，可以考虑使用QSyntaxHighlighter

    def highlight_output(self, text):
        """高亮显示输出中的重要信息"""
        # 高亮特定的关键词
        patterns = [
            (r"(\[warning\]|\[WARNING\])", f"<span style='color:{THEME['warning']};font-weight:bold;'>\\1</span>"),  # noqa
            (r"(\[error\]|\[ERROR\]|\[CRITICAL\])", f"<span style='color:{THEME['accent']};font-weight:bold;'>\\1</span>"),  # noqa
            (r"\[payload\]|\[PAYLOAD\]", f"<span style='color:{THEME['payload']};font-weight:bold;'>\\1</span>"),  # noqa
            (r"(information_schema|mysql|information_schema\.tables)", f"<span style='color:{THEME['primary']};'>\\1</span>"),  # noqa
        ]

        for pattern, replacement in patterns:
            text = re.sub(pattern, replacement, text)

        return text

    def save_command(self):
        """保存命令到文件"""
        cmd = " ".join(self.build_command())
        if not cmd:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存SQLMap命令", "", "文本文件 (*.txt);;所有文件 (*)"
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(cmd)
                self.statusBar().showMessage(f"命令已保存到: {file_path}", 3000)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存命令时出错: {str(e)}")

    def save_output(self):
        """保存输出结果到文件"""
        # 获取纯文本内容
        output = self.output_text.toPlainText()
        if not output:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存输出结果", "", "文本文件 (*.txt);;HTML文件 (*.html);;所有文件 (*)"
        )

        if file_path:
            try:
                if file_path.endswith('.html'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        # 命令文本使用HTML转义以确保安全显示
                        command = ' '.join(self.build_command())
                        command_escaped = command.replace("<", "&lt;").replace(">", "&gt;")  # noqa

                        html_content = f"""<!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>SQLMap 输出结果</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            pre {{ background-color: #f5f5f5; padding: 10px; border-radius: 5px; overflow-x: auto; font-size: 14px; }}
            h2 {{ color: {THEME['primary']}; }}
            .command {{
                background-color: #2c3e50;
                color: #ffffff; /* 确保文字为白色 */
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
                white-space: pre-wrap;
                word-break: break-all;
                font-family: 'Courier New', monospace;
                font-size: 14px;
                line-height: 1.5;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }}
            .output {{
                line-height: 1.5;
                font-family: 'Courier New', monospace;
            }}
            .highlight-warning {{ color: {THEME['warning']}; font-weight: bold; }}
            .highlight-error {{ color: {THEME['accent']}; font-weight: bold; }}
            .highlight-success {{ color: {THEME['info']}; font-weight: bold; }}
            .highlight-payload {{ color: {THEME['payload']}; font-weight: bold; }}
            .highlight-db {{ color: {THEME['primary']}; }}
        </style>
    </head>
    <body>
        <h2>SQLMap 执行结果</h2>
        <h3>执行命令:</h3>
        <div class="command">{command_escaped}</div>
        <h3>输出结果:</h3>
        <pre class="output">{self.process_output_for_html(output)}</pre>
    </body>
    </html>"""  # noqa
                        f.write(html_content)
                else:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(f"SQLMap 命令: {' '.join(self.build_command())}\n\n")
                        f.write("="*80 + "\n\n")
                        f.write(output)
                self.statusBar().showMessage(f"输出结果已保存到: {file_path}", 3000)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存输出时出错: {str(e)}")

    def process_output_for_html(self, output):
        """处理输出文本以在HTML中显示, 包括高亮关键词"""
        # HTML转义
        output = output.replace("<", "&lt;").replace(">", "&gt;")

        # 高亮特定的关键词
        patterns = [
            (r"(\[!\]|warning|WARNING)", r'<span class="highlight-warning">\1</span>'),  # noqa
            (r"(error|ERROR|CRITICAL)", r'<span class="highlight-error">\1</span>'),  # noqa
            (r"(vulnerable|VULNERABLE|success|SUCCESS)", r'<span class="highlight-success">\1</span>'),  # noqa
            (r"(information_schema|mysql|information_schema\.tables)", r'<span class="highlight-db">\1</span>'),  # noqa
        ]

        for pattern, replacement in patterns:
            output = re.sub(pattern, replacement, output)

        return output

    def clear_fields(self):
        """清除所有输入字段"""
        # 基本选项
        self.url_input.clear()
        self.request_file_input.clear()
        self.data_input.clear()
        self.cookie_input.clear()
        self.headers_input.clear()

        self.update_input_states()

        self.injection_tech_combo.setCurrentIndex(0)
        self.dbms_combo.setCurrentIndex(0)
        self.level_combo.setCurrentIndex(0)
        self.risk_combo.setCurrentIndex(0)
        self.dbs_checkbox.setChecked(False)
        self.tables_checkbox.setChecked(False)
        self.columns_checkbox.setChecked(False)
        self.dump_checkbox.setChecked(False)
        self.batch_checkbox.setChecked(True)  # 保持自动模式开启
        self.db_input.clear()
        self.table_input.clear()
        self.column_input.clear()

        # 高级选项
        self.threads_combo.setCurrentIndex(0)
        self.timeout_input.clear()
        self.delay_input.clear()
        self.retries_input.clear()
        self.verbose_combo.setCurrentIndex(0)
        self.identify_waf_checkbox.setChecked(False)
        self.skip_waf_checkbox.setChecked(False)
        self.tor_checkbox.setChecked(False)
        self.check_internet_checkbox.setChecked(False)
        self.forms_checkbox.setChecked(False)
        self.crawl_checkbox.setChecked(False)
        self.os_combo.setCurrentIndex(0)
        self.random_agent_checkbox.setChecked(False)
        self.proxy_input.clear()
        self.custom_params_input.clear()

        # Tamper脚本
        self.tamper_list.clearSelection()
        self.tamper_view_list.clearSelection()
        self.tamper_search.clear()

        # 结果
        self.command_preview.clear()

        # 更新状态栏
        self.statusBar().showMessage("已清除所有字段")


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 设置应用程序样式
    app.setStyle(QStyleFactory.create("Fusion"))

    window = SqlmapGUI()
    window.show()
    sys.exit(app.exec())
