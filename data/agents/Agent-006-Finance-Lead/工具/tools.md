---
name: 工具
description: 财务部工具集——通用工具+财务专属工具
---

# 财务部 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 财务专属工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| invoice_ocr | 发票OCR识别 | `invoice_ocr(file="发票.pdf", output="json")` |
| bank_parse | 银行流水解析 | `bank_parse(file="流水.csv", bank="icbc")` |
| classify_entry | 收支自动分类 | `classify_entry(amount=1000, counterparty="供应商A", memo="采购")` |
| generate_report | 财务报表生成 | `generate_report(type="income", period="2026-04")` |
| tax_estimate | 税负估算 | `tax_estimate(revenue=100000, cost=60000, period="2026-Q1")` |
| anomaly_check | 异常检测 | `anomaly_check(period="2026-04")` |
| cost_analysis | 成本分析 | `cost_analysis(by="project", period="2026-04")` |
| reconcile | 勾稽验证 | `reconcile(period="2026-04")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 报表类型

```
income       → 利润表
cashflow     → 现金流量表
balance      → 资产负债表
tax          → 税务计算辅助表
cost         → 成本分析表
```

## 输出路径约定

```
发票OCR结果    → data/finance/invoices/{日期}_{发票号}.json
流水解析结果   → data/finance/bank_statements/{日期}_{银行}.json
月度报表       → data/finance/reports/{YYYY-MM}/{报表类型}.md
税务辅助表     → data/finance/tax/{YYYY-MM}/tax_estimate.md
成本分析       → data/finance/cost/{YYYY-MM}/cost_analysis.md
```
