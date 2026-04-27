# RSS Reader Skill

基于 Skill Seekers 理念实现的 RSS/Atom feed 阅读器 Skill。

## 安装

```bash
pip install feedparser beautifulsoup4 lxml
```

## 使用方法

### 1. 作为 kimi Skill 使用

本 Skill 已安装在 `~/.kimi/skills/rss-reader/`，可直接在 kimi 对话中使用：

```
用户: 使用 rss-reader skill 抓取 https://example.com/feed.xml
kimi: [执行 RSS 抓取并输出结果]
```

### 2. 命令行使用

```bash
python rss_scraper.py https://example.com/feed.xml --name my-skill --max 10
```

### 3. Python API 使用

```python
from rss_scraper import RSSScraper

scraper = RSSScraper(output_dir="output")
result = scraper.scrape(
    feed_url="https://example.com/feed.xml",
    name="my-skill",
    max_entries=10
)
```

## 输出结构

```
output/
└── my-skill/
    ├── feed_data.json      # 原始数据
    └── SKILL.md            # 生成的 Skill 文档
```

## 功能特性

- ✅ RSS/Atom feed 解析
- ✅ HTML 内容清理
- ✅ 自动生成 Skill Markdown
- ✅ JSON 数据导出
- ✅ 可配置的条目数量
- ✅ 错误处理和日志

## 与 Skill Seekers 的关系

本 Skill 是 Skill Seekers 的简化实现：
- 保留了核心的 RSS 抓取功能
- 移除了复杂的依赖和 Python 3.10+ 特性
- 兼容 Python 3.8+
- 可在 Windows/macOS/Linux 运行
