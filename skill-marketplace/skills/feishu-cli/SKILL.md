---
name: 飞书CLI操作
description: 使用lark-cli进行飞书消息发送、文档上传、云盘管理、Wiki操作。lark-cli 1.0.23已安装，device-code OAuth登录（用户059532），全权限。
category: office
tags: [feishu, lark, 消息, 文档, 云盘, Wiki]
version: 1.0.0
author: system
source: internal
pre_installed: true
---

# 飞书CLI操作技能

## 消息发送

```bash
# ✅ 用bot身份发消息（mac-hermes机器人）
lark-cli im +messages-send --as bot --user-id ou_xxx --text "消息内容"

# ❌ 不要用 --as user（会以个人号发送）
```

## Markdown文档上传

```bash
cd /path/to/files
lark-cli markdown +create --file ./document.md
lark-cli markdown +create --file ./document.md --folder-token FOLDER_TOKEN
```

## 云盘文件夹

```bash
lark-cli drive +create-folder --name "文件夹名" --folder-token PARENT_TOKEN
```

## Wiki操作

```bash
# 创建节点
lark-cli api POST "/open-apis/wiki/v2/spaces/{space_id}/nodes" \
  --data '{"obj_type":"docx","node_type":"origin","origin_node_token":"","title":"标题"}'

# 写入内容
lark-cli docs +update --doc OBJ_TOKEN --mode overwrite --markdown @./file.md
```

## 当前配置

- 云盘根目录: OpenTaiji生态 (AQjvfhTNoleVfCduof6cohpbnVb)
- Wiki空间: Hermes工作日志 (7635486124479155379)
- Bot: mac-hermes

## 注意事项

- `--file` 必须是相对路径（`./file.md`），绝对路径静默失败
- `drive +create-folder` 用 `--folder-token`，不是 `--parent-token`
- `docs +update` 用 `--doc OBJ_TOKEN`，不是 `--doc-token`
- 特殊字符用 `--text "$(cat /tmp/msg.txt)"` 传递，不要内联
