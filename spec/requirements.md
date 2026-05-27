# 一人AI公司 — 项目需求

## 产品定位
一人AI公司 = 虚拟CEO（Hermes）+ 215个专业AI Agent + Web Dashboard控制面板。
董事长通过自然语言对话给CEO下达任务，CEO按NEXUS协议调度Agent团队，Dashboard展示公司状态。

## 核心功能
1. **CEO对话** — 董事长与CEO（小林）通过Dashboard聊天框交互，SSE流式响应
2. **Agent团队** — 215个SKILL.md已部署，系统自动按任务关键词注入Agent专业知识
3. **NEXUS协议** — 3种模式（Micro/Sprint/Full），7阶段流水线，10条规则
4. **考勤打卡** — Agent/Human签到签退，日报统计
5. **会话管理** — 多会话CRUD，刷新不丢失
6. **self-heal** — 自诊断自修复脚本

## 非功能需求
- 响应时间：简单对话<15s，NEXUS任务<5min
- 可用性：CEO不编造信息，不知道就说不知道
- 安全性：API Key不暴露，identity不泄露

## 当前阶段
MVP已完成核心功能，正在测试迭代。下一步：前端对话栏升级、连续对话稳定性。
