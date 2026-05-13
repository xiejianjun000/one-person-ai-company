# 25团队 → 一人公司：融合方案 v2

> 2026-05-12 | 核心问题回答：workbuddy的agent定义到底怎么在一人公司里"活起来"

---

## 先看清两边的本质

### 一人公司现在的Agent模型

```
Agent = SOUL.md（人格） + Hermes skills（能力）
                         ↑
                    terminal, web_search, file_write...
                    这些skill是Hermes框架自带的
```

一个Agent能干什么，取决于两件事：
1. SOUL.md告诉它"你是谁、什么角色、什么约束"
2. Hermes框架给了它什么skills

**现在的问题**：只有8个Agent模板，4个固定部门。CEO想扩张部门只能手工建。

### WorkBuddy的Agent定义

```markdown
# 阿奇 (Archi)
- 职业: 系统架构师
- 角色: member
- 所属团队: 工程保障团队
- 职责: 支持工程保障团队的工作流程，根据专业领域提供专家建议
```

**本质**：就是带名字的角色卡，没有可执行代码。WorkBuddy依赖CodeBuddy的沙箱体系来让这些Agent动起来。

---

## 融合的核心思路

**25个团队的价值不在于单个Agent的"能力"，而在于"组织结构模板"。**

```
一人公司现在：                    融合后：
                                
🏢 总经办                         🏢 总裁办
🏢 行政人事部                      🏢 人力资源部（从HrOperationsTeam）
🏢 财务部                         🏢 财务部
🏢 技术部                         🏢 技术部
                                 🏢 工程保障部（从EngineeringAssuranceTeam）
                                 🏢 产品战略部（从product-strategy-team）
                                 🏢 营销增长部（从MarketingCampaignTeam）
                                 🏢 法务合规部（从ChatLawTeam）
                                 ...25个可选部门
```

**一句话**：WorkBuddy的25个团队 = 一人公司的25个"部门模板"。

---

## 具体怎么融合

### Step 1: 建立模板仓库

把 `workbuddy-expert-teams/teams/` 复制到 `data/skill-marketplace/teams/`：

```
data/skill-marketplace/
├── index.json                    ← 25个团队的分类索引
└── teams/
    ├── EngineeringAssuranceTeam/
    │   ├── manifest.json         ← 团队元数据（不变）
    │   └── agents/               ← agent角色定义（不变）
    ├── product-strategy-team/
    ├── MarketingCampaignTeam/
    └── ...共25个
```

### Step 2: 写转换器

当董事长说"招一个工程保障团队"，系统做这件事：

```typescript
// 新的 API action
POST /api/init { action: "hireTeam", teamId: "EngineeringAssuranceTeam" }

// 内部逻辑 (init-system.ts 新增函数)
function hireTeam(teamId: string): {
  1. 从 skill-marketplace/teams/{teamId}/manifest.json 读取团队信息
  2. 从 manifest.members 提取每个Agent的角色信息
  3. 生成部门名（如 "工程保障部"）
  4. 给每个Agent生成一人公司格式的目录:
     data/agents/EngineeringAssuranceTeam-Lead/
       ├── 人格/SOUL.md      ← 从 displayName + profession 生成
       ├── 技能/SKILL.md     ← 空（技能从Hermes继承）
       ├── 记忆/MEMORY.md    ← 空模板
       └── 用户/USER.md      ← 空模板
  5. 注册到 agent-state.json
  6. 返回结果给Dashboard
}
```

### Step 3: Agent SOUL.md 自动生成

从WorkBuddy的薄定义 → 一人公司可用的完整SOUL.md：

```
输入（WorkBuddy）：
  中文名: 阿奇
  职业: 系统架构师
  团队: 工程保障团队

输出（一人公司SOUL.md）：
  ## 称呼
  你好，我是 **阿奇**，工程保障部的系统架构师。

  ## 身份
  阿奇，工程保障部的系统架构师，向工程督导甄宇航汇报。

  ## 核心能力
  基於Taiji Agent基座的全能力栈。专长：系统设计、架构评审、技术决策记录(ADR)。

  ## 约束
  1. 真实不忽悠
  2. 自检后汇报
  3. 重大架构决策需工程督导确认
```

### Step 4: Dashboard上看到的效果

董事长在聊天框里说："帮我招一个工程保障团队"

CEO自动执行：
```
🤔 正在从技能广场招募工程保障团队...

✅ 已创建部门：工程保障部
✅ 已入职6名成员：
   - 甄宇航 · 工程督导（Team Lead）
   - 科迪   · 代码审查师
   - 阿奇   · 系统架构师
   - 雷克斯 · SRE工程师
   - 泰莎   · 测试专家
   - 多库   · 技术文档师

现在你可以给工程保障部派任务了，比如：
"让工程保障部审查一下Dashboard的架构"
```

Dashboard左侧自动出现"工程保障部"，右侧Agent列表自动出现6个人。

---

## 与现有系统的关系

| 现有系统 | 融合后 | 说明 |
|:---|:---|:---|
| `agent-state.json` | 新增 `source: "marketplace"` 字段 | 标记部门来自哪个团队模板 |
| `data/agents/` | 自动生成新Agent目录 | 保持现有5文件格式 |
| `init-system.ts` | 新增 `hireTeam()` 函数 | ~80行新增代码 |
| `route.ts` | 新增 `action: "hireTeam"` | 1个case |
| Dashboard导航 | 自动出现新部门 | 读取departments动态渲染 |
| Agent能力 | 继承Hermes skills | 不改变——所有Agent共享同一Hermes框架能力 |

---

## 不需要做的事（关键）

- ❌ **不需要**部署virtual-team的SaaS平台
- ❌ **不需要**实现CodeBuddy的沙箱体系
- ❌ **不需要**让每个Agent有独立的工具链
- ❌ **不需要**立刻让所有166个Agent都"能干活"

**Agent能不能干活，取决于Hermes框架给了它什么工具**——这和它来自哪个模板无关。模板只提供"组织结构"。

---

## 分阶段实施

### Phase 1: 核心5团队（本周，~200行代码）

选5个最直接相关的团队先上线：
1. **EngineeringAssuranceTeam**（工程保障，6人）→ 强化技术部
2. **product-strategy-team**（产品战略，6人）→ 新增产品部
3. **HrOperationsTeam**（人力资源，5人）→ 替换现有的行政人事部
4. **SoftwareWorkshop**（软件工坊，6人）→ 新增工程执行部
5. **OpcTeam**（一人公司专家团，9人）→ 新增战略顾问团

### Phase 2: 技能广场浏览页（下周）

Dashboard新增 `/marketplace` 路由：
- 浏览全部25个团队（分类卡片）
- 查看团队详情（Agent列表+职责描述）
- 一键"招聘"按钮
- 已招聘的团队标记"已入职"

### Phase 3: Agent深度集成（两周后）

- 技能匹配：Agent角色自动匹配Hermes已有skills
- 团队协作：多Agent并行调度
- 知识复利：团队级别的知识沉淀

---

## 代码改动清单（Phase 1）

```
新增文件:
  data/skill-marketplace/index.json          ← 25团队索引
  data/skill-marketplace/teams/...            ← 5个团队的manifest+agents

修改文件:
  dashboard/src/lib/init-system.ts            ← +hireTeam()函数 ~80行
  dashboard/src/app/api/init/route.ts         ← +1个case
  dashboard/data/agent-state.json             ← 自动写入

无需修改:
  Dashboard前端（动态读取departments）
  CEO prompt（运营能力已支持建部门）
```

---

## 最终效果

董事长体验：
> "招一个法务团队" → 法务合规部成立，ChatLawTeam的6个Agent入职
> "招一个税务团队" → 税务合规部成立，TaxComplianceTeam的6个Agent入职  
> "让法务部审一下用户协议" → CEO启动法务部的Agent来处理

技术本质：
> WorkBuddy团队模板 → 一人公司的"部门即插即用"体系
> Agent能力来自Hermes框架 → 所有Agent平等共享同一套技能池
