#!/usr/bin/env python3
"""
RSS Reader 使用示例
"""

from rss_scraper import RSSScraper

# 示例 1: 抓取技术博客 RSS
def example_tech_blog():
    scraper = RSSScraper(output_dir="output")
    
    # 抓取阮一峰博客
    result = scraper.scrape(
        feed_url="https://www.ruanyifeng.com/blog/atom.xml",
        name="ruanyifeng-blog",
        max_entries=5
    )
    
    print("\n📰 最新文章:")
    for entry in result['entries']:
        print(f"  - {entry['title']}")


# 示例 2: 抓取央行政策动态
def example_pbc_policy():
    scraper = RSSScraper(output_dir="output")
    
    # 注意：实际使用时请替换为真实的 RSS URL
    result = scraper.scrape(
        feed_url="https://www.pbc.gov.cn/rss.xml",  # 示例 URL
        name="pbc-policy",
        max_entries=10
    )
    
    print("\n🏦 央行最新动态:")
    for entry in result['entries']:
        print(f"  - {entry['title']} ({entry['published']})")


# 示例 3: 批量抓取多个源
def example_batch_fetch():
    feeds = {
        'tech-news': 'https://hnrss.org/frontpage',
        'finance-news': 'https://finance.example.com/rss',  # 替换为真实 URL
    }
    
    scraper = RSSScraper(output_dir="output")
    
    for name, url in feeds.items():
        try:
            print(f"\n📡 正在抓取: {name}")
            scraper.scrape(url, name, max_entries=5)
        except Exception as e:
            print(f"❌ 抓取失败: {e}")


if __name__ == '__main__':
    print("=" * 50)
    print("RSS Reader Skill - 使用示例")
    print("=" * 50)
    
    # 运行示例
    example_tech_blog()
    
    print("\n✅ 示例运行完成!")
    print("📁 输出文件位于: output/")
