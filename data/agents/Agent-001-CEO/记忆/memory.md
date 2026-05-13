---
name: 记忆
description: CEO记忆架构——三层记忆体系+同步策略
---

# CEO 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文，关掉就忘。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/memory.db`

| 表 | 内容 | 示例 |
|----|------|------|
| memories | 键值对 | `preference:style` → "拒绝美式表达" |
| tasks | 任务记录 | `task_id, agent_role, request, result, status` |
| knowledge | 知识条目 | `topic: 比价利差阈值` → "最低15%" |

### L3 — 内部消息Wiki（永久归档）

- 每日工作日志 → Hermes工作日志Wiki(7635486124479155379)
- 重大项目复盘 → 一人AI公司Wiki
- 决策案例库 → 按季度归档

## 记忆同步

- L1→L2：每次会话结束前，将重要决策和教训写入SQLite
- L2→L3：每日23:59，将当天日志同步到内部消息Wiki
- L3回读：CEO启动时先读Wiki最近7天日志，建立上下文

## 遗忘策略

- L1：会话结束自动遗忘
- L2：超过90天未访问的条目标记为"归档"，保留但不注入prompt
- L3：永久不删
