# 25团队 → 一人公司：融合真相

> 2026-05-12 | 之前太虚了，这次直击本质

---

## 两个世界的对比

```
WorkBuddy 世界（CodeBuddy环境）         一人公司世界（Hermes环境）
─────────────────────────────────     ─────────────────────────
                                       
Orchestrator SKILL.md                 CEO system prompt
  ├─ 5阶段SOP                          ├─ "建部门、建项目、派任务"
  ├─ TeamCreate并行调度                ├─ hermes -z 启动子Agent
  ├─ 结果收集+传递                     └─ 没有SOP模板
  └─ 最终报告整合
                                       
11个 agent.md                        8个 SOUL.md
  ├─ market-analyst: 技术指标            ├─ Agent-004: 技术架构总监
  ├─ fundamentals-analyst: 财报          ├─ Agent-006: 财务风控总监
  └─ ...11个专业角色                     └─ ...都是通用角色

100+ SKILL.md                         Hermes skills
  ├─ DCF模型、并购模型、审计...          ├─ terminal, web_search...
  └─ 高度专业化                          └─ 通用工具
```

**差距一目了然**：一人公司的Agent有"人格"但没"专业"，CEO有"调度权"但没"SOP"。

---

## 融合：把WorkBuddy的专业能力注入一人公司

### 第一步：100+ Skills → 技能市场

把 `workbuddy-skills-plugins` 全部搬到一人公司的技能加载路径：

```
一人公司现在                       融合后
──────────                       ──────────
CEO能用的技能:                    CEO能用的技能:
  terminal                         terminal
  web_search                       web_search  
  file_write                       file_write
  browser                          browser
  delegate_task                    delegate_task
                                   +
  ── 技能市场新增 ──
  DCF估值模型 (dcf-model)
  并购模型 (merger-model)
  财务报表分析 (financial-statements)
  审计支持 (audit-support)
  竞品分析 (competitive-analysis)
  用户研究 (user-research)
  投资备忘录 (ic-memo)
  交易分析SOP (trading-analysis)  ← Orchestrator!
  ...共100+个专业技能
```

### 第二步：166个Agent → 专业人设

把 `workbuddy-expert-teams/teams/*/agents/*.md` 转换成一人公司的 SOUL.md：

```
转换前（WorkBuddy）:                转换后（一人公司 SOUL.md）:
─────────────────                  ─────────────────────────
# 市场技术分析师                     ## 称呼
- 分析价格走势和技术指标              我是市场技术分析师，专长技术指标分析。
- 计算50日SMA、RSI、MACD...
- 输出 [市场技术分析报告]            ## 核心能力
                                   基於Taiji Agent基座 + 金融分析技能。
                                   专长：OHLCV数据分析、趋势识别、
                                   支撑/阻力位、动量信号、金叉/死叉。
                                   
                                   ## 可用技能
                                   - neodata-financial-search (金融数据)
                                   - trading-analysis (Orchestrator调度)
                                   
                                   ## 约束
                                   1. 真实不忽悠
                                   2. 数据驱动，不主观臆断
                                   3. 输出需结构化
```

### 第三步：Orchestrator SOP → CEO运营模板

把 `trading-analysis/SKILL.md` 的5阶段SOP变成CEO的"运营模板"：

```
现在CEO被问到"分析股票":
  → 不知道怎么做，随便答几句

融合后CEO被问到"分析股票":
  → 加载 trading-analysis 技能
  → 按SOP执行5阶段:
  
  Phase 1: delegate_task 并行启动4个分析师
    ├─ market-analyst (技术面)
    ├─ fundamentals-analyst (基本面)
    ├─ news-analyst (新闻)
    └─ sentiment-analyst (情绪)
    
  Phase 2: 收集结果 → 顺序启动辩论
    bull-researcher → bear-researcher → research-manager
    
  Phase 3: trader → 交易决策
  
  Phase 4: 并行启动3个风险评估
    aggressive / conservative / neutral → risk-manager
    
  Phase 5: CEO整合 → 结构化报告
```

---

## 具体改动（3个文件 + 1个目录）

### 1. 新增 `data/skill-marketplace/` 

把workbuddy-skills-plugins的100+ SKILL.md搬进来：
```
data/skill-marketplace/skills/
├── finance/
│   ├── dcf-model/SKILL.md
│   ├── merger-model/SKILL.md
│   └── ...
├── product-management/
│   ├── competitive-analysis/SKILL.md
│   └── ...
└── trading-analysis/SKILL.md  ← Orchestrator模板
```

### 2. 修改 `hermes-home/SOUL.md`

给CEO注入"技能市场意识"：
```
## 运营能力（新增）

当董事长要求专业领域分析时，你应该：
1. 扫描 data/skill-marketplace/skills/ 找匹配的Orchestrator技能
2. 按SOP分阶段调度子Agent（用 delegate_task 并行）
3. 收集结果 → 下一阶段 → 最终整合
4. 输出结构化报告

目前已上架的专业团队：
- 交易分析: 11人团队，5阶段SOP
- 财务报表分析: 审计/对账/差异分析
- 投行: 买方清单/CIM/并购模型
- 私募股权: DD清单/交易筛选/IC备忘录
...
```

### 3. 修改 `src/lib/init-system.ts`

新增 `loadSkillMarketplace()` 函数，让Agent初始化时自动匹配专业skills。

### 4. Dashboard `/skills` 页面

从简单的技能列表 → 技能市场，显示100+可加载技能。

---

## 一句话总结

**之前**：一人公司的Agent是"有名字的通用AI"——能聊天但不能做专业的事。

**之后**：一人公司的Agent是"有专业技能的领域专家"——能做DCF估值、能写投资备忘录、能审查代码安全、能分析财务报表。

WorkBuddy的25个团队提供了**组织结构**，100+ Skills提供了**专业能力**，Orchestrator提供了**协作SOP**。三者合一 = 一人公司从"草台班子"升级为"专业团队"。

---

## 与virtual-team的关系

virtual-team（SaaS平台）的Turborepo架构可以后续采用，但**当前不需要**。它提供的是基础设施（支付/数据库/GitHub集成），而25个团队+100+Skills才是直接提升Agent能力的"内容资产"。
