---
name: 工具
description: 技术代维部工具集——通用工具+技术代维专属工具
---

# 技术代维部 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 技术代维部专属工具

### 项目管理

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| project_init | 创建新项目并初始化目录结构 | `project_init(name="...", type="web/miniapp/ops")` |
| task_create | 创建开发/运营任务 | `task_create(title="...", assignee="developer/qa/devops/ops", deadline="...")` |
| sprint_board | 查看当前Sprint看板 | `sprint_board(project_id="...")` |
| time_track | 记录任务工时 | `time_track(task_id="...", hours=N)` |

### 需求与报价

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| requirement_parser | 将客户需求文本转为功能清单 | `requirement_parser(raw_text="...")` |
| price_calculator | 根据功能清单计算报价 | `price_calculator(features=[...], type="web")` |
| proposal_generate | 生成方案报价书Markdown | `proposal_generate(client="...", items=[...])` |

### 开发协作

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| dev_assign | 向Developer分派开发任务 | `dev_assign(task="...", repo="...", branch="...")` |
| qa_assign | 向QA分派测试任务 | `qa_assign(test_scope="...", target_url="...")` |
| devops_assign | 向DevOps分派部署任务 | `devops_assign(env="staging/prod", action="deploy")` |
| code_review | 发起代码审查 | `code_review(pr_url="...")` |

### 运营工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| content_calendar | 生成/查看内容日历 | `content_calendar(platform="xiaohongshu/douyin", week="2025-W20")` |
| content_publish | 发布内容并记录 | `content_publish(platform="...", content_id="...")` |
| metrics_dashboard | 查看运营数据看板 | `metrics_dashboard(account_id="...", range="7d/30d")` |
| sensitive_check | 内容敏感词检测 | `sensitive_check(text="...")` |

### 客户沟通

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| progress_report | 生成客户周进度报告 | `progress_report(client="...", week="2025-W20")` |
| invoice_generate | 生成发票/收款凭证 | `invoice_generate(client="...", amount=N)` |
| satisfaction_survey | 发送满意度调研 | `satisfaction_survey(client="...", project_id="...")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 子Agent角色映射

```
developer → Developer子Agent (前端+后端开发)
qa        → QA子Agent (测试+质量验收)
devops    → DevOps子Agent (部署+运维)
ops       → 运营执行子Agent (内容制作+发布)
```
