# dangdang/middlewares.py
import random
import logging
from scrapy.downloadermiddlewares.useragent import UserAgentMiddleware

logger = logging.getLogger(__name__)


class RandomUserAgentMiddleware(UserAgentMiddleware):
    """
    随机User-Agent中间件
    每次请求随机切换浏览器User-Agent，模拟不同用户访问
    """

    def __init__(self, user_agent=''):
        self.user_agent = user_agent
        # 常用浏览器User-Agent列表
        self.user_agent_list = [
            # Chrome on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
            # Chrome on macOS
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            # Firefox
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:125.0) Gecko/20100101 Firefox/125.0',
            # Safari
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Safari/605.1.15',
            # Edge
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0',
        ]

    def process_request(self, request, spider):
        """为每个请求设置随机User-Agent"""
        ua = random.choice(self.user_agent_list)
        request.headers['User-Agent'] = ua
        logger.debug(f"使用User-Agent: {ua}")
        return None


class ProxyMiddleware:
    """
    代理IP中间件（示例）
    当需要代理时启用，可在settings.py中配置
    """

    def __init__(self, proxy_url=None):
        self.proxy_url = proxy_url
        # 代理IP池（示例）
        self.proxies = [
            # 'http://user:pass@proxy1.example.com:8080',
            # 'http://proxy2.example.com:8080',
        ]

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            proxy_url=crawler.settings.get('PROXY_URL')
        )

    def process_request(self, request, spider):
        """为请求设置代理"""
        if self.proxies:
            proxy = random.choice(self.proxies)
            request.meta['proxy'] = proxy
            logger.debug(f"使用代理: {proxy}")
        return None

    def process_exception(self, request, exception, spider):
        """处理代理异常"""
        logger.error(f"代理请求异常: {exception}")
        return None
