#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""直接播放指定歌曲"""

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

def play_song(song_name, artist=""):
    session = load_session()
    
    keyword = f"{artist} {song_name}" if artist else song_name
    print(f"\n🔍 搜索: {keyword}\n")
    
    # 搜索
    r = session.get(f"{API_BASE}/search",
                    params={"keywords": keyword, "limit": 20, "type": 1},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 搜索失败")
        return
    
    songs = data.get("result", {}).get("songs", [])
    if not songs:
        print("❌ 未找到歌曲")
        return
    
    # 找到匹配的歌曲
    target = None
    for song in songs:
        name = song['name']
        artists = [a['name'] for a in song['artists']]
        
        # 匹配歌名和歌手
        if song_name.lower() in name.lower():
            if not artist or any(artist.lower() in a.lower() for a in artists):
                target = song
                break
    
    # 如果没找到精确匹配，用第一个
    if not target:
        target = songs[0]
    
    # 播放
    song_id = target['id']
    name = target['name']
    artists = "/".join([a['name'] for a in target['artists']])
    
    print(f"🎵 正在播放: {name}")
    print(f"🎤 歌手: {artists}\n")
    
    # 获取链接
    r = session.get(f"{API_BASE}/song/url",
                    params={"id": song_id, "br": 999000},
                    timeout=10)
    url_data = r.json()
    song_url = url_data.get("data", [{}])[0].get("url")
    
    if not song_url:
        print("❌ 无法获取播放链接（可能需要 VIP）")
        return
    
    # 生成播放列表
    m3u_content = f"#EXTM3U\n#EXTINF:-1,{artists} - {name}\n{song_url}\n"
    m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), "current_song.m3u")
    
    with open(m3u_file, 'w', encoding='utf-8') as f:
        f.write(m3u_content)
    
    print("✅ 开始播放...")
    os.startfile(m3u_file)

def main():
    if len(sys.argv) < 2:
        print("用法: python play_song.py \"歌曲名\" [歌手]")
        print('示例: python play_song.py "牛仔很忙" "周杰伦"')
        sys.exit(1)
    
    song_name = sys.argv[1]
    artist = sys.argv[2] if len(sys.argv) > 2 else ""
    
    play_song(song_name, artist)

if __name__ == "__main__":
    main()
