---
name: 记忆
description: 品牌推广部记忆架构——三层记忆体系+同步策略
---

# 品牌推广部 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文，关掉就忘。通常保留最近一次内容创作任务的全流程：热点挖掘结果、选题列表、内容草稿、排期确认。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/brand.db`

| 表 | 内容 | 示例 |
|----|------|------|
| content_calendar | 内容发布日历 | `platform, publish_time, topic, content_type, status, note_id` |
| content_metrics | 内容数据 | `note_id, views, likes, saves, comments, shares, click_rate, check_time` |
| topics_pool | 选题池 | `topic_title, angle, keywords, source, generated_date, used` |
| hot_keywords | 热点词库 | `keyword, platform, heat_score, first_seen_date, last_seen_date` |
| templates | 爆文模板库 | `template_name, platform, structure, avg_performance, usage_count` |
| competitors | 竞品追踪 | `competitor_name, platform, account_id, recent_content, engagement_avg` |
| comments_log | 评论日志 | `note_id, comment_text, sentiment, reply_status, handled_by` |
| brand_health | 品牌健康度 | `date, search_volume, positive_ratio, new_followers, total_mentions` |

### L3 — 飞书Wiki（永久归档）

- 每日选题清单 → 一人AI公司Wiki / 品牌推广部 / 选题归档
- 每周内容数据周报 → 一人AI公司Wiki / 品牌推广部
- 月度品牌健康度报告 → 一人AI公司Wiki
- 爆文案例库 → 一人AI公司Wiki（标注结构、数据、可复用度）
- OpenTaiji推广内容 → 一人AI公司Wiki / 品牌推广部 / OpenTaiji推广

## 记忆同步

- L1→L2：每次内容创作任务结束后，将选题、草稿、排期写入SQLite
- L2→L3：每日22:00，将当日内容数据和复盘卡片同步到飞书Wiki
- L3回读：启动时从Wiki读取上周周报和最新热点词库，建立上下文；从SQLite加载最近30天内容数据和当前排期日历

## 遗忘策略

- L1：会话结束自动遗忘
- L2：超过90天未更新的热点词标记为"过期"并从活跃词库移除
- L2：内容数据超过180天从SQLite归档到L3（飞书Wiki），SQLite中保留聚合统计
- L2：品牌健康度月度快照永久保留，用于年度趋势分析
- L3：永久不删
