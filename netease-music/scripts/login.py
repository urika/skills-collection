#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网易云音乐登录脚本"""

import requests
import time
import json
import os
import sys
import base64

sys.stdout.reconfigure(encoding='utf-8')

API_BASE = "http://localhost:3000"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COOKIE_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "cookies.json")
QR_FILE = os.path.join(os.path.dirname(SCRIPT_DIR), "qrcode.png")

def load_session():
    """加载 session"""
    session = requests.Session()
    if os.path.exists(COOKIE_FILE):
        try:
            with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                for k, v in cookies.items():
                    session.cookies.set(k, v)
        except:
            pass
    return session

def save_cookies(session):
    """保存 cookies"""
    cookies = {c.name: c.value for c in session.cookies}
    with open(COOKIE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)

def check_login(session):
    """检查登录状态"""
    try:
        r = session.get(f"{API_BASE}/login/status", timeout=10)
        data = r.json()
        account = data.get("data", {}).get("account")
        profile = data.get("data", {}).get("profile") or {}
        
        if account and not account.get("anonimousUser", False):
            nickname = profile.get("nickname") or "未知"
            vip_type = account.get("vipType", 0)
            vip_status = "VIP" if vip_type > 0 else "普通用户"
            print(f"✅ 已登录: {nickname} [{vip_status}]")
            return True
        return False
    except:
        return False

def qr_login():
    """二维码登录"""
    session = load_session()
    
    if check_login(session):
        print("您已登录，无需重复登录")
        return
    
    print("\n🎵 网易云音乐二维码登录\n")
    
    # 获取二维码
    r = session.get(f"{API_BASE}/login/qr/key", timeout=10)
    qr_key = r.json()["data"]["unikey"]
    
    r = session.get(f"{API_BASE}/login/qr/create", 
                    params={"key": qr_key, "qrimg": "true"},
                    timeout=10)
    qrimg = r.json()["data"]["qrimg"]
    
    # 保存二维码
    qr_data = qrimg.split(",")[1]
    with open(QR_FILE, "wb") as f:
        f.write(base64.b64decode(qr_data))
    
    print(f"📱 二维码已保存: {QR_FILE}")
    try:
        os.startfile(QR_FILE)
        print("✅ 已自动打开二维码图片")
    except:
        print("请手动打开二维码图片")
    
    print("\n请使用网易云音乐 APP 扫描二维码并确认登录\n")
    
    # 轮询检查
    for i in range(60):
        time.sleep(3)
        r = session.get(f"{API_BASE}/login/qr/check", 
                        params={"key": qr_key},
                        timeout=10)
        data = r.json()
        code = data.get("code")
        
        if code == 800:
            print("❌ 二维码已过期")
            return
        elif code == 801:
            print("等待扫码...")
        elif code == 802:
            print("已扫码，等待确认...")
        elif code == 803:
            print("\n✅ 登录成功！")
            save_cookies(session)
            check_login(session)
            try:
                os.remove(QR_FILE)
            except:
                pass
            return
    
    print("⏰ 登录超时")

def phone_login():
    """手机号登录"""
    session = load_session()
    
    phone = input("请输入手机号: ").strip()
    if not phone:
        return
    
    print("\n1. 密码登录")
    print("2. 验证码登录")
    choice = input("请选择 (1-2): ").strip()
    
    if choice == "1":
        password = input("请输入密码: ").strip()
        r = session.get(f"{API_BASE}/login/cellphone",
                        params={"phone": phone, "password": password},
                        timeout=10)
    elif choice == "2":
        # 发送验证码
        session.get(f"{API_BASE}/captcha/sent", params={"phone": phone}, timeout=10)
        captcha = input("请输入验证码: ").strip()
        r = session.get(f"{API_BASE}/login/cellphone",
                        params={"phone": phone, "captcha": captcha},
                        timeout=10)
    else:
        return
    
    data = r.json()
    if data.get("code") == 200:
        print("✅ 登录成功！")
        save_cookies(session)
        check_login(session)
    else:
        print(f"❌ 登录失败: {data.get('msg', '未知错误')}")

def logout():
    """退出登录"""
    session = load_session()
    try:
        session.get(f"{API_BASE}/logout", timeout=10)
    except:
        pass
    
    if os.path.exists(COOKIE_FILE):
        os.remove(COOKIE_FILE)
    print("✅ 已退出登录")

def main():
    print("=" * 50)
    print("🎵 网易云音乐登录")
    print("=" * 50)
    
    session = load_session()
    
    # 检查当前状态
    print("\n检查登录状态...")
    if check_login(session):
        choice = input("\n是否退出当前账号? (y/n): ").strip().lower()
        if choice == 'y':
            logout()
        return
    
    print("❌ 未登录\n")
    
    print("登录方式:")
    print("1. 二维码登录（推荐）")
    print("2. 手机号登录")
    print("0. 取消")
    
    choice = input("\n请选择 (0-2): ").strip()
    
    if choice == "1":
        qr_login()
    elif choice == "2":
        phone_login()

if __name__ == "__main__":
    main()
