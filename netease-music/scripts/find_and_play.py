#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查找并播放歌曲"""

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

def main():
    session = load_session()
    
    # 搜索周杰伦的歌
    print("搜索周杰伦的歌曲...\n")
    r = session.get(f"{API_BASE}/search", 
                    params={"keywords": "周杰伦", "limit": 100, "type": 1},
                    timeout=10)
    data = r.json()
    songs = data.get("result", {}).get("songs", [])
    
    # 找歌名包含牛仔的
    target = None
    for song in songs:
        name = song["name"]
        if "牛仔" in name:
            artists = [a["name"] for a in song["artists"]]
            if "周杰伦" in artists:
                target = song
                break
    
    if target:
        print(f"✅ 找到原唱: {target['name']}")
        print(f"🎤 歌手: {[a['name'] for a in target['artists']]}")
        print(f"🆔 ID: {target['id']}\n")
        
        # 获取播放链接
        song_id = target["id"]
        name = target["name"]
        artists = "/".join([a["name"] for a in target["artists"]])
        
        r = session.get(f"{API_BASE}/song/url",
                        params={"id": song_id, "br": 999000},
                        timeout=10)
        url_data = r.json()
        song_url = url_data.get("data", [{}])[0].get("url")
        
        if song_url:
            print(f"🎵 正在播放: {name} - {artists}")
            
            # 生成播放列表
            m3u_content = f"#EXTM3U\n#EXTINF:-1,{artists} - {name}\n{song_url}\n"
            m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), "cowboy_busy.m3u")
            
            with open(m3u_file, 'w', encoding='utf-8') as f:
                f.write(m3u_content)
            
            os.startfile(m3u_file)
        else:
            print("❌ 无法获取播放链接")
    else:
        print("❌ 未找到周杰伦原唱的《牛仔很忙》")
        print("可能是版权原因，原唱版本暂不可用")

if __name__ == "__main__":
    main()
