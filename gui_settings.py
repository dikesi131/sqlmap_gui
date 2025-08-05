from PyQt6.QtGui import QFont

# 颜色主题定义
THEME = {
    "primary": "#3498db",       # 蓝色
    "secondary": "#2c3e50",     # 深蓝灰色
    "accent": "#e74c3c",        # 红色
    "background": "#ecf0f1",    # 浅灰色
    "text": "#2c3e50",          # 深蓝灰色文字
    "light_text": "#7f8c8d",    # 浅灰色文字
    "info": "#2ecc71",       # 绿色
    "warning": "#f39c12",       # 橙色
    "payload": "#8e44ad",       # 紫色
    "button_hover": "#2980b9",  # 深蓝色
    "input_bg": "#ffffff",      # 白色输入框
    "panel_bg": "#f5f5f5",      # 面板背景
}

# 字体设置
FONTS = {
    "normal": QFont("Arial", 10),
    "bold": QFont("Arial", 10, QFont.Weight.Bold),
    "large": QFont("Arial", 12),
    "title": QFont("Arial", 14, QFont.Weight.Bold),
    "small": QFont("Arial", 9),
    "code": QFont("Courier New", 10),
}

# GUI 样式表
STYLE_SHEET = f"""
    QMainWindow, QDialog {{
        background-color: {THEME["background"]};
    }}

    QTabWidget::pane {{
        border: 1px solid #bdc3c7;
        border-radius: 4px;
        background-color: {THEME["panel_bg"]};
    }}

    QTabBar::tab {{
        background-color: {THEME["panel_bg"]};
        color: {THEME["text"]};
        border: 1px solid #bdc3c7;
        padding: 8px 16px;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
        margin-right: 2px;
    }}

    QTabBar::tab:selected {{
        background-color: {THEME["primary"]};
        color: white;
        border-bottom: none;
    }}

    QGroupBox {{
        font-weight: bold;
        border: 1px solid #bdc3c7;
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 16px;
        background-color: {THEME["panel_bg"]};
    }}

    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 10px;
        padding: 0 5px;
    }}

    QLineEdit {{
        border: 1px solid #bdc3c7;
        border-radius: 4px;
        padding: 4px 8px;
        background-color: {THEME["input_bg"]};
        color: {THEME["text"]};
        selection-background-color: {THEME["primary"]};
        min-height: 25px;
    }}

    QLineEdit:focus {{
        border: 1px solid {THEME["primary"]};
    }}

    QComboBox {{
        border: 1px solid #bdc3c7;
        border-radius: 4px;
        padding: 4px 8px;
        background-color: {THEME["input_bg"]};
        color: {THEME["text"]};
        min-height: 25px;
    }}

    QComboBox:focus {{
        border: 1px solid {THEME["primary"]};
    }}

    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 20px;
        border-left-width: 1px;
        border-left-color: #bdc3c7;
        border-left-style: solid;
    }}

    QCheckBox {{
        color: {THEME["text"]};
        spacing: 8px;
    }}

    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
    }}

    QListWidget {{
        border: 1px solid #bdc3c7;
        border-radius: 4px;
        background-color: {THEME["input_bg"]};
        alternate-background-color: #f9f9f9;
    }}

    QListWidget::item:selected {{
        background-color: {THEME["primary"]};
        color: white;
    }}

    QSplitter::handle {{
        background-color: #bdc3c7;
    }}

    QStatusBar {{
        background-color: {THEME["secondary"]};
        color: white;
        padding: 4px;
    }}
    """

# SQLMap 用法说明
SQLMAP_USAGE = """
用法: python sqlmap.py [选项]

选项:
  -h, --help            显示基本帮助信息并退出
  -hh                   显示高级帮助信息并退出
  --version             显示程序版本号并退出
  -v VERBOSE            详细级别: 0-6 (默认为 1)

  ------------------------------------------------------------------------------
  [目标]:
    至少需要提供以下选项之一来定义目标

    -u URL, --url=URL   目标 URL (例如 "http://www.site.com/vuln.php?id=1")
    -d DIRECT           用于直接数据库连接的连接字符串
    -l LOGFILE          从 Burp 或 WebScarab 代理日志文件解析目标
    -m BULKFILE         扫描文本文件中给出的多个目标
    -r REQUESTFILE      从文件加载 HTTP 请求
    -g GOOGLEDORK       将 Google dork 结果作为目标 URL 处理
    -c CONFIGFILE       从配置 INI 文件加载选项

  ------------------------------------------------------------------------------
  [请求]:
    这些选项可用于指定如何连接到目标 URL

    -A AGENT, --user..  HTTP User-Agent 头部值
    -H HEADER, --hea..  额外的头部 (例如 "X-Forwarded-For: 127.0.0.1")
    --method=METHOD     强制使用给定的 HTTP 方法 (例如 PUT)
    --data=DATA         通过 POST 发送的数据字符串 (例如 "id=1")
    --param-del=PARA..  用于拆分参数值的字符 (例如 &)
    --cookie=COOKIE     HTTP Cookie 头部值 (例如 "PHPSESSID=a8d127e..")
    --cookie-del=COO..  用于拆分 Cookie 值的字符 (例如 ;)
    --live-cookies=L..  用于加载最新值的实时 Cookies 文件
    --load-cookies=L..  包含 Netscape/wget 格式 Cookies 的文件
    --drop-set-cookie   忽略响应中的 Set-Cookie 头部
    --http2             使用 HTTP 版本 2 (实验性)
    --mobile            通过 HTTP User-Agent 头部模拟智能手机
    --random-agent      使用随机选择的 HTTP User-Agent 头部值
    --host=HOST         HTTP Host 头部值
    --referer=REFERER   HTTP Referer 头部值
    --headers=HEADERS   额外的头部 (例如 "Accept-Language: fr
ETag: 123")
    --auth-type=AUTH..  HTTP 认证类型 (Basic, Digest, Bearer, ...)
    --auth-cred=AUTH..  HTTP 认证凭据 (用户名:密码)
    --auth-file=AUTH..  HTTP 认证 PEM 证书/私钥文件
    --abort-code=ABO..  在 (有问题的) HTTP 错误代码上中止 (例如 401)
    --ignore-code=IG..  忽略 (有问题的) HTTP 错误代码 (例如 401)
    --ignore-proxy      忽略系统默认代理设置
    --ignore-redirects  忽略重定向尝试
    --ignore-timeouts   忽略连接超时
    --proxy=PROXY       使用代理连接到目标 URL
    --proxy-cred=PRO..  代理认证凭据 (用户名:密码)
    --proxy-file=PRO..  从文件加载代理列表
    --proxy-freq=PRO..  从给定列表更改代理之间的请求数
    --tor               使用 Tor 匿名网络
    --tor-port=TORPORT  设置 Tor 代理端口（非默认端口）
    --tor-type=TORTYPE  设置 Tor 代理类型 (HTTP, SOCKS4 或 SOCKS5 (默认))
    --check-tor         检查 Tor 是否正确使用
    --delay=DELAY       每个 HTTP 请求之间的延迟秒数
    --timeout=TIMEOUT   连接超时前等待的秒数 (默认 30)
    --retries=RETRIES   连接超时时的重试次数 (默认 3)
    --retry-on=RETRYON  在正则表达式匹配内容时重试请求 (例如 "drop")
    --randomize=RPARAM  随机更改给定参数的值
    --safe-url=SAFEURL  在测试期间频繁访问的 URL 地址
    --safe-post=SAFE..  发送到安全 URL 的 POST 数据
    --safe-req=SAFER..  从文件加载安全的 HTTP 请求
    --safe-freq=SAFE..  访问安全 URL 之间的常规请求数
    --skip-urlencode    跳过载荷数据的 URL 编码
    --csrf-token=CSR..  用于保存反 CSRF 令牌的参数
    --csrf-url=CSRFURL  访问以提取反 CSRF 令牌的 URL 地址
    --csrf-method=CS..  访问反 CSRF 令牌页面时使用的 HTTP 方法
    --csrf-data=CSRF..  访问反 CSRF 令牌页面时发送的 POST 数据
    --csrf-retries=C..  反 CSRF 令牌检索的重试次数 (默认 0)
    --force-ssl         强制使用 SSL/HTTPS
    --chunked           使用 HTTP 分块传输编码 (POST) 请求
    --hpp               使用 HTTP 参数污染方法
    --eval=EVALCODE     在请求之前评估提供的 Python 代码 (例如
                        "import hashlib;id2=hashlib.md5(id).hexdigest()")

  ------------------------------------------------------------------------------
  [优化]:
    这些选项可用于优化 sqlmap 的性能

    -o                  打开所有优化开关
    --predict-output    预测常见查询输出
    --keep-alive        使用持久的 HTTP(s) 连接
    --null-connection   在没有实际 HTTP 响应体的情况下检索页面长度
    --threads=THREADS   最大并发 HTTP(s) 请求数 (默认 1)

  ------------------------------------------------------------------------------
  [注入]:
    这些选项可用于指定要测试的参数、提供自定义注入载荷和可选的篡改脚本

    -p TESTPARAMETER    可测试的参数
    --skip=SKIP         跳过给定参数的测试
    --skip-static       跳过测试似乎不是动态的参数
    --param-exclude=..  用于从测试中排除参数的正则表达式 (例如 "ses")
    --param-filter=P..  按位置选择可测试参数 (例如 "POST")
    --dbms=DBMS         强制后端 DBMS 为提供的值
    --dbms-cred=DBMS..  DBMS 认证凭据 (用户名:密码)
    --os=OS             强制后端 DBMS 操作系统为提供的值
    --invalid-bignum    使用大数字使值无效
    --invalid-logical   使用逻辑运算使值无效
    --invalid-string    使用随机字符串使值无效
    --no-cast           关闭载荷转换机制
    --no-escape         关闭字符串转义机制
    --prefix=PREFIX     注入载荷前缀字符串
    --suffix=SUFFIX     注入载荷后缀字符串
    --tamper=TAMPER     使用给定脚本篡改注入数据

  ------------------------------------------------------------------------------
  [检测]:
    这些选项可用于自定义检测阶段

    --level=LEVEL       要执行的测试级别 (1-5, 默认 1)
    --risk=RISK         要执行的测试风险 (1-3, 默认 1)
    --string=STRING     查询评估为 True 时匹配的字符串
    --not-string=NOT..  查询评估为 False 时匹配的字符串
    --regexp=REGEXP     查询评估为 True 时匹配的正则表达式
    --code=CODE         查询评估为 True 时匹配的 HTTP 代码
    --smart             仅在正启发式成立时执行彻底测试
    --text-only         仅基于文本内容比较页面
    --titles            仅基于标题比较页面

  ------------------------------------------------------------------------------
  [技术]:
    这些选项可用于调整特定 SQL 注入技术的测试

    --technique=TECH..  要使用的 SQL 注入技术 (默认 "BEUSTQ")
    --time-sec=TIMESEC  延迟 DBMS 响应的秒数 (默认 5)
    --disable-stats     禁用检测延迟的统计模型
    --union-cols=UCOLS  测试 UNION 查询 SQL 注入的列范围
    --union-char=UCHAR  用于暴力破解列数的字符
    --union-from=UFROM  UNION 查询 SQL 注入中 FROM 部分使用的表
    --union-values=U..  UNION 查询 SQL 注入使用的列值
    --dns-domain=DNS..  用于 DNS 渗透攻击的域名
    --second-url=SEC..  搜索二阶响应的结果页面 URL
    --second-req=SEC..  从文件加载二阶 HTTP 请求

  ------------------------------------------------------------------------------
  [指纹]:
    -f, --fingerprint   执行广泛的 DBMS 版本指纹识别

  ------------------------------------------------------------------------------
  [枚举]:
    这些选项可用于枚举后端数据库管理系统信息、结构和表中包含的数据

    -a, --all           检索所有内容
    -b, --banner        检索 DBMS 横幅
    --current-user      检索 DBMS 当前用户
    --current-db        检索 DBMS 当前数据库
    --hostname          检索 DBMS 服务器主机名
    --is-dba            检测 DBMS 当前用户是否为 DBA
    --users             枚举 DBMS 用户
    --passwords         枚举 DBMS 用户密码哈希
    --privileges        枚举 DBMS 用户权限
    --roles             枚举 DBMS 用户角色
    --dbs               枚举 DBMS 数据库
    --tables            枚举 DBMS 数据库表
    --columns           枚举 DBMS 数据库表列
    --schema            枚举 DBMS 模式
    --count             检索表的条目数
    --dump              转储 DBMS 数据库表条目
    --dump-all          转储所有 DBMS 数据库表条目
    --search            搜索列、表和/或数据库名称
    --comments          在枚举期间检查 DBMS 注释
    --statements        检索在 DBMS 上运行的 SQL 语句
    -D DB               要枚举的 DBMS 数据库
    -T TBL              要枚举的 DBMS 数据库表
    -C COL              要枚举的 DBMS 数据库表列
    -X EXCLUDE          不枚举的 DBMS 数据库标识符
    -U USER             要枚举的 DBMS 用户
    --exclude-sysdbs    枚举表时排除 DBMS 系统数据库
    --pivot-column=P..  枢轴列名称
    --where=DUMPWHERE   表转储时使用 WHERE 条件
    --start=LIMITSTART  要检索的第一个转储表条目
    --stop=LIMITSTOP    要检索的最后一个转储表条目
    --first=FIRSTCHAR   要检索的第一个查询输出单词字符
    --last=LASTCHAR     要检索的最后一个查询输出单词字符
    --sql-query=SQLQ..  要执行的 SQL 语句
    --sql-shell         提示交互式 SQL shell
    --sql-file=SQLFILE  从给定文件执行 SQL 语句

  ------------------------------------------------------------------------------
  [暴力破解]:
    这些选项可用于运行暴力破解检查

    --common-tables     检查常见表的存在
    --common-columns    检查常见列的存在
    --common-files      检查常见文件的存在

  ------------------------------------------------------------------------------
  [用户定义函数注入]:
    这些选项可用于创建自定义用户定义函数

    --udf-inject        注入自定义用户定义函数
    --shared-lib=SHLIB  共享库的本地路径

  ------------------------------------------------------------------------------
  [文件系统访问]:
    这些选项可用于访问后端数据库管理系统底层文件系统

    --file-read=FILE..  从后端 DBMS 文件系统读取文件
    --file-write=FIL..  在后端 DBMS 文件系统上写入本地文件
    --file-dest=FILE..  后端 DBMS 写入的绝对文件路径

  ------------------------------------------------------------------------------
  [操作系统访问]:
    这些选项可用于访问后端数据库管理系统底层操作系统

    --os-cmd=OSCMD      执行操作系统命令
    --os-shell          提示交互式操作系统 shell
    --os-pwn            提示 OOB shell, Meterpreter 或 VNC
    --os-smbrelay       一键提示 OOB shell, Meterpreter 或 VNC
    --os-bof            存储过程缓冲区溢出利用
    --priv-esc          数据库进程用户权限提升
    --msf-path=MSFPATH  安装 Metasploit Framework 的本地路径
    --tmp-path=TMPPATH  临时文件目录的远程绝对路径

  ------------------------------------------------------------------------------
  [Windows 注册表访问]:
    这些选项可用于访问后端数据库管理系统 Windows 注册表

    --reg-read          读取 Windows 注册表键值
    --reg-add           写入 Windows 注册表键值数据
    --reg-del           删除 Windows 注册表键值
    --reg-key=REGKEY    Windows 注册表键
    --reg-value=REGVAL  Windows 注册表键值
    --reg-data=REGDATA  Windows 注册表键值数据
    --reg-type=REGTYPE  Windows 注册表键值类型

  ------------------------------------------------------------------------------
  [常规]:
    这些选项可用于设置一些常规工作参数

    -s SESSIONFILE      从存储的 (.sqlite) 文件加载会话
    -t TRAFFICFILE      将所有 HTTP 流量记录到文本文件中
    --abort-on-empty    在结果为空时中止数据检索
    --answers=ANSWERS   设置预定义答案 (例如 "quit=N,follow=N")
    --base64=BASE64P..  包含 Base64 编码数据的参数
    --base64-safe       使用 URL 和文件名安全的 Base64 字母表 (RFC 4648)
    --batch             从不询问用户输入，使用默认行为
    --binary-fields=..  具有二进制值的结果字段 (例如 "digest")
    --check-internet    在评估目标之前检查 Internet 连接
    --cleanup           从 sqlmap 特定的 UDF 和表中清理 DBMS
    --crawl=CRAWLDEPTH  从目标 URL 开始爬取网站
    --crawl-exclude=..  用于从爬取中排除页面的正则表达式 (例如 "logout")
    --csv-del=CSVDEL    CSV 输出中使用的分隔字符 (默认 ",")
    --charset=CHARSET   盲注 SQL 注入字符集 (例如 "0123456789abcdef")
    --dump-file=DUMP..  将转储数据存储到自定义文件
    --dump-format=DU..  转储数据的格式 (CSV (默认), HTML 或 SQLITE)
    --encoding=ENCOD..  用于数据检索的字符编码 (例如 GBK)
    --eta               为每个输出显示预计到达时间
    --flush-session     刷新当前目标的会话文件
    --forms             解析和测试目标 URL 上的表单
    --fresh-queries     忽略存储在会话文件中的查询结果
    --gpage=GOOGLEPAGE  使用指定页码的 Google dork 结果
    --har=HARFILE       将所有 HTTP 流量记录到 HAR 文件
    --hex               在数据检索期间使用十六进制转换
    --output-dir=OUT..  自定义输出目录路径
    --parse-errors      解析并显示响应中的 DBMS 错误消息
    --preprocess=PRE..  使用给定脚本进行预处理 (请求)
    --postprocess=PO..  使用给定脚本进行后处理 (响应)
    --repair            重新转储具有未知字符标记 (?) 的条目
    --save=SAVECONFIG   将选项保存到配置 INI 文件
    --scope=SCOPE       用于过滤目标的正则表达式
    --skip-heuristics   跳过漏洞的启发式检测
    --skip-waf          跳过 WAF/IPS 保护的启发式检测
    --table-prefix=T..  临时表使用的前缀 (默认: "sqlmap")
    --test-filter=TE..  按载荷和/或标题选择测试 (例如 ROW)
    --test-skip=TEST..  按载荷和/或标题跳过测试 (例如 BENCHMARK)
    --time-limit=TIM..  以秒为单位运行的时间限制 (例如 3600)
    --unsafe-naming     禁用 DBMS 标识符的转义 (例如 "user")
    --web-root=WEBROOT  Web 服务器文档根目录 (例如 "/var/www")

  ------------------------------------------------------------------------------
  [杂项]:
    这些选项不属于任何其他类别

    -z MNEMONICS        使用短助记符 (例如 "flu,bat,ban,tec=EU")
    --alert=ALERT       找到 SQL 注入时运行主机 OS 命令
    --beep              在提问和/或发现漏洞时发出蜂鸣声
    --dependencies      检查缺少的 (可选) sqlmap 依赖项
    --disable-coloring  禁用控制台输出着色
    --disable-hashing   禁用表转储的哈希分析
    --list-tampers      显示可用的篡改脚本列表
    --no-logging        禁用文件日志记录
    --no-truncate       禁用控制台输出截断 (例如长条目...)
    --offline           在离线模式下工作 (仅使用会话数据)
    --purge             安全地从 sqlmap 数据目录中删除所有内容
    --results-file=R..  多目标模式下 CSV 结果文件的位置
    --shell             提示交互式 sqlmap shell
    --tmp-dir=TMPDIR    用于存储临时文件的本地目录
    --unstable          为不稳定的连接调整选项
    --update            更新 sqlmap
    --wizard            面向初学者用户的简单向导界面
"""

# HTML 格式化的 sqlmap 用法
SQLMAP_USAGE_HTML_FORMAT = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
            h1 {{ color: {THEME['primary']}; text-align: center; }}
            h2 {{ color: {THEME['secondary']}; margin-top: 20px; }}
            h3 {{ color: {THEME['primary']}; }}
            code {{ background-color: #f5f5f5; padding: 2px 5px; border-radius: 3px; }}
            pre {{ background-color: #f5f5f5; padding: 10px; border-radius: 5px; overflow-x: auto; }}
            .option {{ font-weight: bold; color: {THEME['accent']}; }}
            .command {{ color: #0066cc; }}
            .example {{ background-color: #f8f9fa; padding: 10px; border-left: 3px solid {THEME['primary']}; margin: 10px 0; }}
        </style>
    </head>
    <body>
    """  # noqa
