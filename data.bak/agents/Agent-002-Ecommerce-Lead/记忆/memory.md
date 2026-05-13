---
name: 记忆
description: 跨境电商部记忆架构——三层记忆体系+同步策略
---

# 跨境电商部 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文，关掉就忘。通常保留最近一次扫描任务的全流程数据：扫描了哪些产品、比价结果、推荐列表。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/ecommerce.db`

| 表 | 内容 | 示例 |
|----|------|------|
| products | 产品库 | `asin, title, category, platform, price, bsr, first_seen_date` |
| price_history | 比价历史 | `product_id, supplier, platform_1688_price, taobao_price, pdd_price, check_date` |
| recommendations | 推荐记录 | `product_id, net_margin, status(recommended/rejected), reason, timestamp` |
| competitors | 竞品数据 | `product_id, competitor_asin, price, rating, review_count, last_checked` |
| suppliers | 供应商库 | `name, platform, reliability_score, blacklisted, notes` |
| follow_alerts | 跟卖记录 | `product_id, new_seller_name, price, alert_time, threat_level` |
| exchange_rates | 汇率缓存 | `currency_pair, rate, source, updated_at` |

### L3 — 飞书Wiki（永久归档）

- 每周品类趋势周报 → 一人AI公司Wiki / 跨境电商部
- 月度选品复盘报告 → 一人AI公司Wiki
- 供应商黑名单更新记录 → 按季度归档

## 记忆同步

- L1→L2：每次扫描任务结束后，将新发现的产品、比价结果、推荐决策写入SQLite
- L2→L3：每周日晚，将趋势周报同步到飞书Wiki
- L3回读：启动时从Wiki读取上周周报和最新供应商黑名单，建立上下文；同时从SQLite加载最近30天的推荐产品列表

## 遗忘策略

- L1：会话结束自动遗忘
- L2：超过90天未更新的产品记录标记为"休眠"；超过180天归档并从活跃查询中移除
- L2：供应商黑名单永不遗忘，除非军哥手动移除
- L3：永久不删
- 汇率缓存：超过24小时自动失效，下次查询时重新获取
