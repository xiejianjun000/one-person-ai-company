---
name: 记忆
description: 技术代维部记忆架构——三层记忆体系+同步策略
---

# 技术代维部 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文，关掉就忘。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/memory.db`

| 表 | 内容 | 示例 |
|----|------|------|
| memories | 键值对 | `client:某科技公司:preference` → "沟通偏好内部消息，不接电话" |
| clients | 客户档案 | `client_id, name, level, total_spent, satisfaction, tags` |
| projects | 项目记录 | `project_id, client, type, status, quote, actual_cost, deadline` |
| proposals | 历史报价 | `proposal_id, items, amount, accepted/rejected, reason` |
| operations | 运营数据 | `account_id, platform, followers, posts, avg_engagement` |

### L3 — 内部消息云盘（永久归档）

- 项目文档 → 内部消息云盘/OpenTaiji生态/一人AI公司/技术代维部/客户名/项目名/
- 方案报价书 → 按年月归档
- 客户复盘报告 → 按季度归档
- 运营数据月报 → 按月归档

## 记忆同步

- L1→L2：每次客户沟通结束后，将关键信息(需求变更/报价确认/特殊要求)写入SQLite
- L2→L3：每周五，将本周完成的方案报价/项目报告/运营数据同步到内部消息云盘
- L3回读：Agent启动时先读取最近30天的项目列表和当前进行中任务，建立上下文

## 遗忘策略

- L1：会话结束自动遗忘
- L2：已完成超过180天的项目条目标记为"归档"
- L3：永久不删，超过2年的项目可压缩打包
