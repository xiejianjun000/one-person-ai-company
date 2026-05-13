# 25团队融合 + 架构问题 — 深度梳理

> 2026-05-12 | 全面代码审计结果

---

## 一、数据源错位问题（最严重）

### 现状

```
右侧栏 Dashboard 读的:            CEO 实际使用的:
─────────────────────────         ──────────────────
SOUL.md  → data/agents/CEO/SOUL   hermes-home/SOUL.md ← 不同文件!
USER.md  → data/memory/USER.md    hermes-home/memories/ ← 已被删除
MEMORY.md→ data/memory/MEMORY.md  hermes-home/memories/ ← 已被删除
```

### 两套SOUL.md内容完全不同

| 文件 | 内容 | 问题 |
|:---|:---|:---|
| `hermes-home/SOUL.md` | "你是一名AI公司的CEO。你务实、直接..." | ← **CEO真正用的**。纯净，不知道公司名/CEO名 |
| `data/agents/.../SOUL.md` | "我是小林，湖南广通众创环境科技有限公司的CEO" | ← **Dashboard展示的**。含具体人名，但CEO看不到 |

### 根因链

```
1. ceo-chat/route.ts 启动 hermes_stream.py，设 HERMES_HOME=hermes-home/
2. Hermes框架自动 → hermes-home/memories/ 写记忆 ✓
3. 对话结束后 → route.ts 第180行: rm -rf ...sessions/* ...memories ...cache/* ← 删了!
4. Dashboard右侧栏 → memory/route.ts 读 data/memory/ ← 这个目录从未被CEO写入
5. 结果: 右侧栏显示的内容和CEO实际记忆完全脱节
```

### 修复方案（3处改动）

**A. ceo-chat/route.ts 第180行：保护记忆**

```typescript
// 改前:
execSync("rm -rf ...sessions/* ...memories ...cache/* ...")

// 改后: 只清临时文件，保留memories
execSync("rm -rf " + [
  path.resolve(HERMES_HOME, "sessions/*"),
  path.resolve(HERMES_HOME, "cache/*"),
  path.resolve(HERMES_HOME, ".skills_prompt_snapshot.json"),
  path.resolve(HERMES_HOME, "models_dev_cache.json"),
].join(" "), { timeout: 3000 })
```

**B. memory/route.ts 第5行：路径指向 hermes-home**

```typescript
// 改前:
const MEMORY_DIR = path.join(process.cwd(), "data", "memory")

// 改后:
const HERMES_HOME = path.resolve(process.cwd(), "..", "hermes-home")
const MEMORY_DIR = path.join(HERMES_HOME, "memories")

// SOUL.md 读路径改为:
path.join(HERMES_HOME, "SOUL.md")
```

**C. ceo-chat/route.ts：sync SOUL.md**

```typescript
// 在CEO改名/公司改名时，同时更新 hermes-home/SOUL.md
// 当前只更新了 data/agents/Agent-001-CEO/人格/SOUL.md
// 需要也更新 hermes-home/SOUL.md（CEO实际读取的）
```

---

## 二、调度引擎问题

### 已完成的

| 文件 | 行数 | 内容 | 状态 |
|:---|:---:|:---|:---|
| `src/lib/team-scheduler.ts` | 376 | 完整4层调度引擎 | ✅ 代码完成 |
| `src/data/team-profiles.json` | 1902 | 17个团队99个Agent | ✅ 数据完成 |

### 未完成 / 有问题

| 问题 | 严重度 | 详情 |
|:---|:---:|:---|
| **未接入ceo-chat** | 🔴 阻塞 | `ceo-chat/route.ts` 没有 `import` 调度引擎。代码写好了但没用上 |
| **agent文件路径错** | 🟡 功能 | `buildCapabilityPrompt()` 读 `${agentsDir}/${team.id}/${lead.id}.md`，但agent文件在 `skill-marketplace/teams/` 下，不在 `data/agents/` 下。导致永远读取失败，agentInstructions 永远为空 |
| **管线硬编码** | 🟡 维护 | `planPipeline()` 用 switch-case，新增团队需改代码 |
| **关键词分类粗糙** | 🟢 优化 | `classifyTask()` 只做 includes 匹配，跨类别词会导致误判 |

### 调度引擎接入路线

```typescript
// ceo-chat/route.ts send() 中新增（约30行）:
import { route } from '@/lib/team-scheduler'
import teamProfiles from '@/data/team-profiles.json'

// 在 system prompt 构建后:
const routing = route(teamProfiles, lastMessage, AGENTS_DIR)

if (routing.topTeam && routing.mode !== 'roleplay') {
  opsCapability += '\n\n' + routing.capabilityPrompt
  if (routing.mode === 'pipeline') {
    opsCapability += '\n\n## 当前任务管线\n'
    routing.pipeline.forEach((s, i) => {
      opsCapability += `${i+1}. ${s.displayName}: ${s.instruction}\n`
    })
  }
}
```

---

## 三、17个团队选择的合理性分析

| 类别 | 选了 | 没选 | 判断 |
|:---|:---|:---|:---|
| 产品设计 | product-strategy-team | ai-content-creator-team | ✅ 合理，先上核心产品团队 |
| 技术工程 | EngineeringAssurance/SoftwareWorkshop/RUM | software-company/DesignEngine | ⚠️ software-company是最通用的，建议加上 |
| 金融投资 | AShareAnalysis | investment-masters(21人)/trading-agent(12人)/stock-partner | ⚠️ trading-agent是唯一有完整Orchestrator SOP的团队，不选可惜 |
| 数据智能 | AiDataCopilot | gpt-researcher-team | ✅ 合理 |
| 营销增长 | 全选3个 | - | ✅ 完整 |
| 行业顾问 | OpcTeam + 新增"福帮手" | - | ✅ OpcTeam是一人公司方法论核心 |

**建议**: 至少补充 `trading-agent`（唯一带完整SOP的Orchestrator），它定义了5阶段并行调度模式，可以作为其他团队Orchestrator的参考模板。

---

## 四、与一人公司现有Agent体系的关系

### 两条Agent流水线（当前未统一）

```
Pipeline A（现有）:
  data/agents/Agent-004-TechService-Lead/
    ├── 人格/SOUL.md    ← 一人公司格式
    ├── 技能/SKILL.md
    ├── 记忆/MEMORY.md
    └── 用户/USER.md

Pipeline B（WorkBuddy）:
  skill-marketplace/teams/SoftwareWorkshop/
    ├── manifest.json   ← 团队元数据
    └── agents/
        ├── gstack-lead.md      ← WorkBuddy格式（薄角色卡）
        └── gstack-qa-lead.md
```

**融合策略**：调度引擎做桥接层，不要求两套Agent格式统一。当董事长触发调度时，引擎读 WorkBuddy 的 agent.md 提取角色信息 → 注入到CEO的system prompt → CEO以该角色视角回复。Agent本身不需要改格式。

---

## 五、实施优先级

| 优先级 | 任务 | 改动量 | 产出 |
|:---:|:---|:---|:---|
| **P0** 🔴 | 修复右侧栏数据源错位 | 3处改动，~15行 | 右侧栏显示CEO真实记忆 |
| **P0** 🔴 | 保护CEO记忆不被删除 | 1处改动，~5行 | CEO对话中学到的信息持久化 |
| **P1** 🟡 | 调度引擎接入ceo-chat | 1处改动，~30行 | CEO能自动调度17个团队 |
| **P1** 🟡 | 修复agent文件路径 | 1处改动，~3行 | Agent指令能正确加载 |
| **P2** 🟢 | 管线配置化（去硬编码） | 重构planPipeline | 新团队自带管线定义 |
| **P3** 🟢 | 补充trading-agent | 加1个团队profile | 最佳Orchestrator SOP模板 |

---

*分析结束。要我从P0开始动手修吗？*
