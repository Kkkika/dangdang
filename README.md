# 🐍 Dangdang Book Scrapy

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://python.org)
[![Scrapy](https://img.shields.io/badge/Scrapy-2.16-green?logo=scrapy)](https://scrapy.org)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql)](https://mysql.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

> 🎯 基于 **Scrapy** 框架的当当网图书爬虫，自动抓取 Python 分类下图书信息并持久化到 **MySQL** 数据库。

---

## 📦 项目结构

```
dangdang/
├── 📄 scrapy.cfg              # 部署配置
└── 📁 dangdang/
    ├── 📄 __init__.py
    ├── 📄 items.py            # 数据模型（书名/价格/评论等字段）
    ├── 📄 middlewares.py      # 防反爬中间件（随机User-Agent）
    ├── 📄 pipelines.py        # 数据管道（验证→清洗→入库）
    ├── 📄 settings.py         # 全局配置（延迟/并发/数据库）
    └── 📁 spiders/
        ├── 📄 __init__.py
        └── 📄 dangdang.py     # 🕷️ 核心爬虫（XPath解析+翻页）
```

---

## ⚡ 快速开始

### 1. 安装依赖

```bash
pip install scrapy pymysql
```

### 2. 创建数据库

```sql
CREATE DATABASE dangdang_db CHARACTER SET utf8mb4;
```

### 3. 修改配置

编辑 `dangdang/settings.py`：

```python
MYSQL_PASSWORD = '你的密码'   # ← 改成你的MySQL密码
```

### 4. 运行爬虫

```bash
scrapy crawl dangdang
```

> 🎉 10 页 × 60 本 = **600 条** 图书数据自动入库！

---

## 📊 数据字段

| 字段             | 说明     | 示例                   |
| ---------------- | -------- | ---------------------- |
| `book_name`      | 书名     | Python编程从入门到实践 |
| `publisher`      | 出版社   | 人民邮电出版社         |
| `author`         | 作者     | 埃里克·马瑟斯          |
| `price`          | 当前售价 | ¥89.00                 |
| `original_price` | 原价     | ¥128.00                |
| `review_count`   | 评论数   | 2345条评论             |
| `star_rating`    | 星级     | 100%                   |
| `category`       | 分类     | Python编程             |

---

## 🔧 进阶用法

```bash
# 指定爬取页数
scrapy crawl dangdang -a pages=5

# 调试模式
scrapy crawl dangdang -L DEBUG

# 导出 JSON（跳过数据库）
scrapy crawl dangdang -o books.json

# 交互式测试 XPath
scrapy shell "https://category.dangdang.com/cp01.54.06.00.00.00.html"
```

---

## 🛡️ 反爬策略

| 策略            | 实现位置         | 说明                          |
| --------------- | ---------------- | ----------------------------- |
| 随机 User-Agent | `middlewares.py` | 每次请求切换浏览器标识        |
| 下载延迟        | `settings.py`    | `DOWNLOAD_DELAY = 2`          |
| 自动限速        | `settings.py`    | `AUTOTHROTTLE_ENABLED = True` |
| 并发控制        | `settings.py`    | `CONCURRENT_REQUESTS = 4`     |

---

## 📈 运行效果

```
2026-05-23 13:42 [dangdang] INFO: 爬虫初始化完成，准备爬 10 页
2026-05-23 13:42 [dangdang] INFO: 正在解析第 1 页
2026-05-23 13:42 [dangdang] INFO: 本页找到 60 本书
...
2026-05-23 13:46 [scrapy.core.engine] INFO: Spider closed (finished)

📊 Stats:
- item_scraped_count: 600
- response_status_count/200: 10
- responses_per_minute: 28.6
```

---

## 🗄️ 数据库查询

```sql
USE dangdang_db;

-- 查看总量
SELECT COUNT(*) FROM books;

-- Top 10 热门图书
SELECT book_name, price, review_count 
FROM books 
ORDER BY CAST(review_count AS UNSIGNED) DESC 
LIMIT 10;

-- 出版社分布
SELECT publisher, COUNT(*) AS cnt 
FROM books 
GROUP BY publisher 
ORDER BY cnt DESC;
```

---

## 📚 技术栈

- **Scrapy** — 异步爬虫框架
- **XPath** — HTML 解析
- **PyMySQL** — MySQL 连接
- **Twisted** — 异步网络引擎

---

## 📜 License

MIT License © 2026

---

> ⭐ 如果对你有帮助，欢迎 Star & Fork！
