# AI & 投资新闻聚合器

一个自动搜索AI和投资最新新闻并生成小红书风格HTML报告的程序。

## 功能特性

- 🔍 自动搜索AI和投资领域的最新新闻
- 📊 智能筛选4-6条最重要的新闻
- 📝 自动摘要和分类
- 🎨 生成小红书风格的HTML报告
- 💄 现代化UI设计，支持移动端

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python news_aggregator.py
```

程序会自动：
1. 搜索最新的AI和投资新闻
2. 筛选并摘要最重要的5条新闻
3. 生成 `news_report.html` 文件

## 输出文件

- `news_report.html` - 美观的新闻报告HTML文件

## 自定义配置

你可以在 `news_aggregator.py` 中修改：
- 搜索关键词
- 新闻数量（默认5条）
- 输出文件名
