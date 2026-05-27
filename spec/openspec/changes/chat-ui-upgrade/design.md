# 设计：对话栏升级

## 技术方案
- Markdown: react-markdown + remark-gfm（替代dangerouslySetInnerHTML+markedParse）
- 思考动画: 保持现有动画+增加当前工具名显示
- 工具时间线: 独立ToolTimeline组件，显示调用顺序、耗时、状态
- 会话: 优化左侧栏交互（hover显示更多操作）

## 风险
- react-markdown包体积（~200KB），需验证对首次加载的影响
- 现有markedParse渲染的旧消息兼容性
