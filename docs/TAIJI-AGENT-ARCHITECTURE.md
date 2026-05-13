# TAIJI AGENT 统一基座架构设计

> 2026-05-07 军哥决策  
> 核心原则：Taiji Agent = Hermes能力栈 + Manus自主规划引擎 + 统一分身模型

---

## 一、当前现状：三线割裂

```
┌─────────────────────────┐
│  Hermes（=我，当前CLI）   │  ← 基座能力全有，但Dashboard没接
│  terminal/file/browser   │
│  feishu/120+skills       │
│  memory/delegation/cron  │
├─────────────────────────┤
│  OpenManus 提取项目       │  ← 自主规划引擎，Python独立跑
│  ReActAgent/ToolCallAgent│     端口9002，Dashboard没接
│  BaseTool/ToolCollection │
│  6角色Agent/SQLite记忆    │
├─────────────────────────┤
│  Dashboard CEO（王芳）    │  ← 阉割版，自调DeepSeek+模拟工具
│  ceo-chat/route.ts       │     既不走Hermes也不走Manus
│  5个模拟工具             │     fallback里还有假数据
└─────────────────────────┘
```

**根因**：V2.0蓝图画了分身模型，但没有实现桥接。三条线各自能跑，互不连通。

---

## 二、目标架构：统一基座

```
                       ┌──────────────┐
                       │   Dashboard   │  纯可视化外壳
                       │  (Next.js 14) │  不做AI逻辑
                       └──────┬───────┘
                              │ HTTP API (SSE流式)
                              ▼
┌─────────────────────────────────────────────────┐
│              TAIJI AGENT 基座                     │
│                                                   │
│  ┌─────────────────┐  ┌─────────────────────┐    │
│  │  Hermes 能力栈    │  │  Manus 自主规划引擎   │    │
│  │                  │  │                      │    │
│  │ terminal 执行     │  │ ReActAgent 循环      │    │
│  │ file 读写         │  │ ToolCallAgent 工具链  │    │
│  │ browser 操控       │  │ PlanningFlow 多步编排 │    │
│  │ feishu 集成       │  │ PlanStepStatus 状态机 │    │
│  │ 120+ skills       │  │ 任务分解+依赖管理     │    │
│  │ memory 持久记忆    │  │ 自主纠错+重试        │    │
│  │ delegate_task     │  │ Iron Law 调试协议     │    │
│  │ cron 定时          │  │                      │    │
│  │ web_search        │  │                      │    │
│  │ gateway 多平台     │  │                      │    │
│  └─────────────────┘  └─────────────────────┘    │
│                                                   │
│  ┌─────────────────────────────────────────┐     │
│  │            统一 LLM 层（DeepSeek）         │     │
│  └─────────────────────────────────────────┘     │
│                                                   │
│  ┌─────────────────────────────────────────┐     │
│  │            分身层                          │     │
│  │  CEO(王芳) CTO CFO COO CMO ...           │     │
│  │  每个分身 = SOUL.md(人格滤镜) + 继承全部能力栈  │     │
│  └─────────────────────────────────────────┘     │
└─────────────────────────────────────────────────┘
```

---

## 三、Hermes 核心能力（已具备，需暴露为API）

| 能力 | 当前状态 | 暴露方式 |
|------|---------|---------|
| terminal 执行 | ✅ 基座已有 | `hermes -z "跑这个命令"` 或 Dashboard API |
| file 读写 | ✅ 基座已有 | 同上 |
| browser 操控 | ✅ Chrome扩展已装 | 同上 |
| feishu 集成 | ✅ token已授权 | 同上 |
| 120+ skills | ✅ skills目录 | 基座加载后自动可用 |
| memory 持久记忆 | ✅ SQLite FTS5 | 基座自带 |
| delegate_task | ✅ 子Agent委派 | 基座自带 |
| cron 定时 | ✅ 已配置 | 基座自带 |
| web_search | ✅ DuckDuckGo | 基座自带 |

---

## 四、Manus 核心能力（已提取，需融入基座）

| Manus 能力 | 已提取位置 | 融入方式 |
|-----------|----------|---------|
| ReActAgent 循环 | `~/workspace/one-person-ai-company/core/agent/base.py` | 融入基座的tool-calling循环 |
| ToolCallAgent 工具链 | `core/agent/toolcall.py` | 基座已有同等能力，不需重复 |
| PlanningFlow 编排 | `app/flow/planning.py` | 融入基座的delegate_task + OPC Phase 0-5 |
| 任务状态机 | PlanStepStatus | 基座的process管理可对应 |
| 自主纠错 | max_steps+重试 | 融入基座的Iron Law（失败2次停） |
| MCP 集成 | `app/tool/mcp.py` | 基座已有native-mcp |

---

## 五、实施路线

### P1：搭桥 —— Dashboard CEO 接基座（本周）

改 `dashboard/src/app/api/ceo-chat/route.ts`：
- 不再自调DeepSeek + 模拟工具
- 改为转发到 Hermes Dashboard API（`localhost:9119`）或 `hermes -z` CLI
- 基座返回真实结果（终端/文件/飞书/技能真实执行）
- 保持 SSE 流式输出格式不变

### P2：融入 Manus 规划引擎（下周）

- 把 Manus 的 ReActAgent 自主规划能力集成到基座的委托执行层
- CEO收到复杂任务 → 基座用ReAct循环拆解 → 分派给分身执行
- 融入 OPC v5.3 的 Phase 0-5 编排协议

### P3：分身孵化自动化（两周内）

- CEO通过基座真实能力 spawn 新Agent
- 自动生成 SOUL/技能/知识/工具/记忆 5文件
- Dashboard刷新可见

### P4：完整运营闭环（一个月）

- 支付宝小额支付
- CFO自动记账
- 每日经营会（WFGY防虚幻过滤）
- Agent心跳监控

---

## 六、关键决策记录

1. **不做三个项目，做一个基座**：Hermes能力栈 + Manus规划引擎 → 统一 Taiji Agent 基座
2. **Dashboard 是外壳不是引擎**：所有AI逻辑在基座，Dashboard只是展示和输入
3. **分身继承，不构建**：每个分身出生就有完整能力栈，SOUL.md只是人格滤镜
4. **先搭桥再完善**：P1先把Dashboard CEO接到基座，不求完美，先通再优
