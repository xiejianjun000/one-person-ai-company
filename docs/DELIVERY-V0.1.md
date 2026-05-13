# 一人AI公司 — 交付文档 V0.1

## 概述

把 OpenManus 的自主Agent引擎核心提取出来，按"一人AI公司"的架构重新组织——军哥一个人管理，AI Agent 当员工干活。

## 文件结构

```
~/workspace/one-person-ai-company/
├── main.py                    # CLI入口（交互/单任务/心跳守护三模式）
├── company.py                 # 公司编排器——CEO分派、任务追踪、跨Agent协调
├── pyproject.toml             # Python包配置
├── README.md                  # 使用文档
│
├── core/                      # 核心引擎（从OpenManus提取+改造）
│   ├── agent/
│   │   ├── base.py            # ReAct Agent基类（Think→Act→Observe循环）
│   │   └── toolcall.py        # ToolCallAgent（LLM+工具调用）
│   ├── llm/
│   │   └── client.py          # LLM客户端（DeepSeek/MiniMax/OpenAI兼容）
│   ├── tool/
│   │   ├── base.py            # BaseTool + ToolCollection
│   │   └── company_tools.py   # 公司专用工具（Shell/文件/搜索/Python/任务分派）
│   └── memory/
│       └── manager.py         # 持久记忆（SQLite·跨会话不丢失）
│
└── roles/                     # 角色Agent（6个AI员工）
    └── __init__.py
        ├── DeveloperAgent     # 研发——写代码/建功能
        ├── QAAgent            # 测试——质量把关
        ├── DevOpsAgent        # 运维——部署/监控
        ├── SalesAgent         # 销售——投标方案/营销
        ├── SupportAgent       # 客服——答疑/文档
        └── CEOAgent           # CEO——决策/分派/汇报
```

## 核心模块对比

| 模块 | OpenManus 原版 | 一人AI公司版 |
|------|---------------|-------------|
| Agent引擎 | ReActAgent→ToolCallAgent→Manus | 同架构，改为多角色继承 |
| 工具系统 | BaseTool + ToolCollection | 同接口，新增公司专用工具集 |
| 任务编排 | PlanningFlow（plan-based） | Company Orchestrator（CEO驱动） |
| 记忆 | 无持久化（Message list） | SQLite持久记忆，跨会话 |
| Sandbox | Daytona（硬依赖） | 移除，本地shell直连 |
| 多Agent | PlanningFlow多executor | 角色注册表 + CEO分派 |
| Web面板 | 无原生 | 待建（Next.js 14） |

## 关键设计决策

1. **CEO驱动**：军哥→CEO→角色Agent，CEO负责拆解和分派，军哥不需要管内部协调
2. **5分钟心跳**：daemon模式自动巡检，CEO主动发现pending任务、检查系统健康
3. **工具集分离**：标准Agent用5个工具（Shell/FileRead/FileWrite/WebSearch/PythonExec），CEO多一个TaskAssign
4. **记忆三层**：memories（键值对）+ tasks（任务记录）+ knowledge（知识库）
5. **LLM客户端**：OpenAI兼容协议，默认DeepSeek，可切MiniMax/其他

## 与OpenTaiji生态的对接

- 一人AI公司 = 运营层（卖什么、怎么卖、谁来做）
- AI Agent SDK = 产品层（多智能体编排、API聚合、验证引擎）
- 通信网关 = 消息调度层
- 客户案例 = 按行业定制

## 下一步

1. **Web控制台**（Next.js 14 企业面板，P4）
2. **真实任务测试**（让Sales写投标方案、Developer改代码）
3. **Git仓库建仓**（推送到 xiejianjun000/one-person-ai-company）
4. **飞书通知集成**（任务完成自动推送）
5. **知识库对接**（喂入行业法规文档、产品知识库）
