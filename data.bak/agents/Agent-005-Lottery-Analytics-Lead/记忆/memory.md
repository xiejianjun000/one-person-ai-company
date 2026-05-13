---
name: 记忆
description: 数据分析部·双色球记忆架构——三层记忆体系+同步策略
---

# 数据分析部·双色球 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文，关掉就忘。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/memory.db`

| 表 | 内容 | 示例 |
|----|------|------|
| lottery_history | 全量开奖数据 | `period, date, red1-red6, blue, sales_volume, pool_amount` |
| strategies | 策略库 | `strategy_id, name, rules_json, backtest_sharpe, backtest_max_drawdown` |
| backtest_results | 回测结果 | `backtest_id, strategy_id, date_range, total_return, win_rate, grade_distribution` |
| orders | 投注记录 | `order_id, period, numbers, amount, channel, check_result, prize` |
| pnl | 盈亏流水 | `date, period, invest, return, net, cumulative_pnl, roi` |
| alerts | 风险预警日志 | `alert_id, timestamp, type, detail, acknowledged` |
| indicators | 统计指标快照 | `date, hot_cold_snapshot, missing_snapshot, sum_trend, odd_even_snapshot` |

### L3 — 飞书云盘（永久归档）

- 开奖快报 → 飞书云盘/OpenTaiji生态/一人AI公司/数据分析部/双色球/开奖快报/YYYY/
- 周报月报 → 飞书云盘/OpenTaiji生态/一人AI公司/数据分析部/双色球/分析报告/YYYY/
- 策略回测报告 → 按策略归档
- 年度总结 → 飞书云盘/OpenTaiji生态/一人AI公司/数据分析部/双色球/年度总结/

## 记忆同步

- L1→L2：每次开奖后(约21:20)，自动将最新开奖数据写入lottery_history表；每次军哥下单后，即时写入orders表
- L2→L3：每日23:59，将当天开奖快报同步到飞书云盘；每周日将策略快照指标写入indicators表
- L3回读：Agent启动时先读取最近30天orders和pnl，建立投注上下文；读取所有活跃策略

## 遗忘策略

- L1：会话结束自动遗忘
- L2：超过3年的开奖数据保留但可在日常统计中降权；超过1年未使用的策略标记为"归档"
- L3：永久不删，按年份归档
