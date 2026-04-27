---
name: podcast-player
description: RSS 播客播放器，支持小宇宙、Apple Podcasts、Overcast、喜马拉雅等任何 RSS 源的播客。支持订阅播客、播放节目、管理播客列表。当用户想要听播客、订阅播客、播放播客节目、查看播客列表、播放小宇宙播客时使用此 Skill。
triggers:
  - "播放播客"
  - "订阅播客"
  - "听播客"
  - "podcast"
  - "RSS 播客"
  - "小宇宙"
  - "小宇宙播客"
---

# 🎧 Podcast Player - RSS 播客播放器

通过 RSS 订阅和播放播客节目，支持几乎所有播客平台。

## 功能特性

- 📻 **订阅管理** - 添加/删除 RSS 播客源
- 🎵 **节目播放** - 在线播放播客节目
- 📂 **列表浏览** - 查看已订阅播客和节目列表
- 🔍 **搜索发现** - 支持热门播客推荐
- 💾 **本地存储** - 订阅列表持久化保存

## 支持平台

- ✅ **小宇宙** - 支持热门推荐和搜索
- ✅ Apple Podcasts
- ✅ Overcast
- ✅ Pocket Casts
- ✅ 喜马拉雅
- ✅ 荔枝 FM
- ✅ 任何标准 RSS 播客源

## 🎯 小宇宙播客特别支持

### 查看小宇宙热门播客

```bash
python scripts/xiaoyuzhou.py popular
```

显示10个热门中文播客，可直接订阅。

### 搜索小宇宙播客

```bash
python scripts/xiaoyuzhou.py search <关键词>
```

示例：
```bash
python scripts/xiaoyuzhou.py search 忽左忽右
```

## 快速开始

### 1. 订阅播客

```bash
python scripts/podcast.py subscribe <RSS_URL> [名称]
```

示例：
```bash
python scripts/podcast.py subscribe https://feeds.simplecast.com/54nAGcIl "The Daily"
```

**订阅小宇宙播客（以忽左忽右为例）：**
```bash
python scripts/xiaoyuzhou.py popular
# 然后输入序号 1 订阅忽左忽右
```

### 2. 播放播客

```bash
# 播放最新一期
python scripts/podcast.py play <播客名称>

# 播放特定期数
python scripts/podcast.py episode <播客名称> <期数>
```

### 3. 查看列表

```bash
# 查看已订阅播客
python scripts/podcast.py list

# 查看播客节目列表
python scripts/podcast.py episodes <播客名称>
```

## 命令详解

### subscribe - 订阅播客

订阅一个新的 RSS 播客源。

```bash
python scripts/podcast.py subscribe <RSS_URL> [自定义名称]
```

参数：
- `RSS_URL` - 播客的 RSS 订阅地址（必需）
- `名称` - 自定义名称，不填则使用播客原标题

示例：
```bash
python scripts/podcast.py subscribe https://feeds.fireside.fm/left-right/rss 忽左忽右
```

### play - 播放播客

播放指定播客的节目。

```bash
python scripts/podcast.py play <名称或URL> [--episode 期数]
```

参数：
- `名称或URL` - 已订阅的播客名称，或直接输入 RSS URL 播放
- `--episode, -e` - 指定播放第几期（默认最新）

示例：
```bash
# 播放最新一期
python scripts/podcast.py play "The Daily"

# 播放第5期
python scripts/podcast.py play "The Daily" --episode 5

# 直接播放 RSS（不订阅）
python scripts/podcast.py play https://feeds.simplecast.com/54nAGcIl
```

### list - 列出播客

显示所有已订阅的播客列表。

```bash
python scripts/podcast.py list
```

### episodes - 节目列表

显示指定播客的所有节目。

```bash
python scripts/podcast.py episodes <播客名称>
```

### remove - 取消订阅

取消订阅指定播客。

```bash
python scripts/podcast.py remove <播客名称>
```

## 推荐播客 RSS

### 小宇宙热门中文播客

| 播客名称 | 主播 | RSS 地址 | 简介 |
|---------|------|---------|------|
| **忽左忽右** | JustPod | `https://feeds.fireside.fm/left-right/rss` | 文化类播客，讨论历史、政治、文化 |
| **随机波动** | 随机波动 | `https://anchor.fm/s/2d7e17f8/podcast/rss` | 泛文化类播客，三位女性主播 |
| **文化有限** | 超哥/星光/大壹 | `https://anchor.fm/s/3a0c7e10/podcast/rss` | 读书类播客，分享书籍和阅读体验 |
| **八分** | 梁文道 | `https://api.vistopia.com.cn/rss/program/4` | 梁文道的播客，谈论文化、社会话题 |
| **声东击西** | 徐涛 | `https://feeds.fireside.fm/xishuo/rss` | 科技与文化类播客 |
| **展开讲讲** | 洞姐/康堤/王老师 | `https://feeds.fireside.fm/zhankai/rss` | 影视文化类播客 |
| **日谈公园** | 李志明/冯广健 | `https://www.xiaoyuzhoufm.com/podcast/rss/5e285318418a84a0461fd930` | 脱口秀类播客，谈天说地 |
| **故事FM** | 寇爱哲 | `https://storyfm.cn/feed/episodes` | 讲述普通人的真实故事 |
| **看理想电台** | 看理想 | `https://kanlixiang.lenovo.com/rss/kanlixiang` | 看理想出品，文化艺术类 |

**快速订阅小宇宙热门播客：**
```bash
python scripts/xiaoyuzhou.py popular
# 输入序号即可订阅
```

### 英文播客

| 播客名称 | RSS 地址 |
|---------|---------|
| The Daily | `https://feeds.simplecast.com/54nAGcIl` |
| TED Talks | `https://feeds.feedburner.com/TEDTalks_audio` |
| This American Life | `https://www.thisamericanlife.org/podcast/rss.xml` |

## 文件说明

```
podcast-player/
├── SKILL.md              # 本说明文档
├── scripts/
│   └── podcast.py        # 主程序
├── podcasts.json         # 订阅列表（自动创建）
└── playlists/            # 播放列表目录（自动创建）
```

## 依赖要求

- Python 3.7+
- requests 库

安装依赖：
```bash
pip install requests
```

## 注意事项

1. **网络要求** - 需要能访问播客 RSS 源的网络环境
2. **播放器** - 使用系统默认播放器打开播客（支持 VLC、Windows Media Player 等）
3. **订阅列表** - 存储在 `podcasts.json`，可手动编辑
4. **版权** - 请遵守播客内容的版权规定

## 故障排除

### 无法解析 RSS

- 检查 RSS URL 是否正确
- 确认网络可以访问该地址
- 部分播客可能需要代理

### 无法播放音频

- 检查音频链接是否有效
- 确认系统有默认的音频播放器
- 部分播客可能有地区限制

## 进阶用法

### 批量订阅

创建 `subscriptions.txt` 文件，每行一个 RSS URL：

```
https://feeds.simplecast.com/54nAGcIl,The Daily
https://feeds.fireside.fm/left-right/rss,忽左忽右
```

然后批量导入：
```bash
python scripts/podcast.py import subscriptions.txt
```

### 自动更新

可以设置定时任务定期更新播客列表：

```bash
# Windows 任务计划程序
python scripts/podcast.py update
```
