# 提案：前端对话栏升级

## 为什么做
当前对话栏是简易React气泡，缺少流式Markdown渲染、专业思考状态、工具调用时间线等Hermes Web UI级别的交互体验。用户反馈"不能完整一直进行对话"、"看不到多人头脑风暴过程"。

## 改什么
1. 流式Markdown渲染（react-markdown + remark-gfm替代markedParse）
2. 思考状态升级（专业loading动画+工具名提示）
3. 工具调用时间线（替代折叠卡片）
4. 会话管理交互优化
5. typing状态全面覆盖

## 不改什么
- 不嵌入xterm.js终端
- 不改变SSE通信架构
- 不动后端ceo-chat逻辑
