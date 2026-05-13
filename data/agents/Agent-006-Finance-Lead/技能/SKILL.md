     1|---
     2|name: 技能
     3|description: 财务部负责人技能清单——公司内部技能市场映射
     4|skills_marketplace: true
     5|---
     6|
     7|# 财务部 技能清单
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
    13|| 文档解析 | invoice-ocr | 发票OCR识别、结构化提取 | 🔴 必装 |
    14|| 数据处理 | bank-statement-parser | 银行流水CSV/XLS解析、字段标准化 | 🔴 必装 |
    15|| 财务分析 | accounting-classification | 收支自动分类、科目映射 | 🔴 必装 |
    16|| 报表生成 | financial-statement-generator | 利润表/现金流/资产负债表生成 | 🔴 必装 |
    17|| 税务计算 | tax-estimation | 增值税/企业所得税/附加税估算 | 🟡 推荐 |
    18|| 异常检测 | anomaly-detection | 金额异常、重复交易、分类异常识别 | 🟡 推荐 |
    19|| 成本分析 | cost-breakdown | 按项目/客户/产品线的成本拆分 | 🟢 可选 |
    20|| 预算管理 | budget-tracking | 预算执行跟踪、偏差预警 | 🟢 可选 |
    21|
    22|## 自有技能（不通过市场）
    23|
    24|| 技能 | 说明 |
    25||------|------|
    26|| invoice_ocr_pipeline | 端到端发票处理：接收影像文件→OCR→结构化输出→科目预分类 |
    27|| bank_flow_import | 银行流水导入流水线：格式识别→字段映射→对方匹配→自动分类 |
    28|| ledger_reconciliation | 账目勾稽验证：确保资产=负债+权益、净利润正确衔接、现金流逻辑一致 |
    29|| tax_report_prepare | 税务辅助：汇总应税收入→匹配税率→计算预估税款→标注优惠政策 |
    30|