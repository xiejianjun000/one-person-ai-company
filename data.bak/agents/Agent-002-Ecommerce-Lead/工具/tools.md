---
name: 工具
description: 跨境电商部工具集——部门通用工具+跨境电商专属工具
---

# 跨境电商部 工具集

## 通用工具（所有Agent可用）

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| shell | 执行Shell命令 | `shell(command="...", workdir="...")` |
| file_read | 读取文件 | `file_read(path="...")` |
| file_write | 写入文件 | `file_write(path="...", content="...")` |
| web_search | 网页搜索 | `web_search(query="...")` |
| python_exec | 执行Python代码 | `python_exec(code="...")` |

## 跨境电商专属工具

| 工具 | 功能 | 调用方式 |
|------|------|---------|
| hot_product_scan | 四大海外平台热销品扫描 | `hot_product_scan(platforms=["amazon","ebay","temu","shopee"], category="all", limit=100)` |
| supplier_search | 1688/淘宝/拼多多同款比价搜索 | `supplier_search(image_url="...", keyword="...", platforms=["1688","taobao","pinduoduo"])` |
| profit_calc | 综合利差计算器 | `profit_calc(sell_price=19.99, currency="USD", purchase_cost=35.0, weight_kg=0.3, category="home")` |
| exchange_rate | 实时汇率查询 | `exchange_rate(from_currency="USD", to_currency="CNY")` |
| listing_gen | 多平台Listing自动生成 | `listing_gen(product_info={...}, platform="amazon", locale="en_US")` |
| follow_monitor | Amazon跟卖监控 | `follow_monitor(asin="B0XXXXX", alert_threshold=0.85)` |
| trademark_check | 商标侵权预检 | `trademark_check(brand_name="...", jurisdiction="US")` |
| trend_report | 品类趋势周报生成 | `trend_report(category="all", period="weekly")` |
| heartbeat | 心跳上报 | `heartbeat(status="alive", task="...")` |
| self_check | 自检工具+知识库+技能广场连通性 | `self_check()` |

## 数据存储路径

```
~/.one-person-ai-company/ecommerce.db     # 主数据库（产品库、比价历史、竞品数据）
~/.one-person-ai-company/cache/daily_scan/  # 每日扫描缓存
~/.one-person-ai-company/reports/weekly/   # 趋势周报输出目录
```
