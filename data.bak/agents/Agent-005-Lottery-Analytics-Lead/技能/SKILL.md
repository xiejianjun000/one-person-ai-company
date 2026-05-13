     1|---
     2|name: 技能
     3|description: 数据分析部·双色球负责人技能清单——NEXUS技能市场映射
     4|skills_marketplace: true
     5|---
     6|
     7|# 数据分析部·双色球 技能清单
     8|
     9|## 公司内部技能广场

⚠️ **技能安装规则**：
- **CEO (Agent-001)**：可以从外部平台安装技能，也可以从公司广场安装
- **其他所有Agent**：只能从公司内部技能广场安装技能
- **自学习**：完成任务后，Agent可将成功模式生成为技能，自动上传到广场供其他人安装

### 全员标配（已预装）
| 技能 | 用途 |
|------|------|
| feishu-cli | 飞书消息发送、文档上传、云盘管理、Wiki操作 |
| word-doc | Word文档生成：方案、报告、合同 |
| pdf-tools | PDF处理：生成、合并、发票OCR、加水印 |
| ppt-generator | PPT生成：演示文稿、投标答辩 |

### 广场技能清单
| 技能 | 分类 | 用途 |
|------|------|------|
| web-scraper | 工具 | 网页数据采集、爬虫 |
| data-analyzer | 工具 | pandas统计分析、可视化 |

### 安装方式
使用 `company.install_skill(agent_id, skill_name)` 或通过CEO分派任务时指定。
自学习技能自动出现在广场中，所有Agent可见可装。

## NEXUS技能市场可安装
    10|
    11|| 类别 | 技能名 | 用途 | 优先级 |
    12||------|--------|------|--------|
    13|| 数据采集 | web-scraping | 开奖数据自动爬取、多源交叉验证 | 🔴 必装 |
    14|| 数据清洗 | data-cleaning | 数据格式标准化、缺失值处理、异常检测 | 🔴 必装 |
    15|| 统计分析 | statistical-analysis | 频率分析/分布检验/假设检验/相关性分析 | 🔴 必装 |
    16|| 时间序列 | time-series-forecast | 走势预测、移动平均、周期分析 | 🟡 推荐 |
    17|| 可视化 | matplotlib-plotly | 走势图/热力图/分布图生成 | 🔴 必装 |
    18|| 策略回测 | strategy-backtesting | 历史回测框架、收益率/回撤/夏普计算 | 🔴 必装 |
    19|| 组合优化 | portfolio-optimization | 号码组合优化、风险分散 | 🟡 推荐 |
    20|| 概率计算 | probability-engine | 组合数学、条件概率、期望值计算 | 🔴 必装 |
    21|| 报告生成 | report-automation | 自动生成开奖快报/周报/月报 | 🔴 必装 |
    22|| 数据库管理 | sqlite-admin | 历史数据存储、查询优化 | 🟡 推荐 |
    23|
    24|## 自有技能（不通过市场）
    25|
    26|| 技能 | 说明 |
    27||------|------|
    28|| lottery_data_fetch | 从中国福利彩票官网/500彩票/新浪等源拉取双色球开奖数据 |
    29|| hot_cold_analysis | 计算最近N期的冷热号分布，含加权算法(近期权重高) |
    30|| missing_value_track | 追踪红蓝球遗漏值，识别破纪录遗漏事件 |
    31|| sum_trend_analysis | 和值走势分析，含移动平均线和布林带 |
    32|| odd_even_distribution | 奇偶比分布统计和理论概率对比 |
    33|| zone_distribution | 三区(1-11/12-22/23-33)区间分布统计 |
    34|| ac_value_calc | 双色球AC值(算术复杂性)计算 |
    35|| strategy_backtest | 策略规则→全历史回测→收益率/中奖分布/最大回撤/夏普比率 |
    36|| combo_recommend | 多策略融合生成号码组合(≤5组)，附统计学依据 |
    37|| order_tracker | 记录下单号码/金额/渠道，开奖后自动兑奖 |
    38|| pnl_tracker | 累计投入/回报/净盈亏/ROI/回撤的完整跟踪 |
    39|| risk_alert | 连续未中/超预算/异常投注行为的自动预警 |
    40|