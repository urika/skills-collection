# 🎧 Podcast Player Skill

适用于 Kimi 的 RSS 播客播放器 Skill，支持订阅、播放和管理播客节目。

## ✨ 功能特点

- 📻 **订阅管理** - 添加/删除 RSS 播客源
- 🎵 **节目播放** - 在线播放播客节目
- 📂 **列表浏览** - 查看已订阅播客和节目列表
- 🌐 **广泛支持** - 支持任何标准 RSS 播客源

## 🚀 快速开始

### 1. 订阅播客

```bash
cd C:\Users\urika\Desktop\kimi1\podcast-player\scripts

# 订阅 The Daily
python podcast.py subscribe https://feeds.simplecast.com/54nAGcIl "The Daily"
```

### 2. 播放播客

```bash
# 播放最新一期
python podcast.py play "The Daily"

# 播放第5期
python podcast.py play "The Daily" --episode 5
```

### 3. 查看列表

```bash
# 查看已订阅播客
python podcast.py list

# 查看节目列表
python podcast.py episodes "The Daily"
```

## 📚 命令说明

| 命令 | 用法 | 说明 |
|-----|------|-----|
| `subscribe` | `subscribe <RSS_URL> [名称]` | 订阅新播客 |
| `remove` | `remove <名称>` | 取消订阅 |
| `list` | `list` | 列出所有播客 |
| `episodes` | `episodes <名称>` | 显示节目列表 |
| `play` | `play <名称或URL> [-e 期数]` | 播放节目 |

## 🌟 推荐播客

### 中文播客

- **忽左忽右** - `https://feeds.fireside.fm/left-right/rss`
- **随机波动** - `https://anchor.fm/s/2d7e17f8/podcast/rss`
- **文化有限** - `https://anchor.fm/s/3a0c7e10/podcast/rss`

### 英文播客

- **The Daily** (NYT) - `https://feeds.simplecast.com/54nAGcIl`
- **TED Talks** - `https://feeds.feedburner.com/TEDTalks_audio`

## 📁 文件结构

```
podcast-player/
├── SKILL.md              # 技能文档
├── README.md             # 本文件
├── scripts/
│   └── podcast.py        # 主程序
├── examples/
│   └── subscriptions.txt # 推荐订阅列表示例
├── podcasts.json         # 订阅列表（自动创建）
└── playlists/            # 播放列表目录（自动创建）
```

## 💡 使用示例

```bash
# 订阅中文播客
python podcast.py subscribe https://feeds.fireside.fm/left-right/rss 忽左忽右

# 播放最新一期忽左忽右
python podcast.py play 忽左忽右

# 直接播放 RSS（不保存订阅）
python podcast.py play https://feeds.fireside.fm/left-right/rss

# 查看所有播客
python podcast.py list
```

## ⚠️ 注意事项

1. 需要 Python 3.7+
2. 需要安装 requests: `pip install requests`
3. 使用系统默认播放器播放音频
4. 首次使用会自动创建 `podcasts.json` 和 `playlists/` 目录

## 📝 许可

MIT License
