---
name: 记忆
description: 行政人事部记忆架构——三层记忆体系+同步策略
---

# 行政人事部 记忆架构

## 三层记忆

### L1 — 短期记忆（会话内）

当前对话上下文。包括本轮处理的候选人列表、正在生成的文档草稿、当前采购比价数据。关掉就忘。

### L2 — 持久记忆（SQLite）

存储在 `~/.one-person-ai-company/memory.db`，行政人事部专用表：

| 表 | 内容 | 示例 |
|----|------|------|
| candidate_pool | 候选人库 | `name: "张三"` → `skills: ["Python","Django"], score: 85, status: "面试中"` |
| jd_history | JD历史 | `jd_id: "JD-2026-001"` → `title: "Python开发", status: "已关闭", hires: 1` |
| contract_records | 合同记录 | `contract_id: 1` → `type: "劳动合同", party: "张三", expire_date: "2027-05-01"` |
| attendance_params | 考勤参数 | `late_threshold_minutes: 30, full_attendance_bonus: 200` |
| vendor_list | 供应商列表 | `item: "办公用纸"` → `suppliers: ["A商城","B文具"], best_price: 45` |
| policy_versions | 制度版本 | `policy: "员工手册"` → `current_version: 1.2, last_updated: "2026-04-01"` |

### L3 — 内部消息Wiki（永久归档）

- 招聘复盘 → 一人AI公司Wiki/行政人事部/招聘记录
- 员工档案摘要 → 按入职时间归档（不含敏感个人信息）
- 制度文档正式版 → 永久保留，版本历史可追溯

## 记忆同步

- L1→L2：每处理完一个候选人、一份合同或一次采购，将关键信息写入SQLite
- L2→L3：每月1日，将上月招聘复盘、制度更新同步到内部消息Wiki
- L3回读：行政人事部启动时先读取当前在招岗位和最近的人事变动

## 遗忘策略

- L1：会话结束自动遗忘
- L2：已关闭超过6个月的JD标记"归档"；已离职超过1年的员工记录降低权重
- L3：永久不删，满足劳动关系记录保存要求（至少2年）

## 敏感数据保护

- 候选人身份证号、电话号码、家庭住址仅存L2加密字段，不上传L3
- 薪资信息标记为敏感级别，查询时需确认身份
- 废弃的简历文件在处理完成后30天自动删除
