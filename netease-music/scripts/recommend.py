#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""获取并播放每日推荐歌曲"""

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

def get_recommend():
    session = load_session()
    
    print("\n🎵 获取每日推荐...\n")
    
    r = session.get(f"{API_BASE}/recommend/songs", timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取失败，可能需要登录")
        return
    
    songs = data.get("data", {}).get("dailySongs", [])
    
    print(f"✅ 今日推荐 ({len(songs)} 首)\n")
    print("-" * 70)
    
    for i, song in enumerate(songs[:15], 1):
        name = song.get('name', '未知')
        artists = "/".join([a.get('name', '') for a in song.get('artists', [])])
        reason = song.get('reason', '')
        
        reason_tag = f" [{reason}]" if reason else ""
        print(f"{i:2}. {name} - {artists}{reason_tag}")
    
    if len(songs) > 15:
        print(f"   ... 还有 {len(songs)-15} 首")
    print("-" * 70)
    
    # 选择播放
    choice = input("\n请输入序号播放 (0 取消, a 全部前10首): ").strip()
    
    if choice == "0":
        return
    
    if choice.lower() == "a":
        selected = songs[:10]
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
    print(f"\n🎧 准备播放 {len(selected)} 首...\n")
    
    m3u_content = "#EXTM3U\n#PLAYLIST:每日推荐\n"
    
    for song in selected:
        song_id = song.get('id')
        name = song.get('name', '未知')
        artists = "/".join([a.get('name', '') for a in song.get('artists', [])])
        
        r = session.get(f"{API_BASE}/song/url",
                        params={"id": song_id, "br": 999000},
                        timeout=10)
        url_data = r.json()
        song_url = url_data.get("data", [{}])[0].get("url")
        
        if song_url:
            print(f"✅ {name}")
            m3u_content += f"#EXTINF:-1,{artists} - {name}\n"
            m3u_content += f"{song_url}\n"
        else:
            print(f"❌ {name}")
    
    if len(m3u_content) > 50:
        m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), "daily_recommend.m3u")
        with open(m3u_file, 'w', encoding='utf-8') as f:
            f.write(m3u_content)
        print(f"\n💾 已保存播放列表")
        os.startfile(m3u_file)

def main():
    get_recommend()

if __name__ == "__main__":
    main()
