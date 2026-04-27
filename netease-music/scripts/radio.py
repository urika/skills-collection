#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网易云音乐电台/播客播放器
支持：热门电台、推荐节目、分类浏览、订阅电台
"""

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

def get_hot_radios():
    """获取热门电台"""
    session = load_session()
    
    print("\n🔥 热门电台")
    print("=" * 60)
    
    r = session.get(f"{API_BASE}/dj/hot", params={"limit": 20}, timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取失败")
        return
    
    radios = data.get("djRadios", [])
    
    for i, radio in enumerate(radios, 1):
        name = radio.get("name", "未知")
        dj = radio.get("dj", {}).get("nickname", "未知")
        category = radio.get("category", "未分类")
        sub_count = radio.get("subCount", 0)
        radio_id = radio.get("id")
        
        print(f"{i:2}. {name}")
        print(f"     DJ: {dj} | 分类: {category} | 订阅: {sub_count}")
        print(f"     ID: {radio_id}")
        print()
    
    return radios

def get_recommend_radio():
    """获取推荐电台"""
    session = load_session()
    
    print("\n✨ 推荐电台")
    print("=" * 60)
    
    r = session.get(f"{API_BASE}/dj/recommend", timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取失败")
        return
    
    radios = data.get("djRadios", [])
    
    for i, radio in enumerate(radios, 1):
        name = radio.get("name", "未知")
        dj = radio.get("dj", {}).get("nickname", "未知")
        rcmd_text = radio.get("rcmdText", "")
        radio_id = radio.get("id")
        
        print(f"{i:2}. {name}")
        print(f"     DJ: {dj}")
        if rcmd_text:
            print(f"     推荐语: {rcmd_text}")
        print(f"     ID: {radio_id}")
        print()
    
    return radios

def get_radio_programs(radio_id):
    """获取电台节目列表"""
    session = load_session()
    
    print(f"\n📻 获取电台节目 (ID: {radio_id})")
    print("=" * 60)
    
    # 先获取电台详情
    r = session.get(f"{API_BASE}/dj/detail", params={"rid": radio_id}, timeout=10)
    detail = r.json()
    
    if detail.get("code") == 200:
        radio = detail.get("data", {})
        print(f"电台: {radio.get('name', '未知')}")
        print(f"DJ: {radio.get('dj', {}).get('nickname', '未知')}")
        print(f"节目数: {radio.get('programCount', 0)}")
        print(f"订阅数: {radio.get('subCount', 0)}")
        print("-" * 60)
    
    # 获取节目
    r = session.get(f"{API_BASE}/dj/program",
                    params={"rid": radio_id, "limit": 30},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取节目失败")
        return
    
    programs = data.get("programs", [])
    
    print(f"\n最新 {len(programs)} 期节目:\n")
    
    for i, prog in enumerate(programs, 1):
        name = prog.get("name", "未知")
        create_time = prog.get("createTime", "")
        duration = prog.get("duration", 0) // 1000  # 转为秒
        listener = prog.get("listenerCount", 0)
        prog_id = prog.get("id")
        
        # 格式化时长
        min_sec = f"{duration // 60}:{duration % 60:02d}"
        
        print(f"{i:2}. {name}")
        print(f"     时长: {min_sec} | 收听: {listener} | ID: {prog_id}")
    
    return programs

def play_program(program_id, program_name=""):
    """播放指定节目"""
    session = load_session()
    
    print(f"\n🎵 正在获取节目: {program_name or program_id}")
    
    # 获取节目详情
    r = session.get(f"{API_BASE}/dj/program/detail",
                    params={"id": program_id},
                    timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取节目失败")
        return
    
    program = data.get("program", {})
    main_song = program.get("mainSong", {})
    
    # 获取播放链接
    song_id = main_song.get("id")
    if not song_id:
        print("❌ 无法获取音频")
        return
    
    r = session.get(f"{API_BASE}/song/url",
                    params={"id": song_id, "br": 999000},
                    timeout=10)
    url_data = r.json()
    song_url = url_data.get("data", [{}])[0].get("url")
    
    if not song_url:
        print("❌ 无法获取播放链接")
        return
    
    # 播放
    name = program.get("name", "未知节目")
    radio_name = program.get("radio", {}).get("name", "未知电台")
    
    print(f"\n✅ 正在播放: {name}")
    print(f"📻 来自: {radio_name}")
    
    # 生成播放列表
    m3u_content = f"#EXTM3U\n#EXTINF:-1,{radio_name} - {name}\n{song_url}\n"
    m3u_file = os.path.join(os.path.dirname(SCRIPT_DIR), "radio_program.m3u")
    
    with open(m3u_file, 'w', encoding='utf-8') as f:
        f.write(m3u_content)
    
    os.startfile(m3u_file)

def get_radio_categories():
    """获取电台分类"""
    session = load_session()
    
    print("\n📂 电台分类")
    print("=" * 60)
    
    r = session.get(f"{API_BASE}/dj/catelist", timeout=10)
    data = r.json()
    
    if data.get("code") != 200:
        print("❌ 获取失败")
        return
    
    categories = data.get("categories", [])
    
    for i, cat in enumerate(categories, 1):
        name = cat.get("name", "未知")
        cat_id = cat.get("id")
        print(f"{i:2}. {name} (ID: {cat_id})")
    
    return categories

def main():
    while True:
        print("\n" + "=" * 60)
        print("📻 网易云音乐电台/播客")
        print("=" * 60)
        print("\n1. 热门电台")
        print("2. 推荐电台")
        print("3. 电台分类")
        print("4. 播放指定电台节目")
        print("5. 播放指定节目ID")
        print("0. 退出")
        
        choice = input("\n请选择 (0-5): ").strip()
        
        if choice == "0":
            break
        
        elif choice == "1":
            radios = get_hot_radios()
            if radios:
                c = input("\n输入序号查看节目 (0 取消): ").strip()
                if c != "0":
                    try:
                        idx = int(c) - 1
                        if 0 <= idx < len(radios):
                            radio_id = radios[idx]["id"]
                            programs = get_radio_programs(radio_id)
                            if programs:
                                c2 = input("\n输入序号播放节目 (0 取消): ").strip()
                                if c2 != "0":
                                    try:
                                        idx2 = int(c2) - 1
                                        if 0 <= idx2 < len(programs):
                                            play_program(programs[idx2]["id"], programs[idx2]["name"])
                                    except:
                                        pass
                    except:
                        pass
        
        elif choice == "2":
            radios = get_recommend_radio()
            if radios:
                c = input("\n输入序号查看节目 (0 取消): ").strip()
                if c != "0":
                    try:
                        idx = int(c) - 1
                        if 0 <= idx < len(radios):
                            radio_id = radios[idx]["id"]
                            programs = get_radio_programs(radio_id)
                            if programs:
                                c2 = input("\n输入序号播放节目 (0 取消): ").strip()
                                if c2 != "0":
                                    try:
                                        idx2 = int(c2) - 1
                                        if 0 <= idx2 < len(programs):
                                            play_program(programs[idx2]["id"], programs[idx2]["name"])
                                    except:
                                        pass
                    except:
                        pass
        
        elif choice == "3":
            get_radio_categories()
        
        elif choice == "4":
            radio_id = input("请输入电台ID: ").strip()
            if radio_id:
                programs = get_radio_programs(radio_id)
                if programs:
                    c = input("\n输入序号播放节目 (0 取消): ").strip()
                    if c != "0":
                        try:
                            idx = int(c) - 1
                            if 0 <= idx < len(programs):
                                play_program(programs[idx]["id"], programs[idx]["name"])
                        except:
                            pass
        
        elif choice == "5":
            prog_id = input("请输入节目ID: ").strip()
            if prog_id:
                play_program(prog_id)
        
        else:
            print("无效选择")

if __name__ == "__main__":
    main()
