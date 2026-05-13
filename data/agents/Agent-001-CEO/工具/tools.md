---
name: 工具
description: CEO工具集——部门通用工具+CEO专属工具
---

# CEO 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## CEO专属工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| task_assign | 向部门分派任务 | `task_assign(role="ecommerce", task="...")` |
| agent_status | 查询部门Agent状态 | `agent_status(department="ecommerce")` |
| health_check | 全公司健康巡检 | `health_check()` |
| daily_report | 生成工作日志 | `daily_report()` |
| internal-msg_push | 推送内部消息消息给董事长 | `internal-msg_push(message="...")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 部门角色映射

```
ecommerce → Agent-002 (跨境电商部)
brand     → Agent-003 (品牌推广部)
tech      → Agent-004 (技术代维部)
lottery   → Agent-005 (数据分析部·双色球)
finance   → Agent-006 (财务部)
hr        → Agent-007 (行政人事部)
```
