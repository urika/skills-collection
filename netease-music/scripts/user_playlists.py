#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查看用户歌单"""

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

def get_user_playlists():
    session = load_session()
    
    # 获取用户信息
    r = session.get(f"{API_BASE}/login/status", timeout=10)
    data = r.json()
    user_id = data.get("data", {}).get("account", {}).get("id")
    profile = data.get("data", {}).get("profile") or {}
    nickname = profile.get("nickname", "未知")
    
    if not user_id:
        print("❌ 请先登录")
        return
    
    print(f"\n🎵 {nickname} 的歌单\n")
    print("=" * 70)
    
    # 获取歌单
    r = session.get(f"{API_BASE}/user/playlist",
                    params={"uid": user_id},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取失败")
        return
    
    playlists = data.get("playlist", [])
    
    print(f"共 {len(playlists)} 个歌单\n")
    
    for i, pl in enumerate(playlists, 1):
        name = pl.get('name', '未知')
        track_count = pl.get('trackCount', 0)
        play_count = pl.get('playCount', 0)
        pl_id = pl.get('id')
        
        # 标记我喜欢的音乐
        tag = "❤️ " if pl.get('specialType') == 5 else "   "
        
        # 格式化播放次数
        if play_count > 10000:
            play_str = f"{play_count/10000:.1f}万"
        else:
            play_str = str(play_count)
        
        print(f"{i:2}. {tag}{name}")
        print(f"     歌曲: {track_count}首 | 播放: {play_str}次 | ID: {pl_id}")
    
    print("=" * 70)
    
    # 询问是否播放
    choice = input("\n输入序号播放歌单 (0 取消): ").strip()
    
    if choice == "0":
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(playlists):
            pl_id = playlists[idx]['id']
            print(f"\n启动播放歌单 ID: {pl_id}")
            # 调用 playlist.py
            os.system(f'python "{os.path.join(SCRIPT_DIR, "playlist.py")}" {pl_id}')
    except ValueError:
        print("❌ 请输入数字")

def main():
    get_user_playlists()

if __name__ == "__main__":
    main()
