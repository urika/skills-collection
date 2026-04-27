#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查音质设置"""

import requests
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

API_BASE = "http://localhost:3000"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COOKIE_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "cookies.json")

def main():
    session = requests.Session()
    
    # 加载 cookies
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
            for k, v in cookies.items():
                session.cookies.set(k, v)
    
    print('=' * 60)
    print('🎵 当前账号音质信息')
    print('=' * 60)
    
    # 检查登录状态
    r = session.get(f"{API_BASE}/login/status", timeout=10)
    data = r.json()
    
    account = data.get("data", {}).get("account")
    profile = data.get("data", {}).get("profile") or {}
    
    if account and not account.get("anonimousUser", False):
        nickname = profile.get("nickname") or "未知"
        vip_type = account.get("vipType", 0)
        
        print(f"\n👤 用户名: {nickname}")
        
        if vip_type == 11:
            print("💎 VIP 状态: 🖤 黑胶 VIP")
            print("\n🎧 可用音质等级:")
            print("   ⭐⭐⭐⭐⭐ 无损音质 (FLAC) - 最高品质")
            print("   ⭐⭐⭐⭐☆ 极高音质 (320Kbps)")
            print("   ⭐⭐⭐☆☆ 较高音质 (192Kbps)")
            print("   ⭐⭐☆☆☆ 标准音质 (128Kbps)")
            print("\n✅ 当前脚本默认请求: 999000 (无损 FLAC)")
            print("✅ 你已解锁最高音质！")
            
        elif vip_type > 0:
            print("💎 VIP 状态: 💛 普通 VIP")
            print("\n🎧 可用音质等级:")
            print("   ⭐⭐⭐⭐☆ 极高音质 (320Kbps) - 最高品质")
            print("   ⭐⭐⭐☆☆ 较高音质 (192Kbps)")
            print("   ⭐⭐☆☆☆ 标准音质 (128Kbps)")
            print("\n✅ 当前脚本默认请求: 999000 (无损)")
            print("⚠️  但普通 VIP 最高支持 320Kbps")
            
        else:
            print("💎 VIP 状态: 👤 普通用户")
            print("\n🎧 可用音质等级:")
            print("   ⭐⭐☆☆☆ 标准音质 (128Kbps)")
            print("\n⚠️  当前脚本默认请求: 999000 (无损)")
            print("❌ 但你当前只能播放 128Kbps 标准音质")
            print("💡 建议登录 VIP 账号解锁更高音质")
    else:
        print("\n❌ 未登录 (匿名用户)")
        print("\n🎧 可用音质:")
        print("   ⭐⭐☆☆☆ 标准音质 (128Kbps)")
        print("\n⚠️  无法获取 VIP 音质")
        print("💡 运行 login.py 登录以解锁更高音质")
    
    print("\n" + "=" * 60)
    print("💡 音质说明:")
    print("=" * 60)
    print("   码率数值:")
    print("   • 999000 = 无损音质 (FLAC)")
    print("   • 320000 = 极高音质 (320Kbps MP3)")
    print("   • 192000 = 较高音质 (192Kbps MP3)")
    print("   • 128000 = 标准音质 (128Kbps MP3)")
    print("\n   实际播放音质取决于:")
    print("   1. 你的 VIP 等级")
    print("   2. 歌曲是否提供无损版本")
    print("   3. 音源文件本身质量")
    print("=" * 60)

if __name__ == "__main__":
    main()
