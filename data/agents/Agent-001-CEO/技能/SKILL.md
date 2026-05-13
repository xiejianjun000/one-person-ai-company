     1|---
     2|name: 技能
     3|description: CEO技能清单——公司内部技能市场映射
     4|skills_marketplace: true
     5|---
     6|
     7|# CEO 技能清单
     8|
     9|## 公司内部技能广场

⚠️ **技能安装规则**：
- **CEO (Agent-001)**：可以从外部平台安装技能，也可以从公司广场安装
- **其他所有Agent**：只能从公司内部技能广场安装技能
- **自学习**：完成任务后，Agent可将成功模式生成为技能，自动上传到广场供其他人安装

### 全员标配（已预装）
| 技能 | 用途 |
|------|------|
| internal-msg-cli | 内部消息消息发送、文档上传、云盘管理、Wiki操作 |
| word-doc | Word文档生成：方案、报告、合同 |
| pdf-tools | PDF处理：生成、合并、发票OCR、加水印 |
| ppt-generator | PPT生成：演示文稿、投标答辩 |

### 广场技能清单
| 技能 | 分类 | 用途 |
|------|------|------|
| web-scraper | 工具 | 网页数据采集、爬虫 |
| data-analyzer | 工具 | pandas统计分析、可视化 |

### 安装方式
使用 `company.install_skill(agent_id, skill_name)` 或通过CEO分派任务时指定。
自学习技能自动出现在广场中，所有Agent可见可装。

## 公司内部技能市场可安装
    10|
    11|| 类别 | 技能名 | 用途 | 优先级 |
    12||------|--------|------|--------|
    13|| 项目管理 | project-planning | 需求拆解、任务分派、甘特图 | 🔴 必装 |
    14|| 数据分析 | business-intelligence | 财报解读、利润率分析、趋势预测 | 🔴 必装 |
    15|| 通信 | internal-msg-notification | 内部消息消息推送、日志写入 | 🔴 必装 |
    16|| 风险管理 | risk-assessment | 业务风险识别、预警规则配置 | 🟡 推荐 |
    17|| 决策支持 | decision-matrix | 多因素决策分析、A/B方案对比 | 🟡 推荐 |
    18|| 人事管理 | performance-review | Agent效率评估、季度绩效 | 🟢 可选 |
    19|| 战略规划 | swot-analysis | 季度战略review、业务线评估 | 🟢 可选 |
    20|
    21|## 自有技能（不通过市场）
    22|
    23|| 技能 | 说明 |
    24||------|------|
    25|| task_decompose | 将复杂需求拆解为部门级可执行任务 |
    26|| department_dispatch | 根据任务类型路由到正确部门 |
    27|| health_check | 5分钟心跳巡检全部Agent和任务状态 |
    28|| daily_report | 自动生成每日工作日志并写入内部消息Wiki |
    29|