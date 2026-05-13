# 25团队融入一人公司项目 — 全景分析

> 分析日期: 2026-05-12  
> 源仓库: virtual-team / workbuddy-expert-teams / workbuddy-skills-plugins

---

## 一、三仓库全景

```
┌──────────────────────────────────────────────────────────────────┐
│                     WorkBuddy 生态总览                             │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  📦 virtual-team                 SaaS平台（基础设施）             │
│  ├─ Turborepo monorepo (115文件)                                 │
│  ├─ Next.js 15 + Fastify + tRPC + Prisma + Stripe                │
│  ├─ 50+ AI 智能体架构蓝图（gstack/Superpowers/Compound）          │
│  └─ 状态: ⚠️ 架构框架完成，实际Agent代码待填充                    │
│                                                                  │
│  📦 workbuddy-expert-teams       25专家团队（人力资源池）          │
│  ├─ 11个类别 × 25个团队 = 166个Agent定义                         │
│  ├─ 每个团队: manifest.json + agents/*.md + plugin.json          │
│  ├─ 格式: WorkBuddy插件标准（与CodeBuddy兼容）                   │
│  └─ 状态: ✅ 完整可用的Agent模板库                                │
│                                                                  │
│  📦 workbuddy-skills-plugins      19技能插件（能力扩展包）         │
│  ├─ data-analysis / data 两大分类                                │
│  ├─ SKILL.md + references + scripts 标准格式                     │
│  └─ 状态: ✅ 完整可用                                             │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 二、一人公司现有架构

```
一人AI公司 (one-person-ai-company)
├── Dashboard (Next.js)
│   ├── 公司名 + CEO名 + 4部门（总经办/行政人事部/财务部/技术部）
│   ├── CEO聊天 (SSE流式，hermes -z → hermes_stream.py)
│   ├── 日程管理（日历+三层cron任务）
│   ├── 会话管理（多会话CRUD）
│   └── 右侧记忆面板（SOUL/USER/MEMORY/FILES）
├── data/agents/ (8个Agent模板)
├── agent-state.json (简单状态: departments/projects/schedules)
├── meeting-room/ (每日经营会引擎)
└── hermes-home/ (CEO独立Hermes配置)
```

**核心问题**：
- 只有4个部门，无法动态扩展
- Agent模板只有8个（技术+财务+行政）
- 没有"技能广场"/"团队市场"——CEO只能用手头的Agent
- 没有外部Agent团队的接入标准

---

## 三、25个团队分类详情（166个Agent）

| 类别 | 团队数 | Agent数 | 代表团队 |
|:---|:---:|:---:|:---|
| 产品设计 | 2 | 11 | 产品战略(6)、AI内容创作(5) |
| 技术工程 | 5 | 26 | 工程保证(6)、软件工坊(6)、设计引擎(6) |
| 金融投资 | 4 | 48 | 投资大师(21)、A股分析(8)、交易Agent(12) |
| 数据智能 | 2 | 13 | 数据副驾(6)、GPT研究员(7) |
| 营销增长 | 3 | 17 | SEO内容(7)、营销活动(5)、内容分发(5) |
| 内容创作 | 3 | 16 | 内容变现(5)、社交互动(5)、IP库(6) |
| 销售商务 | 1 | 5 | 销售战斗(5) |
| 运营人力 | 1 | 5 | HR运营(5) |
| 项目质量 | 1 | 4 | 开放文档(4) |
| 法务安全 | 2 | 12 | 法律团队(6)、税务合规(6) |
| 行业顾问 | 1 | 9 | **一人公司专家团✨**(9) |

### 🔥 最直接相关的团队

| 团队 | Agent数 | 与一人公司的关系 |
|:---|:---:|:---|
| **OpcTeam (一人公司专家团)** | 9 | 直接基于"一人企业方法论"，资源盘点→利基→MVP→转化→复盘 |
| **product-strategy-team** | 6 | 产品舵手+竞品分析+需求分析+路线图+用户研究+数据分析 |
| **EngineeringAssuranceTeam** | 6 | 架构师+代码审查+测试+SRE+技术文档 |
| **SoftwareWorkshop** | 6 | 基于gstack的产品评审/代码审查/安全审计/QA/设计系统/调试 |
| **HrOperationsTeam** | 5 | 招聘+薪酬+组织发展+HR运营 |

---

## 四、融合策略：三层架构

```
┌──────────────────────────────────────────────────────────────────┐
│                    一人AI公司 v2.0 架构                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  🏢 公司运营层（现有Dashboard）                                   │
│  ├── 董事长办公室 → CEO → 部门管理 → 项目管理                     │
│  ├── 经营会 (meeting-room/)                                       │
│  └── 日程/知识库/设置                                             │
│                                                                  │
│  🛒 技能广场（NEW — 外部Agent市场）                               │
│  ├── 浏览25个专家团队                                             │
│  ├── 一键"招聘"团队 → 自动生成部门+Agent                          │
│  ├── Agent模板自动适配（manifest.json → agent-state.json）         │
│  └── 技能评分/评价/版本管理                                       │
│                                                                  │
│  ⚙️ Agent运行时（NEW — 从hermes -z 升级）                         │
│  ├── Agent调度器：多Agent并行+依赖关系                             │
│  ├── 技能注入：从workbuddy-skills-plugins加载                     │
│  ├── 知识复利：virtual-team的Compound体系                        │
│  └── 质量保障：virtual-team的Superpowers铁律                      │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 五、分阶段实施路线

### Phase 1: 技能广场底座（本周）

- [ ] **创建 skill-marketplace 模块**
  - `data/skill-marketplace/teams.json` — 25个团队的索引
  - 从 `workbuddy-expert-teams` 复制 manifest.json → 生成可浏览的团队目录
  - API: `GET /api/skill-marketplace/teams` → 返回分类列表
  - API: `GET /api/skill-marketplace/teams/:id` → 返回团队详情+Agent列表

- [ ] **一键招聘 → 自动建部门**
  - API: `POST /api/skill-marketplace/hire` {teamId, customName?}
  - 自动: 生成部门 → 复制Agent模板 → 注册到agent-state.json
  - 如"招聘"EngineeringAssuranceTeam → 自动建"工程保证部"(6人)

### Phase 2: Agent运行时升级（下周）

- [ ] **Agent模板标准格式**
  - 统一 agent.md 格式（角色名/职责/触发条件/技能列表）
  - 从 workbuddy 的 agent/*.md 转换为一人公司格式
  - 支持 skills 引用（SKILL.md 自动注入Agent上下文）

- [ ] **Agent调度器**
  - 替代 `hermes -z` → `hermes orchestrate`
  - 支持并行Agent（技术部6人同时处理不同子任务）
  - 依赖关系图（架构师→前端→后端→QA→DevOps）

### Phase 3: 50+虚拟团队整合（两周）

- [ ] **virtual-team 架构采用**
  - 评估 Turborepo monorepo vs 现有单体Dashboard
  - 采用 tRPC 替代 REST（类型安全）
  - 采用 Prisma 替代 JSON文件（持久化）

- [ ] **知识复利系统**
  - 从 Compound Engineering 复制/learn /ce:compound 逻辑
  - 每次CEO对话后自动沉淀
  - 部门知识库独立（技术部/财务部各自的解决方案库）

---

## 六、关键技术决策

### 1. Agent格式转换

WorkBuddy的agent.md格式：
```markdown
# 船长 (Captain)
## 角色信息
- 中文名: 船长
- 职业: 软件工坊CEO
- 角色: lead
```

一人公司需要的格式（参考 data/agents/Agent-004-TechService-Lead/）：
```
├── 人格/SOUL.md    ← 从agent.md的角色信息提取
├── 技能/SKILL.md   ← 从workbuddy-skills-plugins匹配
├── 记忆/MEMORY.md  ← 空模板
├── 用户/USER.md    ← 空模板
└── 配置/config.json← 自动生成
```

### 2. 部门动态化

当前4个部门是硬编码的。需要改为：
```typescript
// agent-state.json 新结构
{
  "departments": {
    "技术部": {
      "name": "技术部",
      "source": "builtin",  // builtin | marketplace
      "sourceTeamId": null,  // 如果从marketplace招聘
      "agents": [...]
    },
    "工程保证部": {
      "name": "工程保证部",
      "source": "marketplace",
      "sourceTeamId": "EngineeringAssuranceTeam",
      "agents": [...]
    }
  }
}
```

### 3. 技能注入机制

不直接复制19个技能插件到一人公司，而是建立引用：
```typescript
// Agent的技能定义
{
  "skills": [
    { "type": "builtin", "name": "terminal" },
    { "type": "marketplace", "pluginId": "xlsx", "skillId": "xlsx" }
  ]
}
```

运行时自动从 `workbuddy-skills-plugins` 加载对应的 SKILL.md + scripts。

---

## 七、风险与注意事项

| 风险 | 应对 |
|:---|:---|
| **166 Agent太多，CEO无法管理** | 技能广场默认只显示推荐团队（Phase1放5个核心团队），其余通过搜索发现 |
| **Agent格式不一致导致集成失败** | 先手动转换5个核心团队，验证流程后再批量 |
| **25个团队互相冲突（如两个投资团队）** | 技能广场提供对比视图，CEO选择最适合的 |
| **virtual-team的SaaS平台太重** | 不直接部署virtual-team，而是抽取其Agent调度/知识复利逻辑轻量化集成 |

---

## 八、与OpenTaiji生态的映射

```
一人公司 Dashboard          ← 平台层（NEXUS → 一人公司引擎）
技能广场 (25团队)           ← 应用层（外部Agent资源池）
Agent运行时 (调度/技能注入)  ← 平台层（Taiji Agent框架能力）
virtual-team 知识复利       ← 基础层（govmcp审计链可记录）
```

25个团队补充了OpenTaiji生态中缺失的"通用商业Agent"层——之前只有政务/环保垂直Agent，现在有了产品/工程/营销/金融/法务的全品类Agent库。

---

## 九、立即可以做的（本周产出）

1. **`data/skill-marketplace/` 目录** — 从workbuddy-expert-teams拉取5个核心团队的manifest.json
2. **技能广场浏览页面** — Dashboard新增路由 `/marketplace`，显示25个团队分类卡片
3. **一键招聘API** — `POST /api/init {action: "hireTeam", teamId: "EngineeringAssuranceTeam"}` 
4. **Agent模板自动生成脚本** — 从agent.md → 一人公司5文件标准格式

---

*分析人: Hermes Agent (Xiao Jia)*  
*签字: 待董事长审批后启动Phase 1*
