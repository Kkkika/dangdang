# dangdang/pipelines.py
import pymysql  # 用来连接MySQL数据库
from itemadapter import ItemAdapter  # Scrapy提供的Item适配器
from dangdang.items import DangdangItem  # 导入我们的Item定义


class DangdangPipeline:
    """
    数据持久化管道
    负责：验证数据 → 清洗数据 → 存入MySQL
    功能：
    1. 初始化连接到MySQL数据库
    2. 验证爬取数据是否符合Item字段定义
    3. 将爬取结果保存到数据库中或丢弃不符合要求的数据
    """

    # ========== 1. 初始化：从settings读取配置 ==========
    def __init__(self, mysql_host, mysql_port, mysql_user, mysql_password, mysql_database):
        """
        构造函数，接收数据库连接参数
        这些参数从settings.py里读取
        """
        self.mysql_host = mysql_host  # 数据库地址
        self.mysql_port = mysql_port  # 端口
        self.mysql_user = mysql_user  # 用户名
        self.mysql_password = mysql_password  # 密码
        self.mysql_database = mysql_database  # 数据库名

        # 连接和游标先设为None，等open_spider时再创建
        self.connection = None
        self.cursor = None

    @classmethod
    def from_crawler(cls, crawler):
        """
        类方法：Scrapy会自动调用这个方法来创建Pipeline实例
        crawler对象可以访问settings.py里的所有配置
        """
        return cls(
            mysql_host=crawler.settings.get('MYSQL_HOST', 'localhost'),
            mysql_port=crawler.settings.get('MYSQL_PORT', 2024),
            mysql_user=crawler.settings.get('MYSQL_USER', 'root'),
            mysql_password=crawler.settings.get('MYSQL_PASSWORD', '123456'),
            mysql_database=crawler.settings.get('MYSQL_DATABASE', 'dangdang_db')
        )

    # ========== 2. 爬虫启动时：连接数据库 ==========
    def open_spider(self, spider):
        """
        当爬虫启动时，Scrapy会自动调用这个方法（只调用一次）
        适合做一些初始化工作：连接数据库、创建表等
        """
        print("正在连接数据库...")
        try:
            # 连接MySQL数据库
            self.connection = pymysql.connect(
                host=self.mysql_host,  # 地址
                port=self.mysql_port,  # 端口
                user=self.mysql_user,  # 用户名
                password=self.mysql_password,  # 密码
                database=self.mysql_database,  # 数据库名
                charset='utf8mb4',  # 编码（支持中文）
                cursorclass=pymysql.cursors.DictCursor  # 返回字典格式结果
            )

            # 创建游标（用来执行SQL语句的工具）
            self.cursor = self.connection.cursor()

            # 创建图书信息表（如果不存在）
            create_table_sql = """
                               CREATE TABLE IF NOT EXISTS books \
                               ( \
                                   id \
                                   INT \
                                   AUTO_INCREMENT \
                                   PRIMARY \
                                   KEY, \
                                   book_name \
                                   VARCHAR \
                               ( \
                                   255 \
                               ) NOT NULL COMMENT '书名',
                                   publisher VARCHAR \
                               ( \
                                   100 \
                               ) COMMENT '出版社',
                                   author VARCHAR \
                               ( \
                                   100 \
                               ) COMMENT '作者',
                                   price DECIMAL \
                               ( \
                                   10, \
                                   2 \
                               ) COMMENT '当前价格',
                                   original_price DECIMAL \
                               ( \
                                   10, \
                                   2 \
                               ) COMMENT '原价',
                                   review_count INT DEFAULT 0 COMMENT '评论数量',
                                   category VARCHAR \
                               ( \
                                   100 \
                               ) COMMENT '图书分类',
                                   detail_url TEXT COMMENT '详情页链接',
                                   cover_image TEXT COMMENT '封面图片链接',
                                   publish_date VARCHAR \
                               ( \
                                   50 \
                               ) COMMENT '出版日期',
                                   description TEXT COMMENT '图书简介',
                                   star_rating VARCHAR \
                               ( \
                                   20 \
                               ) COMMENT '星级评分',
                                   crawl_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '爬取时间',
                                   INDEX idx_category \
                               ( \
                                   category \
                               ),
                                   INDEX idx_price \
                               ( \
                                   price \
                               )
                                   ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='当当网图书信息表'; \
                               """
            self.cursor.execute(create_table_sql)  # 执行SQL
            self.connection.commit()  # 提交事务（保存更改）

            spider.logger.info("✅ 数据库连接成功，图书表初始化完成")

        except Exception as e:
            spider.logger.error(f"❌ 数据库连接失败: {e}")
            raise e  # 抛出异常，停止爬虫

    # ========== 3. 处理每个Item（核心方法） ==========
    def process_item(self, item, spider):
        """
        每爬到一个Item，Scrapy就会自动调用这个方法
        item: Spider传来的数据
        spider: 当前运行的爬虫实例
        1. 验证数据完整性
        2. 清洗数据
        3. 插入数据库或丢弃
        """
        if not isinstance(item, DangdangItem):
            spider.logger.warning(f"未知的Item类型: {type(item)}，已丢弃")
            return None

        adapter = ItemAdapter(item)

        # 数据验证：书名和价格必须存在
        if not adapter.get('book_name') or not adapter.get('price'):
            spider.logger.warning(f"数据验证失败，缺少必要字段: {dict(adapter)}")
            return None  # 丢弃不符合要求的数据

        # 数据清洗：提取数字、去除空白等
        cleaned_data = self._clean_data(adapter)

        # 插入数据库
        # %s 是占位符，防止SQL注入攻击
        try:
            insert_sql = """
                         INSERT INTO books (book_name, publisher, author, price, original_price, \
                                            review_count, category, detail_url, cover_image, \
                                            publish_date, description, star_rating) \
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) \
                         """
            self.cursor.execute(insert_sql, (
                cleaned_data['book_name'],
                cleaned_data['publisher'],
                cleaned_data['author'],
                cleaned_data['price'],
                cleaned_data['original_price'],
                cleaned_data['review_count'],
                cleaned_data['category'],
                cleaned_data['detail_url'],
                cleaned_data['cover_image'],
                cleaned_data['publish_date'],
                cleaned_data['description'],
                cleaned_data['star_rating']
            ))
            self.connection.commit()
            spider.logger.info(f"成功保存图书: {cleaned_data['book_name']}")

        except Exception as e:
            self.connection.rollback()
            spider.logger.error(f"数据保存失败 [{cleaned_data.get('book_name', 'unknown')}]: {e}")

        return item

    # ========== 4. 数据清洗方法 ==========
    def _clean_data(self, adapter):
        """
        清洗数据：去除空白字符、统一格式
        adapter: ItemAdapter对象
        """
        data = {}

        # 书名：去除空白
        data['book_name'] = str(adapter.get('book_name', '')).strip()

        # 出版社
        data['publisher'] = str(adapter.get('publisher', '')).strip()

        # 作者
        data['author'] = str(adapter.get('author', '')).strip()

        # 价格：提取数字，处理"¥"符号
        price_str = str(adapter.get('price', '0')).replace('¥', '').replace(',', '').strip()
        try:
            data['price'] = float(price_str) if price_str else 0.0
        except ValueError:
            data['price'] = 0.0

        # 原价
        original_str = str(adapter.get('original_price', '0')).replace('¥', '').replace(',', '').strip()
        try:
            data['original_price'] = float(original_str) if original_str else 0.0
        except ValueError:
            data['original_price'] = 0.0

        # 评论数量：提取数字
        review_str = str(adapter.get('review_count', '0')).replace('条评论', '').replace(',', '').strip()
        try:
            data['review_count'] = int(review_str) if review_str.isdigit() else 0
        except ValueError:
            data['review_count'] = 0

        # 分类
        data['category'] = str(adapter.get('category', '')).strip()

        # URL
        data['detail_url'] = str(adapter.get('detail_url', '')).strip()
        data['cover_image'] = str(adapter.get('cover_image', '')).strip()

        # 出版日期
        data['publish_date'] = str(adapter.get('publish_date', '')).strip()

        # 简介
        data['description'] = str(adapter.get('description', '')).strip()

        # 星级
        data['star_rating'] = str(adapter.get('star_rating', '')).strip()

        return data

    # ========== 5. 爬虫关闭时：释放资源 ==========
    def close_spider(self, spider):
        """
        当爬虫结束时，Scrapy会自动调用这个方法（只调用一次）
        适合做清理工作：关闭数据库连接
        """
        # 先关闭游标
        if self.cursor:
            self.cursor.close()
        # 再关闭数据库连接
        if self.connection:
            self.connection.close()
            spider.logger.info("✅ 数据库连接已关闭")


class DangdangJsonPipeline:
    """
    备选管道：将数据保存为JSON Lines格式文件
    当数据库不可用时使用
    """

    def __init__(self):
        self.file = None

    def open_spider(self, spider):
        self.file = open('dangdang_books.json', 'w', encoding='utf-8')

    def process_item(self, item, spider):
        import json
        line = json.dumps(dict(item), ensure_ascii=False) + '\n'
        self.file.write(line)
        return item

    def close_spider(self, spider):
        if self.file:
            self.file.close()
