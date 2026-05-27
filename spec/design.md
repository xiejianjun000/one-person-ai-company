# 一人AI公司 — 架构设计

## 技术栈
- 前端: Next.js 14 + React 18 + TypeScript + Tailwind CSS
- 后端: Hermes Agent (Python 3.11) + DeepSeek API (deepseek-v4-pro)
- Agent调度: hermes_stream.py → AIAgent.run_conversation()
- 数据: JSON文件 (agent-state.json, sessions/*.jsonl)

## 核心模块
```
src/app/api/ceo-chat/      ← CEO SSE通道，身份构建+Agent注入
src/lib/agent-loader.ts    ← 任务关键词匹配→SKILL.md注入
src/lib/team-scheduler.ts  ← WorkBuddy团队调度
hermes-home/SOUL.md        ← CEO人格（SpecCoding+NEXUS+10规则）
hermes-home/self-heal.py   ← 系统自检修复
hermes-home/skills/agency-agents/  ← 215个Agent SKILL.md
```

## 数据流
```
Dashboard → POST /api/ceo-chat → loadAgentSkills() → hermes_stream.py
  → AIAgent.run_conversation() → DeepSeek API → SSE events → 前端渲染
```

## 关键决策
1. 不用skill_view()（AIAgent无此工具）→ 用agent-loader预注入system prompt
2. 不嵌xterm.js（架构差异大）→ 保留自定义React气泡
3. 会话用JSON文件（非SQLite）→ 简单够用，后期可迁移
4. NEXUS按需加载（日常对话不走NEXUS，触发词才加载）
