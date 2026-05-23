# dangdang/settings.py

# ========== 1. 项目基本信息 ==========

# 项目名字
BOT_NAME = 'dangdang'

# 爬虫模块路径
SPIDER_MODULES = ['dangdang.spiders']
NEWSPIDER_MODULE = 'dangdang.spiders'

# ========== 2. 爬虫行为配置 ==========

# 不遵守robots.txt（因为robots.txt可能限制搜索页面）
ROBOTSTXT_OBEY = False

# 下载延迟：每次请求间隔多少秒（防封关键！）
# 设为2秒，模拟人类浏览速度
DOWNLOAD_DELAY = 2
# 是否随机化延迟（在1~3秒之间随机）
RANDOMIZE_DOWNLOAD_DELAY = True

# 并发控制
# 全局并发请求数（同时发多少个请求）
# 设为4，不要太多，避免被封
CONCURRENT_REQUESTS = 4
# 每个域名最多同时几个请求
CONCURRENT_REQUESTS_PER_DOMAIN = 4

# ========== 3. 请求头配置 ==========

# 请求超时和重试
DOWNLOAD_TIMEOUT = 30
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]

# 默认请求头
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
}

# ========== 4. 中间件配置（重要！） ==========

DOWNLOADER_MIDDLEWARES = {
    # 启用我们自己的User-Agent中间件（优先级400）
    # 数字越小，优先级越高
    'dangdang.middlewares.RandomUserAgentMiddleware': 400,
    # 禁用Scrapy默认的User-Agent中间件（设为None表示禁用）
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
}

# ========== 5. Pipeline配置（重要！） ==========

# 启用我们自己的Pipeline（优先级300）
# 如果没有这个配置，数据不会存到数据库！
ITEM_PIPELINES = {
    'dangdang.pipelines.DangdangPipeline': 300,
}

# ========== 6. 数据库配置 ==========

# 数据库配置
MYSQL_HOST = 'localhost'  # 数据库地址
MYSQL_PORT = 3306  # 端口
MYSQL_USER = 'root'  # 用户名
MYSQL_PASSWORD = '123456'  # 密码（改成你自己的！）
MYSQL_DATABASE = 'dangdang_db'  # 数据库名

# ========== 7. 日志配置 ==========

# 日志级别：DEBUG（最详细） < INFO < WARNING < ERROR < CRITICAL
LOG_LEVEL = 'INFO'

# 日志文件（不设置就输出到控制台）
# LOG_FILE = 'dangdang.log'

# ========== 8. 自动限速配置 ==========

# 启用自动限速（根据网站响应速度自动调整请求频率）
AUTOTHROTTLE_ENABLED = True
# 初始延迟
AUTOTHROTTLE_START_DELAY = 1
# 最大延迟
AUTOTHROTTLE_MAX_DELAY = 10
