#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""播放歌单"""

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

def play_playlist(playlist_id, loop=False):
    session = load_session()
    
    print(f"\n🎵 获取歌单 {playlist_id}...\n")
    
    # 获取歌单
    r = session.get(f"{API_BASE}/playlist/detail",
                    params={"id": playlist_id},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取歌单失败")
        return
    
    playlist = data.get("playlist", {})
    tracks = playlist.get("tracks", [])
    name = playlist.get("name", "未知歌单")
    
    print(f"✅ 歌单: {name}")
    print(f"🎸 共 {len(tracks)} 首\n")
    
    if not tracks:
        print("❌ 歌单为空")
        return
    
    # 显示前10首
    print("歌曲预览:")
    print("-" * 60)
    for i, song in enumerate(tracks[:10], 1):
        song_name = song.get('name', '未知')
        artists = "/".join([a.get('name', '') for a in song.get('ar', [])])
        print(f"{i:2}. {song_name} - {artists}")
    if len(tracks) > 10:
        print(f"   ... 还有 {len(tracks)-10} 首")
    print("-" * 60)
    
    # 获取歌曲链接
    print(f"\n⏳ 正在获取链接...")
    songs = []
    
    for i, song in enumerate(tracks, 1):
        song_id = song.get('id')
        song_name = song.get('name', '未知')
        artists = "/".join([a.get('name', '') for a in song.get('ar', [])])
        
        r = session.get(f"{API_BASE}/song/url",
                        params={"id": song_id, "br": 999000},
                        timeout=10)
        url_data = r.json()
        song_url = url_data.get("data", [{}])[0].get("url")
        
        if song_url:
            songs.append({'name': song_name, 'artists': artists, 'url': song_url})
            print(f"  [{i}/{len(tracks)}] ✅ {song_name}")
        else:
            print(f"  [{i}/{len(tracks)}] ❌ {song_name}")
    
    print(f"\n✅ 成功: {len(songs)}/{len(tracks)} 首")
    
    # 生成播放列表
    m3u_content = "#EXTM3U\n"
    m3u_content += f"#PLAYLIST:{name}\n"
    if loop:
        m3u_content += "#EXTLOOP:1\n"
    
    for song in songs:
        m3u_content += f"#EXTINF:-1,{song['artists']} - {song['name']}\n"
        m3u_content += f"{song['url']}\n"
    
    # 保存
    safe_name = "".join([c for c in name if c.isalnum() or c in (' ', '-', '_')]).strip()[:30]
    m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), f"{safe_name}.m3u")
    
    with open(m3u_file, 'w', encoding='utf-8') as f:
        f.write(m3u_content)
    
    print(f"\n💾 播放列表: {m3u_file}")
    print(f"🎧 正在启动播放器...")
    
    if loop:
        print("🔁 已开启循环播放模式")
    
    os.startfile(m3u_file)

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("id", help="歌单ID")
    parser.add_argument("--loop", "-l", action="store_true", help="循环播放")
    args = parser.parse_args()
    
    play_playlist(args.id, args.loop)

if __name__ == "__main__":
    main()
