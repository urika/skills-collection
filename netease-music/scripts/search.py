#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""搜索并播放歌曲"""

import requests
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

API_BASE = "http://localhost:3000"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COOKIE_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "cookies.json")

def load_session():
    session = requests.Session()
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
            for k, v in cookies.items():
                session.cookies.set(k, v)
    return session

def search_and_play(keyword, limit=10):
    session = load_session()
    
    print(f"\n🔍 搜索: {keyword}\n")
    
    # 搜索歌曲
    r = session.get(f"{API_BASE}/search",
                    params={"keywords": keyword, "limit": limit, "type": 1},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 搜索失败")
        return
    
    songs = data.get("result", {}).get("songs", [])
    if not songs:
        print("❌ 未找到歌曲")
        return
    
    # 显示结果
    print("搜索结果:")
    print("-" * 70)
    for i, song in enumerate(songs, 1):
        name = song['name']
        artists = "/".join([a['name'] for a in song['artists']])
        fee = song.get('fee', 0)
        
        tag = ""
        if fee == 1:
            tag = " [VIP]"
        elif fee == 4:
            tag = " [付费]"
        
        print(f"{i:2}. {name}{tag}")
        print(f"    {artists}")
    print("-" * 70)
    
    # 选择播放
    choice = input("\n请输入序号播放 (0 取消, a 全部): ").strip()
    
    if choice == "0":
        return
    
    # 获取选择
    if choice.lower() == "a":
        selected = songs[:5]  # 最多播放前5首
    else:
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(songs):
                selected = [songs[idx]]
            else:
                print("❌ 无效序号")
                return
        except ValueError:
            print("❌ 请输入数字")
            return
    
    # 播放
    print(f"\n🎵 准备播放 {len(selected)} 首歌曲...\n")
    
    m3u_content = "#EXTM3U\n"
    
    for song in selected:
        song_id = song['id']
        name = song['name']
        artists = "/".join([a['name'] for a in song['artists']])
        
        r = session.get(f"{API_BASE}/song/url",
                        params={"id": song_id, "br": 999000},
                        timeout=10)
        url_data = r.json()
        song_url = url_data.get("data", [{}])[0].get("url")
        
        if song_url:
            print(f"✅ {name} - {artists}")
            m3u_content += f"#EXTINF:-1,{artists} - {name}\n"
            m3u_content += f"{song_url}\n"
        else:
            print(f"❌ {name} - 无法获取链接")
    
    # 保存并播放
    if len(m3u_content) > 10:
        m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), "search_result.m3u")
        with open(m3u_file, 'w', encoding='utf-8') as f:
            f.write(m3u_content)
        
        print(f"\n💾 播放列表已保存")
        os.startfile(m3u_file)

def main():
    if len(sys.argv) < 2:
        print("用法: python search.py \"关键词\" [数量]")
        print('示例: python search.py "周杰伦 晴天"')
        sys.exit(1)
    
    keyword = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    search_and_play(keyword, limit)

if __name__ == "__main__":
    main()
