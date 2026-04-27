#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

"""
RSS 播客播放器 - 支持任何 RSS 源的播客

用法:
    python podcast.py subscribe <RSS_URL> [名称]     # 订阅播客
    python podcast.py play <名称或URL> [选项]         # 播放播客
    python podcast.py list                           # 列出播客
    python podcast.py episodes <名称>                # 列出节目
    python podcast.py remove <名称>                  # 取消订阅
"""

import os
import sys
import json
import argparse
from datetime import datetime
import requests
import xml.etree.ElementTree as ET

# 配置文件路径
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
PODCASTS_FILE = os.path.join(SKILL_DIR, "podcasts.json")
PLAYLISTS_DIR = os.path.join(SKILL_DIR, "playlists")

# 确保播放列表目录存在
os.makedirs(PLAYLISTS_DIR, exist_ok=True)


def load_podcasts():
    """加载播客订阅列表"""
    if os.path.exists(PODCASTS_FILE):
        try:
            with open(PODCASTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_podcasts(podcasts):
    """保存播客订阅列表"""
    with open(PODCASTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(podcasts, f, ensure_ascii=False, indent=2)


def parse_rss(rss_url):
    """
    解析 RSS 播客源
    
    Args:
        rss_url: RSS 订阅地址
        
    Returns:
        dict: 包含播客信息和节目列表的字典
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print(f"  正在获取 RSS...")
        response = requests.get(rss_url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # 解析 XML
        root = ET.fromstring(response.content)
        
        # 处理命名空间
        ns = {
            'itunes': 'http://www.itunes.com/dtds/podcast-1.0.dtd',
            'content': 'http://purl.org/rss/1.0/modules/content/'
        }
        
        # 获取 channel
        channel = root.find('channel')
        if channel is None:
            print("  ❌ RSS 格式错误: 未找到 channel 节点")
            return None
        
        # 提取播客信息
        podcast_info = {
            'title': channel.findtext('title', '未知播客'),
            'description': channel.findtext('description', ''),
            'author': channel.findtext('itunes:author', '', ns),
            'link': channel.findtext('link', ''),
            'rss_url': rss_url,
            'language': channel.findtext('language', 'zh-cn'),
            'categories': [],
            'episodes': []
        }
        
        # 提取分类
        for cat in channel.findall('itunes:category', ns):
            cat_name = cat.get('text', '')
            if cat_name:
                podcast_info['categories'].append(cat_name)
        
        # 提取节目列表
        for item in channel.findall('item'):
            episode = {
                'title': item.findtext('title', '未知节目'),
                'description': item.findtext('description', '')[:200],
                'pub_date': item.findtext('pubDate', ''),
                'duration': item.findtext('itunes:duration', '', ns),
                'guid': item.findtext('guid', ''),
            }
            
            # 获取音频链接
            enclosure = item.find('enclosure')
            if enclosure is not None:
                episode['audio_url'] = enclosure.get('url', '')
                episode['audio_type'] = enclosure.get('type', 'audio/mpeg')
                episode['audio_size'] = enclosure.get('length', '')
            else:
                # 有些播客使用 content:encoded
                episode['audio_url'] = ''
            
            podcast_info['episodes'].append(episode)
        
        return podcast_info
        
    except requests.RequestException as e:
        print(f"  ❌ 网络错误: {e}")
        return None
    except ET.ParseError as e:
        print(f"  ❌ RSS 解析错误: {e}")
        return None
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        return None


def subscribe(rss_url, name=None):
    """订阅播客"""
    print(f"\n📻 订阅播客")
    print(f"   RSS: {rss_url}")
    if name:
        print(f"   名称: {name}")
    
    # 解析 RSS
    podcast = parse_rss(rss_url)
    if not podcast:
        print("\n❌ 订阅失败: 无法解析 RSS")
        return False
    
    # 确定播客名称
    podcast_name = name or podcast['title']
    
    # 加载现有订阅
    podcasts = load_podcasts()
    
    # 添加新订阅
    podcasts[podcast_name] = {
        'rss_url': rss_url,
        'title': podcast['title'],
        'author': podcast['author'],
        'description': podcast['description'][:150] if podcast['description'] else '',
        'categories': podcast['categories'],
        'episode_count': len(podcast['episodes']),
        'subscribed_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    # 保存
    save_podcasts(podcasts)
    
    print(f"\n✅ 订阅成功: {podcast_name}")
    print(f"   标题: {podcast['title']}")
    print(f"   作者: {podcast['author']}")
    print(f"   节目数: {len(podcast['episodes'])}")
    if podcast['categories']:
        print(f"   分类: {', '.join(podcast['categories'])}")
    
    return True


def remove_podcast(name):
    """取消订阅播客"""
    podcasts = load_podcasts()
    
    if name not in podcasts:
        print(f"\n❌ 未找到播客: {name}")
        print("   使用 'list' 命令查看已订阅播客")
        return False
    
    del podcasts[name]
    save_podcasts(podcasts)
    
    print(f"\n✅ 已取消订阅: {name}")
    return True


def list_podcasts():
    """列出所有已订阅的播客"""
    podcasts = load_podcasts()
    
    if not podcasts:
        print("\n📭 还没有订阅任何播客")
        print("\n使用以下命令订阅:")
        print("  python podcast.py subscribe <RSS_URL> [名称]")
        print("\n示例:")
        print('  python podcast.py subscribe https://feeds.simplecast.com/54nAGcIl "The Daily"')
        return
    
    print(f"\n📻 已订阅播客 ({len(podcasts)} 个)")
    print("=" * 70)
    
    for i, (name, info) in enumerate(podcasts.items(), 1):
        print(f"\n{i}. {name}")
        print(f"   标题: {info.get('title', '未知')}")
        print(f"   作者: {info.get('author', '未知')}")
        print(f"   节目: {info.get('episode_count', 0)} 期")
        
        if info.get('categories'):
            print(f"   分类: {', '.join(info['categories'][:3])}")
        
        if info.get('description'):
            desc = info['description'][:80]
            print(f"   简介: {desc}...")
    
    print("\n" + "=" * 70)


def list_episodes(name):
    """列出播客的所有节目"""
    podcasts = load_podcasts()
    
    if name not in podcasts:
        print(f"\n❌ 未找到播客: {name}")
        return
    
    info = podcasts[name]
    rss_url = info['rss_url']
    
    print(f"\n🎵 {name} - 节目列表")
    print("=" * 70)
    print(f"正在获取最新节目...\n")
    
    # 重新解析 RSS 获取最新节目
    podcast = parse_rss(rss_url)
    if not podcast:
        print("❌ 无法获取节目列表")
        return
    
    episodes = podcast['episodes']
    
    if not episodes:
        print("📭 该播客暂无节目")
        return
    
    print(f"共 {len(episodes)} 期节目\n")
    
    # 显示前20期
    for i, ep in enumerate(episodes[:20], 1):
        title = ep['title']
        duration = ep.get('duration', '未知')
        pub_date = ep.get('pub_date', '')
        
        # 简化日期显示
        if pub_date:
            try:
                # 尝试解析常见日期格式
                pub_date = pub_date.split(',')[1].split('+')[0].strip() if ',' in pub_date else pub_date[:16]
            except:
                pub_date = pub_date[:16]
        
        print(f"{i:2}. {title}")
        if duration:
            print(f"    时长: {duration}")
        if pub_date:
            print(f"    日期: {pub_date}")
    
    if len(episodes) > 20:
        print(f"\n... 还有 {len(episodes) - 20} 期")
    
    print("\n" + "=" * 70)


def play_episode(podcast_name, episode_num=1):
    """播放指定播客的节目"""
    podcasts = load_podcasts()
    
    # 检查是否是已订阅的播客
    if podcast_name in podcasts:
        info = podcasts[podcast_name]
        rss_url = info['rss_url']
    elif podcast_name.startswith('http'):
        # 直接传入 RSS URL
        rss_url = podcast_name
        podcast_name = "直接播放"
    else:
        print(f"\n❌ 未找到播客: {podcast_name}")
        print("   使用 'list' 查看已订阅播客，或直接输入 RSS URL")
        return
    
    print(f"\n🎧 正在获取播客...")
    print(f"   来源: {podcast_name}")
    
    # 解析 RSS
    podcast = parse_rss(rss_url)
    if not podcast:
        print("\n❌ 无法获取播客内容")
        return
    
    episodes = podcast['episodes']
    
    if not episodes:
        print("\n📭 该播客暂无节目")
        return
    
    # 验证期数
    if episode_num < 1 or episode_num > len(episodes):
        print(f"\n❌ 期数无效: {episode_num}")
        print(f"   该播客共有 {len(episodes)} 期节目")
        return
    
    # 获取指定节目
    episode = episodes[episode_num - 1]
    audio_url = episode.get('audio_url', '')
    
    if not audio_url:
        print("\n❌ 该节目没有音频链接")
        return
    
    # 显示节目信息
    print(f"\n✅ 正在播放")
    print("=" * 70)
    print(f"📻 播客: {podcast['title']}")
    print(f"🎵 节目: {episode['title']}")
    
    if episode.get('duration'):
        print(f"⏱️  时长: {episode['duration']}")
    
    if episode.get('pub_date'):
        print(f"📅 发布: {episode['pub_date']}")
    
    print("=" * 70)
    
    # 创建播放列表文件
    m3u_content = f"#EXTM3U\n"
    m3u_content += f"#PLAYLIST:{podcast['title']}\n"
    m3u_content += f"#EXTINF:-1,{episode['title']}\n"
    m3u_content += f"{audio_url}\n"
    
    # 保存播放列表
    safe_name = "".join([c for c in podcast['title'] if c.isalnum() or c in (' ', '-', '_')]).strip()[:30]
    m3u_file = os.path.join(PLAYLISTS_DIR, f"{safe_name}_{episode_num}.m3u")
    
    with open(m3u_file, 'w', encoding='utf-8') as f:
        f.write(m3u_content)
    
    # 使用系统默认播放器打开
    try:
        os.startfile(m3u_file)
        print(f"\n▶️  播放器已启动")
    except Exception as e:
        print(f"\n⚠️  无法启动播放器: {e}")
        print(f"   播放列表已保存: {m3u_file}")


def play_rss_directly(rss_url):
    """直接播放 RSS，不保存订阅"""
    print(f"\n📻 直接播放 RSS")
    print(f"   URL: {rss_url}")
    
    podcast = parse_rss(rss_url)
    if not podcast:
        print("\n❌ 无法解析该 RSS")
        return
    
    print(f"\n✅ 播客: {podcast['title']}")
    print(f"   作者: {podcast['author']}")
    print(f"   节目: {len(podcast['episodes'])} 期")
    
    if not podcast['episodes']:
        print("\n📭 没有节目可播放")
        return
    
    # 显示最新5期
    print(f"\n📋 最新节目:")
    print("-" * 70)
    for i, ep in enumerate(podcast['episodes'][:5], 1):
        title = ep['title']
        duration = ep.get('duration', '')
        print(f"{i}. {title}")
        if duration:
            print(f"   时长: {duration}")
    print("-" * 70)
    
    # 播放最新一期
    episode = podcast['episodes'][0]
    audio_url = episode.get('audio_url', '')
    
    if audio_url:
        print(f"\n🎵 正在播放最新一期...")
        
        # 创建播放列表
        m3u_content = f"#EXTM3U\n"
        m3u_content += f"#EXTINF:-1,{podcast['title']} - {episode['title']}\n"
        m3u_content += f"{audio_url}\n"
        
        m3u_file = os.path.join(PLAYLISTS_DIR, "temp_playlist.m3u")
        with open(m3u_file, 'w', encoding='utf-8') as f:
            f.write(m3u_content)
        
        os.startfile(m3u_file)
        print(f"✅ 播放器已启动")
    else:
        print("\n❌ 无法获取音频链接")


def main():
    parser = argparse.ArgumentParser(
        description="RSS 播客播放器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 订阅播客
  python podcast.py subscribe https://feeds.simplecast.com/54nAGcIl "The Daily"
  
  # 播放最新一期
  python podcast.py play "The Daily"
  
  # 播放第5期
  python podcast.py play "The Daily" -e 5
  
  # 查看节目列表
  python podcast.py episodes "The Daily"
  
  # 直接播放 RSS（不订阅）
  python podcast.py play https://feeds.simplecast.com/54nAGcIl
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # subscribe 命令
    sub = subparsers.add_parser('subscribe', help='订阅播客')
    sub.add_argument('rss_url', help='RSS 订阅地址')
    sub.add_argument('name', nargs='?', help='自定义名称（可选）')
    
    # remove 命令
    sub = subparsers.add_parser('remove', help='取消订阅')
    sub.add_argument('name', help='播客名称')
    
    # list 命令
    subparsers.add_parser('list', help='列出已订阅的播客')
    
    # episodes 命令
    sub = subparsers.add_parser('episodes', help='列出播客的所有节目')
    sub.add_argument('name', help='播客名称')
    
    # play 命令
    sub = subparsers.add_parser('play', help='播放播客节目')
    sub.add_argument('name', help='播客名称或 RSS URL')
    sub.add_argument('--episode', '-e', type=int, default=1, 
                     help='播放第几期（默认最新）')
    
    args = parser.parse_args()
    
    if args.command == 'subscribe':
        subscribe(args.rss_url, args.name)
    
    elif args.command == 'remove':
        remove_podcast(args.name)
    
    elif args.command == 'list':
        list_podcasts()
    
    elif args.command == 'episodes':
        list_episodes(args.name)
    
    elif args.command == 'play':
        # 判断是名称还是 URL
        if args.name.startswith('http://') or args.name.startswith('https://'):
            play_rss_directly(args.name)
        else:
            play_episode(args.name, args.episode)
    
    else:
        parser.print_help()
        print("\n" + "=" * 70)
        print("💡 快速开始:")
        print("=" * 70)
        print("1. 订阅一个播客:")
        print('   python podcast.py subscribe https://feeds.simplecast.com/54nAGcIl "The Daily"')
        print("\n2. 播放最新一期:")
        print('   python podcast.py play "The Daily"')
        print("\n3. 查看所有播客:")
        print('   python podcast.py list')


if __name__ == "__main__":
    main()
