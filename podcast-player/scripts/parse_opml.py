#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import json
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

opml_file = r'C:\Users\urika\Desktop\kimi1\tmp_cosmos_1037650566382652_opml.xml'

with open(opml_file, 'r', encoding='utf-8') as f:
    content = f.read()

# 提取所有 outline
pattern = r'<outline[^>]*title="([^"]*)"[^>]*xmlUrl="([^"]*)"[^>]*>'
matches = re.findall(pattern, content)

print(f'找到 {len(matches)} 个播客订阅\n')
print('=' * 70)
print('📻 你的小宇宙订阅清单')
print('=' * 70)

podcasts = []
for i, (title, rss) in enumerate(matches, 1):
    # 解码 HTML 实体
    title = title.replace('&quot;', '"').replace('&amp;', '&')
    print(f'{i:2}. {title}')
    podcasts.append({'title': title, 'rss': rss})

print('=' * 70)

# 保存到播客列表
podcasts_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'podcasts.json')

existing = {}
if os.path.exists(podcasts_file):
    with open(podcasts_file, 'r', encoding='utf-8') as f:
        existing = json.load(f)

# 添加新播客
imported = 0
for p in podcasts:
    name = p['title']
    if name not in existing:
        existing[name] = {
            'rss_url': p['rss'],
            'title': name,
            'author': '',
            'description': '',
            'episode_count': 0,
            'source': 'xiaoyuzhou'
        }
        imported += 1

with open(podcasts_file, 'w', encoding='utf-8') as f:
    json.dump(existing, f, ensure_ascii=False, indent=2)

print(f'\n✅ 已导入 {len(podcasts)} 个播客到播放器！')
