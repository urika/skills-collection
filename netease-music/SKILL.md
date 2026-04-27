---
name: netease-music
description: 网易云音乐播放器，支持登录、搜索歌曲、播放歌单、获取每日推荐。使用 NeteaseCloudMusicApi 提供本地 API 服务。当用户想要播放网易云音乐、搜索歌曲、查看歌单、登录网易云账号时使用此 Skill。
---

# 网易云音乐播放器

通过本地 API 服务控制网易云音乐，支持 VIP 账号登录和高质量音乐播放。

## 前置要求

1. **Node.js** 已安装 (>= 14)
2. **Python 3** 已安装
3. **NeteaseCloudMusicApi** 已部署

## 快速开始

### 1. 启动 API 服务

```bash
cd ~/netease-api-package/node_modules/NeteaseCloudMusicApi
node app.js
```

服务运行在: http://localhost:3000

### 2. 登录网易云账号

```bash
python ~/.kimi/skills/netease-music/scripts/login.py
```

支持二维码登录（推荐）、手机号+密码、手机号+验证码。

### 3. 播放音乐

```bash
# 搜索并播放
python ~/.kimi/skills/netease-music/scripts/search.py "周杰伦 晴天"

# 播放歌单
python ~/.kimi/skills/netease-music/scripts/playlist.py <歌单ID>

# 查看每日推荐
python ~/.kimi/skills/netease-music/scripts/recommend.py
```

## 功能脚本

### scripts/login.py - 登录管理

登录网易云音乐账号，支持三种方式：
- 二维码登录（最安全，推荐）
- 手机号+密码
- 手机号+验证码

登录状态保存在 `cookies.json`，下次自动使用。

### scripts/search.py - 搜索播放

搜索歌曲并播放：

```bash
python search.py "关键词" [数量]
```

示例：
```bash
python search.py "许巍 蓝莲花"
python search.py "周杰伦" 20
```

### scripts/playlist.py - 歌单播放

获取并播放歌单：

```bash
python playlist.py <歌单ID> [--loop]
```

示例：
```bash
# 播放 The Beatles 歌单
python playlist.py 17646942005

# 播放并循环
python playlist.py 2987435403 --loop
```

### scripts/recommend.py - 每日推荐

获取并播放每日推荐歌曲（需登录）：

```bash
python recommend.py
```

### scripts/user_playlists.py - 用户歌单

查看当前登录用户的所有歌单：

```bash
python user_playlists.py
```

## 工作流程

### 播放指定歌曲

1. 检查 API 服务是否运行
2. 检查登录状态（VIP 歌曲需要登录）
3. 搜索歌曲
4. 获取播放链接
5. 生成 m3u 播放列表
6. 打开系统播放器

### 播放歌单

1. 检查 API 服务
2. 获取歌单详情
3. 批量获取歌曲链接
4. 生成 m3u 播放列表
5. 打开播放器（支持循环播放）

## 注意事项

- API 服务必须保持运行
- 部分歌曲因版权限制可能无法播放
- VIP 歌曲需要登录 VIP 账号
- 播放列表使用 m3u 格式，支持大多数播放器
- 推荐使用 VLC 播放器获得最佳体验（支持循环播放）

## 文件位置

- Cookies: `~/.kimi/skills/netease-music/cookies.json`
- 播放列表: `~/.kimi/skills/netease-music/*.m3u`
- 二维码: `~/.kimi/skills/netease-music/qrcode.png`
