     1|---
     2|name: 技能
     3|description: 技术代维部负责人技能清单——公司内部技能市场映射
     4|skills_marketplace: true
     5|---
     6|
     7|# 技术代维部 技能清单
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
    13|| 项目管理 | agile-project-management | 需求拆解、Sprint规划、燃尽图 | 🔴 必装 |
    14|| 需求分析 | requirements-elicitation | 客户需求访谈、功能规格书撰写 | 🔴 必装 |
    15|| 报价估算 | cost-estimation | 工时估算、人天单价计算、报价生成 | 🔴 必装 |
    16|| 代码审查 | code-review-assistant | Pull Request审查、代码质量检查 | 🔴 必装 |
    17|| 前端开发 | react-nextjs-fullstack | React/Next.js前端开发能力 | 🟡 推荐 |
    18|| 后端开发 | python-fastapi-backend | FastAPI/Django后端开发能力 | 🟡 推荐 |
    19|| 小程序开发 | wechat-miniapp | 微信小程序开发与审核流程 | 🟡 推荐 |
    20|| 运维部署 | docker-kubernetes | 容器化部署、CI/CD流水线 | 🟡 推荐 |
    21|| 社媒运营 | social-media-scheduler | 小红书/抖音内容排期与发布 | 🔴 必装 |
    22|| 数据分析 | content-analytics | 运营数据分析、粉丝画像、互动率计算 | 🟡 推荐 |
    23|| 客户沟通 | client-communication | 需求确认模板、进度报告模板、验收话术 | 🔴 必装 |
    24|| 测试自动化 | e2e-testing | Playwright/Cypress端到端测试 | 🟢 可选 |
    25|
    26|## 自有技能（不通过市场）
    27|
    28|| 技能 | 说明 |
    29||------|------|
    30|| requirement_decompose | 将客户模糊描述拆解为功能清单+技术规格 |
    31|| pricing_engine | 基于工时×人天单价+管理费+buffer自动生成报价 |
    32|| sprint_planner | 将技术规格拆为sprint任务，分派给Developer/QA/DevOps |
    33|| content_calendar_gen | 根据运营目标自动生成小红书/抖音内容日历 |
    34|| delivery_qa_checklist | 交付前自动检查浏览器兼容性/敏感词/接口响应 |
    35|| progress_report_gen | 自动生成客户周报/双周运营数据报告 |
    36|| renewal_reminder | 运营到期前14天自动触发续费提醒 |
    37|