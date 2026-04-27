#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小宇宙播客助手
支持：获取小宇宙播客 RSS、热门榜单、搜索播客
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import requests
import json
import os

# 小宇宙 API
XIAOYUZHOU_API = "https://www.xiaoyuzhoufm.com/api"

def get_podcast_rss(podcast_id):
    """
    获取小宇宙播客的 RSS 地址
    
    小宇宙播客页面 URL 格式: https://www.xiaoyuzhoufm.com/podcast/<id>
    通过页面解析获取 RSS
    """
    url = f"https://www.xiaoyuzhoufm.com/podcast/{podcast_id}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        # 从小宇宙页面中提取 RSS 链接
        # 小宇宙通常会在页面中嵌入 RSS 链接
        import re
        
        # 查找 RSS feed
        rss_match = re.search(r'https://[^"\s<>]+\.xiaoyuzhoufm\.com/[^"\s<>]+\.xml', response.text)
        if rss_match:
            return rss_match.group(0)
        
        # 或者查找其他 RSS 格式
        rss_match = re.search(r'https://[^"\s<>]+rss[^"\s<>]*\.xml', response.text, re.IGNORECASE)
        if rss_match:
            return rss_match.group(0)
            
        return None
        
    except Exception as e:
        print(f"获取失败: {e}")
        return None

def search_xiaoyuzhou(keyword):
    """搜索小宇宙播客"""
    print(f"\n🔍 在小宇宙搜索: {keyword}\n")
    
    # 小宇宙搜索 API
    search_url = f"https://www.xiaoyuzhoufm.com/api/search?q={keyword}&type=podcast"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0',
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=30)
        data = response.json()
        
        if 'data' in data and 'podcasts' in data['data']:
            podcasts = data['data']['podcasts']
            
            print(f"找到 {len(podcasts)} 个播客:\n")
            print("=" * 70)
            
            for i, podcast in enumerate(podcasts[:10], 1):
                title = podcast.get('title', '未知')
                author = podcast.get('author', '未知')
                desc = podcast.get('description', '')[:80]
                podcast_id = podcast.get('id', '')
                episodes = podcast.get('episodeCount', 0)
                
                print(f"{i}. {title}")
                print(f"   主播: {author}")
                print(f"   节目: {episodes} 期")
                if desc:
                    print(f"   简介: {desc}...")
                print(f"   ID: {podcast_id}")
                print()
            
            print("=" * 70)
            return podcasts
        else:
            print("未找到结果")
            return []
            
    except Exception as e:
        print(f"搜索失败: {e}")
        return []

def get_popular_podcasts():
    """获取小宇宙热门播客"""
    print("\n🔥 小宇宙热门播客\n")
    
    # 一些热门播客的固定 RSS（这些通常比较稳定）
    popular_podcasts = [
        {
            "name": "忽左忽右",
            "author": "JustPod",
            "rss": "https://feeds.fireside.fm/left-right/rss",
            "desc": "文化类播客，讨论历史、政治、文化"
        },
        {
            "name": "随机波动",
            "author": "随机波动",
            "rss": "https://anchor.fm/s/2d7e17f8/podcast/rss",
            "desc": "泛文化类播客，三位女性主播"
        },
        {
            "name": "文化有限",
            "author": "超哥 / 星光 / 大壹",
            "rss": "https://anchor.fm/s/3a0c7e10/podcast/rss",
            "desc": "读书类播客，分享书籍和阅读体验"
        },
        {
            "name": "八分",
            "author": "梁文道",
            "rss": "https://api.vistopia.com.cn/rss/program/4",
            "desc": "梁文道的播客，谈论文化、社会话题"
        },
        {
            "name": "声东击西",
            "author": "徐涛",
            "rss": "https://feeds.fireside.fm/xishuo/rss",
            "desc": "科技与文化类播客"
        },
        {
            "name": "忽左忽右·裸猿",
            "author": "JustPod",
            "rss": "https://feeds.fireside.fm/luoyuan/rss",
            "desc": "忽左忽右的姐妹播客"
        },
        {
            "name": "展开讲讲",
            "author": "洞姐 / 康堤 / 王老师",
            "rss": "https://feeds.fireside.fm/zhankai/rss",
            "desc": "影视文化类播客"
        },
        {
            "name": "日谈公园",
            "author": "李志明 / 冯广健",
            "rss": "https://www.xiaoyuzhoufm.com/podcast/rss/5e285318418a84a0461fd930",
            "desc": "脱口秀类播客，谈天说地"
        },
        {
            "name": "故事FM",
            "author": "寇爱哲",
            "rss": "https://storyfm.cn/feed/episodes",
            "desc": "讲述普通人的真实故事"
        },
        {
            "name": "看理想电台",
            "author": "看理想",
            "rss": "https://kanlixiang.lenovo.com/rss/kanlixiang",
            "desc": "看理想出品，文化艺术类"
        }
    ]
    
    print("=" * 70)
    for i, p in enumerate(popular_podcasts, 1):
        print(f"{i}. {p['name']}")
        print(f"   主播: {p['author']}")
        print(f"   简介: {p['desc']}")
        print(f"   RSS: {p['rss']}")
        print()
    print("=" * 70)
    
    return popular_podcasts

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="小宇宙播客助手")
    subparsers = parser.add_subparsers(dest='command')
    
    # search 命令
    sub = subparsers.add_parser('search', help='搜索小宇宙播客')
    sub.add_argument('keyword', help='搜索关键词')
    
    # popular 命令
    subparsers.add_parser('popular', help='热门播客推荐')
    
    # rss 命令
    sub = subparsers.add_parser('rss', help='获取播客 RSS')
    sub.add_argument('podcast_id', help='小宇宙播客 ID')
    
    args = parser.parse_args()
    
    if args.command == 'search':
        podcasts = search_xiaoyuzhou(args.keyword)
        
        if podcasts:
            choice = input("\n输入序号订阅播客 (0 取消): ").strip()
            if choice != "0" and choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(podcasts):
                    podcast = podcasts[idx]
                    pid = podcast.get('id', '')
                    name = podcast.get('title', '')
                    
                    print(f"\n正在获取 {name} 的 RSS...")
                    rss = get_podcast_rss(pid)
                    
                    if rss:
                        print(f"✅ RSS: {rss}")
                        
                        # 调用主程序订阅
                        subscribe = input("是否订阅此播客? (y/n): ").strip().lower()
                        if subscribe == 'y':
                            skill_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                            podcast_py = os.path.join(skill_dir, 'scripts', 'podcast.py')
                            os.system(f'python "{podcast_py}" subscribe {rss} "{name}"')
                    else:
                        print("❌ 无法获取 RSS，该播客可能没有公开 RSS")
    
    elif args.command == 'popular':
        podcasts = get_popular_podcasts()
        
        choice = input("\n输入序号订阅播客 (0 取消): ").strip()
        if choice != "0" and choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(podcasts):
                p = podcasts[idx]
                skill_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                podcast_py = os.path.join(skill_dir, 'scripts', 'podcast.py')
                os.system(f'python "{podcast_py}" subscribe {p["rss"]} "{p["name"]}"')
    
    elif args.command == 'rss':
        rss = get_podcast_rss(args.podcast_id)
        if rss:
            print(f"\n✅ RSS 地址: {rss}")
        else:
            print("\n❌ 无法获取 RSS")
    
    else:
        parser.print_help()
        print("\n" + "=" * 70)
        print("💡 快速开始:")
        print("=" * 70)
        print("1. 查看热门播客:")
        print("   python xiaoyuzhou.py popular")
        print("\n2. 搜索播客:")
        print("   python xiaoyuzhou.py search 忽左忽右")

if __name__ == "__main__":
    main()
