# 项目目录结构

```
one-person-ai-company/
├── spec/                       ← SpecCoding 项目级文档
│   ├── requirements.md
│   ├── design.md
│   ├── tasks.md
│   ├── devlog.md
│   ├── structure.md
│   └── openspec/
│       └── changes/            ← 变更提案（当前空）
├── dashboard/                  ← Next.js 前端
│   └── src/
│       ├── app/
│       │   ├── api/ceo-chat/   ← CEO SSE通道
│       │   ├── chairman/       ← 董事长对话页
│       │   ├── attendance/     ← 考勤页面
│       │   └── layout.tsx      ← 全局布局+导航
│       ├── lib/
│       │   ├── agent-loader.ts ← Agent自动注入
│       │   ├── team-scheduler.ts
│       │   ├── agency-orchestrator.ts
│       │   ├── attendance-types.ts
│       │   └── dept-data.ts
│       └── data/
│           ├── agent-state.json
│           ├── team-profiles.json
│           └── sessions/
├── hermes-home/                ← CEO独立Hermes配置
│   ├── SOUL.md                 ← CEO人格（核心）
│   ├── config.yaml
│   ├── hermes_stream.py
│   ├── self-heal.py
│   ├── memories/
│   ├── skills/
│   │   └── agency-agents/      ← 215 Agent
│   └── sessions/
├── meeting-room/               ← 经营会引擎
├── test-ceo.py                 ← CEO测试套件
└── data/
    └── agents/                 ← Agent模板
```
