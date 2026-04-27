---
name: rss-reader
description: RSS/Atom feed 阅读器 Skill，支持抓取、解析、摘要 RSS 订阅源。适用于新闻监控、博客订阅、政策跟踪、学术研究等场景。当用户想要阅读 RSS、订阅 feed、抓取新闻、监控资讯、获取最新文章时使用此 Skill。
triggers:
  - "阅读 RSS"
  - "RSS 阅读"
  - "订阅 feed"
  - "抓取新闻"
  - "RSS 监控"
  - "获取最新文章"
  - "feed 订阅"
  - "rss reader"
---

# RSS 阅读器

## 功能概述

本 Skill 提供 RSS/Atom feed 的抓取、解析和内容提取功能，支持新闻、博客、政策公告等多种订阅源。

## 使用方法

### 1. 抓取 RSS Feed

```python
import feedparser
from datetime import datetime

# 解析 RSS feed
feed = feedparser.parse('https://example.com/feed.xml')

# 提取文章信息
for entry in feed.entries[:10]:  # 获取前10条
    title = entry.get('title', '无标题')
    link = entry.get('link', '')
    published = entry.get('published', '未知日期')
    summary = entry.get('summary', entry.get('description', ''))
    print(f"标题: {title}")
    print(f"链接: {link}")
    print(f"日期: {published}")
    print(f"摘要: {summary[:200]}...")
    print("-" * 50)
```

### 2. 常用 RSS 源配置

| 来源类型 | RSS URL | 说明 |
|---------|---------|------|
| 中国人民银行 | https://www.pbc.gov.cn/rss.xml | 政策法规 |
| 金融监管总局 | https://www.nfra.gov.cn/rss.xml | 监管动态 |
| 证监会 | https://www.csrc.gov.cn/rss.xml | 公告信息 |
| Hacker News | https://hnrss.org/frontpage | 技术新闻 |
| 阮一峰周刊 | https://www.ruanyifeng.com/blog/atom.xml | 技术博客 |
| AI 简报 | https://ai-brief.liziran.com/zh/feed.xml | AI 前沿资讯（每日更新） |

### 3. 带摘要生成的 RSS 阅读

```python
import feedparser
from bs4 import BeautifulSoup

def fetch_rss_with_summary(feed_url, max_entries=5):
    """抓取 RSS 并提取关键信息"""
    feed = feedparser.parse(feed_url)
    results = []
    
    for entry in feed.entries[:max_entries]:
        # 清理 HTML 标签
        summary = entry.get('summary', '')
        soup = BeautifulSoup(summary, 'html.parser')
        clean_summary = soup.get_text()[:300]
        
        results.append({
            'title': entry.get('title', ''),
            'link': entry.get('link', ''),
            'published': entry.get('published', ''),
            'summary': clean_summary,
            'author': entry.get('author', '')
        })
    
    return results

# 使用示例
articles = fetch_rss_with_summary('https://example.com/feed.xml')
for article in articles:
    print(f"📰 {article['title']}")
    print(f"   {article['summary']}...")
    print(f"   🔗 {article['link']}")
    print()
```

### 4. 监管政策 RSS 监控

```python
def monitor_regulatory_updates():
    """监控监管机构 RSS 动态"""
    regulatory_feeds = {
        '央行': 'https://www.pbc.gov.cn/goutongjiaoliu/113456/index.html',
        '金融监管总局': 'https://www.nfra.gov.cn/cn/view/pages/index.html',
    }
    
    updates = {}
    for name, url in regulatory_feeds.items():
        feed = feedparser.parse(url)
        updates[name] = [
            {
                'title': e.get('title'),
                'link': e.get('link'),
                'date': e.get('published')
            }
            for e in feed.entries[:5]
        ]
    
    return updates
```

## 依赖安装

```bash
pip install feedparser beautifulsoup4 lxml
```

## 注意事项

1. **频率限制**：RSS 抓取请遵守网站的访问频率限制，建议间隔 5-10 分钟
2. **编码问题**：部分中文 RSS 源可能需要指定编码
3. **失效处理**：RSS 源可能失效，需要定期检查和更新
4. **数据缓存**：建议对抓取结果进行本地缓存，避免重复请求

## 高级用法

### 与 LLM 结合生成摘要

```python
def summarize_rss_entry(entry_text, llm_client):
    """使用 LLM 生成文章摘要"""
    prompt = f"请为以下文章生成简短摘要（50字以内）：\n\n{entry_text[:1000]}"
    summary = llm_client.generate(prompt)
    return summary
```

### 定时监控任务

```python
import schedule
import time

def daily_rss_check():
    """每日 RSS 检查"""
    feeds = ['https://example.com/feed.xml']
    for feed_url in feeds:
        articles = fetch_rss_with_summary(feed_url)
        # 处理或推送新文章

def schedule_monitoring():
    """设置定时任务"""
    schedule.every().day.at("09:00").do(daily_rss_check)
    while True:
        schedule.run_pending()
        time.sleep(60)
```
