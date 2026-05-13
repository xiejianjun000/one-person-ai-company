# 一人AI公司 — 工程规范 v1.0

> 基于 gstack (94K★) Monorepo架构 + Superpowers (187K★) 工程纪律 + Compound (16K★) 知识复利
> 本标准适用于一人公司所有子项目：dashboard / meeting-room / hermes-home / 未来新增模块

---

## 一、Monorepo 架构 (自 gstack)

### 目录结构

```
one-person-ai-company/
├── apps/
│   ├── dashboard/          # Next.js 15 前端（CEO操作面板）
│   └── meeting-room/       # Python 经营会引擎
├── packages/
│   └── shared/             # 共享类型 + 配置
├── data/
│   ├── agents/             # Agent 模板（5文件格式）
│   └── skill-marketplace/  # 25团队市场
├── hermes-home/            # CEO 独立 Hermes 配置
├── docs/                   # 设计文档 + 决策记录
│   ├── plans/              # 实现计划
│   ├── solutions/          # 知识沉淀（Compound标准）
│   └── brainstorms/        # 需求讨论
├── CLAUDE.md               # 本文件 — Agent开发标准
├── tsconfig.base.json      # 共享 TS 配置
└── .editorconfig           # 编辑器统一
```

### 原则

- **apps/ 之间零依赖** — dashboard 和 meeting-room 通过 HTTP API 通信，不共享代码
- **packages/shared 只放类型** — 不引入运行时依赖
- **每个 app 独立构建/测试/部署** — 一个挂了不影响另一个

---

## 二、工程纪律 (自 Superpowers)

### 铁律三条

| # | 规则 | 来源 | 违反后果 |
|:--:|:---|:---|:---|
| 1 | **无测试不写代码** | Superpowers TDD | PR 拒绝合并 |
| 2 | **无调查不修bug** | Superpowers 系统调试 | 修了也白修 |
| 3 | **无证据不说完工** | Superpowers 验证 | 不算完成 |

### 开发流程

```
Think → Plan → Build → Test → Review → Ship → Reflect
  ↑                                              ↓
  └──────────── 知识复利循环 (Compound) ←────────┘
```

每一步的硬要求：

| 阶段 | 最少产出 | 检查点 |
|:---|:---|:---|
| **Think** | 1句话问题定义 | 如果不清楚问题，就不进入Plan |
| **Plan** | `docs/plans/YYYY-MM-DD-xxx.md` | 5-10个原子步骤，每步可验证 |
| **Build** | 代码 + 测试 | `bun test` / `pytest` 通过 |
| **Test** | 测试报告 | 覆盖率不降 |
| **Review** | 自我审查清单 | PR前自查 |
| **Ship** | 部署 + 冒烟测试 | curl 验证关键端点 |
| **Reflect** | `docs/solutions/xxx.md` | 知识不丢 |

### 分支规范 (自 Compound)

```
main ← feature/xxx ← 开发分支
  ↑         ↑
  │    PR + review + test passing = 才能合并
  │    
  └── 禁止直接push
```

Commit 格式：`type(scope): description`
- type: feat / fix / refactor / docs / test / chore
- scope: dashboard / meeting-room / hermes / docs
- 例: `feat(dashboard): 接入虚拟团队调度引擎`

---

## 三、知识复利 (自 Compound)

### 每次任务完成后必须

1. **写 `docs/solutions/` 记录**：
   - 解决了什么问题
   - 技术方案选择及理由
   - 遇到什么坑、怎么解决的
   - 关键代码片段

2. **写或更新 SKILL.md**（如果模式可复用）

3. **更新 CLAUDE.md**（如果发现新的项目约定）

### 禁止

- ❌ "改动很小就不写文档了" → Compound 标准：每次都得写
- ❌ "之后补测试" → Superpowers 标准：没有之后
- ❌ "手动测过了就行" → Superpowers 标准：自动化测试才算

---

## 四、共享配置 (自 Superpowers)

### TypeScript (tsconfig.base.json)

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "forceConsistentCasingInFileNames": true
  }
}
```

### EditorConfig

```
root = true
[*]
indent_style = space
indent_size = 2
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true
```

### 关键约定

- 缩进: 2空格（TypeScript/Python/YAML/JSON 统一）
- 行尾: LF（不用CRLF）
- 编码: UTF-8
- 命名: 文件用 kebab-case，变量用 camelCase，类型用 PascalCase

---

## 五、自检清单 (PR前)

- [ ] `bun test` / `pytest` 全部通过
- [ ] 新功能有测试
- [ ] curl 验证关键API返回200
- [ ] 浏览器打开页面确认渲染正常
- [ ] Console无报错
- [ ] docs/solutions/ 写了本次的知识沉淀
- [ ] Commit message 符合 `type(scope): description` 格式

---

## 六、与 gstack/Superpowers/Compound 的映射

| 标准来源 | 一人公司采用 | 说明 |
|:---|:---|:---|
| gstack "Boil the Lake" | 做事做完整 | 不留TODO、不skip测试 |
| gstack "Search Before Build" | 先搜再建 | 参考 skill-marketplace 现有技能 |
| gstack Daemon模型 | 不适用 | 当前架构不需要常驻浏览器 |
| Superpowers TDD | 铁律1 | 无测试不写代码 |
| Superpowers 系统调试 | 铁律2 | bug最多修2次 |
| Superpowers 多平台 | 不适用 | 当前只面向 Hermes/DeepSeek |
| Compound 分支+PR | 强制执行 | main 禁止直接push |
| Compound 知识复利 | docs/solutions/ | 每次任务后写 |
| Compound commit规范 | type(scope) | feat/fix/refactor |

---

*最后更新: 2026-05-12*
*基于: gstack v1.6+ | Superpowers latest | Compound Engineering latest*
