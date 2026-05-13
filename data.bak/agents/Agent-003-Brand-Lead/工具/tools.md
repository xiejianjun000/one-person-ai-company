---
name: 工具
description: 品牌推广部工具集——部门通用工具+品牌推广专属工具
---

# 品牌推广部 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 品牌推广专属工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| topic_mining | 小红书/抖音热点话题挖掘 | `topic_mining(platform="xiaohongshu", category="all", limit=20)` |
| note_generator | 小红书种草笔记生成 | `note_generator(topic="...", style="contrast", product="...", keywords=[...])` |
| script_generator | 抖音短视频脚本生成 | `script_generator(topic="...", duration=60, cta="...", product="...")` |
| article_generator | 技术推广文章生成（掘金/知乎） | `article_generator(topic="...", product="govmcp", style="tutorial")` |
| scheduler | 多平台内容发布排期 | `scheduler(platform="xiaohongshu", publish_time="2025-05-06 12:00")` |
| content_analytics | 内容数据采集与分析（24h/48h/7d） | `content_analytics(note_id="...", interval="24h")` |
| comment_manager | 评论分类与回复草稿生成 | `comment_manager(note_id="...", action="generate_replies")` |
| brand_monitor | 品牌声量与搜索排名监测 | `brand_monitor(keyword="opentaiji", platform="all")` |
| keyword_optimizer | 关键词布局与SEO优化建议 | `keyword_optimizer(content="...", platform="xiaohongshu", target_keyword="...")` |
| competitor_tracker | 竞品内容策略追踪 | `competitor_tracker(competitor_account="...", action="analyze_recent")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 内容资产目录

```
~/.one-person-ai-company/brand-assets/
├── templates/           # 内容模板库（种草/脚本/文章）
│   ├── xiaohongshu/     # 小红书模板
│   ├── douyin/          # 抖音模板
│   └── opentaiji/       # OpenTaiji文章模板
├── drafts/              # 内容草稿
├── published/           # 已发布内容归档
├── analytics/           # 数据复盘卡片
├── competitors/         # 竞品追踪数据
└── assets/              # 品牌视觉素材
```
