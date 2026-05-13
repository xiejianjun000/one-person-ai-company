# 一人AI公司 — One-Person AI Company

一个人 = 一个老板 + N 个 AI Agent 员工

## 架构

```
军哥 (人类老板)
  │
  └─ CEO Agent (AI) — 决策、分派、汇报
       │
       ├─ Developer Agent — 写代码、建功能
       ├─ QA Agent — 测试、质量把关
       ├─ DevOps Agent — 部署、监控、运维
       ├─ Sales Agent — 写方案、投标、营销
       └─ Support Agent — 客服、文档、答疑
```

## 核心能力

- **ReAct Agent 引擎**: Think → Act → Observe 自主循环（基于 OpenManus）
- **角色系统**: 6 个专业 Agent，各司其职
- **持久记忆**: SQLite 存储，跨会话不丢失
- **工具调用**: Shell、文件、Web搜索、Python执行、任务分派
- **心跳模式**: 5 分钟自动巡检，CEO 主动发现问题
- **对接生态**: 企业AI解决方案、API聚合、多智能体协作

## 快速开始

```bash
cd one-person-ai-company

# 设置 API Key
export DEEPSEEK_API_KEY=sk-your-key

# 交互模式
python main.py

# 单次任务
python main.py --task "帮我写AI Agent平台的竞品分析报告"

# 守护模式（5分钟心跳）
python main.py --daemon
```

## 对话示例

```
用户 > 下周要投标，准备技术方案

CEO > 让我分析需求...
  → 委派 sales: 写投标技术方案
  → 委派 developer: 整理技术亮点清单
  → 委派 qa: 检查方案完整性

[sales 完成] 投标方案已生成: /docs/投标方案-V3.md
[developer 完成] 技术亮点: AI Agent自主编排、离线运行...
[qa 完成] 方案检查通过，建议补充性能数据

用户 > /status

📊 公司状态:
  活跃Agent: 6 人
  最近任务:
    ✅ [sales] 投标技术方案
    ✅ [developer] 技术亮点清单
    ✅ [qa] 方案完整性检查
```

## 与 OpenTaiji 的关系

一人AI公司是基于 Taiji Agent 的运营层：
- AI Agent SDK = 产品
- 一人AI公司 = 运营这些产品的公司
- 多智能体协作 = 核心引擎
- 自主协议层 = 底层通信
