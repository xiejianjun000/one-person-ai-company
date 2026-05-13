---
name: 工具
description: 数据分析部·双色球工具集——通用工具+双色球数据分析专属工具
---

# 数据分析部·双色球 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 双色球专属工具

### 数据采集

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| fetch_latest | 拉取最新一期开奖结果 | `fetch_latest(source="cwl/500/sina")` |
| fetch_history | 拉取指定期号范围的历史数据 | `fetch_history(start_period="2025001", end_period="2025120")` |
| fetch_verify | 多源交叉验证数据一致性 | `fetch_verify(period="2025120")` |
| data_integrity_check | 检查数据库完整性 | `data_integrity_check()` |

### 统计分析

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| hot_cold_report | 生成冷热号分析报告 | `hot_cold_report(window=30, weighted=True)` |
| missing_analysis | 生成遗漏值分析报告 | `missing_analysis(ball_type="red/blue")` |
| sum_trend_chart | 生成和值走势图 | `sum_trend_chart(periods=100, ma_lines=[10,30])` |
| odd_even_stats | 生成奇偶比分布统计 | `odd_even_stats(periods=50)` |
| zone_analysis | 生成区间分布分析 | `zone_analysis(periods=50)` |
| ac_value_track | 计算并追踪AC值走势 | `ac_value_track(periods=100)` |
| correlation_matrix | 红球间相关性矩阵 | `correlation_matrix(periods=500)` |

### 策略回测

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| backtest_run | 运行策略历史回测 | `backtest_run(strategy="...", start="2003001", end="latest")` |
| backtest_compare | 多策略回测结果对比 | `backtest_compare(strategies=[...])` |
| drawdown_analysis | 策略最大回撤分析 | `drawdown_analysis(strategy="...")` |
| sharpe_calc | 计算策略夏普比率 | `sharpe_calc(strategy="...", risk_free_rate=0.02)` |

### 号码推荐

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| combo_generate | 生成号码组合推荐(≤5组) | `combo_generate(strategies=[...], count=5)` |
| combo_explain | 解释每组号码的统计学依据 | `combo_explain(combo_id="...")` |
| combo_random_baseline | 生成随机组合作为对比基线 | `combo_random_baseline(count=5)` |

### 投注与盈亏

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| order_record | 记录军哥实际投注 | `order_record(numbers=[[r1..r6,b]], amount=10, channel="线下")` |
| auto_check | 开奖后自动兑奖 | `auto_check(period="2025120")` |
| pnl_report | 生成盈亏分析报告 | `pnl_report(range="month/week/quarter")` |
| budget_alert | 月度预算使用率检查 | `budget_alert()` |

### 报告输出

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| quick_report | 生成开奖后快报 | `quick_report(period="2025120")` |
| weekly_report | 生成每周走势周报 | `weekly_report(week="2025-W20")` |
| monthly_report | 生成月度分析报告 | `monthly_report(month="2025-05")` |
| disclaimer_append | 所有报告末尾追加风险警示 | `disclaimer_append(content="...")` |

### 数据库

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| db_query | 查询历史数据库 | `db_query(sql="SELECT ... FROM lottery_history")` |
| db_export | 导出数据为CSV/JSON | `db_export(format="csv", range="2020-2025")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |
