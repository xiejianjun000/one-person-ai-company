---
name: Word文档生成
description: 使用python-docx生成专业Word文档——报告、方案、合同、标书。支持样式模板、表格、图表、页眉页脚。
category: office
tags: [word, docx, 文档, 报告, 合同]
version: 1.0.0
author: system
source: internal
pre_installed: true
---

# Word文档生成技能

## 环境

```bash
pip3 install python-docx
```

## 生成文档模板

```python
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = Document()

# 标题
title = doc.add_heading('文档标题', level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# 正文
doc.add_paragraph('正文内容...')

# 表格
table = doc.add_table(rows=3, cols=4, style='Light Grid Accent 1')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

# 保存
doc.save('output.docx')
```

## 常用场景

| 场景 | 模板特点 | 文件命名 |
|------|---------|---------|
| 投标方案 | 封面+目录+技术方案+报价+公司介绍 | 投标方案-项目名-V版本.md |
| 技术报告 | 摘要+方法+结果+结论+参考文献 | 技术报告-主题-日期.md |
| 合同 | 甲乙双方+条款+金额+签章 | 合同-项目名-版本.md |
| 会议纪要 | 时间地点+参会人+议题+决议+待办 | 会议纪要-日期.md |

## 注意事项

- 文档生成后先输出为.md→自检→再转docx
- 中文文档字体用"宋体"或"微软雅黑"
- 标题层级不超过3级
