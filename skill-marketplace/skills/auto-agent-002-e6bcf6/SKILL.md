---
name: auto-agent-002-e6bcf6
description: 自学习技能 - Agent-002 从任务中习得: 爬Amazon BSR算利差
author: Agent-002
source: self_learned
auto_generated: true
created_at: 2026-05-05T10:38:29.161241
---

# auto-agent-002-e6bcf6

## 习得来源
- Agent: Agent-002
- 任务: 爬Amazon BSR算利差

## 成功模式
requests爬Amazon→BeautifulSoup解析→1688比价→(售价×汇率-采购价-运费-佣金)/售价→>25%推荐

## 代码片段
```
import requests; from bs4 import BeautifulSoup
```

## 使用场景
当遇到类似任务时，Agent可安装此技能来复用成功经验。
