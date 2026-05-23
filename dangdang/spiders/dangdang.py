# dangdang/spiders/dangdang.py
import scrapy
from dangdang.items import DangdangItem  # 导入我们定义的Item


class DangdangSpider(scrapy.Spider):
    """
    爬虫类，负责去网页上抓数据
    必须继承scrapy.Spider

    使用分类页面（避免 405 错误）
    爬取地址：http://category.dangdang.com/cp01.54.06.00.00.00.html
    （计算机/网络 -> 程序设计 -> Python分类）
    """

    # ========== 1. 基本信息 ==========

    # 爬虫的名字，运行时用：scrapy crawl dangdang
    name = 'dangdang'

    # 允许访问的域名（防止爬到别的网站去）
    allowed_domains = ['category.dangdang.com', 'dangdang.com']

    # 要爬的第一页网址
    # cp01.54.06.00.00.00 是Python图书分类编码
    base_url = 'https://category.dangdang.com/cp01.54.06.00.00.00'
    start_urls = [f'{base_url}.html']

    # 最大爬几页（防止爬太多被封）
    max_pages = 10

    # 记录当前爬到第几页了
    current_page = 1

    # ========== 2. 构造函数（可选） ==========
    def __init__(self, pages=None, **kwargs):
        """
        初始化方法
        pages参数可以从命令行传入：scrapy crawl dangdang -a pages=5
        """
        super().__init__(**kwargs)
        if pages:
            self.max_pages = int(pages)  # 如果传了pages参数，就用传的值
        self.logger.info(f"爬虫初始化完成，目标: Python图书分类, 准备爬 {self.max_pages} 页")

    # ========== 3. 核心方法：解析页面 ==========
    def parse(self, response):
        """
        解析分类页面中的图书列表

        response就是Scrapy下载好的网页内容
        每下载一个页面，就会自动调用这个方法
        """
        self.logger.info(f"正在解析第 {self.current_page} 页: {response.url}")

        # ---------------------------------------------------------
        # 3.1 找到所有图书（每本书在一个<li>标签里）
        # ---------------------------------------------------------
        # response.xpath() 用XPath语法找标签
        # "//ul[@id='component_59']/li" 的意思是：
        #   //          → 从整个页面开始找
        #   ul          → 找ul标签
        #   [@id='...'] → 且id属性等于component_59
        #   /li         → 再找它下面的li标签（每本书）
        # ---------------------------------------------------------
        book_list = response.xpath("//ul[@id='component_59']/li")

        print(f"本页找到 {len(book_list)} 本书")

        if not book_list:
            # 尝试其他可能的选择器
            book_list = response.xpath("//ul[contains(@class,'bigimg')]/li")

        if not book_list:
            self.logger.warning(f"第 {self.current_page} 页未找到图书数据")
            # 保存页面源码用于调试
            with open(f'debug_page_{self.current_page}.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            self.logger.info("已保存调试页面到 debug_page_{}.html".format(self.current_page))
            return

        self.logger.info(f"第 {self.current_page} 页找到 {len(book_list)} 本图书")

        # ---------------------------------------------------------
        # 3.2 遍历每本书
        # ---------------------------------------------------------
        for book in book_list:
            # 创建一个空的Item对象（就像拿一张空白表格）
            item = DangdangItem()

            try:
                # 1. 书名（先尝试从<a>标签的title属性取）
                name = book.xpath(".//a/@title").extract_first()

                # 如果title没有，再从<img>标签的alt属性取
                if not name:
                    name = book.xpath(".//img/@alt").extract_first()

                # 存到item里（就像填表格）
                item['book_name'] = name.strip() if name else ''

                # 2. 详情页链接
                detail_url = book.xpath(".//a/@href").extract_first()
                # response.urljoin() 把相对链接变成完整链接
                item['detail_url'] = response.urljoin(detail_url) if detail_url else ''

                # 3. 封面图片（处理懒加载：data-original优先于src）
                cover = book.xpath(".//img/@data-original").extract_first()
                if not cover:
                    cover = book.xpath(".//img/@src").extract_first()
                item['cover_image'] = response.urljoin(cover.strip()) if cover else ''

                # 4. 价格（当前售价）
                price = book.xpath(".//p[@class='price']/span[@class='search_now_price']/text()").extract_first()
                if not price:
                    # 备选选择器
                    price = book.xpath(".//p[@class='price']/span[1]/text()").extract_first()
                item['price'] = price.strip() if price else ''

                # 5. 原价
                original_price = book.xpath(
                    ".//p[@class='price']/span[@class='search_pre_price']/text()").extract_first()
                item['original_price'] = original_price.strip() if original_price else ''

                # 6. 评论数量
                review = book.xpath(
                    ".//p[@class='search_star_line']/a[@class='search_comment_num']/text()").extract_first()
                item['review_count'] = review.strip() if review else '0'

                # 7. 作者（第一个span下的a标签）
                author = book.xpath(".//p[@class='search_book_author']/span[1]/a/@title").extract_first()
                if not author:
                    author = book.xpath(".//p[@class='search_book_author']/span[1]/a/text()").extract_first()
                item['author'] = author.strip() if author else ''

                # 8. 出版社（第二个span下的a标签）
                publisher = book.xpath(".//p[@class='search_book_author']/span[3]/a/@title").extract_first()
                if not publisher:
                    publisher = book.xpath(".//p[@class='search_book_author']/span[3]/a/text()").extract_first()
                item['publisher'] = publisher.strip() if publisher else ''

                # 9. 出版日期（最后一个span）
                pub_date = book.xpath(".//p[@class='search_book_author']/span[last()]/text()").extract_first()
                item['publish_date'] = pub_date.strip() if pub_date else ''

                # 10. 图书简介
                desc = book.xpath(".//p[@class='detail']/text()").extract_first()
                item['description'] = desc.strip() if desc else ''

                # 11. 星级评分（从style属性提取百分比）
                star_style = book.xpath(
                    ".//p[@class='search_star_line']/span[@class='search_star_black']/span/@style").extract_first()
                if star_style:
                    import re
                    # 用正则表达式提取数字：从"width: 100%;"里提取100
                    match = re.search(r'width:\s*(\d+)%', star_style)
                    item['star_rating'] = match.group(1) + '%' if match else ''
                else:
                    item['star_rating'] = ''

                # 12. 分类（固定为Python）
                item['category'] = 'Python编程'

                # 数据验证：书名必须存在
                if item['book_name']:
                    self.logger.debug(f"提取图书: {item['book_name']}")
                    # yield 是Python关键字，意思是"产出一个数据，交给Pipeline处理"
                    # 就像工厂流水线上，做完一道工序，传给下一道工序
                    yield item
                else:
                    self.logger.warning("跳过无效数据：书名为空")

            except Exception as e:
                self.logger.error(f"解析单本图书时出错: {e}")
                continue

        # 翻页处理
        if self.current_page < self.max_pages:
            self.current_page += 1
            # 翻页URL格式：pg2-cp01.54.06.00.00.00.html
            next_url = f"{self.base_url}-pg{self.current_page}-cp01.54.06.00.00.00.html"

            self.logger.info(f"准备爬取第 {self.current_page} 页")
            yield scrapy.Request(
                url=next_url,
                callback=self.parse,
                errback=self.parse_error,
                dont_filter=True
            )
        else:
            self.logger.info(f"已达到最大页数限制 ({self.max_pages})，爬虫结束")

    # ========== 4. 错误处理方法 ==========
    def parse_error(self, failure):
        """
        请求失败时的回调
        failure包含了错误信息
        """
        self.logger.error(f"请求失败: {failure.getErrorMessage()}")
        self.logger.error(f"失败URL: {failure.request.url}")

    # ========== 5. 爬虫关闭时的清理 ==========
    def closed(self, reason):
        """
        爬虫结束时调用（无论成功还是失败）
        reason是结束原因，比如'finished'表示正常完成
        """
        self.logger.info(f"爬虫已关闭，原因: {reason}")
        self.logger.info(f"共爬取 {self.current_page} 页数据")
