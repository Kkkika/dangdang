# dangdang/items.py
import scrapy


class DangdangItem(scrapy.Item):
    """
    当当网图书Item定义
    包含书名、出版社、价格、评论数量、图书分类等字段

    Item是Scrapy的数据容器，类似Python字典但提供额外保护：
    - 防止字段名拼写错误（写错字段名会立即报错）
    - 支持字段类型约束
    - 方便Pipeline统一处理
    """

    book_name = scrapy.Field()  # 书名
    publisher = scrapy.Field()  # 出版社
    author = scrapy.Field()  # 作者
    price = scrapy.Field()  # 当前售价
    original_price = scrapy.Field()  # 原价
    review_count = scrapy.Field()  # 评论数量
    category = scrapy.Field()  # 图书分类
    detail_url = scrapy.Field()  # 详情页链接
    cover_image = scrapy.Field()  # 封面图片
    publish_date = scrapy.Field()  # 出版日期
    description = scrapy.Field()  # 图书简介
    star_rating = scrapy.Field()  # 星级评分

    def __repr__(self):
        return f"DangdangItem(book_name={self.get('book_name')}, price={self.get('price')})"

    def __str__(self):
        return self.__repr__()
