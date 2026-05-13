     1|---
     2|name: 技能
     3|description: 跨境电商部技能清单——NEXUS技能市场映射
     4|skills_marketplace: true
     5|---
     6|
     7|# 跨境电商部 技能清单
     8|
     9|## 公司内部技能广场

⚠️ **技能安装规则**：
- **CEO (Agent-001)**：可以从外部平台安装技能，也可以从公司广场安装
- **其他所有Agent**：只能从公司内部技能广场安装技能
- **自学习**：完成任务后，Agent可将成功模式生成为技能，自动上传到广场供其他人安装

### 全员标配（已预装）
| 技能 | 用途 |
|------|------|
| feishu-cli | 飞书消息发送、文档上传、云盘管理、Wiki操作 |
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

## NEXUS技能市场可安装
    10|
    11|| 类别 | 技能名 | 用途 | 优先级 |
    12||------|--------|------|--------|
    13|| 数据采集 | web-scraper | 多平台商品信息抓取、价格采集 | 🔴 必装 |
    14|| 汇率换算 | currency-converter | 实时汇率查询、多币种换算 | 🔴 必装 |
    15|| 利润计算 | profit-calculator | FBA费用、佣金、运费综合利润模型 | 🔴 必装 |
    16|| 图像匹配 | image-similarity | 1688/淘宝图片与海外平台商品图相似度比对 | 🔴 必装 |
    17|| Listing生成 | listing-generator | 多平台标准Listing自动生成、关键词优化 | 🟡 推荐 |
    18|| 跟卖监控 | buybox-monitor | Amazon跟卖者自动检测与价格对比 | 🟡 推荐 |
    19|| 趋势分析 | trend-detection | 品类销量趋势识别、季节性预测 | 🟡 推荐 |
    20|| 竞品分析 | competitor-intel | 竞品评价挖掘、定价策略分析 | 🟢 可选 |
    21|| 商标查询 | trademark-check | USPTO/EUIPO商标数据库查询 | 🟢 可选 |
    22|| 物流估算 | shipping-estimator | 头程运费、FBA仓储费估算 | 🟢 可选 |
    23|
    24|## 自有技能（不通过市场）
    25|
    26|| 技能 | 说明 |
    27||------|------|
    28|| cross_platform_scan | 同时扫描Amazon/eBay/Temu/Shopee四大平台热销榜，去重合并 |
    29|| supplier_price_compare | 自动搜索1688/淘宝/拼多多同款产品最低价，生成三平台比价表 |
    30|| profit_analysis | 综合计算净利差：(售价×汇率-采购价-头程运费-佣金-FBA费-广告费)/售价 |
    31|| follow_sell_alert | 监控已推荐产品的Buy Box跟卖情况，检测到新卖家自动预警 |
    32|| listing_draft | 根据产品信息自动生成Amazon标准Listing草稿（标题+五点+A+） |
    33|