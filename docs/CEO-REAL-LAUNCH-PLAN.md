# CEO 真实登场 — 去预设化任务计划

> 目标：从安装开始，CEO从无到有被真实创建，所有数据从文件系统读取，无任何硬编码预设。
> 原则：Dashboard 是看板不是剧本。每一个数字背后都有真实文件。

---

## P0：Agent 真实扫描 API（先解决前端撒谎）

**问题**：前端 `AGENTS_BY_DEPT` 是硬编码数组，永远显示"12/12在线"，不管实际有没有Agent文件。

**改动**：
1. 新增 `GET /api/agents` → 扫描 `data/agents/` 目录，返回真实Agent列表
2. 新增 `GET /api/company/status` 增强版 → 返回真实公司状态（从 agent-state.json + 目录扫描）
3. 前端 `chairman/page.tsx` → `AGENTS_BY_DEPT` 改为 `useEffect` 从 API 读取
4. 没有Agent时右侧面板显示"暂无部门，等待CEO创建"

**验收**：删除 `data/agents/` 下所有子目录，刷新Dashboard → 右侧团队面板显示空

---

## P1：CEO 首次对话 — 自我发现（解决开场白预设）

**问题**：CEO的system prompt写了"所有部门就绪待命"，从不验证。第一次对话像背台词。

**改动**：
1. CEO API 增加 `isInitial` 参数（前端传 `state.ceoInitialized === false`）
2. `isInitial === true` 时，system prompt 追加：
   ```
   ## 首次就位协议
   这是你第一次运行。你必须：
   1. 调用 get_company_status 读取公司状态
   2. 扫描 data/agents/ 确认实际存在哪些Agent
   3. 报告真实情况，不知道就说"待确认"
   禁止说"所有部门就绪"除非你验证了每个Agent文件都存在。
   ```
3. 首次对话完成后，CEO调用 `update_company` 标记 `ceoInitialized: true`

**验收**：删除 `agent-state.json`，重启，CEO第一条消息会说"我刚被创建，正在检查系统状态..."而不是"所有部门就绪"

---

## P2：初始化流程 — 从零开始（解决一次性的剧本感）

**问题**：第一次启动→随机生成名字→用户确认→结束。整个过程太快太假。

**改动**：
1. `loadState()` 不再返回默认值 `companyName:"一人AI公司"` → 返回 `null`
2. 前端检测 `state === null` → 显示初始化向导：
   - 步骤1："输入公司名或让系统随机生成"
   - 步骤2："确认CEO名字"  
   - 步骤3："系统正在创建公司结构..."（真实写文件）
   - 步骤4：跳转到董事长办公室 → CEO第一次对话自动触发
3. CEO的SOUL.md 在初始化时才被创建，不是预设文件

**验收**：删除 `data/agent-state.json` 和所有 Agent 目录，刷新 → 看到初始化向导而不是直接进办公室

---

## P3：Agent 状态真实化（解决全部 online 的谎言）

**问题**：所有Agent状态硬编码为 `online`，实际上它们从未运行过。

**改动**：
1. Agent 状态从 `data/agents/Agent-XXX/记忆/status.json` 读取
2. 没有 status.json → 显示"未启动"
3. 有 status.json 且心跳时间在5分钟内 → 显示"在线"
4. 有 status.json 但心跳超时 → 显示"离线"

**验收**：新建的Agent显示"未启动"，CEO调 spawn_agent 创建的Agent也显示"未启动"

---

## P4：CEO 调度技术部升级（后续）

**问题**：CEO不能命令技术部改Dashboard代码。

**改动**：
1. CEO 的 `delegate_taiji` 工具增加 `target_department` 参数
2. 技术部Agent的SOUL.md增加"可以修改Dashboard代码"的能力描述
3. CEO说"技术部给Dashboard加个按钮"→ Taiji基座调terminal执行代码修改 → 前端热更新

**验收**：CEO说"把标题改成XXX"，Dashboard标题真的变了

---

## 执行顺序

```
P0（今天）→ Agent API + 前端去硬编码
P1（今天）→ CEO首次对话自我发现
P2（今天）→ 初始化流程去剧本
P3（明天）→ Agent状态真实化
P4（后续）→ CEO调度技术部
```

每个P做完自检通过再往下走。不跳步。
