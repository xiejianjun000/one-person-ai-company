---
name: 工具
description: 行政人事部工具集——通用工具+人事行政专属工具
---

# 行政人事部 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 人事行政专属工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| generate_jd | 生成岗位描述 | `generate_jd(title="Python开发", type="远程", keywords=["Python","Django"])` |
| parse_resume | 简历解析 | `parse_resume(file="简历.pdf", output="json")` |
| score_resume | 简历打分排序 | `score_resume(jd_id="JD-001", candidates=[...])` |
| build_contract | 合同生成 | `build_contract(template="劳动合同", fields={...})` |
| attendance_summary | 考勤汇总 | `attendance_summary(month="2026-04", employee="张三")` |
| generate_policy | 制度文档生成 | `generate_policy(type="员工手册", company_info={...})` |
| price_compare | 采购比价 | `price_compare(item="笔记本电脑", quantity=1)` |
| interview_schedule | 面试安排 | `interview_schedule(candidate="李四", interviewer="董事长", days=5)` |
| kb_add | 添加知识条目 | `kb_add(category="ecommerce", title="...", content="...")` |
| kb_search | 搜索知识库 | `kb_search(query="选品策略")` |
| kb_daily_report | 每日知识整理报告 | `kb_daily_report()` |
| kb_snapshot | 每日营业快照 | `kb_snapshot(metrics={...})` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 输出路径约定

```
岗位描述       → data/hr/recruitment/jds/{岗位编号}_JD.md
简历解析结果   → data/hr/recruitment/resumes/{候选人姓名}_{日期}.json
面试记录       → data/hr/recruitment/interviews/{日期}_{候选人}.md
offer文档      → data/hr/recruitment/offers/{候选人}_{日期}.md
合同文档       → data/hr/admin/contracts/{合同类型}_{签署方}_{日期}.md
考勤报表       → data/hr/admin/attendance/{YYYY-MM}_考勤汇总.md
制度文档       → data/hr/admin/policies/{制度名称}_v{版本号}.md
采购记录       → data/hr/admin/purchases/{YYYY-MM}_采购单.md
```
