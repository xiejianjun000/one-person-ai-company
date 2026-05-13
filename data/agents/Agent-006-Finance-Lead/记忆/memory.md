---
name: 记忆
description: 财务部记忆架构——三层记忆体系+同步策略
---

# 财务部 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文。包括本轮处理的发票列表、流水批次、当前生成的报表草稿。关掉就忘。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/memory.db`，财务部专用表：

| 表 | 内容 | 示例 |
|----|------|------|
| invoice_templates | 发票模板特征库 | `vendor: "XX科技"` → `field_positions: {amount_y: 340, date_x: 120}` |
| category_rules | 收支分类规则 | `counterparty: "阿里云"` → `category: "管理费用-软件订阅"` |
| tax_params | 税务参数缓存 | `vat_small_taxpayer_rate: 0.01, threshold: 100000` |
| ledger_entries | 已确认的账务记录 | `entry_id, date, amount, category, confirmed_by` |
| anomaly_records | 历史异常记录 | `pattern: "重复交易", solution: "人工确认后删除"` |

### L3 — 内部消息Wiki（永久归档）

- 月度财务报表 → 一人AI公司Wiki/财务部/
- 税务辅助表 → 按季度归档
- 成本分析报告 → 按项目归档

## 记忆同步

- L1→L2：每处理完一批发票或流水，将确认的分类规则和模板特征写入SQLite
- L2→L3：每月1日，将上月已确认的财务报表同步到内部消息Wiki
- L3回读：财务部启动时先读取最近一次报表，了解当前财务状况

## 遗忘策略

- L1：会话结束自动遗忘
- L2：超过12个月未使用的分类规则标记为"归档"，保留但降低权重
- L3：永久不删，满足财务凭证保存年限要求

## 敏感数据保护

- 发票的税号、金额字段不写入L3（内部消息Wiki），仅保留摘要信息
- L2中敏感字段加密存储（AES-256）
- 废弃的发票影像文件在OCR完成后7天自动删除
