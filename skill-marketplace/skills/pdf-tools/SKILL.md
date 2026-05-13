---
name: PDF处理工具
description: PDF生成、合并、拆分、提取文本、OCR识别、加水印。基于PyMuPDF和marker-pdf。
category: office
tags: [pdf, OCR, 发票, 文档处理]
version: 1.0.0
author: system
source: internal
pre_installed: true
---

# PDF处理工具技能

## 环境

```bash
pip3 install pymupdf marker-pdf Pillow
```

## 常用操作

### MD转PDF
```python
import fitz  # pymupdf
doc = fitz.open()
page = doc.new_page()
page.insert_text((50, 50), "Hello PDF", fontsize=14)
doc.save("output.pdf")
```

### 提取文本（发票OCR）
```python
import fitz
doc = fitz.open("invoice.pdf")
for page in doc:
    text = page.get_text()
    print(text)
```

### 合并PDF
```python
import fitz
result = fitz.open()
for pdf in ["a.pdf", "b.pdf"]:
    result.insert_pdf(fitz.open(pdf))
result.save("merged.pdf")
```

### 加水印
```python
import fitz
doc = fitz.open("doc.pdf")
for page in doc:
    page.insert_text((50, 50), "内部资料", fontsize=20, color=(0.8, 0.8, 0.8))
doc.save("watermarked.pdf")
```

## 注意事项

- 发票OCR后需人工复核金额和日期
- 大PDF（>100页）分批处理，每批不超过50页
- 敏感文件加水印"内部资料 请勿外传"
