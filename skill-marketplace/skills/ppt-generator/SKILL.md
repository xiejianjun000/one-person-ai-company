---
name: PPT演示文稿生成
description: 使用python-pptx生成专业PPT——演示文稿、汇报材料、方案展示。支持母版、图表、动画。
category: office
tags: [ppt, pptx, 演示, 汇报, 方案]
version: 1.0.0
author: system
source: internal
pre_installed: true
---

# PPT演示文稿生成技能

## 环境

```bash
pip3 install python-pptx
```

## 生成模板

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.333)  # 16:9
prs.slide_height = Inches(7.5)

# 封面
slide = prs.slides.add_slide(prs.slide_layouts[0])
slide.shapes.title.text = "方案标题"
slide.placeholders[1].text = "一人AI公司 | 2026"

# 内容页
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "核心亮点"

# 表格
from pptx.util import Inches
rows, cols = 4, 3
table = slide.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(10), Inches(4)).table

prs.save("presentation.pptx")
```

## 常用场景

| 场景 | 页数 | 风格 |
|------|------|------|
| 产品发布会 | 10-15页 | 简洁大气，少字多图 |
| 投标答辩 | 15-20页 | 结构化，数据密集 |
| 周报/月报 | 5-8页 | 数据驱动，图表为主 |
| 路演/融资 | 10-12页 | 故事线，商业逻辑 |

## 设计规范

- 配色：企业蓝(#1a73e8)+白底+灰边框
- 字体：标题微软雅黑24pt，正文14pt
- 每页不超过5个要点
- 表格和图表优先于纯文字
