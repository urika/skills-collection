#!/usr/bin/env python3
"""
RSS Scraper - 从 RSS/Atom feed 抓取内容
基于 Skill Seekers 理念简化实现
"""

import feedparser
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from bs4 import BeautifulSoup


class RSSScraper:
    """RSS 抓取器"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def scrape(self, feed_url: str, name: str, max_entries: int = 10) -> Dict:
        """
        抓取 RSS feed
        
        Args:
            feed_url: RSS feed URL
            name: Skill 名称
            max_entries: 最大条目数
        
        Returns:
            抓取结果字典
        """
        print(f"[RSS] 正在抓取: {feed_url}")
        feed = feedparser.parse(feed_url)
        
        if feed.bozo:
            print(f"⚠️ 警告: Feed 解析异常 - {feed.bozo_exception}")
        
        # 提取 feed 信息
        feed_info = {
            'title': feed.feed.get('title', 'Unknown'),
            'link': feed.feed.get('link', ''),
            'description': feed.feed.get('description', ''),
            'language': feed.feed.get('language', 'zh'),
            'last_build_date': feed.feed.get('lastBuildDate', ''),
        }
        
        # 提取条目
        entries = []
        for entry in feed.entries[:max_entries]:
            # 清理 HTML
            summary = entry.get('summary', entry.get('description', ''))
            soup = BeautifulSoup(summary, 'html.parser')
            clean_text = soup.get_text()
            
            entries.append({
                'title': entry.get('title', ''),
                'link': entry.get('link', ''),
                'published': entry.get('published', ''),
                'summary': clean_text[:500],
                'author': entry.get('author', ''),
                'tags': [tag.term for tag in entry.get('tags', [])]
            })
        
        result = {
            'feed_info': feed_info,
            'entries': entries,
            'total': len(feed.entries),
            'scraped_at': datetime.now().isoformat(),
            'source_url': feed_url
        }
        
        # 保存结果
        self._save_result(name, result)
        
        print(f"[OK] 成功抓取 {len(entries)} 条内容")
        print(f"[SAVE] 保存至: {self.output_dir}/{name}/")
        
        return result
    
    def _save_result(self, name: str, result: Dict):
        """保存抓取结果"""
        skill_dir = os.path.join(self.output_dir, name)
        os.makedirs(skill_dir, exist_ok=True)
        
        # 保存 JSON
        json_path = os.path.join(skill_dir, 'feed_data.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        # 生成 Markdown
        md_path = os.path.join(skill_dir, 'SKILL.md')
        self._generate_skill_md(name, result, md_path)
    
    def _generate_skill_md(self, name: str, result: Dict, output_path: str):
        """生成 Skill Markdown 文件"""
        feed_info = result['feed_info']
        entries = result['entries']
        
        md_content = f"""---
name: {name}
description: |
  从 {feed_info['title']} 生成的 RSS Skill
  包含 {len(entries)} 篇文章，涵盖最新动态和资讯
  
  触发词：阅读{name}、获取最新文章、{name}动态
---

# {feed_info['title']}

> 来源: {feed_info['link']}  
> 抓取时间: {result['scraped_at']}  
> 文章数量: {len(entries)}

## 简介

{feed_info['description']}

## 最新文章

"""
        
        for i, entry in enumerate(entries, 1):
            md_content += f"""### {i}. {entry['title']}

- **发布日期**: {entry['published']}
- **作者**: {entry['author'] or '未知'}
- **原文链接**: {entry['link']}

**摘要**:  
{entry['summary'][:300]}...

---

"""
        
        md_content += """## 使用方法

```python
import feedparser

# 重新抓取最新内容
feed = feedparser.parse('{source_url}')
for entry in feed.entries[:5]:
    print(entry.title)
    print(entry.link)
```

## 注意事项

- 本 Skill 基于 RSS feed 自动生成
- 内容版权归原作者所有
- 建议定期更新以获取最新内容
""".format(source_url=result['source_url'])
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='RSS Scraper')
    parser.add_argument('feed_url', help='RSS feed URL')
    parser.add_argument('--name', '-n', required=True, help='Output skill name')
    parser.add_argument('--max', '-m', type=int, default=10, help='Max entries to fetch')
    parser.add_argument('--output', '-o', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    scraper = RSSScraper(output_dir=args.output)
    scraper.scrape(args.feed_url, args.name, args.max)


if __name__ == '__main__':
    main()
