#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导入小宇宙 OPML 订阅清单
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import xml.etree.ElementTree as ET
import os
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
PODCASTS_FILE = os.path.join(SKILL_DIR, "podcasts.json")

def load_podcasts():
    if os.path.exists(PODCASTS_FILE):
        try:
            with open(PODCASTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_podcasts(podcasts):
    with open(PODCASTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(podcasts, f, ensure_ascii=False, indent=2)

def import_opml(opml_file):
    """导入 OPML 文件"""
    print(f"\n📥 正在导入: {opml_file}\n")
    
    try:
        tree = ET.parse(opml_file)
        root = tree.getroot()
        
        # 查找所有 outline 节点
        podcasts = []
        for outline in root.findall('.//outline'):
            xml_url = outline.get('xmlUrl', '')
            title = outline.get('title', '')
            text = outline.get('text', '')
            
            if xml_url and title:
                podcasts.append({
                    'title': title,
                    'rss': xml_url,
                    'description': text
                })
        
        print(f"✅ 找到 {len(podcasts)} 个播客订阅\n")
        
        if not podcasts:
            print("❌ OPML 文件中没有找到播客")
            return
        
        # 显示播客列表
        print("=" * 70)
        print("📻 你的小宇宙订阅清单")
        print("=" * 70)
        
        for i, p in enumerate(podcasts, 1):
            print(f"{i:2}. {p['title']}")
        
        print("=" * 70)
        
        # 导入到播客播放器
        existing = load_podcasts()
        imported = 0
        failed = []
        
        print(f"\n⏳ 正在导入到播客播放器...\n")
        
        for p in podcasts:
            # 添加到订阅列表（简化版，不验证 RSS）
            name = p['title']
            existing[name] = {
                'rss_url': p['rss'],
                'title': name,
                'author': '',
                'description': p['description'][:100] if p['description'] else '',
                'episode_count': 0,
                'source': 'xiaoyuzhou',
                'imported_at': '2026-03-25'
            }
            imported += 1
            print(f"  ✅ {name}")
        
        save_podcasts(existing)
        
        print(f"\n✅ 成功导入 {imported} 个播客！")
        print(f"📁 已保存到: {PODCASTS_FILE}")
        
        return podcasts
        
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return []

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python import_opml.py <opml文件路径>")
        sys.exit(1)
    
    import_opml(sys.argv[1])
